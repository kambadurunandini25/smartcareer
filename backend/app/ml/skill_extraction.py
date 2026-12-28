"""
Skill extraction from free text (job descriptions, resumes) - HYBRID NLP:

  A) Keyword matcher  : regex over a skill lexicon (aliases such as "k8s" -> Kubernetes). Precise, but only finds skills
                        that are written explicitly.
  B) ML classifier    : TF-IDF (1-2 word n-grams) + One-vs-Rest Logistic Regression, trained on labelled job descriptions.
                        Learns IMPLICIT phrases ("orchestrating clusters of workloads" -> Kubernetes).
  Hybrid = A or B. All three are evaluated on a held-out test set (precision / recall / F1).

FUTURE: swap B for a fine-tuned transformer (BERT / spaCy NER) - keep the same extract() output.
"""
import re
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.multiclass import OneVsRestClassifier
from sklearn.preprocessing import MultiLabelBinarizer


def _alias_regex(alias: str):
    return re.compile(r"(?<![a-z0-9+#])" + re.escape(alias.lower()) + r"(?![a-z0-9+#])")


def _prf(true_sets, pred_sets):
    tp = sum(len(t & p) for t, p in zip(true_sets, pred_sets))
    fp = sum(len(p - t) for t, p in zip(true_sets, pred_sets))
    fn = sum(len(t - p) for t, p in zip(true_sets, pred_sets))
    prec = tp / (tp + fp) if tp + fp else 0.0
    rec = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * prec * rec / (prec + rec) if prec + rec else 0.0
    return dict(precision=round(prec, 3), recall=round(rec, 3), f1=round(f1, 3))


class SkillExtractor:
    def __init__(self, lexicon: dict[str, list[str]]):
        self.lexicon = lexicon
        self._patterns = {s: [(a, _alias_regex(a)) for a in aliases] for s, aliases in lexicon.items()}
        self.threshold = 0.4
        self.metrics: dict = {}

    # ---------- A) keyword matcher ----------
    def keyword_matches(self, text: str) -> dict[str, dict]:
        low = text.lower()
        found = {}
        for skill, pats in self._patterns.items():
            spans, aliases = [], set()
            for alias, rx in pats:
                for m in rx.finditer(low):
                    spans.append((m.start(), m.end()))
                    aliases.add(alias)
            if spans:
                found[skill] = dict(mentions=len(spans), matched=sorted(aliases), spans=spans)
        return found

    # ---------- B) ML classifier ----------
    def fit(self, docs: list[dict], seed: int = 7):
        texts = [d["text"] for d in docs]
        self.mlb = MultiLabelBinarizer(classes=sorted(self.lexicon))
        Y = self.mlb.fit_transform([d["skills"] for d in docs])
        n = len(docs)
        idx = np.random.RandomState(seed).permutation(n)
        tr, va, te = idx[: int(n * .6)], idx[int(n * .6): int(n * .8)], idx[int(n * .8):]

        def build():
            return (TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True, min_df=2),
                    OneVsRestClassifier(LogisticRegression(C=12, max_iter=500)))

        vec, clf = build()
        clf.fit(vec.fit_transform([texts[i] for i in tr]), Y[tr])
        # choose the probability threshold on the validation set
        val_prob = clf.predict_proba(vec.transform([texts[i] for i in va]))
        val_true = [set(d["skills"]) for d in (docs[i] for i in va)]
        best_t, best_f1 = 0.4, -1
        for t in np.arange(0.2, 0.7, 0.05):
            pred = [set(self.mlb.classes_[row >= t]) for row in val_prob]
            f1 = _prf(val_true, pred)["f1"]
            if f1 > best_f1:
                best_t, best_f1 = float(t), f1
        self.threshold = round(best_t, 2)

        # honest evaluation on the untouched test set
        test_texts = [texts[i] for i in te]
        test_true = [set(docs[i]["skills"]) for i in te]
        test_prob = clf.predict_proba(vec.transform(test_texts))
        ml_pred = [set(self.mlb.classes_[row >= self.threshold]) for row in test_prob]
        kw_pred = [set(self.keyword_matches(t)) for t in test_texts]
        hy_pred = [a | b for a, b in zip(kw_pred, ml_pred)]
        self.metrics = dict(
            train_docs=len(tr), validation_docs=len(va), test_docs=len(te), threshold=self.threshold,
            keyword=_prf(test_true, kw_pred), ml=_prf(test_true, ml_pred), hybrid=_prf(test_true, hy_pred),
        )
        # final model: retrain on everything for deployment
        self.vec, self.clf = build()
        self.clf.fit(self.vec.fit_transform(texts), Y)
        return self

    def ml_scores(self, text: str) -> dict[str, float]:
        prob = self.clf.predict_proba(self.vec.transform([text]))[0]
        return dict(zip(self.mlb.classes_, map(float, prob)))

    # ---------- hybrid extraction ----------
    def extract(self, text: str, ml_threshold: float | None = None) -> list[dict]:
        thr = self.threshold if ml_threshold is None else ml_threshold
        kw = self.keyword_matches(text)
        scores = self.ml_scores(text)
        out = []
        for skill in sorted(set(kw) | {s for s, p in scores.items() if p >= thr}):
            if skill in kw:
                out.append(dict(skill=skill, method="keyword", confidence=1.0, mentions=kw[skill]["mentions"],
                                matched=kw[skill]["matched"], spans=kw[skill]["spans"], ml_score=round(scores[skill], 2)))
            else:
                out.append(dict(skill=skill, method="ml", confidence=round(scores[skill], 2), mentions=0, matched=[], spans=[],
                                ml_score=round(scores[skill], 2)))
        out.sort(key=lambda d: (-(d["method"] == "keyword"), -d["confidence"], d["skill"]))
        return out
