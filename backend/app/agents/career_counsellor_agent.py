"""
CAREER COUNSELLOR AGENT (Module 11) - the student's virtual career advisor.

It does NOT use an AI language model. It
  1. understands the question (intent rules + the skill dictionary + job-role names)
  2. asks the other components for facts: Skill Gap Agent, Recommendation Agent, Forecasting Agent, roadmap, trends, dataset
  3. writes the answer from those facts and says where the answer came from:
        dataset  - based on the project's job-posting dataset and the agents
        mixed    - general advice, tailored with skills from the dataset
        general  - general guidance, not from the dataset

FUTURE: put an LLM behind `answer()` (give it the same facts) - the API and the chat window stay the same.
"""
import re
from app.agents.forecasting_agent import get_agent as forecasting
from app.agents.recommendation_agent import agent as rec_agent
from app.agents.skill_gap_agent import agent as gap_agent, student_levels
from app.pipeline import dictionary as skilldict, runner, trends
from app.pipeline.extraction import DictionaryExtractor
from app.pipeline.requirements import all_roles, role_requirements
from app.services import learning_roadmap
from app.services.career_paths import career_paths, salary_table
from app.services.data_loader import get_skills as skill_meta

SRC_DATA = "Job-posting dataset"
ROLE_PATTERNS = {
    "Java Developer": r"\bjava (developer|dev|engineer|programmer|backend|role|career|job)", "Python Developer": r"\bpython (developer|dev|engineer|programmer|role|career|job)",
    "Full Stack Developer": r"full[\s-]*stack", "Data Analyst": r"data analy|business analy", "Data Scientist": r"data scien",
    "AI Engineer": r"\bai engineer|artificial intelligence|\bai (role|career|job)", "Machine Learning Engineer": r"machine learning engineer|\bml engineer|\bml (role|career|job)",
    "Backend Developer": r"back[\s-]*end", "Frontend Developer": r"front[\s-]*end|\bui developer", "Cloud Engineer": r"cloud|devops",
    "Software Engineer": r"software (engineer|developer)|\bsde\b|\bsoftware (role|career|job)"}
ROLE_INFO = {
    "Java Developer": "builds enterprise back-end applications and services in Java, often with Spring Boot, SQL databases and REST APIs",
    "Python Developer": "writes back-end services, automation and data tools in Python, often with REST APIs, databases and testing",
    "Full Stack Developer": "builds both the user interface (HTML, CSS, JavaScript, React) and the server side (APIs, databases) of web applications",
    "Data Analyst": "turns data into insights using SQL, Excel/Power BI, Python and visualization, and presents them to the business",
    "Data Scientist": "builds statistical and machine-learning models to predict outcomes and solve business problems",
    "AI Engineer": "builds AI-powered products using machine learning, deep learning and NLP, and ships them as services",
    "Machine Learning Engineer": "trains, packages and deploys machine-learning models to production (MLOps, Docker, APIs)",
    "Backend Developer": "designs the server side of applications: APIs, databases, performance, security and deployment",
    "Frontend Developer": "builds fast, responsive user interfaces with HTML, CSS, JavaScript/TypeScript and frameworks like React",
    "Cloud Engineer": "designs, deploys and automates infrastructure on cloud platforms such as AWS using Docker, Kubernetes and CI/CD",
    "Software Engineer": "designs and builds software systems using strong programming fundamentals, data structures and good engineering practice"}

# (intent, regex) - first match wins
INTENTS = [
    ("thanks", r"\b(thanks|thank you|thx|great|awesome)\b"),
    ("help", r"\b(what can you|what do you do|who are you|your (name|role|capabilit)|how can you help|help me)\b|^help\b"),
    ("greeting", r"^(hi|hello|hey|hii|good (morning|afternoon|evening)|namaste)\b"),
    ("followup_more", r"^(why\??|how come\??|tell me more|more details?|elaborate|explain( that| more)?|go on|and\?)$"),
    ("how_app", r"how (does|do) (this|the|your) (app|project|system|website|tool) work|\b(agents?|modules?|workflow|architecture)\b|forecasting agent|skill gap agent|recommendation agent"),
    ("dataset", r"\bdata ?set\b|job postings?|how many (jobs|postings|rows)|data source|where .*data|cleaning|cleaned|duplicate|how was the data"),
    ("compare", r"difference|differ\b|compare|\bvs\b|versus"),
    ("progress", r"progress|how much (have|did) i|completed so far|done so far|roadmap status"),
    ("roadmap", r"roadmap|learning (plan|path)|study plan|\bplan\b|schedule|timeline|how long|how many weeks|phases?"),
    ("future_gap", r"future (skill|gap|requirement)|will i need|need in (the )?future|next few years|upcoming skills"),
    ("gap", r"\bgaps?\b|missing|lack|weak|what am i missing|where (do|am) i|improve"),
    ("readiness", r"ready|readiness|score|prepared|chances|eligible"),
    ("predict", r"predict|forecast|future (demand|of)|next year|growth|(will|is|are|does|going to).*(grow|increas|decreas|declin|fall|rise|drop)"),
    ("trending", r"trend|popular|\bhot\b|emerging|rising|growing|declining|fastest|in demand|high demand|most demanded|top skills"),
    ("fresher", r"fresher|internship|entry[- ]level|first job|campus|no experience|switch|change (my )?career|non[- ]?it|gap year"),
    ("recommend", r"recommend|(what|which) skills?|should i learn|learn first|to learn|priority|start with|what next|what should i"),
    ("salary", r"salary|\bpay\b|package|\blpa\b|\bctc\b|earn|income"),
    ("how_to_use", r"how (do|can) i (use|upload|add|change|edit|set)|upload|scanner|where (is|can i (add|change|edit|upload|set))"),
    ("location", r"\b(where|cities|city|location|locations|remote|bangalore|bengaluru|hyderabad|pune|chennai|mumbai|delhi)\b"),
    ("industry", r"industry|industries|sector"),
    ("best_career", r"(best|suitable|right|fit|good|ideal) (career|role|job|path)|which (it )?(career|job|role)|what (career|job|role)|career (path|option)s?|suit me"),
    ("role_demand", r"(jobs?|roles?|careers?) (demand|market|openings|outlook)|openings|hiring|job market|which roles"),
    ("interview", r"interview|placement|hr round|technical round|coding round|aptitude"),
    ("resume", r"resume|\bcv\b|portfolio|linkedin|github"),
    ("projects", r"project ideas?|\bprojects?\b|what (should i )?build|mini project|capstone"),
    ("explain", r"what is|what's|what are|explain|why (learn|should|is)|tell me about|meaning of|about\b|how to learn|how do i learn"),
]
FOLLOWUPS = {
    "gap": ["What should I learn first?", "What are my future skill gaps?", "Create a learning plan for me"],
    "future_gap": ["What are my current skill gaps?", "Which skills are emerging?", "Create a learning plan for me"],
    "recommend": ["Why is the first skill recommended?", "Create a learning plan for me", "Which skills are trending?"],
    "roadmap": ["How much have I completed?", "What project should I build?", "How can I prepare for interviews?"],
    "progress": ["What should I learn next?", "Show my learning plan", "What are my skill gaps?"],
    "trending": ["Which roles are growing the fastest?", "What are my skill gaps?", "Predict demand for Docker"],
    "predict": ["Which skills are emerging?", "Which roles are in demand?", "What are my skill gaps?"],
    "role_demand": ["Which career suits my skills?", "What is the salary for my target role?", "Where are the jobs?"],
    "salary": ["Which roles are in demand?", "What skills should I learn?", "Where are the jobs for my role?"],
    "location": ["Which industries hire the most?", "What is the salary for my target role?", "Which roles are in demand?"],
    "industry": ["Where are the jobs for my role?", "Which roles are in demand?", "What skills should I learn?"],
    "best_career": ["What are my skill gaps for that role?", "Compare backend and full stack developer", "Create a learning plan for me"],
    "default": ["What are my biggest skill gaps?", "What should I learn first?", "Which skills are trending?"]}


def b(x):
    return f"**{x}**"


def bullets(items):
    return "\n".join(f"- {i}" for i in items)


class CareerCounsellorAgent:
    name = "Career Counsellor Agent"

    # ------------------------------------------------------------------ understanding
    def _roles_in(self, text: str) -> list[str]:
        return [r for r, p in ROLE_PATTERNS.items() if re.search(p, text)]

    def _skills_in(self, text: str) -> list[str]:
        return list(DictionaryExtractor(skilldict.load()).extract(text))

    def _intent(self, text: str, roles, skills, ctx) -> str:
        if re.search(r"\bor\b", text) and (len(roles) >= 2 or len(skills) >= 2):
            return "compare"
        for name, rx in INTENTS:
            if re.search(rx, text):
                if name == "compare" and len(roles) < 2 and len(skills) < 2:
                    continue
                if name == "predict" and not roles and not skills:
                    continue            # "which roles are growing?" is a market question, not a prediction for one item
                if name == "location" and not re.search(r"where|cities|city|location|remote|bangalore|bengaluru|hyderabad|pune|chennai|mumbai|delhi", text):
                    continue
                return name
        if roles and not skills:
            return "role_overview"
        if skills:
            return "explain_skill"
        return "fallback"

    # ------------------------------------------------------------------ main entry
    def answer(self, message: str, role: str, skills, interests, projects, hours: int, progress: dict, ctx: dict) -> dict:
        text = re.sub(r"\s+", " ", message.lower()).strip()
        roles, found = self._roles_in(text), self._skills_in(text)
        intent = self._intent(text, roles, found, ctx)
        entity_only = (bool(re.fullmatch(r"(and |what about |how about |for |ok |okay )?[a-z0-9 .+#/&-]{1,40}\??", text)) and (roles or found)
                       and intent in ("role_overview", "explain_skill", "fallback") and (re.match(r"(and|what about|how about|for|ok|okay)\b", text) or len(text.split()) <= 3))
        if entity_only and ctx.get("intent") in ("predict", "salary", "location", "industry", "role_overview", "explain_skill", "recommend", "gap") and len(text.split()) <= 6:
            intent = ctx["intent"]            # "and for data scientist?" re-uses the last topic
        if intent == "explain":
            intent = "explain_skill" if found else "role_overview" if roles else "fallback"
        if intent == "trending" and re.search(r"\b(roles?|jobs?|careers?)\b", text) and not re.search(r"skills?", text):
            intent = "role_demand"
        if intent == "followup_more":
            intent = ctx.get("intent") or "gap"
            ctx = {**ctx, "detail": True}
        target = roles[0] if roles and intent in ("salary", "location", "industry", "role_overview", "predict", "gap", "recommend", "roadmap", "readiness", "interview", "projects") else role
        handler = getattr(self, f"_{intent}", self._fallback)
        out = handler(dict(text=text, role=target, my_role=role, roles=roles, skills=found, student=skills, interests=interests, projects=projects,
                           hours=hours, progress=progress, ctx=ctx))
        out["context"] = dict(intent=intent, role=target, skill=(found[0] if found else ctx.get("skill")))
        out.setdefault("suggestions", FOLLOWUPS.get(intent, FOLLOWUPS["default"]))
        out["intent"] = intent
        return out

    @staticmethod
    def _reply(text: str, kind: str, sources: list[str], suggestions=None) -> dict:
        out = dict(reply=text, basis=kind, sources=sources)
        if suggestions:
            out["suggestions"] = suggestions
        return out

    # ------------------------------------------------------------------ handlers: the student's own situation
    def _gap(self, q):
        g = gap_agent.analyze(q["role"], q["student"])
        lines = [f"For {b(q['role'])} I compared your skills with {g['postings_analysed']:,} job postings. Your readiness is {b(str(g['readiness_score']) + '%')} (skill-gap score {g['gap_score']})."]
        if g["current_gaps"]:
            lines.append("\nYour biggest current gaps:")
            lines.append(bullets(f"{b(x['skill'])} - {'missing' if x['status'] == 'missing' else 'you are ' + x['student_label'] + ', employers expect ' + x['required_label']}; in {x['share_pct']:.0f}% of postings" for x in g["current_gaps"][:5]))
        else:
            lines.append("\nYou meet every current requirement for this role. Well done!")
        if g["skills_have"]:
            lines.append("\nSkills you already have: " + ", ".join(x["skill"] for x in g["skills_have"]) + ".")
        if q["ctx"].get("detail") and g["future_gaps"]:
            lines.append("\nFuture gaps: " + ", ".join(x["skill"] for x in g["future_gaps"][:5]) + ".")
        return self._reply("\n".join(lines), "dataset", [SRC_DATA, "Skill Gap Agent", "Forecasting Agent"])

    def _future_gap(self, q):
        g = gap_agent.analyze(q["role"], q["student"])
        if not g["future_gaps"]:
            return self._reply(f"I found no rising skills you are missing for {b(q['role'])}. Keep an eye on the trending skills page.", "dataset", [SRC_DATA, "Skill Gap Agent"])
        rows = [f"{b(x['skill'])} - in {x['share_pct']:.0f}% of postings today, predicted growth {x['growth_pct']:+.0f}% ({x['demand_label']})" for x in g["future_gaps"][:6]]
        return self._reply(f"These skills are not standard yet for {b(q['role'])}, but demand is growing, so they are your {b('future gaps')}:\n{bullets(rows)}\n\nLearning one or two of them now will keep you ahead of other candidates.", "dataset", [SRC_DATA, "Forecasting Agent", "Skill Gap Agent"])

    def _readiness(self, q):
        g = gap_agent.analyze(q["role"], q["student"])
        fr = f" Your future readiness (rising skills you know) is {g['future_readiness_score']}%." if g["future_readiness_score"] is not None else ""
        verdict = "You are close - focus on the last few gaps." if g["readiness_score"] >= 70 else "You are making progress - a focused plan will lift this quickly." if g["readiness_score"] >= 40 else "You are early in the journey, which is completely normal - start with the highest-priority skills."
        top = g["priority_skills"][0]["skill"] if g["priority_skills"] else None
        return self._reply(f"Your career readiness for {b(q['role'])} is {b(str(g['readiness_score']) + '%')}. You meet {g['match_pct']}% of the current requirements.{fr}\n\n{verdict}" + (f" Start with {b(top)}." if top else ""),
                           "dataset", [SRC_DATA, "Skill Gap Agent"])

    def _recommend(self, q):
        r = rec_agent.recommend(q["role"], q["student"], q["interests"], limit=6)
        recs = r["recommendations"]
        if not recs:
            return self._reply(f"You already meet every requirement for {b(q['role'])}. Build a portfolio project, or try a more advanced role.", "dataset", [SRC_DATA, "Recommendation Agent"])
        n = 5 if q["ctx"].get("detail") else 4
        rows = [f"{b(x['skill'])} ({x['priority']} priority, about {x['weeks']} weeks) - {x['reason'].split('. ')[0]}." for x in recs[:n]]
        more = f"\n\nWhy {recs[0]['skill']} first? {recs[0]['reason']}" if q["ctx"].get("detail") else "\n\nAsk me \"why?\" for the reasoning, or \"create a learning plan\"."
        return self._reply(f"For {b(q['role'])}, the Recommendation Agent suggests learning these first:\n{bullets(rows)}{more}", "dataset", [SRC_DATA, "Recommendation Agent", "Forecasting Agent"])

    def _roadmap(self, q):
        r = learning_roadmap.build(q["role"], q["student"], q["interests"], q["hours"])
        lines = [f"Here is your {b(str(r['total_weeks']) + '-week')} plan for {b(q['role'])} at {r['hours_per_week']} hours per week:"]
        for p in r["phases"]:
            what = ", ".join(s["skill"] for s in p["skills"]) if p["skills"] else p["project"]["title"]
            lines.append(f"- {b('Phase ' + str(p['phase']) + ': ' + p['name'])} (~{p['weeks']} weeks): {what}")
        lines.append("\nOpen **Learning Roadmap** to see topics, practice tasks and to track progress.")
        return self._reply("\n".join(lines), "dataset", [SRC_DATA, "Recommendation Agent", "Learning roadmap"])

    def _progress(self, q):
        r = learning_roadmap.build(q["role"], q["student"], q["interests"], q["hours"])
        skills = [s["skill"] for p in r["phases"] for s in p["skills"]]
        done = [s for s in skills if q["progress"].get(s) == "Completed"]
        going = [s for s in skills if q["progress"].get(s) == "In Progress"]
        if not skills:
            return self._reply("Your roadmap has no skills to learn right now - you meet the current requirements.", "dataset", ["Learning roadmap"])
        nxt = next((s for s in skills if q["progress"].get(s) not in ("Completed", "In Progress")), None)
        txt = f"You have completed {b(f'{len(done)} of {len(skills)}')} roadmap skills ({round(len(done) / len(skills) * 100)}%)."
        if going:
            txt += f" In progress: {', '.join(going)}."
        if nxt:
            txt += f" Next up: {b(nxt)}."
        if not done and not going:
            txt += " You have not started yet - mark a skill as In Progress on the Roadmap page when you begin."
        return self._reply(txt, "dataset", ["Learning roadmap", "Your saved progress"])

    # ------------------------------------------------------------------ handlers: market facts
    def _no_history(self):
        fa = forecasting()
        return self._reply(f"I can't predict future demand yet: the loaded dataset covers only {fa.history_months} month(s) of posting dates and forecasting needs at least 12. "
                           "I can still tell you what employers ask for today (skill gaps, recommendations, roadmap, salaries, locations). Load a dataset with a longer date range on the Job Data Collection page to enable predictions.",
                           "dataset", [SRC_DATA, "Forecasting Agent"], FOLLOWUPS["default"])

    def _trending(self, q):
        if forecasting().insufficient:
            return self._no_history()
        rows = forecasting().skills_table()
        emerging = [r for r in rows if r["label"] == "Emerging"][:5]
        high = [r for r in rows if r["label"] == "High Demand"][:4]
        declining = [r for r in rows if r["label"] == "Declining"][:3]
        lines = ["Based on how often skills appear in job postings over time:", f"\n{b('Emerging')} (fast-growing):", bullets(f"{r['name']} ({r['growth_pct']:+.0f}% predicted)" for r in sorted(emerging, key=lambda r: -r['growth_pct']))]
        lines += [f"\n{b('High demand')} today:", bullets(f"{r['name']} ({r['share_pct']:.0f}% of postings)" for r in high)]
        if declining:
            lines += [f"\n{b('Declining')}:", bullets(f"{r['name']} ({r['growth_pct']:+.0f}%)" for r in declining)]
        return self._reply("\n".join(lines), "dataset", [SRC_DATA, "Forecasting Agent"])

    def _role_demand(self, q):
        if forecasting().insufficient:
            return self._no_history()
        rows = forecasting().roles_table()[:6]
        lines = ["Roles ranked by predicted openings for the next 12 months:", bullets(f"{b(r['name'])} - {r['next_12m']:,} openings ({r['growth_pct']:+.0f}%, {r['trend'].lower()})" for r in rows)]
        fastest = max(forecasting().roles_table(), key=lambda r: r["growth_pct"])
        lines.append(f"\nFastest growing: {b(fastest['name'])} ({fastest['growth_pct']:+.0f}%).")
        return self._reply("\n".join(lines), "dataset", [SRC_DATA, "Forecasting Agent"])

    def _predict(self, q):
        fa = forecasting()
        if fa.insufficient:
            return self._no_history()
        if q["skills"] and not q["roles"]:
            f = fa.skills.get(q["skills"][0])
            if f:
                nxt = f"{f['next_12m']:,}"
                return self._reply(f"{b(f['name'])}: {f['last_12m']:,} postings mentioned it in the last 12 months; the model predicts about {b(nxt)} in the next 12 months ({f['growth_pct']:+.0f}%). Category: {b(f['label'])}.\n\nModel used: {f['best_model']} (back-test MAE {f['mae']:.1f}, RMSE {f['rmse']:.1f}).", "dataset", [SRC_DATA, "Forecasting Agent"])
        f = fa.roles.get(q["role"])
        if not f:
            return self._fallback(q)
        nxt = f"{f['next_12m']:,}"
        return self._reply(f"{b(q['role'])}: {f['last_12m']:,} openings in the last 12 months; predicted {b(nxt)} for the next 12 months ({f['growth_pct']:+.0f}%) - demand looks {b(f['trend'].lower())}.\n\nModel used: {f['best_model']} (back-test MAE {f['mae']:.1f}, RMSE {f['rmse']:.1f}). These are prototype predictions from the sample dataset.", "dataset", [SRC_DATA, "Forecasting Agent"])

    def _salary(self, q):
        s = salary_table().get(q["role"])
        if not s:
            return self._reply(f"The loaded dataset has no salary information for {b(q['role'])}, so I can't give a salary range. (Salary is read from the salary column when the dataset provides one in Indian rupees.)", "dataset", [SRC_DATA])
        rng = f"{s['min']}-{s['max']} LPA"
        lines = [f"Typical salary for {b(q['role'])} in the dataset: {b(rng)} (median of the posted ranges)."]
        if s["by_experience"]:
            lines.append(bullets(f"{k}: {v['min']}-{v['max']} LPA" for k, v in s["by_experience"].items()))
        lines.append("\nSalaries in the sample data are simulated and only show how the feature works.")
        return self._reply("\n".join(lines), "dataset", [SRC_DATA])

    def _location(self, q):
        t = trends.overview(dict(role=q["role"]))
        rows = [f"{x['name']} - {x['openings']:,} openings ({x['share']}%)" for x in t["locations"][:5]]
        return self._reply(f"Where {b(q['role'])} openings are posted (last 3 years):\n{bullets(rows)}", "dataset", [SRC_DATA, "Trend analysis"])

    def _industry(self, q):
        t = trends.overview(dict(role=q["role"]))
        rows = [f"{x['name']} - {x['openings']:,} openings ({x['share']}%)" for x in t["industries"][:5]]
        return self._reply(f"Industries hiring {b(q['role'])}:\n{bullets(rows)}", "dataset", [SRC_DATA, "Trend analysis"])

    def _best_career(self, q):
        if not q["student"]:
            return self._reply("Add your skills on the Skill Gap or Profile page first, then I can match you to careers. You can also upload your resume on the Resume Scanner page.", "general", [])
        paths = career_paths(q["student"])[:3]
        rows = [f"{b(p['role'])} - skill fit {p['fit_pct']}%, {p['outlook'].lower()}" for p in paths]
        return self._reply(f"Based on your skills and the predicted job demand, your best matches are:\n{bullets(rows)}\n\nAsk me \"what are my skill gaps for {paths[0]['role']}?\" to see what to work on.", "dataset", [SRC_DATA, "Skill Gap Agent", "Forecasting Agent"],
                           [f"What are my skill gaps for {paths[0]['role']}?", "Create a learning plan for me", "Compare these roles"])

    # ------------------------------------------------------------------ handlers: roles and skills
    def _role_overview(self, q):
        role = q["role"]
        req = role_requirements(role)
        f = forecasting().roles.get(role, {})
        s = salary_table().get(role, {})
        core = [f"{x['skill']} ({x['share_pct']:.0f}%)" for x in req["skills"][:6]]
        g = gap_agent.analyze(role, q["student"])
        return self._reply(f"A {b(role)} {ROLE_INFO[role]}.\n\n{b('Skills employers ask for')} (share of postings): {', '.join(core)}.\n"
                           f"{b('Demand')}: {f.get('last_12m', 0):,} openings in the last 12 months, predicted {f.get('growth_pct', 0):+.0f}% next year ({f.get('trend', 'Stable').lower()}).\n"
                           f"{b('Salary')}: {(str(s['min']) + '-' + str(s['max']) + ' LPA') if s else 'not available in this dataset'}.\n{b('Your readiness')}: {g['readiness_score']}%.", "dataset", [SRC_DATA, "Forecasting Agent", "Skill Gap Agent"],
                           [f"What skills should I learn for {role}?", f"Salary for {role}?", "Compare with another role"])

    def _compare_skills(self, q):
        a, c = q["skills"][:2]
        fa = forecasting()
        rows = []
        for sk in (a, c):
            o = fa.skill_outlook(sk) or {}
            need = [r for r in all_roles() for x in role_requirements(r)["skills"] if x["skill"] == sk and x["share_pct"] >= 35]
            rows.append(f"{b(sk)} - in {o.get('share_pct', 0):.0f}% of postings, predicted {o.get('growth_pct', 0):+.0f}% ({o.get('label', 'n/a')}). Core for: {', '.join(need[:4]) or 'no role in particular'}.")
        better = max((a, c), key=lambda s: (fa.skill_outlook(s) or {}).get("next_12m", 0))
        return self._reply(f"{b(a + ' vs ' + c)}\n\n" + "\n\n".join(rows) + f"\n\nBy predicted demand, {b(better)} has more openings ahead. Choose by the role you want - both can be worth learning.", "dataset", [SRC_DATA, "Forecasting Agent"])

    def _compare(self, q):
        roles = q["roles"][:2]
        if len(roles) < 2:
            return self._compare_skills(q) if len(q["skills"]) >= 2 else self._fallback(q)
        a, b_ = roles
        ra, rb = ({x["skill"]: x for x in role_requirements(r)["skills"] if x["share_pct"] >= 35} for r in (a, b_))
        shared = sorted(set(ra) & set(rb))
        fa = forecasting().roles
        sal = salary_table()

        def line(r, only):
            return f"{b(r)} - {ROLE_INFO[r]}. Unique skills: {', '.join(only) or 'none'}. Openings last 12 months: {fa[r]['last_12m']:,} ({fa[r]['growth_pct']:+.0f}% predicted). Salary: {(str(sal[r]['min']) + '-' + str(sal[r]['max']) + ' LPA') if r in sal else 'not available'}."
        return self._reply(f"{b(a + ' vs ' + b_)}\n\n" + line(a, sorted(set(ra) - set(rb))) + "\n\n" + line(b_, sorted(set(rb) - set(ra))) + f"\n\nSkills both need: {', '.join(shared) or 'very little overlap'}.",
                           "dataset", [SRC_DATA, "Forecasting Agent"], [f"What are my skill gaps for {a}?", f"What are my skill gaps for {b_}?", "Which career suits my skills?"])

    def _explain_skill(self, q):
        skill = (q["skills"] or [q["ctx"].get("skill")])[0]
        if not skill:
            return self._fallback(q)
        info = skilldict.load().get(skill, {})
        m = skill_meta().get(skill, {})
        o = forecasting().skill_outlook(skill) or {}
        roles = [r for r in all_roles() for x in role_requirements(r)["skills"] if x["skill"] == skill and x["share_pct"] >= 35]
        mine = student_levels(q["student"]).get(skill, 0)
        lines = [f"{b(skill)} ({info.get('category', 'skill')})."]
        if m.get("why"):
            lines.append(m["why"])
        if o:
            lines.append(f"Demand: mentioned in {o['share_pct']:.0f}% of postings, predicted {o['growth_pct']:+.0f}% next year - {b(o['label'])}.")
        if roles:
            lines.append(f"Core requirement for: {', '.join(roles[:5])}.")
        if m:
            lines.append(f"Learning effort: about {m['weeks']} weeks, {m['difficulty'].lower()} difficulty.")
        lines.append(f"Your level: {['not added yet', 'Beginner', 'Intermediate', 'Advanced'][mine]}.")
        return self._reply("\n".join(lines), "dataset", [SRC_DATA, "Forecasting Agent"], [f"Predict demand for {skill}", "What should I learn first?", "Which skills are trending?"])

    # ------------------------------------------------------------------ handlers: advice (general, tailored with dataset skills)
    def _core_topics(self, role):
        return [x["skill"] for x in role_requirements(role)["skills"][:6]]

    def _interview(self, q):
        core = self._core_topics(q["role"])
        return self._reply(f"Interview preparation for {b(q['role'])}:\n" + bullets([
            f"Revise the skills employers ask for most: {', '.join(core)}",
            "Practise 2-3 data structure and algorithm problems every day (easy to medium)", "Be ready to explain every project on your resume: why you chose the tools, what went wrong, what you would improve",
            "Revise core subjects: OOP, DBMS/SQL, operating systems and networks", "Practise explaining your thinking out loud, then do mock interviews with friends",
            "Prepare short answers for 'Tell me about yourself' and 'Why this role?'"]), "mixed", ["General guidance", SRC_DATA])

    def _resume(self, q):
        pr = [p.title for p in q["projects"]]
        have = ", ".join(sorted(student_levels(q["student"]))[:6]) or "your skills"
        return self._reply("Resume tips:\n" + bullets([
            f"Put the skills employers want for {q['role']} first: {', '.join(self._core_topics(q['role'])[:5])}", "Use one page, simple formatting and action verbs (built, deployed, improved)",
            "Show results: numbers, users, speed-ups or accuracy for each project", (f"Highlight your projects: {', '.join(pr)}" if pr else "Add 2-3 projects - add them on your Profile page so I can use them"),
            f"Skills section: group them (languages, frameworks, tools) - you currently list {have}", "Keep GitHub tidy with a README for each project"]) + "\n\nTry the **Resume Scanner** to see which skills the system detects in your resume.",
            "mixed", ["General guidance", SRC_DATA], ["Which skills are missing from my profile?", "What project should I build?", "How can I prepare for interviews?"])

    def _projects(self, q):
        g = rec_agent.recommend(q["role"], q["student"], q["interests"], limit=4)["recommendations"]
        idea = learning_roadmap.PROJECTS.get(q["role"], "A complete project for your target role")
        use = ", ".join(x["skill"] for x in g) or "your strongest skills"
        return self._reply(f"A strong project for {b(q['role'])}:\n{b(idea)}\n\nUse it to practise the skills you are missing: {use}. Break it into: plan features, build a first version, add tests, deploy, and write a README.", "mixed", ["General guidance", "Recommendation Agent", SRC_DATA])

    def _fresher(self, q):
        paths = career_paths(q["student"])[:2] if q["student"] else []
        extra = ("\n\nRoles that fit your current skills best: " + ", ".join(p["role"] for p in paths) + ".") if paths else ""
        return self._reply("If you are starting out or switching into IT:\n" + bullets([
            "Pick ONE target role first - the platform's roles and their requirements come from real posting patterns", "Learn the foundations in order (see the Learning Roadmap): programming basics, SQL, Git, then the role's core tools",
            "Build 2-3 projects and publish them on GitHub - projects matter more than certificates for freshers", "Apply for internships and entry-level postings while you learn", "Track progress weekly and ask me for the next skill whenever you are stuck"]) + extra,
            "mixed", ["General guidance", SRC_DATA])

    # ------------------------------------------------------------------ handlers: about the project
    def _dataset(self, q):
        m = runner.get_meta()
        if not m:
            return self._reply("No dataset is loaded yet. Open **Job Data Collection** to load the sample or upload a CSV.", "general", [])
        r = m["report"]
        return self._reply(f"The system currently uses: {b(m['source'])}.\n" + bullets([f"{m['raw_rows']:,} rows in the file, {m['clean_rows']:,} after cleaning", f"Posting dates: {m['date_from']} to {m['date_to']}",
            f"Cleaning: removed {r['duplicates_exact'] + r['duplicates_near']} duplicates, standardized job titles ({r['titles']['unique_before']} spellings to {r['titles']['unique_after']} roles) and skill names", f"{m['skills_found']} different skills found in the descriptions"])
            + "\n\nThe default dataset is simulated sample data. An administrator can upload a real CSV on the Job Data Collection page.", "dataset", [SRC_DATA, "Data pipeline"])

    def _how_app(self, q):
        return self._reply("Smart Career works as a pipeline of modules and agents:\n" + bullets([
            "Job data (CSV) is collected, cleaned and its skills are extracted", "Trends are analysed and the " + b("Forecasting Agent") + " predicts future demand for roles and skills",
            "The " + b("Skill Gap Agent") + " compares your skills with current and future requirements", "The " + b("Recommendation Agent") + " ranks what to learn and explains why",
            "A phased roadmap lets you track progress", "I am the " + b("Career Counsellor Agent") + " - I answer questions using all of the above"]) + "\n\nAll results come from the dataset loaded in the system.", "general", ["Project documentation"])

    def _how_to_use(self, q):
        return self._reply("Quick guide:\n" + bullets(["**Add skills**: Skill Gap Analysis or Student Profile page", "**Upload your resume**: Resume Scanner - skills are detected automatically",
            "**Change the target role**: Skill Gap Analysis page (dropdown)", "**Add a new skill to the system / upload a dataset**: Skill Extraction and Job Data Collection pages (admin login needed)", "**Dark mode**: moon icon at the top; **quick search**: Ctrl + K"]), "general", ["Project documentation"])

    def _help(self, q):
        return self._reply(f"I'm your {b('Career Counsellor Agent')}. I can answer questions about:\n" + bullets([
            "Your skill gaps, readiness, recommendations and learning roadmap", "Your progress on the roadmap", "Trending, emerging and declining skills", "Which roles are in demand, salaries, locations and industries",
            "Predictions for a role or a skill", "What a role or skill involves, and comparing two roles", "Interview, resume, project and fresher advice", "The dataset and how this system works"]) + "\n\nI use your profile and the project's job dataset (no AI language model), and I tell you when an answer is general advice.", "general", [])

    def _greeting(self, q):
        g = gap_agent.analyze(q["my_role"], q["student"])
        return self._reply(f"Hello! I'm your Career Counsellor. Your target role is {b(q['my_role'])} and your readiness is {b(str(g['readiness_score']) + '%')}. What would you like to know?", "dataset", ["Skill Gap Agent"])

    def _thanks(self, q):
        return self._reply("You're welcome! Ask me anything else about your career path.", "general", [], FOLLOWUPS["default"])

    def _fallback(self, q):
        return self._reply("I can only answer career questions that relate to this project: your profile and skill gaps, recommendations and roadmap, job and skill trends, predictions, salaries, roles and skills, interview and resume advice, and the dataset. I did not find a match for that question - try one of the suggestions below.", "general", [])


agent = CareerCounsellorAgent()
