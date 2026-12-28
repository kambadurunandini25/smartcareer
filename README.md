# Smart Career: AI-Based Job Trend Prediction and Skill Gap Development

A working **prototype** (React + Vite frontend, FastAPI backend, SQLite or MySQL, scikit-learn).
**All job-market data is simulated sample data.** The models and agents are real, but their numbers show that the method works, not real-world accuracy. Upload a real CSV on the *Job Data Collection* page and everything is recalculated.

## The 11 modules and where to find them
| # | Module | Page in the app |
|---|---|---|
| 1 | Job data collection | Job Data Collection (CSV upload with field validation, sample dataset) |
| 2 | Cleaning and preprocessing | Data Cleaning (before/after report) |
| 3 | Skill extraction | Skill Extraction (editable dictionary, frequency by role / industry / time) |
| 4 | Job trend analysis | Job Market Trends |
| 5 | Future job demand prediction | Job Demand Prediction (**Forecasting Agent**, MAE / RMSE) |
| 6 | Future skill demand prediction | Skill Demand Prediction (High Demand / Emerging / Stable / Declining) |
| 7 | Student profile | Student Profile (+ **Resume Scanner** to fill skills from a resume) |
| 8 | Skill gap analysis | Skill Gap Analysis (**Skill Gap Agent**: current + future gaps) |
| 9 | Personalized recommendation | Skill Recommendations (**Recommendation Agent**: score + reason) |
| 10 | Learning roadmap | Learning Roadmap (phases, practice tasks, progress tracking) |
| 11 | Career guidance / Q&A | **Career Counsellor Agent** - the floating agent icon (bottom-right) on every page |

Workflow: CSV -> clean -> extract skills -> monthly counts -> Forecasting Agent -> Skill Gap Agent -> Recommendation Agent -> Roadmap -> Career Counsellor.
Dark mode (moon icon), quick search (Ctrl + K) and a first-visit onboarding wizard are included.

## Run it on Windows (PowerShell or CMD) - needs Python 3.10+ and Node.js 18+
Open **two** terminals in the `smart-career` folder.

**Terminal 1 - backend**
```
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```
Wait for `Application startup complete` (the first start takes a few seconds). Health check: http://localhost:8000/api/health - API docs: http://localhost:8000/docs
(PowerShell: if activation is blocked run `Set-ExecutionPolicy -Scope Process Bypass` first.)

**Terminal 2 - frontend**
```
cd frontend
npm install
npm run dev
```
Open **http://localhost:5173**. Keep both terminals open.

## Settings: `backend\.env` (database and admin password)
```
cd backend
copy .env.example .env
```
Then edit `.env` with Notepad. If there is no `.env` file the defaults are used (SQLite, admin password `admin123`).

### Admin login
Open the dashboard to choose **Student** or **Admin** sign-in. Students can create an account with their name, email, and a password (minimum 8 characters), then sign in with those credentials. Accounts are stored in the configured database. The signed-in session expires after 8 hours. Students see career, market, and profile tools; the data pipeline and dataset management are available only to admins.

Admins use the **admin password** (set with `ADMIN_PASSWORD` in `backend\.env`; default: `admin123`). Uploading a dataset, reloading the sample, and changing the skill dictionary remain admin-only. **Change the default password** before using the app beyond local development.

### Using MySQL instead of SQLite
SQLite needs no setup and is the default. For MySQL:
1. Install MySQL Server and create a database and user (MySQL Workbench or the `mysql` command line):
   ```
   CREATE DATABASE smart_career CHARACTER SET utf8mb4;
   CREATE USER 'smart'@'localhost' IDENTIFIED BY 'choose-a-password';
   GRANT ALL ON smart_career.* TO 'smart'@'localhost';
   ```
2. In `backend\.env` add (use your own password):
   ```
   DATABASE_URL=mysql+pymysql://smart:choose-a-password@localhost:3306/smart_career
   ```
3. Restart the backend. The tables are created automatically and the sample dataset is loaded. *Job Data Collection* shows **Database: MySQL**.

The same code runs on both. It was tested end to end on SQLite and on MariaDB 10.11 (a MySQL-compatible server); results were identical.

## Jupyter notebooks (`notebooks/`)
`01_data_cleaning_and_skill_extraction.ipynb` (Modules 1-3) and `02_demand_forecasting.ipynb` (Modules 5-6) run the project's own code step by step, with charts and tables, and are already executed. To open them:
```
cd backend
venv\Scripts\activate
pip install notebook matplotlib
cd ..\notebooks
jupyter notebook
```

## Folder guide
| Path | What it does |
|---|---|
| `backend/app/main.py` | FastAPI app, CORS, error handling, start-up (trains models, loads the sample data) |
| `backend/app/pipeline/` | Modules 1-4: `cleaning.py`, `dictionary.py`, `extraction.py`, `runner.py` (runs the pipeline), `trends.py`, `requirements.py` (what each role needs, from postings) |
| `backend/app/agents/` | `forecasting_agent.py`, `skill_gap_agent.py`, `recommendation_agent.py`, `career_counsellor_agent.py` |
| `backend/app/ml/` | `forecasting.py` (3 candidate models + back-test), resume-scanner NLP models |
| `backend/app/services/` | `learning_roadmap.py`, `career_paths.py`, `resume.py`, `profile_store.py` |
| `backend/app/routes/` | API endpoints (data, trends, student, counsellor, resume, profile, auth) |
| `backend/app/utils/` | `db.py` (SQLite/MySQL layer), `auth.py` (admin token), `config.py` |
| `backend/app/data/` | `sample_jobs.csv` (simulated postings) and skill / lexicon JSON files |
| `backend/scripts/` | `generate_sample_csv.py` creates the sample dataset |
| `frontend/src/pages/` | The app's pages; `components/`, `layouts/`, `services/api.js`, `context/` |
| `notebooks/` | The two Jupyter notebooks |
| `docs/screenshots/` | Screenshots of the application |

## How the agents work (they are algorithms, not LLMs)
| Agent | Method |
|---|---|
| Forecasting | Monthly counts -> time features -> 3 candidate models (Linear, Ridge + seasonality, damped Holt) -> rolling back-test (MAE, RMSE, MAPE) -> best model per series -> next-12-month forecast, Increasing / Stable / Decreasing label, skill categories and ranking |
| Skill Gap | Role requirements from postings (share of postings) vs the student's levels (Beginner = 1, Intermediate = 2, Advanced = 3) -> current gaps, future gaps (rising skills), priority, readiness and gap score |
| Recommendation | Score = gap size 30% + role importance 25% + predicted growth 20% + market demand 15% + student interest 10%; a plain-language reason for each skill |
| Career Counsellor | Intent rules + skill dictionary + role names -> asks the other agents for facts -> answers and labels the source (dataset / general guidance) |

## Assumptions to mention in your review
- Data is simulated. Real postings rarely state proficiency, so the **target level** for a role is a documented rule: Intermediate for skills in 60%+ of the role's postings, Beginner otherwise (`pipeline/requirements.py`).
- The Career Counsellor does not use a language model. It answers career questions about this project; for other topics it says so. An LLM can be put behind `CareerCounsellorAgent.answer()` later without changing the API.
- Student accounts use salted PBKDF2 password hashes. Career profile and roadmap progress are not yet isolated per student account; the optional profile API currently stores one shared profile record.

## API (open http://localhost:8000/docs for the full list)
`/api/data/*` (status, upload, preview, cleaning report, skill dictionary, analytics) - `/api/trends/overview` - `/api/forecast/roles`, `/api/forecast/skills` - `/api/student/*` (options, skill-gap, recommendations, roadmap, career-paths) - `/api/counsellor/chat` - `/api/resume/*` - `/api/profile` - `/api/auth/login`, `/api/auth/student/*`
