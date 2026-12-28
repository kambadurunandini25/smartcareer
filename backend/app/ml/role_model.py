"""
Job-role classifier + career matching.

RoleClassifier : TF-IDF + Logistic Regression that predicts the job role from text (a job description, resume text or a
                 list of skills). Evaluated on a held-out test set.
career_match() : blends (a) cosine similarity between the student's skill vector and each role's requirement vector with
                 (b) the classifier probability. Explainable + learned.
FUTURE: replace with a learned embedding model / collaborative filtering.
"""
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score


class RoleClassifier:
    def fit(self, docs: list[dict], seed: int = 7):
        texts = [d["text"] for d in docs]
        titles = np.array([d["title"] for d in docs])
        idx = np.random.RandomState(seed).permutation(len(docs))
        cut = int(len(docs) * 0.8)
        tr, te = idx[:cut], idx[cut:]
        vec = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True, min_df=2)
        clf = LogisticRegression(C=8, max_iter=1000)
        clf.fit(vec.fit_transform([texts[i] for i in tr]), titles[tr])
        pred = clf.predict(vec.transform([texts[i] for i in te]))
        top3 = clf.predict_proba(vec.transform([texts[i] for i in te]))
        top3_hit = np.mean([titles[i] in clf.classes_[np.argsort(p)[-3:]] for i, p in zip(te, top3)])
        self.metrics = dict(train_docs=len(tr), test_docs=len(te), accuracy=round(float(accuracy_score(titles[te], pred)), 3),
                            top3_accuracy=round(float(top3_hit), 3), classes=len(clf.classes_))
        self.vec = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True, min_df=2)
        self.clf = LogisticRegression(C=8, max_iter=1000)
        self.clf.fit(self.vec.fit_transform(texts), titles)
        return self

    def predict(self, text: str, top: int = 3) -> list[dict]:
        prob = self.clf.predict_proba(self.vec.transform([text]))[0]
        order = np.argsort(prob)[::-1][:top]
        return [dict(role=str(self.clf.classes_[i]), probability=round(float(prob[i]), 3)) for i in order]

    def proba_all(self, text: str) -> dict[str, float]:
        prob = self.clf.predict_proba(self.vec.transform([text]))[0]
        return {str(c): float(p) for c, p in zip(self.clf.classes_, prob)}
