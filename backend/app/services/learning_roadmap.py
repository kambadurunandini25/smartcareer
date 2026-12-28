"""
Personalized learning roadmap (Module 10).

Takes the skills ranked by the Recommendation Agent and
  1. orders them logically using a prerequisite map (Java before Spring Boot, Python before Machine Learning ...)
  2. groups them into phases: Foundations -> Core skills -> Advanced and future-ready -> Projects and portfolio
  3. adds topics, a practical activity per skill and a capstone project for the target role
Progress (Not Started / In Progress / Completed) is tracked per skill in the browser.
"""
import math
from app.agents.recommendation_agent import agent as rec_agent
from app.services.data_loader import get_skills as skill_meta

PREREQ = {
    "Spring Boot": ["Java", "SQL", "REST APIs"], "React": ["JavaScript", "HTML", "CSS"], "Node.js": ["JavaScript"], "TypeScript": ["JavaScript"],
    "Docker": ["Linux"], "Kubernetes": ["Docker"], "Terraform": ["AWS"], "AWS": ["Linux", "Networking"], "CI/CD": ["Git", "Docker"],
    "Machine Learning": ["Python", "Statistics", "Pandas", "NumPy"], "Deep Learning": ["Machine Learning"], "NLP": ["Machine Learning"],
    "TensorFlow/PyTorch": ["Deep Learning", "Python"], "MLOps": ["Machine Learning", "Docker"], "FastAPI": ["Python", "REST APIs"],
    "Microservices": ["REST APIs", "Docker"], "Power BI": ["Excel", "SQL"], "Data Visualization": ["Python", "Pandas"], "Pandas": ["Python"],
    "NumPy": ["Python"], "System Design": ["REST APIs", "SQL"], "Deployment": ["Git"], "REST APIs": ["SQL"], "Web Performance": ["JavaScript", "CSS"],
    "Apache Spark": ["Python", "SQL"], "Hadoop": ["Linux", "SQL"],
}
PRACTICE = {
    "Java": "Build a console Library Management app using classes, collections and exceptions", "SQL": "Design a 4-table database and write 15 queries with joins and aggregates",
    "Spring Boot": "Create a CRUD REST service with Spring Boot and a database", "REST APIs": "Design and test a 5-endpoint API with Postman", "Git": "Publish a project on GitHub with branches and a pull request",
    "Python": "Write 3 automation scripts (file organiser, web scraper, report generator)", "JavaScript": "Build an interactive to-do app with the DOM and fetch()", "React": "Build a multi-page React app that calls an API",
    "Docker": "Containerize one of your projects with a Dockerfile and docker compose", "Machine Learning": "Train and evaluate a classifier on a public dataset and report accuracy",
    "Pandas": "Clean and analyse a messy CSV and summarise the findings", "Statistics": "Run a hypothesis test on a dataset and explain the result", "Power BI": "Create a 3-page dashboard from a sales dataset",
    "Excel": "Build a pivot-table report with charts", "AWS": "Deploy a small web app on an EC2 instance with an S3 bucket", "Kubernetes": "Deploy and scale a containerized app on a local cluster",
    "FastAPI": "Build a validated API with automatic docs", "Data Structures": "Solve 30 practice problems on arrays, trees and graphs", "Testing": "Add unit tests with 80% coverage to one of your projects",
}
PROJECTS = {
    "Java Developer": "Online Bookstore: Java + Spring Boot REST API with a SQL database, tests and Docker", "Python Developer": "Task manager API with FastAPI, a database, tests and a deployed demo",
    "Full Stack Developer": "Job board web app: React frontend, Node.js API, database, login and deployment", "Data Analyst": "Sales analytics dashboard: clean data with Pandas, query with SQL, present in Power BI",
    "Data Scientist": "End-to-end prediction project: data cleaning, modelling, evaluation and a short report", "AI Engineer": "Text classifier or chatbot using NLP, wrapped in an API",
    "Machine Learning Engineer": "Train a model, package it with Docker and serve it through an API with monitoring", "Backend Developer": "Scalable REST service with authentication, caching, tests and CI",
    "Frontend Developer": "Responsive portfolio / e-commerce UI with React, TypeScript and good performance scores", "Cloud Engineer": "Deploy a 3-tier app on AWS with Docker, CI/CD and infrastructure as code",
    "Software Engineer": "A well-tested multi-feature application with clean architecture and documentation",
}


def _topics(skill: str, info: dict) -> list[str]:
    t = [x["title"] for x in info.get("topics", [])]
    return t or [f"{skill} fundamentals", f"Hands-on practice with {skill}"]


def build(role: str, skills, interests, hours_per_week: int = 10) -> dict:
    rec = rec_agent.recommend(role, skills, interests, limit=30)
    meta = skill_meta()
    chosen = rec["recommendations"][:8]
    names = {r["skill"] for r in chosen}
    depth: dict[str, int] = {}

    def d(s, seen=()):
        if s in depth:
            return depth[s]
        pre = [p for p in PREREQ.get(s, []) if p in names and p not in seen]
        depth[s] = 0 if not pre else 1 + max(d(p, seen + (s,)) for p in pre)
        return depth[s]

    for r in chosen:
        d(r["skill"])
    ordered = sorted(chosen, key=lambda r: (depth[r["skill"]], -r["score"]))
    buckets = {"Foundations": [], "Core skills": [], "Advanced and future-ready": []}
    for r in ordered:
        k = "Advanced and future-ready" if (depth[r["skill"]] >= 2 or r["type"] == "Future gap") else "Core skills" if depth[r["skill"]] == 1 else "Foundations"
        buckets[k].append(r)

    scale = 10 / hours_per_week
    phases, n = [], 0
    blurbs = {"Foundations": "Build the base that every later skill depends on", "Core skills": "Learn the main tools employers ask for in this role",
              "Advanced and future-ready": "Add skills that are growing fast or build on your core skills"}
    for name, rs in buckets.items():
        if not rs:
            continue
        n += 1
        items = []
        for r in rs:
            info = meta.get(r["skill"], {})
            items.append(dict(skill=r["skill"], priority=r["priority"], type=r["type"], difficulty=r["difficulty"], weeks=max(1, math.ceil(r["weeks"] * scale)),
                              hours=r["weeks"] * 10, topics=_topics(r["skill"], info), activity=PRACTICE.get(r["skill"], f"Build a small project that uses {r['skill']}"),
                              prerequisites=[p for p in PREREQ.get(r["skill"], []) if p in names], reason=r["reason"]))
        phases.append(dict(phase=n, name=name, objective=blurbs[name], weeks=sum(i["weeks"] for i in items), skills=items))
    n += 1
    used = ", ".join(r["skill"] for r in ordered[:5]) or "your current skills"
    phases.append(dict(phase=n, name="Projects and portfolio", objective="Prove your skills with real work", weeks=max(2, math.ceil(3 * scale)), skills=[], project=dict(
        title=PROJECTS.get(role, "A complete project for your target role"), uses=used,
        steps=["Plan the features and data model", "Build the first working version", "Add tests and fix bugs", "Deploy it and write a clear README", "Add it to GitHub and your resume"])))
    return dict(target_role=role, hours_per_week=hours_per_week, readiness_score=rec["readiness_score"], total_weeks=sum(p["weeks"] for p in phases),
                total_skills=len(chosen), phases=phases, log=rec["log"], already_ready=len(chosen) == 0)
