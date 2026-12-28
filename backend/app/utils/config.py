"""Central settings. Change them here (or in backend/.env) instead of searching through the code."""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent          # .../backend/app
DATA_DIR = BASE_DIR / "data"
DB_PATH = BASE_DIR / "smart_career.db"                      # used only for SQLite (the default)


def _load_dotenv():
    """Read backend/.env (KEY=VALUE lines) so beginners do not have to set environment variables by hand."""
    f = BASE_DIR.parent / ".env"
    if f.exists():
        for line in f.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


_load_dotenv()

# SQLite by default. For MySQL set DATABASE_URL, e.g.  mysql+pymysql://user:password@localhost:3306/smart_career
DATABASE_URL = os.getenv("DATABASE_URL") or f"sqlite:///{DB_PATH.as_posix()}"
# Admin login (protects dataset upload and the skill dictionary). CHANGE THE DEFAULT PASSWORD.
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "admin123")
TOKEN_HOURS = 8

# Frontend dev-server addresses that are allowed to call the API (CORS)
ALLOWED_ORIGINS = ["http://localhost:5173", "http://127.0.0.1:5173"]

LEVELS = {"Beginner": 1, "Intermediate": 2, "Advanced": 3}
LEVEL_NAMES = {1: "Beginner", 2: "Intermediate", 3: "Advanced"}
