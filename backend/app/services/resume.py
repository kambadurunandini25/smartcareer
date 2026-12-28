"""
Resume scanner: PDF / DOCX / TXT  ->  text  ->  skills (+ estimated proficiency levels).

Proficiency is a HEURISTIC estimate from the text (mentions, years of experience, words like "expert" or "basic").
It is shown to the student as an editable suggestion, never as a fact.
Files are processed in memory and never saved.
"""
import io
import re
from app.ml.registry import state
from app.utils.config import LEVEL_NAMES

MAX_BYTES = 5 * 1024 * 1024
ALLOWED = {".pdf", ".docx", ".txt"}
STRONG = re.compile(r"\b(expert|advanced|mastery|architect)\b")
ADV = re.compile(r"\b(proficient|strong|extensive|deep|lead|led|senior)\b")
BEG = re.compile(r"\b(basic|beginner|familiar|familiarity|exposure|learning|coursework|introductory|currently learning)\b")
YEARS = re.compile(r"(\d{1,2})\s*\+?\s*(?:years|yrs|year)")


class ResumeError(ValueError):
    pass


def extract_text(filename: str, data: bytes) -> str:
    ext = "." + filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if ext not in ALLOWED:
        raise ResumeError("Unsupported file type. Please upload a PDF, DOCX or TXT file.")
    if len(data) > MAX_BYTES:
        raise ResumeError("File is too large (max 5 MB).")
    if not data:
        raise ResumeError("The file is empty.")
    try:
        if ext == ".pdf":
            from pypdf import PdfReader
            reader = PdfReader(io.BytesIO(data))
            text = "\n".join((page.extract_text() or "") for page in reader.pages[:10])
        elif ext == ".docx":
            from docx import Document
            doc = Document(io.BytesIO(data))
            parts = [p.text for p in doc.paragraphs]
            for table in doc.tables:
                for row in table.rows:
                    parts.extend(c.text for c in row.cells)
            text = "\n".join(parts)
        else:
            text = data.decode("utf-8", errors="ignore")
    except Exception:
        raise ResumeError("Could not read this file. It may be corrupted or password protected.")
    if len(text.strip()) < 30:
        raise ResumeError("No readable text found. Scanned/image PDFs are not supported - try a text-based PDF or paste the text.")
    return text


def _segment(text: str, a: int, b: int) -> str:
    """The phrase around a match, bounded by commas, full stops, semicolons or line breaks."""
    left = max(text.rfind(ch, 0, a) for ch in ".,;\n:")
    rights = [i for i in (text.find(ch, b) for ch in ".,;\n") if i != -1]
    return text[left + 1: min(rights) if rights else len(text)]


def _estimate_level(text_low: str, item: dict) -> tuple[int, str]:
    if item["method"] != "keyword":
        return 1, "Inferred by the ML model from related wording - please confirm."
    score, why = 1, []
    if item["mentions"] >= 2:
        score += 1; why.append(f"mentioned {item['mentions']} times")
    ctx = " ".join(_segment(text_low, a, b) for a, b in item["spans"][:6])
    if STRONG.search(ctx):
        score += 2; why.append("expert/advanced wording")
    elif ADV.search(ctx):
        score += 1; why.append("strength wording")
    years = [int(y) for y in YEARS.findall(ctx)]
    if years and max(years) >= 2:
        score += 1; why.append(f"{max(years)}+ years mentioned")
    if BEG.search(ctx):
        score = min(score, 1); why.append("beginner wording")
    return max(1, min(3, score)), ("; ".join(why) or "mentioned once")


def analyze_text(text: str) -> dict:
    st = state()
    text = text[:60000]
    items = st["extractor"].extract(text, ml_threshold=0.55)  # stricter threshold: resumes differ from job ads
    low = text.lower()
    skills = []
    for it in items:
        lvl, why = _estimate_level(low, it)
        skills.append(dict(name=it["skill"], level=LEVEL_NAMES[lvl], method=it["method"], confidence=it["confidence"],
                           mentions=it["mentions"], matched=it["matched"], reason=why))
    skill_text = " ".join(s["name"].lower() for s in skills) or text[:3000]
    roles = st["role_clf"].predict(skill_text, top=3)
    return dict(characters=len(text), words=len(text.split()), skills=skills, suggested_roles=roles,
                note="Levels are estimated from the text. Review and edit before applying them to your profile.")
