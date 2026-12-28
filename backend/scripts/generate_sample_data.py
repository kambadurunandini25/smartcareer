"""
Generates the SAMPLE datasets used by the prototype (roles.json, skills.json, jobs.json).
Run:  python scripts/generate_sample_data.py
All numbers are simulated. Replace the JSON files (or the loaders in
app/services/data_loader.py) with real job-market data later.
"""
import json, random
from pathlib import Path
from datetime import date

random.seed(42)
OUT = Path(__file__).resolve().parent.parent / "app" / "data"
L = {"Beginner": 1, "Intermediate": 2, "Advanced": 3}

# ---------- SKILLS: demand (0-100), growth (% / yr), difficulty, weeks, topics ----------
def sk(demand, growth, difficulty, weeks, category, why, topics):
    return dict(demand=demand, growth=growth, difficulty=difficulty, weeks=weeks,
                category=category, why=why,
                topics=[dict(title=t, objective=o) for t, o in topics])

SKILLS = {
 "Java": sk(88, 6, "Intermediate", 6, "Programming", "Java powers a large share of enterprise and backend systems, so it is a core requirement.", [("Core Java and OOP revision", "Write clean object-oriented programs"), ("Collections, Streams and Exceptions", "Use the Java standard library confidently")]),
 "Python": sk(94, 14, "Beginner", 5, "Programming", "Python is the most requested language for data, AI and automation roles.", [("Python fundamentals and data structures", "Write idiomatic Python scripts"), ("Working with files, modules and virtual environments", "Structure small Python projects")]),
 "JavaScript": sk(91, 8, "Intermediate", 5, "Programming", "JavaScript is required for almost every web role, frontend or full stack.", [("Modern JavaScript (ES6+)", "Use arrow functions, modules and async/await"), ("DOM and browser APIs", "Build interactive web pages")]),
 "SQL": sk(90, 7, "Beginner", 3, "Data", "SQL appears in nearly every data and backend job description.", [("SQL queries and joins", "Query multiple related tables"), ("Database design and normalization", "Design a clean relational schema")]),
 "Spring Boot": sk(92, 12, "Intermediate", 4, "Backend", "Spring Boot is frequently required in Java backend roles and helps you build production-ready applications.", [("Spring Boot fundamentals", "Create and configure a Spring Boot project"), ("Spring Data JPA and security basics", "Connect an API to a database safely")]),
 "REST APIs": sk(89, 9, "Beginner", 2, "Backend", "REST APIs are how modern frontends, mobile apps and services talk to each other.", [("REST principles and HTTP", "Design resource-based endpoints"), ("Build and test an API", "Create CRUD endpoints and test them with Postman")]),
 "Git": sk(86, 5, "Beginner", 1, "Tools", "Git and GitHub are expected in every software team and for your portfolio.", [("Git basics and branching", "Commit, branch and merge confidently"), ("GitHub workflow and pull requests", "Collaborate on a shared repository")]),
 "Data Structures": sk(87, 4, "Intermediate", 6, "Computer Science", "Data structures and algorithms are tested in most technical interviews.", [("Arrays, linked lists, stacks and queues", "Implement core structures from scratch"), ("Trees, graphs and sorting", "Solve medium-level interview problems")]),
 "HTML": sk(80, 2, "Beginner", 1, "Web", "HTML is the foundation of every web interface.", [("Semantic HTML and forms", "Build accessible page structure")]),
 "CSS": sk(78, 3, "Beginner", 2, "Web", "CSS lets you build responsive, professional-looking interfaces.", [("CSS layout with Flexbox and Grid", "Build responsive layouts")]),
 "React": sk(90, 13, "Intermediate", 5, "Web", "React is the most requested frontend library and common in full stack roles.", [("React components, props and state", "Build reusable UI components"), ("Routing, hooks and API calls", "Create a multi-page React app")]),
 "Node.js": sk(82, 9, "Intermediate", 4, "Backend", "Node.js lets JavaScript developers build backends and full stack applications.", [("Node.js and Express basics", "Build a simple server")]),
 "FastAPI": sk(76, 28, "Beginner", 2, "Backend", "FastAPI is a fast-growing Python framework for building modern APIs.", [("FastAPI routes and Pydantic models", "Build validated API endpoints")]),
 "Docker": sk(88, 18, "Intermediate", 2, "DevOps", "Docker is widely used to package and deploy applications consistently.", [("Docker images and containers", "Containerize a small application")]),
 "AWS": sk(91, 17, "Intermediate", 5, "Cloud", "Cloud skills, especially AWS, are among the fastest-growing requirements.", [("Core AWS services (EC2, S3, IAM)", "Deploy an application to the cloud"), ("Networking and monitoring basics", "Understand VPCs and CloudWatch")]),
 "Linux": sk(79, 6, "Beginner", 2, "Cloud", "Linux command-line skills are essential for servers and cloud work.", [("Linux shell and permissions", "Work comfortably in a terminal")]),
 "Kubernetes": sk(80, 21, "Advanced", 4, "DevOps", "Kubernetes is the standard for orchestrating containers at scale.", [("Kubernetes core concepts", "Deploy and scale a containerized app")]),
 "Terraform": sk(68, 22, "Intermediate", 3, "DevOps", "Infrastructure-as-code skills are increasingly expected for cloud roles.", [("Terraform basics", "Provision cloud resources from code")]),
 "Pandas": sk(89, 11, "Beginner", 3, "Data", "Pandas is the everyday tool for cleaning and analysing data in Python.", [("DataFrames, filtering and grouping", "Clean and summarise a dataset")]),
 "NumPy": sk(80, 8, "Beginner", 2, "Data", "NumPy underpins numerical computing and most machine-learning libraries.", [("Arrays and vectorized operations", "Replace slow loops with array operations")]),
 "Statistics": sk(84, 8, "Intermediate", 4, "Data", "Statistics helps you interpret data correctly and evaluate models.", [("Descriptive statistics and probability", "Summarise and reason about data"), ("Hypothesis testing and regression", "Test ideas with data")]),
 "Excel": sk(74, 1, "Beginner", 2, "Data", "Excel remains a common tool for quick analysis and reporting.", [("Excel formulas and pivot tables", "Build a simple analysis report")]),
 "Power BI": sk(78, 12, "Beginner", 3, "Data", "Business intelligence tools like Power BI are central to Data Analyst roles.", [("Power BI dashboards", "Create an interactive dashboard")]),
 "Data Visualization": sk(82, 10, "Beginner", 2, "Data", "Communicating insights with clear charts is a key analyst skill.", [("Charts with Matplotlib and Seaborn", "Tell a story with data")]),
 "Machine Learning": sk(93, 24, "Advanced", 8, "AI/ML", "Machine learning is the core skill behind data science and AI roles.", [("Supervised learning with scikit-learn", "Train and evaluate classification and regression models"), ("Model evaluation and feature engineering", "Improve models and avoid overfitting")]),
 "Deep Learning": sk(88, 27, "Advanced", 8, "AI/ML", "Deep learning drives modern vision, speech and language applications.", [("Neural networks with PyTorch", "Build and train a neural network"), ("CNNs and sequence models", "Apply deep learning to images and text")]),
 "NLP": sk(85, 31, "Advanced", 5, "AI/ML", "NLP skills are in high demand as language-based AI products grow.", [("Text processing and embeddings", "Turn text into features"), ("Transformers overview", "Use pre-trained language models")]),
 "TensorFlow/PyTorch": sk(86, 23, "Advanced", 5, "AI/ML", "Deep learning frameworks are required to build and deploy AI models.", [("PyTorch fundamentals", "Build tensors, models and training loops")]),
 "MLOps": sk(72, 30, "Advanced", 4, "AI/ML", "MLOps skills help you take models from notebooks to production.", [("Model packaging and deployment", "Serve a model through an API")]),
 "Testing": sk(77, 7, "Intermediate", 2, "Engineering", "Testing skills show that you can ship reliable code.", [("Unit testing and test design", "Write automated tests for your code")]),
 "Deployment": sk(81, 11, "Intermediate", 1, "Engineering", "Deploying your project proves it works outside your laptop.", [("Deploying a web application", "Publish a project online")]),
 "System Design": sk(83, 12, "Advanced", 5, "Engineering", "System design is expected for mid-level engineering roles and interviews.", [("Scalable system design basics", "Design a simple scalable service")]),
 "Problem Solving": sk(88, 4, "Intermediate", 4, "Computer Science", "Strong problem solving is evaluated in almost every technical interview.", [("Practice problem-solving patterns", "Solve problems systematically")]),
 "TypeScript": sk(84, 19, "Intermediate", 3, "Web", "TypeScript is increasingly the default for professional frontend teams.", [("TypeScript types and interfaces", "Add type safety to a JavaScript project")]),
 "Microservices": sk(79, 14, "Advanced", 4, "Backend", "Microservice architecture is common in large backend systems.", [("Microservices fundamentals", "Split a monolith into services")]),
 "MongoDB": sk(72, 7, "Beginner", 2, "Data", "MongoDB is a popular NoSQL database in full stack projects.", [("MongoDB basics", "Store and query documents")]),
 "Web Performance": sk(60, 6, "Intermediate", 2, "Web", "Fast websites improve user experience and ranking.", [("Frontend performance basics", "Measure and improve page speed")]),
 "CI/CD": sk(80, 15, "Intermediate", 2, "DevOps", "CI/CD pipelines automate testing and deployment.", [("CI/CD with GitHub Actions", "Automate tests and deploys")]),
 "Networking": sk(65, 4, "Intermediate", 3, "Cloud", "Networking fundamentals are needed to design secure cloud setups.", [("Networking and security basics", "Understand IP, DNS, HTTP and firewalls")]),
}

# ---------- ROLES: required skills with required level, category, base numbers ----------
def role(cat, base, trend, sal, outlook, req, ind):
    return dict(category=cat, base=base * 0.88, trend=trend, salary=sal, outlook=outlook,
                required_skills={k: L[v] for k, v in req.items()}, industries=ind)

ROLES = {
 "Java Developer": role("Software Development", 74, 0.35, (5, 14), "Stable demand in banking, enterprise and e-commerce.",
    {"Java": "Advanced", "SQL": "Intermediate", "Spring Boot": "Intermediate", "REST APIs": "Intermediate", "Git": "Intermediate", "Data Structures": "Intermediate", "HTML": "Beginner", "JavaScript": "Beginner"}, ["Banking & Finance", "IT Services", "E-commerce"]),
 "Python Developer": role("Software Development", 80, 0.55, (5, 15), "Strong growth driven by automation, data and AI.",
    {"Python": "Advanced", "SQL": "Intermediate", "REST APIs": "Intermediate", "Git": "Intermediate", "FastAPI": "Beginner", "Data Structures": "Intermediate", "Testing": "Beginner", "Docker": "Beginner"}, ["IT Services", "Startups", "Healthcare"]),
 "Full Stack Developer": role("Software Development", 82, 0.6, (6, 18), "High demand as companies prefer versatile engineers.",
    {"JavaScript": "Advanced", "React": "Intermediate", "Node.js": "Intermediate", "SQL": "Intermediate", "REST APIs": "Intermediate", "Git": "Intermediate", "HTML": "Intermediate", "CSS": "Intermediate"}, ["Startups", "E-commerce", "IT Services"]),
 "Data Analyst": role("Data & AI", 78, 0.5, (4, 11), "Steady growth as every industry becomes data-driven.",
    {"SQL": "Advanced", "Excel": "Intermediate", "Python": "Intermediate", "Pandas": "Intermediate", "Data Visualization": "Intermediate", "Power BI": "Intermediate", "Statistics": "Intermediate"}, ["Banking & Finance", "Healthcare", "E-commerce"]),
 "Data Scientist": role("Data & AI", 85, 0.7, (8, 24), "Strong demand, with growing focus on applied ML.",
    {"Python": "Advanced", "Statistics": "Advanced", "Machine Learning": "Intermediate", "Pandas": "Advanced", "SQL": "Intermediate", "Data Visualization": "Intermediate", "NumPy": "Intermediate"}, ["Healthcare", "Banking & Finance", "Startups"]),
 "AI Engineer": role("Data & AI", 88, 1.0, (9, 28), "Among the fastest-growing roles across industries.",
    {"Python": "Advanced", "Machine Learning": "Advanced", "Deep Learning": "Intermediate", "NLP": "Intermediate", "TensorFlow/PyTorch": "Intermediate", "Docker": "Beginner", "Git": "Intermediate"}, ["Startups", "IT Services", "Healthcare"]),
 "Machine Learning Engineer": role("Data & AI", 86, 0.9, (9, 26), "Very strong demand for engineers who can deploy models.",
    {"Python": "Advanced", "Machine Learning": "Advanced", "MLOps": "Intermediate", "Docker": "Intermediate", "SQL": "Intermediate", "NumPy": "Intermediate", "Git": "Intermediate", "Deep Learning": "Intermediate"}, ["Startups", "IT Services", "Banking & Finance"]),
 "Backend Developer": role("Software Development", 79, 0.5, (5, 16), "Consistent demand across all product companies.",
    {"SQL": "Intermediate", "REST APIs": "Advanced", "Git": "Intermediate", "Data Structures": "Intermediate", "Docker": "Intermediate", "Testing": "Intermediate", "System Design": "Beginner", "Microservices": "Beginner"}, ["IT Services", "E-commerce", "Startups"]),
 "Frontend Developer": role("Software Development", 76, 0.4, (4, 14), "Healthy demand, with TypeScript and React in focus.",
    {"HTML": "Advanced", "CSS": "Advanced", "JavaScript": "Advanced", "React": "Intermediate", "TypeScript": "Intermediate", "Git": "Intermediate", "Web Performance": "Beginner"}, ["Startups", "E-commerce", "IT Services"]),
 "Cloud Engineer": role("Cloud & Infrastructure", 84, 0.8, (7, 22), "Rapid growth as companies move workloads to the cloud.",
    {"AWS": "Advanced", "Linux": "Intermediate", "Docker": "Intermediate", "Kubernetes": "Beginner", "Terraform": "Beginner", "Networking": "Intermediate", "CI/CD": "Intermediate", "Python": "Beginner"}, ["IT Services", "Banking & Finance", "Healthcare"]),
 "Software Engineer": role("Software Development", 81, 0.45, (6, 20), "Broad, resilient demand across the technology sector.",
    {"Data Structures": "Advanced", "Problem Solving": "Advanced", "Python": "Intermediate", "Git": "Intermediate", "SQL": "Intermediate", "System Design": "Intermediate", "Testing": "Intermediate", "REST APIs": "Intermediate"}, ["IT Services", "Startups", "E-commerce"]),
}

MONTHS = 36
end_year, end_month = 2026, 11
labels = []
y, m = end_year, end_month
for _ in range(MONTHS):
    labels.append(f"{y}-{m:02d}")
    m -= 1
    if m == 0: y, m = y - 1, 12
labels.reverse()

roles_out = {}
for name, r in ROLES.items():
    # simulated monthly demand score history: upward trend + seasonality + noise
    hist = []
    start = r["base"] - r["trend"] * MONTHS * 0.6
    for i in range(MONTHS):
        seasonal = 2.2 * (1 if i % 12 in (0, 1, 2, 8, 9) else -0.6)
        v = start + r["trend"] * i + seasonal + random.uniform(-1.2, 1.2)
        hist.append(round(max(20, min(98, v)), 1))
    growth = round((hist[-1] - hist[-13]) / hist[-13] * 100 + r["trend"] * 6, 1)
    roles_out[name] = dict(category=r["category"], demand_score=round(hist[-1]),
        growth_pct=growth, salary_lpa=dict(min=r["salary"][0], max=r["salary"][1]),
        outlook=r["outlook"], required_skills=r["required_skills"],
        industries=r["industries"], history=dict(months=labels, demand=hist))

# ---------- JOB POSTINGS ----------
LOCS = ["Bengaluru", "Hyderabad", "Pune", "Chennai", "Mumbai", "Delhi NCR", "Remote"]
EXPS = ["Fresher (0-1 yrs)", "Junior (1-3 yrs)", "Mid-level (3-6 yrs)"]
jobs = []
jid = 1
for name, r in ROLES.items():
    for k in range(6):
        exp = EXPS[k % 3]
        factor = [0.85, 1.0, 1.35][k % 3]
        lo = round(r["salary"][0] * factor * random.uniform(0.95, 1.1), 1)
        hi = round(lo * random.uniform(1.35, 1.7), 1)
        d = date(2026, 11, 1 + (jid * 3) % 26)
        jobs.append(dict(id=jid, title=name, category=r["category"],
            required_skills=list(r["required_skills"].keys()), location=LOCS[(jid + k) % len(LOCS)],
            experience=exp, salary_lpa=dict(min=lo, max=hi), industry=r["industries"][k % 3],
            demand_score=max(30, min(99, roles_out[name]["demand_score"] + random.randint(-6, 6))),
            growth_pct=round(roles_out[name]["growth_pct"] + random.uniform(-3, 3), 1),
            openings=random.randint(40, 420), posting_date=d.isoformat()))
        jid += 1

(OUT / "skills.json").write_text(json.dumps(SKILLS, indent=2))
(OUT / "roles.json").write_text(json.dumps(roles_out, indent=2))
(OUT / "jobs.json").write_text(json.dumps(jobs, indent=2))
print("Generated", len(SKILLS), "skills,", len(roles_out), "roles,", len(jobs), "job postings")


# =====================================================================
# PART 2 - data for the ML models (added in v2)
#   skills_history.json : monthly demand history per skill (for skill forecasting)
#   lexicon.json        : skill -> aliases (used by the keyword skill extractor)
#   descriptions.json   : synthetic job descriptions with ground-truth skill labels
#                         (used to TRAIN and TEST the NLP skill-extraction model)
# NOTE: descriptions are synthetic. Replace with real scraped job descriptions later.
# =====================================================================
LEX = {
 "Java": (["java", "core java", "j2ee"], ["strong object oriented design using classes and interfaces", "building enterprise services on the jvm ecosystem"]),
 "Python": (["python", "python3"], ["writing clean scripts and automation using an indentation based scripting language", "comfortable with notebooks and scripting for analysis"]),
 "JavaScript": (["javascript", "js", "es6", "ecmascript"], ["writing client side scripts that make web pages interactive", "asynchronous programming with promises and async await"]),
 "SQL": (["sql", "mysql", "postgresql", "postgres", "sql server"], ["writing complex joins and aggregations on relational tables", "designing normalized relational schemas"]),
 "Spring Boot": (["spring boot", "springboot", "spring framework"], ["building production ready apps with dependency injection and auto configuration", "using hibernate and jpa with an enterprise web framework"]),
 "REST APIs": (["rest api", "rest apis", "restful", "restful apis", "api design"], ["designing and consuming http endpoints with json payloads", "building well documented web service endpoints"]),
 "Git": (["git", "github", "gitlab", "version control", "bitbucket"], ["collaborating through branches pull requests and code reviews", "managing source history in a shared repository"]),
 "Data Structures": (["data structures", "algorithms", "dsa"], ["strong foundation in trees graphs stacks and queues", "solving coding interview style problems efficiently"]),
 "HTML": (["html", "html5"], ["structuring accessible semantic web page markup", "building the markup of responsive web pages"]),
 "CSS": (["css", "css3", "sass", "scss", "tailwind", "flexbox"], ["styling responsive layouts and visual design of web interfaces", "pixel perfect page styling across devices"]),
 "React": (["react", "reactjs", "react.js", "redux", "next.js"], ["building component based user interfaces with hooks and state", "developing single page applications with a virtual dom library"]),
 "Node.js": (["node.js", "nodejs", "express.js", "expressjs"], ["server side javascript services with an event loop runtime", "building backend servers using an npm based ecosystem"]),
 "FastAPI": (["fastapi", "fast api"], ["building async python web services with automatic openapi docs", "type hinted python api framework with pydantic validation"]),
 "Docker": (["docker", "dockerfile", "docker compose"], ["packaging applications into portable images and containers", "containerizing services for consistent environments"]),
 "AWS": (["aws", "amazon web services", "ec2", "s3", "lambda", "cloudformation"], ["running workloads on a public cloud provider using managed compute and storage", "architecting scalable cloud infrastructure with serverless services"]),
 "Linux": (["linux", "ubuntu", "bash", "shell scripting", "unix"], ["comfortable working on servers from the command line", "administering servers with permissions and processes"]),
 "Kubernetes": (["kubernetes", "k8s", "helm", "kubectl"], ["orchestrating clusters of containerized workloads at scale", "managing pods deployments and autoscaling in clusters"]),
 "Terraform": (["terraform", "infrastructure as code", "iac", "ansible"], ["provisioning cloud resources declaratively from versioned configuration", "automating infrastructure setup with reusable modules"]),
 "Pandas": (["pandas", "dataframes", "dataframe"], ["cleaning and reshaping tabular data in python with groupby and merge operations", "wrangling messy datasets before analysis"]),
 "NumPy": (["numpy"], ["fast vectorized numerical computing with n dimensional arrays", "matrix operations and linear algebra in python"]),
 "Statistics": (["statistics", "statistical analysis", "hypothesis testing", "probability", "regression analysis"], ["drawing conclusions with confidence intervals and p values", "understanding distributions variance and sampling"]),
 "Excel": (["excel", "microsoft excel", "pivot tables", "spreadsheets", "vlookup"], ["building reports with formulas and pivot style summaries in spreadsheets", "maintaining business reports in office tools"]),
 "Power BI": (["power bi", "powerbi", "tableau", "looker"], ["creating interactive business intelligence dashboards for stakeholders", "publishing dashboards with dax measures"]),
 "Data Visualization": (["data visualization", "data visualisation", "matplotlib", "seaborn", "plotly"], ["turning data into clear charts and visual stories", "presenting insights through graphs for non technical audiences"]),
 "Machine Learning": (["machine learning", "scikit-learn", "sklearn", "ml models", "xgboost", "random forest"], ["training and evaluating predictive models on labelled data", "feature engineering and tuning models to reduce overfitting"]),
 "Deep Learning": (["deep learning", "neural networks", "cnn", "rnn", "lstm", "transformers"], ["building multi layer networks for vision speech or language tasks", "training large models on gpus with backpropagation"]),
 "NLP": (["nlp", "natural language processing", "text mining", "spacy", "nltk", "bert"], ["working with text data tokenization and embeddings", "building language understanding features such as sentiment and entity recognition"]),
 "TensorFlow/PyTorch": (["tensorflow", "pytorch", "keras"], ["implementing models with a gpu accelerated tensor framework", "writing custom training loops for neural models"]),
 "MLOps": (["mlops", "model deployment", "mlflow", "model serving", "kubeflow"], ["taking trained models to production with monitoring and retraining", "versioning experiments and automating model release pipelines"]),
 "Testing": (["testing", "unit testing", "unit tests", "pytest", "junit", "test automation", "tdd"], ["writing automated checks so code changes do not break features", "ensuring reliability through regression suites and coverage"]),
 "Deployment": (["deployment", "deploying applications", "heroku", "vercel", "netlify"], ["releasing applications to production environments and keeping them running", "publishing services online and handling releases"]),
 "System Design": (["system design", "software architecture", "scalability", "distributed systems"], ["designing services that handle growth with caching load balancing and sharding", "making architecture trade offs for reliability at scale"]),
 "Problem Solving": (["problem solving", "problem-solving", "analytical thinking", "debugging"], ["breaking ambiguous issues into logical steps and finding root causes", "strong analytical mindset when tackling difficult technical challenges"]),
 "TypeScript": (["typescript"], ["adding static types to large front end codebases", "using strongly typed supersets of web scripting language"]),
 "Microservices": (["microservices", "microservice architecture", "service oriented architecture", "api gateway", "kafka"], ["splitting a monolith into small independently deployable services", "designing loosely coupled services communicating over queues"]),
 "MongoDB": (["mongodb", "mongo", "nosql", "dynamodb", "cassandra"], ["storing flexible json like documents in a non relational database", "modelling schema less collections for fast iteration"]),
 "Web Performance": (["web performance", "lighthouse", "core web vitals", "page speed", "lazy loading"], ["reducing load times and bundle sizes of web apps", "profiling and optimizing rendering for smooth user experience"]),
 "CI/CD": (["ci/cd", "cicd", "jenkins", "github actions", "gitlab ci", "continuous integration", "continuous deployment"], ["automating build test and release workflows on every commit", "maintaining automated delivery workflows"]),
 "Networking": (["networking", "tcp/ip", "dns", "vpc", "firewalls", "load balancers"], ["understanding how packets routing and secure connections work", "configuring subnets gateways and secure network access"]),
}
assert set(LEX) == set(SKILLS), set(SKILLS) ^ set(LEX)

# ---- skill demand history (36 months) for skill forecasting ----
skill_hist = {}
for s, info in SKILLS.items():
    vals = []
    for i in range(MONTHS):
        trend = 1 + info["growth"] / 100 * (i - (MONTHS - 1)) / 12
        seasonal = 1.8 * (1 if i % 12 in (0, 1, 2, 8, 9) else -0.6)
        v = info["demand"] * trend + seasonal + random.uniform(-1.0, 1.0)
        vals.append(round(max(10, min(99, v)), 1))
    skill_hist[s] = dict(months=labels, demand=vals)

# ---- synthetic job descriptions with ground-truth labels ----
EXPL_T = ["Hands-on experience with {x}.", "Proficiency in {x} is required.", "You will use {x} every day.", "Good knowledge of {x} is a plus.",
          "Strong skills in {x} are expected.", "Familiarity with {x}.", "We work with {x} across our products."]
IMPL_T = ["Responsibilities include {x}.", "You will be {x}.", "Experience {x} is expected.", "We value people {x}.", "A typical week involves {x}."]
INTRO = ["We are hiring a {t} to join our {i} team.", "Join our {i} company as a {t}.", "Our {i} team is looking for a motivated {t}.", "Exciting opening for a {t} in the {i} domain."]
FILL = ["Collaborate with cross functional teams.", "Good communication skills are important.", "We offer flexible working hours and learning budget.",
        "Work in an agile environment with regular reviews.", "Freshers with strong projects are welcome.", "You will mentor interns and share knowledge."]
descs = []
for title, r in ROLES.items():
    req = list(r["required_skills"])
    same_cat = [s for s, v in SKILLS.items() if s not in req]
    for k in range(40):
        chosen = [s for s in req if random.random() > 0.2]
        chosen += random.sample(same_cat, random.randint(0, 2))
        chosen = list(dict.fromkeys(chosen)) or req[:3]
        sentences = [random.choice(INTRO).format(t=title, i=random.choice(r["industries"]).lower())]
        for s in chosen:
            aliases, implicit = LEX[s]
            if random.random() < 0.62:
                sentences.append(random.choice(EXPL_T).format(x=random.choice(aliases)))
            else:
                sentences.append(random.choice(IMPL_T).format(x=random.choice(implicit)))
        sentences += random.sample(FILL, 2)
        random.shuffle(sentences[1:])
        descs.append(dict(id=len(descs) + 1, title=title, text=" ".join(sentences), skills=sorted(chosen)))
random.shuffle(descs)

(OUT / "skills_history.json").write_text(json.dumps(skill_hist))
(OUT / "lexicon.json").write_text(json.dumps({k: v[0] for k, v in LEX.items()}, indent=1))
(OUT / "descriptions.json").write_text(json.dumps(descs, indent=1))
print("Part 2:", len(skill_hist), "skill histories,", len(descs), "job descriptions")
