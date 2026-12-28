"""
Module 2 - Data cleaning and preprocessing.

Steps (each one is counted in the report shown to the student / admin):
  1. normalize column names and validate required fields
  2. drop rows that cannot be used (no title, no usable date, no description AND no skills)
  3. standardize job titles   ("Sr. Java Dev", "JAVA DEVELOPER" -> Java Developer)
  4. standardize skills       ("ML", "machine-learning" -> Machine Learning)  using the skill dictionary
  5. clean job descriptions   (remove HTML, symbols, emojis; lower-case)
  6. standardize location / industry / employment type; parse salary, experience, dates
  7. handle missing values    (documented per field)
  8. remove exact and near duplicate postings
"""
import re
import numpy as np
import pandas as pd
from app.pipeline import dictionary as skilldict
from app.pipeline.text_utils import clean_description, had_html, had_symbols, norm

REQUIRED_FIELDS = ["job_title", "company", "location", "salary", "experience", "job_description", "required_skills",
                   "posting_date", "employment_type", "industry"]
HEADER_ALIASES = {"title": "job_title", "job": "job_title", "role": "job_title", "description": "job_description", "skills": "required_skills",
                  "skill": "required_skills", "date": "posting_date", "posted_date": "posting_date", "type": "employment_type",
                  "job_type": "employment_type", "company_name": "company", "city": "location", "experience_required": "experience"}

# ordered: first match wins (specific before generic)
ROLE_RULES = [
    ("Machine Learning Engineer", r"machine learning|\bml\b|\bmlops\b"),
    ("AI Engineer", r"\bai\b|\ba\.i\.|artificial intelligence|generative"),
    ("Data Scientist", r"data scien"),
    ("Data Analyst", r"data analy|business analy|bi analyst"),
    ("Full Stack Developer", r"full\s*stack"),
    ("Cloud Engineer", r"cloud|devops|\baws\b|site reliability|\bsre\b"),
    ("Frontend Developer", r"front\s*end|\breact\b|\bui developer|\bui engineer"),
    ("Backend Developer", r"back\s*end"),
    ("Java Developer", r"\bjava\b"),
    ("Python Developer", r"python"),
    ("Software Engineer", r"software|\bsde\b|programmer|developer|engineer"),
]
LOCATION_MAP = {"Bengaluru": ["bengaluru", "bangalore", "blr"], "Hyderabad": ["hyderabad", "hyd"], "Pune": ["pune"], "Chennai": ["chennai", "madras"],
                "Mumbai": ["mumbai", "bombay"], "Delhi NCR": ["delhi", "new delhi", "gurgaon", "gurugram", "noida", "ncr"], "Remote": ["remote", "work from home", "wfh"]}
INDUSTRY_MAP = {"IT Services": ["it services", "information technology", "it"], "Banking & Finance": ["banking", "bfsi", "finance"],
                "E-commerce": ["ecommerce", "e commerce"], "Healthcare": ["healthcare", "health care"], "Startups": ["startup"]}
EMP_MAP = {"Full-time": ["full time", "fulltime", "permanent"], "Part-time": ["part time"], "Internship": ["intern", "internship"], "Contract": ["contract", "contractual"]}


MANDATORY = {"job_title": "Job title", "posting_date": "Posting date"}          # plus: description OR skills
FIELD_LABELS = {"job_title": "Job title", "company": "Company", "location": "Location", "salary": "Salary (Indian rupees)", "experience": "Experience",
                "job_description": "Job description", "required_skills": "Required skills", "posting_date": "Posting date",
                "employment_type": "Employment type", "industry": "Industry"}
SYNONYMS = {
    "job_title": ["job_title", "title", "job_title_short", "position", "designation", "job", "role", "job_role"],
    "company": ["company", "company_name", "employer", "organization", "organisation"],
    "location": ["location", "job_location", "city", "work_location", "place", "region"],
    "salary": ["salary", "job_salary", "salary_range", "ctc", "compensation", "pay", "med_salary", "salary_year_avg"],
    "experience": ["experience", "job_experience_required", "experience_required", "formatted_experience_level", "experience_level", "years_of_experience", "exp", "seniority"],
    "job_description": ["job_description", "description", "job_desc", "jd", "details", "responsibilities"],
    "required_skills": ["required_skills", "skills", "key_skills", "job_skills", "skills_desc", "skill_set", "skillset", "tags"],
    "posting_date": ["posting_date", "posted_date", "date_posted", "listed_time", "original_listed_time", "job_posted_date", "first_seen", "posted_on", "created_at", "crawl_timestamp", "date"],
    "employment_type": ["employment_type", "job_type", "formatted_work_type", "work_type", "job_schedule_type", "schedule", "type"],
    "industry": ["industry", "industry_type", "sector", "functional_area", "role_category", "category", "department"],
}


def _key(col) -> str:
    return re.sub(r"[\s\-]+", "_", str(col).strip().lower())


def suggest_mapping(columns: list[str]) -> dict[str, dict]:
    """For each standard field guess which column of the uploaded file holds it: {field: {column, match}} (match = exact / guess / none)."""
    keys = {c: _key(c) for c in columns}
    used, out = set(), {}
    for field, syns in SYNONYMS.items():
        pick, how = None, "none"
        for syn in syns:                                           # exact synonym, in priority order
            col = next((c for c, k in keys.items() if k == syn and c not in used), None)
            if col:
                pick, how = col, "exact"; break
        if not pick:
            for syn in syns[:6]:                                   # looser: the column name contains the synonym
                col = next((c for c, k in keys.items() if len(syn) >= 4 and syn in k and c not in used), None)
                if col:
                    pick, how = col, "guess"; break
        if pick:
            used.add(pick)
        out[field] = dict(column=pick, match=how)
    return out


def apply_mapping(df: pd.DataFrame, mapping: dict[str, str | None]) -> pd.DataFrame:
    """Build the standard 10-column table from the uploaded file. Fields left unmapped are empty (handled by the cleaning rules)."""
    cols = set(df.columns)
    for f, c in mapping.items():
        if c and c not in cols:
            raise ValueError(f"Column '{c}' was not found in the file.")
    out = pd.DataFrame({f: (df[mapping[f]] if mapping.get(f) else np.nan) for f in REQUIRED_FIELDS})
    if not mapping.get("job_title"):
        raise ValueError("Please choose the column that holds the job title.")
    if not mapping.get("posting_date"):
        raise ValueError("Please choose the column that holds the posting date (needed for trends and forecasts).")
    if not mapping.get("job_description") and not mapping.get("required_skills"):
        raise ValueError("Please choose at least one of: job description or required skills (skills are extracted from them).")
    return out


def normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    cols = {}
    for c in df.columns:
        k = re.sub(r"[\s\-]+", "_", str(c).strip().lower())
        cols[c] = HEADER_ALIASES.get(k, k)
    return df.rename(columns=cols)


def missing_fields(df: pd.DataFrame) -> list[str]:
    return [f for f in REQUIRED_FIELDS if f not in df.columns]


def parse_dates(series: pd.Series) -> pd.Series:
    """Understands ISO dates (2025-03-05, read year-first), day-first text (05/03/2025, Mar 05 2025),
    timestamps with a time zone, and epoch numbers in seconds or milliseconds (as in LinkedIn exports)."""
    s = series.astype(str).str.strip()
    num = pd.to_numeric(series, errors="coerce")
    is_num = num.notna() & (num > 1e8)
    ms, sec = is_num & (num > 1e11), is_num & (num <= 1e11)
    iso = s.str.match(r"^\d{4}-\d{2}-\d{2}") & ~is_num
    a = pd.to_datetime(s.where(iso).str[:10], format="%Y-%m-%d", errors="coerce")
    b = pd.to_datetime(s.where(~iso & ~is_num), format="mixed", dayfirst=True, errors="coerce", utc=True).dt.tz_localize(None)
    e1 = pd.to_datetime(num.where(ms), unit="ms", errors="coerce")
    e2 = pd.to_datetime(num.where(sec), unit="s", errors="coerce")
    return a.fillna(b).fillna(e1).fillna(e2)


def standardize_title(title) -> tuple[str, str]:
    t = norm(title)
    seniority = "Senior" if re.search(r"\bsr\b|senior", t) else "Junior" if re.search(r"\bjr\b|junior|trainee|intern|sde 1|sde-1", t) else "Lead" if re.search(r"lead|principal", t) else "Not specified"
    for role, pattern in ROLE_RULES:
        if re.search(pattern, t):
            return role, seniority
    return "Other", seniority


def _map(value, mapping, default):
    """Standardize a category value; empty / NaN -> default; unknown but non-empty values are kept (title-cased)."""
    if value is None or (isinstance(value, float) and np.isnan(value)) or not str(value).strip():
        return default
    v = norm(value)
    for canon, keys in mapping.items():
        if any(re.search(r"(?<![a-z])" + re.escape(k) + r"(?![a-z])", v) for k in keys):
            return canon
    v = str(value).strip()
    return v.title() if (v.islower() or (v.isupper() and len(v) > 3)) else v


def parse_salary(text):
    """-> (min_lpa, max_lpa) or (nan, nan).  Handles '6-10 LPA', '₹8,00,000 - ₹12,00,000', '12 Lakhs per annum'."""
    nums = [float(n) for n in re.findall(r"\d+(?:\.\d+)?", str(text).replace(",", ""))]
    if not nums:
        return np.nan, np.nan
    nums = [n / 100000 if n >= 10000 else n for n in nums[:2]]
    lo, hi = min(nums), max(nums)
    return (lo, hi) if 0.5 <= lo and hi <= 150 else (np.nan, np.nan)


EXP_WORDS = [(r"intern|fresher|entry|trainee|graduate", (0.0, 1.0)), (r"associate|junior|\bjr\b", (1.0, 3.0)), (r"mid", (3.0, 6.0)),
             (r"director|executive|\bvp\b|head of", (10.0, 15.0)), (r"senior|\bsr\b|lead|principal|manager", (6.0, 9.0))]


def parse_experience(text):
    """-> (min_years, max_years, level).  Understands '2-5 yrs', '3+ years', 'Fresher' and level words such as 'Mid-Senior level'."""
    t = norm(text)
    if not t:
        return np.nan, np.nan, "Not specified"
    nums = [float(n) for n in re.findall(r"\d+(?:\.\d+)?", t)]
    if re.search(r"fresher|entry", t) or not nums:
        hit = next((v for rx, v in EXP_WORDS if re.search(rx, t)), None)
        if hit is None:
            return np.nan, np.nan, "Not specified"
        lo, hi = hit
    else:
        lo = nums[0]
        hi = nums[1] if len(nums) > 1 else (lo + 3 if "+" in str(text) else lo)
    level = "Fresher (0-1 yrs)" if lo < 1 else "Junior (1-3 yrs)" if lo < 3 else "Mid-level (3-6 yrs)" if lo < 6 else "Senior (6+ yrs)"
    return lo, hi, level


def standardize_skill_tokens(raw, amap: dict[str, str]):
    """'ML, machine-learning, Django' -> (['Machine Learning'], ['django'])  = (mapped, unmapped)"""
    if raw is None or (isinstance(raw, float) and np.isnan(raw)) or not str(raw).strip():
        return [], []
    mapped, unmapped = [], []
    for tok in re.split(r"[,;|\n]+", str(raw)):
        n = norm(re.sub(r"[\[\]'\"]", "", tok))        # also reads Python-style lists: ['python', 'sql']
        if not n or len(n) > 60:
            continue
        (mapped if n in amap else unmapped).append(amap.get(n, n))
    return list(dict.fromkeys(mapped)), list(dict.fromkeys(unmapped))


def clean(raw: pd.DataFrame, tech_only: bool = False) -> tuple[pd.DataFrame, dict]:
    df = normalize_columns(raw.copy())
    df = df[REQUIRED_FIELDS].copy()
    df.insert(0, "raw_row", np.arange(1, len(df) + 1))
    report: dict = dict(rows_in=int(len(df)), steps=[])
    blank = lambda s: s.isna() | (s.astype(str).str.strip() == "")
    report["missing"] = {f: int(blank(df[f]).sum()) for f in REQUIRED_FIELDS}

    # ---- 7a. exact duplicates (before any cleaning) ----
    before = len(df)
    df = df.drop_duplicates(subset=REQUIRED_FIELDS, keep="first")
    report["duplicates_exact"] = int(before - len(df))

    # ---- 2. drop unusable rows ----
    amap = skilldict.alias_map()
    dropped = {}
    no_title = blank(df["job_title"]); dropped["No job title"] = int(no_title.sum()); df = df[~no_title]
    df["posting_date"] = parse_dates(df["posting_date"])
    bad_date = df["posting_date"].isna(); dropped["Unreadable posting date"] = int(bad_date.sum()); df = df[~bad_date]
    no_info = blank(df["job_description"]) & blank(df["required_skills"]); dropped["No description and no skills"] = int(no_info.sum()); df = df[~no_info]
    report["dropped"] = {k: v for k, v in dropped.items() if v}
    if df.empty:
        raise ValueError("No usable rows: every row is missing a title, a readable posting date, or both description and skills. Check the column mapping.")

    # ---- 3. titles ----
    titles = df["job_title"].map(standardize_title)
    df["role"] = titles.map(lambda x: x[0]); df["seniority"] = titles.map(lambda x: x[1])
    pairs = pd.DataFrame({"before": df["job_title"].astype(str).str.strip(), "after": df["role"]})
    if tech_only:                                  # drop postings that are not one of the tech roles (useful for big mixed files)
        keep = df["role"] != "Other"
        dropped["Non-tech postings (filtered out)"] = int((~keep).sum())
        report["dropped"] = {k: v for k, v in dropped.items() if v}
        df, pairs = df[keep], pairs[keep.values]
        if df.empty:
            raise ValueError("No tech postings found in this file. Untick 'Keep only tech postings' or check the job title column.")
    changed = pairs[pairs["before"] != pairs["after"]].value_counts().reset_index(name="count").head(10)
    report["titles"] = dict(unique_before=int(df["job_title"].astype(str).str.strip().str.lower().nunique()), unique_after=int(df["role"].nunique()),
                            other=int((df["role"] == "Other").sum()), examples=changed.to_dict("records"))

    # ---- 4. skills (column) ----
    tok = df["required_skills"].map(lambda r: standardize_skill_tokens(r, amap))
    df["skills_from_column"] = tok.map(lambda x: "|".join(x[0]))
    df["unmapped_tokens"] = tok.map(lambda x: "|".join(x[1]))
    variants: dict[str, set] = {}
    for raw_val in df["required_skills"].dropna():
        for t in re.split(r"[,;|\n]+", str(raw_val)):
            t = t.strip()
            if t and norm(t) in amap:
                variants.setdefault(amap[norm(t)], set()).add(t)
    merges = sorted(([k, sorted(v)] for k, v in variants.items() if len(v) > 1), key=lambda x: -len(x[1]))[:8]
    report["skills"] = dict(unique_before=int(len({t.strip() for r in df["required_skills"].dropna() for t in re.split(r"[,;|\n]+", str(r)) if t.strip()})),
                            unique_after=int(len(variants)), merge_examples=[dict(canonical=k, variants=v) for k, v in merges])
    df["required_skills_raw"] = df["required_skills"].fillna("")

    # ---- 5. descriptions ----
    desc_raw = df["job_description"].fillna("").astype(str)
    html_rows = int(desc_raw.map(had_html).sum()); sym_rows = int(desc_raw.map(had_symbols).sum())
    df["description_clean"] = desc_raw.map(clean_description)
    ex = df[desc_raw.map(had_html) | desc_raw.map(had_symbols)].head(3)
    report["descriptions"] = dict(with_html=html_rows, with_symbols=sym_rows,
                                  examples=[dict(before=str(b)[:170], after=a[:170]) for b, a in zip(desc_raw[ex.index], ex["description_clean"])])

    # ---- 6. standardize other fields ----
    df["location"] = df["location"].map(lambda v: _map(v, LOCATION_MAP, "Unknown"))
    df["industry"] = df["industry"].map(lambda v: _map(v, INDUSTRY_MAP, "Other"))
    df["employment_type"] = df["employment_type"].map(lambda v: _map(v, EMP_MAP, "Full-time"))
    df["company"] = df["company"].fillna("").astype(str).str.strip().replace("", "Not specified")
    sal = df["salary"].map(parse_salary)
    df["salary_min_lpa"] = sal.map(lambda x: x[0]); df["salary_max_lpa"] = sal.map(lambda x: x[1])
    exp = df["experience"].map(parse_experience)
    df["exp_min_years"] = exp.map(lambda x: x[0]); df["exp_max_years"] = exp.map(lambda x: x[1]); df["experience_level"] = exp.map(lambda x: x[2])

    # ---- 7b. missing values ----
    sal_missing = int(df["salary_min_lpa"].isna().sum())
    for col in ("salary_min_lpa", "salary_max_lpa"):
        df[col] = df[col].fillna(df.groupby("role")[col].transform("median")).fillna(df[col].median()).round(1)
    df["salary_imputed"] = [bool(x) for x in (sal.map(lambda x: np.isnan(x[0])))]
    report["missing_actions"] = [
        dict(field="job_title", missing=report["missing"]["job_title"], action="Row removed (cannot classify the job)"),
        dict(field="posting_date", missing=report["missing"]["posting_date"], action="Row removed if unreadable (needed for trends)"),
        dict(field="job_description / required_skills", missing=dropped["No description and no skills"], action="Row removed only when BOTH are empty; otherwise the other source is used"),
        dict(field="salary", missing=sal_missing, action="Filled with the median salary of the same job role"),
        dict(field="experience", missing=int((df["experience_level"] == "Not specified").sum()), action='Marked "Not specified"'),
        dict(field="location", missing=int((df["location"] == "Unknown").sum()), action='Set to "Unknown"'),
        dict(field="industry", missing=int((df["industry"] == "Other").sum()), action='Set to "Other"'),
        dict(field="company", missing=report["missing"]["company"], action='Set to "Not specified"'),
        dict(field="employment_type", missing=report["missing"]["employment_type"], action='Set to "Full-time"')]

    # ---- 8. near duplicates (same posting listed again with different spelling / date format) ----
    before = len(df)
    key = (df["role"] + "|" + df["company"].str.lower() + "|" + df["location"] + "|" + df["posting_date"].dt.strftime("%Y-%m-%d") + "|" + df["description_clean"].str[:100]
           + "|" + df["required_skills_raw"].fillna("").astype(str).map(norm) + "|" + df["salary"].fillna("").astype(str) + "|" + df["experience"].fillna("").astype(str).map(norm))   # same posting only if ALL of these match (blanks filled first: a NaN would turn the whole key into NaN)
    df = df[~key.duplicated(keep="first")]
    report["duplicates_near"] = int(before - len(df))

    df["month"] = df["posting_date"].dt.strftime("%Y-%m")
    df["posting_date"] = df["posting_date"].dt.strftime("%Y-%m-%d")
    df = df.drop(columns=["skills_from_column_dummy"], errors="ignore").reset_index(drop=True)
    df.insert(0, "posting_id", np.arange(1, len(df) + 1))
    report["rows_out"] = int(len(df))
    report["steps"] = [
        dict(name="Validate fields", detail=(f"All {len(REQUIRED_FIELDS)} required fields present" if all(report["missing"][f] < report["rows_in"] for f in REQUIRED_FIELDS) else f"{sum(report['missing'][f] < report['rows_in'] for f in REQUIRED_FIELDS)} of {len(REQUIRED_FIELDS)} fields have data (the rest use default values)"), affected=0),
        dict(name="Remove duplicate postings", detail="Exact copies + the same posting listed again with a different spelling or date format", affected=report["duplicates_exact"] + report["duplicates_near"]),
        dict(name="Remove unusable rows", detail="No title, unreadable date, or neither description nor skills", affected=sum(dropped.values())),
        dict(name="Standardize job titles", detail=f'{report["titles"]["unique_before"]} spellings -> {report["titles"]["unique_after"]} standard roles', affected=int((pairs["before"] != pairs["after"]).sum())),
        dict(name="Standardize skill names", detail=f'{report["skills"]["unique_before"]} spellings -> {report["skills"]["unique_after"]} standard skills', affected=int(sum(len(v) for v in variants.values()))),
        dict(name="Clean job descriptions", detail="Remove HTML, symbols, emojis; lower-case; consistent spacing", affected=max(html_rows, sym_rows)),
        dict(name="Standardize location, industry, type", detail="Bangalore / BLR -> Bengaluru, BFSI -> Banking & Finance ...", affected=int(len(df))),
        dict(name="Handle missing values", detail="Documented per field below", affected=sum(a["missing"] for a in report["missing_actions"])),
    ]
    return df, report
