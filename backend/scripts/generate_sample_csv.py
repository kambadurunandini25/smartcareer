"""
Generates data/sample_jobs.csv - a deliberately MESSY sample job-postings dataset (about 3,500 rows, 36 months)
with the 10 fields required by Module 1. It contains duplicates, missing values, title/skill spelling variants,
mixed salary / date / experience formats and HTML noise, so the cleaning pipeline (Module 2) has real work to do.
All companies and postings are FICTIONAL. Replace this file with a real dataset later via the Admin upload page.
Run:  python scripts/generate_sample_csv.py
"""
import csv, json, random
from pathlib import Path
from datetime import date

random.seed(2026)
DATA = Path(__file__).resolve().parent.parent / "app" / "data"
ROLES = json.loads((DATA / "roles.json").read_text())
LEX = json.loads((DATA / "lexicon.json").read_text())

# (monthly base volume, yearly growth)
VOLUME = {"Java Developer": (22, .05), "Python Developer": (24, .18), "Full Stack Developer": (26, .15), "Data Analyst": (20, .14),
          "Data Scientist": (14, .16), "AI Engineer": (10, .55), "Machine Learning Engineer": (11, .45), "Backend Developer": (22, .09),
          "Frontend Developer": (18, .07), "Cloud Engineer": (12, .30), "Software Engineer": (28, .04)}
SEASON = [1.12, 1.10, 1.08, 1.0, .95, .90, .95, 1.0, 1.08, 1.10, 1.0, .88]   # Jan..Dec

TITLES = {
 "Java Developer": ["Java Developer", "java developer", "Sr. Java Developer", "Java Dev", "Junior Java Developer", "JAVA DEVELOPER", "Java Software Engineer"],
 "Python Developer": ["Python Developer", "python developer", "Sr Python Developer", "Python Dev", "Python Programmer", "PYTHON DEVELOPER"],
 "Full Stack Developer": ["Full Stack Developer", "Full-Stack Developer", "fullstack developer", "Sr. Full Stack Engineer", "FULL STACK DEV", "Full Stack Web Developer"],
 "Data Analyst": ["Data Analyst", "data analyst", "Sr. Data Analyst", "Business Data Analyst", "DATA ANALYST", "Junior Data Analyst"],
 "Data Scientist": ["Data Scientist", "data scientist", "Sr. Data Scientist", "Junior Data Scientist", "DATA SCIENTIST"],
 "AI Engineer": ["AI Engineer", "ai engineer", "Artificial Intelligence Engineer", "Sr. AI Engineer", "A.I. Engineer", "Generative AI Engineer"],
 "Machine Learning Engineer": ["Machine Learning Engineer", "ML Engineer", "machine-learning engineer", "Sr. ML Engineer", "MACHINE LEARNING ENGINEER"],
 "Backend Developer": ["Backend Developer", "Back-end Developer", "back end developer", "Sr. Backend Engineer", "BACKEND DEVELOPER", "Backend Engineer"],
 "Frontend Developer": ["Frontend Developer", "Front-end Developer", "front end developer", "React Developer", "UI Developer", "FRONTEND DEVELOPER"],
 "Cloud Engineer": ["Cloud Engineer", "cloud engineer", "DevOps Engineer", "AWS Cloud Engineer", "Sr. Cloud Engineer", "Cloud DevOps Engineer"],
 "Software Engineer": ["Software Engineer", "software engineer", "SDE", "Software Developer", "Sr. Software Engineer", "SOFTWARE ENGINEER", "SDE-1"],
}
OTHER_TITLES = ["Sales Executive", "HR Manager", "Graphic Designer", "Accounts Assistant", "Content Writer"]
COMPANIES = ["NovaSoft", "Brightlabs", "Quantum Bytes", "Orbit Systems", "BlueArc Tech", "Pixel Forge", "CloudNest", "DataHive", "Zenith Infotech",
             "Aurora Digital", "Nimbus Works", "Vertex Labs", "Lumen Analytics", "CodeCraft Solutions", "Skyline Networks", "Helix Software", "Tandem Tech",
             "Mosaic Systems", "Pioneer Infotech", "GreenLeaf Digital", "Atlas Cloudworks", "Cobalt Data", "Ember AI", "Fusion Apps", "Kite Analytics"]
LOCATIONS = {"Bengaluru": ["Bengaluru", "Bangalore", "BLR", "bangalore"], "Hyderabad": ["Hyderabad", "hyderabad", "HYD"], "Pune": ["Pune", "pune"],
             "Chennai": ["Chennai", "chennai", "Madras"], "Mumbai": ["Mumbai", "Bombay", "mumbai"], "Delhi NCR": ["Delhi NCR", "New Delhi", "Gurgaon", "Noida"],
             "Remote": ["Remote", "Work from home", "remote"]}
LOC_W = [28, 18, 14, 10, 10, 12, 8]
INDUSTRIES = {"IT Services": ["IT Services", "it services", "Information Technology"], "Banking & Finance": ["Banking & Finance", "BFSI", "Banking and Finance"],
              "E-commerce": ["E-commerce", "Ecommerce", "e-commerce"], "Healthcare": ["Healthcare", "Health Care", "healthcare"], "Startups": ["Startups", "Startup", "startups"]}
EMP = {"Full-time": ["Full-time", "full time", "FULL-TIME", "Fulltime"], "Internship": ["Internship", "Intern", "internship"],
       "Contract": ["Contract", "contract", "Contractual"], "Part-time": ["Part-time", "part time"]}
EMP_W = [78, 8, 10, 4]

SURF = {"Machine Learning": ["ML", "machine-learning", "Machine Learning", "machine learning", "ml"], "JavaScript": ["JS", "Javascript", "JavaScript", "javascript"],
        "Kubernetes": ["K8s", "Kubernetes", "kubernetes"], "Node.js": ["NodeJS", "Node.js", "node js"], "CI/CD": ["CI/CD", "ci-cd", "CICD", "Jenkins"],
        "REST APIs": ["REST APIs", "RESTful APIs", "REST API", "rest-apis"], "Data Structures": ["Data Structures", "DSA", "data-structures"],
        "Power BI": ["Power BI", "PowerBI", "power-bi", "Tableau"], "TensorFlow/PyTorch": ["TensorFlow", "PyTorch", "Keras"], "Deep Learning": ["Deep Learning", "deep-learning", "Neural Networks"],
        "NLP": ["NLP", "Natural Language Processing", "nlp"], "Data Visualization": ["Data Visualization", "data-visualization", "Matplotlib", "Seaborn"],
        "Spring Boot": ["Spring Boot", "SpringBoot", "spring-boot"], "SQL": ["SQL", "MySQL", "PostgreSQL", "sql"], "AWS": ["AWS", "Amazon Web Services", "aws"],
        "Hadoop": ["Hadoop", "hadoop"], "jQuery": ["jQuery", "jquery"], "Apache Spark": ["Apache Spark", "Spark", "PySpark"],
        "Django": ["Django", "django"], "Flask": ["Flask", "flask"]}
EXTRAS = {"Hadoop": ["Data Analyst", "Data Scientist", "Backend Developer"], "jQuery": ["Frontend Developer", "Full Stack Developer"],
          "Apache Spark": ["Data Analyst", "Data Scientist", "Machine Learning Engineer", "AI Engineer"], "Django": ["Python Developer", "Backend Developer", "Full Stack Developer"],
          "Flask": ["Python Developer", "Backend Developer", "AI Engineer"]}
EXTRA_P = {"Hadoop": (.32, .05), "jQuery": (.38, .08), "Apache Spark": (.10, .38), "Django": (.15, .35), "Flask": (.10, .25)}   # (start, end) probability
DRIFT = {"Excel": (1.0, .6), "Power BI": (.8, 1.0), "Docker": (.75, 1.0), "Kubernetes": (.55, 1.0), "MLOps": (.45, 1.0), "FastAPI": (.5, 1.0),
         "TypeScript": (.7, 1.0), "NLP": (.6, 1.0), "Deep Learning": (.7, 1.0), "Terraform": (.6, 1.0), "CSS": (1.0, .85)}


# skills that many roles increasingly ask for (start probability -> end probability over the 36 months)
CROSS = [
    (["Java Developer", "Python Developer", "Full Stack Developer", "Backend Developer", "Software Engineer"],
     [("Docker", .12, .45), ("AWS", .08, .30), ("CI/CD", .08, .32), ("Microservices", .06, .22), ("Kubernetes", .02, .16), ("Testing", .18, .35)]),
    (["Frontend Developer", "Full Stack Developer"], [("TypeScript", .10, .42), ("Web Performance", .08, .18)]),
    (["Data Scientist", "AI Engineer", "Machine Learning Engineer"], [("MLOps", .05, .30), ("AWS", .06, .22), ("Docker", .08, .30)]),
    (["Data Analyst"], [("Power BI", .20, .35), ("Python", .30, .55)]),
]


def surface(skill):
    if skill in SURF and random.random() < .8:
        return random.choice(SURF[skill])
    r = random.random()
    if r < .55: return skill
    if r < .8: return skill.lower()
    al = LEX.get(skill)
    return random.choice(al) if al else skill


def build_skills(role, t):
    f = t / 35
    skills = []
    for s in ROLES[role]["required_skills"]:
        lo, hi = DRIFT.get(s, (1.0, 1.0))
        if random.random() < min(1.0, .86 * (lo + (hi - lo) * f)):
            skills.append(s)
    for s, roles in EXTRAS.items():
        if role in roles:
            lo, hi = EXTRA_P[s]
            if random.random() < lo + (hi - lo) * f:
                skills.append(s)
    for roles, pool in CROSS:
        if role in roles:
            for sk, lo, hi in pool:
                if sk not in skills and random.random() < lo + (hi - lo) * f:
                    skills.append(sk)
    return skills or list(ROLES[role]["required_skills"])[:3]


def description(role, skills):
    names = [surface(s) for s in skills]
    random.shuffle(names)
    head = names[:3]
    lst = ", ".join(head[:-1]) + " and " + head[-1] if len(head) > 1 else head[0]
    s = [random.choice([f"Looking for a {role.lower()} with {lst} experience.", f"We are hiring a {role} skilled in {lst}.",
                        f"Join us as a {role}. You should know {lst}."])]
    for n in names[3:]:
        s.append(random.choice([f"Hands-on experience with {n} is required.", f"Good knowledge of {n} is a plus.", f"Strong skills in {n}.", f"You will work with {n} every day."]))
    s += random.sample(["Collaborate with cross-functional teams.", "Good communication skills are important.", "Work in an agile environment.",
                        "Freshers with strong projects are welcome.", "Flexible working hours and learning budget."], 2)
    text = " ".join(s)
    r = random.random()
    if r < .22: text = "<p>" + text.replace(". ", ".</p><p>") + "</p>"
    elif r < .32: text = "<ul><li>" + text.replace(". ", "</li><li>") + "</li></ul>"
    elif r < .40: text = "*** " + text + " *** &amp; apply now &nbsp; \U0001F680"
    elif r < .46: text = text.replace(" and ", " &amp; ")
    return text


def salary_text(role, exp_factor):
    lo, hi = ROLES[role]["salary_lpa"]["min"] * exp_factor, ROLES[role]["salary_lpa"]["max"] * exp_factor * .7
    lo, hi = round(lo * random.uniform(.9, 1.15)), round(max(lo + 1, hi * random.uniform(.8, 1.1)))
    r = random.random()
    if r < .05: return random.choice(["", "Not disclosed", "As per industry standards"])
    if r < .50: return f"{lo}-{hi} LPA"
    if r < .62: return f"{lo} LPA"
    if r < .80: return f"₹{lo * 100000:,.0f} - ₹{hi * 100000:,.0f}".replace(",", ",")
    return f"{lo} - {hi} Lakhs per annum"


def experience_text():
    r = random.random()
    if r < .04: return "", .8
    if r < .26: return random.choice(["Fresher", "0-1 years", "Entry level", "0 - 1 yrs"]), .75
    if r < .52: return random.choice(["1-3 years", "1-3 yrs", "2+ years"]), 1.0
    if r < .78: return random.choice(["3-5 years", "3-5 yrs", "4+ years"]), 1.4
    return random.choice(["5-8 years", "6+ years", "5-10 yrs"]), 1.9


def date_text(y, m):
    d = date(y, m, random.randint(1, 28))
    r = random.random()
    if r < .6: return d.isoformat()
    if r < .85: return d.strftime("%d/%m/%Y")
    return d.strftime("%b %d, %Y")


def blank(p, v):
    return "" if random.random() < p else v


rows = []
y, m = 2023, 12
for t in range(36):
    for role, (base, g) in VOLUME.items():
        n = max(1, round(base * .45 * (1 + g * t / 12) * SEASON[m - 1] * random.uniform(.85, 1.15)))
        for _ in range(n):
            skills = build_skills(role, t)
            exp, factor = experience_text()
            loc_key = random.choices(list(LOCATIONS), LOC_W)[0]
            ind_key = random.choice(list(INDUSTRIES))
            emp_key = random.choices(list(EMP), EMP_W)[0]
            surf_skills = ", ".join(surface(s) for s in skills if random.random() < .88)
            rows.append(dict(
                job_title=blank(.006, random.choice(TITLES[role])), company=blank(.02, random.choice(COMPANIES)),
                location=blank(.02, random.choice(LOCATIONS[loc_key])), salary=salary_text(role, factor), experience=exp,
                job_description=blank(.01, description(role, skills)), required_skills=blank(.15, surf_skills),
                posting_date=date_text(y, m), employment_type=blank(.01, random.choice(EMP[emp_key])), industry=blank(.02, random.choice(INDUSTRIES[ind_key]))))
    m += 1
    if m == 13: y, m = y + 1, 1

# off-topic postings (cannot be mapped to a tech role)
for _ in range(60):
    r = dict(random.choice(rows)); r["job_title"] = random.choice(OTHER_TITLES); r["required_skills"] = "communication, excel"; rows.append(r)
# exact duplicates and near duplicates (same posting re-listed with small changes)
exact = random.sample(rows, int(len(rows) * .04)); rows += [dict(r) for r in exact]
for r in random.sample(rows, int(len(rows) * .03)):
    c = dict(r); c["job_title"] = c["job_title"].upper() if c["job_title"] else c["job_title"]; c["location"] = (c["location"] or "").lower(); rows.append(c)
random.shuffle(rows)

FIELDS = ["job_title", "company", "location", "salary", "experience", "job_description", "required_skills", "posting_date", "employment_type", "industry"]
with open(DATA / "sample_jobs.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=FIELDS); w.writeheader(); w.writerows(rows)
print("Wrote", len(rows), "rows to", DATA / "sample_jobs.csv")
