"""
RECOMMENDATION AGENT (Module 9).

Steps:
  1. take the skill gaps found by the Skill Gap Agent (current + future)
  2. check how important each missing skill is for the target role
  3. check current market demand and the PREDICTED future demand / growth (Forecasting Agent)
  4. consider the student's preferred learning areas
  5. calculate a recommendation score and rank the skills from high to low priority
  6. explain every recommendation in plain words

score = 100 x ( 0.30 gap size + 0.25 importance for the role + 0.15 market demand + 0.20 predicted growth + 0.10 student interest )
"""
from app.agents.forecasting_agent import get_agent as forecasting
from app.agents.skill_gap_agent import agent as gap_agent, clamp
from app.services.data_loader import get_skills as skill_meta

WEIGHTS = dict(gap=0.30, importance=0.25, demand=0.15, growth=0.20, interest=0.10)


def recommendation_priority(score: float) -> str:
    return "High" if score >= 62 else "Medium" if score >= 45 else "Low"


def explain(g: dict, role: str, interest_hit: bool) -> str:
    parts = [f"{g['skill']} appears in {g['share_pct']:.0f}% of {role} job postings"]
    if g["status"] == "missing":
        parts.append("and you do not have it yet")
    elif g["status"] == "below":
        parts.append(f"and you have it at {g['student_label']} level while employers expect {g['required_label']}")
    text = " ".join(parts) + "."
    gr = g["growth_pct"]
    if gr is not None:
        trend = f"is predicted to grow {gr:.0f}% over the next 12 months" if gr >= 5 else f"is expected to fall {abs(gr):.0f}%" if gr <= -5 else "is expected to stay steady"
        label = f" ({g['demand_label']})" if g.get("demand_label") else ""
        text += f" Demand for it {trend}{label}."
    if g["kind"] == "future":
        text += " It is not standard yet, so learning it now keeps you ahead."
    if interest_hit:
        text += f" It also matches your interest in {g['category']}."
    return text


class RecommendationAgent:
    name = "Recommendation Agent"

    def recommend(self, role: str, skills, interests: list[str], limit: int = 12) -> dict:
        gap = gap_agent.analyze(role, skills)
        fa = forecasting()
        meta = skill_meta()
        max_share = max((s["share_pct"] for s in fa.skills.values()), default=1) or 1
        wanted = {i.lower() for i in interests}
        gaps = gap["current_gaps"] + gap["future_gaps"]
        log = [dict(step="Receive skill gaps", detail=f"{len(gap['current_gaps'])} current and {len(gap['future_gaps'])} future gaps from the Skill Gap Agent"),
               dict(step="Check importance and demand", detail="Share of target-role postings + share of all postings (Forecasting Agent)"),
               dict(step="Check predicted growth", detail="Next-12-month growth and demand category of each skill")]
        recs = []
        for g in gaps:
            out = fa.skill_outlook(g["skill"]) or {}
            hit = g["category"].lower() in wanted
            sev = {"missing": 1.0, "below": 0.6}[g["status"]] * (1.0 if g["kind"] == "current" else 0.7)
            score = 100 * (WEIGHTS["gap"] * sev + WEIGHTS["importance"] * clamp(g["share_pct"] / 100) + WEIGHTS["demand"] * clamp(out.get("share_pct", 0) / max_share)
                           + WEIGHTS["growth"] * clamp((g["growth_pct"] or 0) / 50) + WEIGHTS["interest"] * (1 if hit else 0))
            m = meta.get(g["skill"], {})
            recs.append(dict(skill=g["skill"], score=round(score, 1), priority=recommendation_priority(score), type="Current gap" if g["kind"] == "current" else "Future gap",
                             status=g["status"], category=g["category"], role_share_pct=g["share_pct"], market_share_pct=out.get("share_pct"), growth_pct=g["growth_pct"],
                             demand_label=g["demand_label"], required_label=g["required_label"], student_label=g["student_label"],
                             weeks=m.get("weeks", 3), difficulty=m.get("difficulty", "Intermediate"), interest_match=hit, reason=explain(g, role, hit)))
        recs.sort(key=lambda r: -r["score"])
        log.append(dict(step="Score and rank", detail="Score = gap size 30% + role importance 25% + predicted growth 20% + market demand 15% + your interests 10%"))
        log.append(dict(step="Explain each recommendation", detail=f"{len(recs)} skills ranked; top: {recs[0]['skill'] if recs else 'none - you meet every requirement'}"))
        return dict(target_role=role, readiness_score=gap["readiness_score"], recommendations=recs[:limit], log=log)


agent = RecommendationAgent()
