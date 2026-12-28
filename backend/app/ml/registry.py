"""Trains / holds every ML model once (at server start) so requests are fast."""
import threading
from app.services.data_loader import _read
from app.ml.skill_extraction import SkillExtractor
from app.ml.role_model import RoleClassifier

_lock = threading.Lock()
_state: dict = {}

DISCLAIMER = ("Models are trained on SIMULATED sample data. Metrics demonstrate that the pipeline works; "
              "they are not real-world accuracy figures.")


def warm_up():
    with _lock:
        if _state:
            return _state
        docs = _read("descriptions.json")
        _state["extractor"] = SkillExtractor(_read("lexicon.json")).fit(docs)
        _state["role_clf"] = RoleClassifier().fit(docs)
        _state["n_docs"] = len(docs)
        return _state


def state():
    return _state or warm_up()
