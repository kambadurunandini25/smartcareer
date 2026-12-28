"""
SKILL GAP AGENT (Module 8).

Steps (written to the log shown in the UI):
  1. receive the student's profile (target role, skills + proficiency)
  2. read the CURRENT requirements of the target role from the job postings
  3. read the FUTURE outlook of each skill from the Forecasting Agent
  4. compare the student's skills with the current requirements       -> have / below level / missing = CURRENT gaps
  5. compare with skills that are not yet standard but are rising     -> FUTURE gaps
  6. rank the gaps by priority (how common, how fast growing, how big the gap)
  7. calculate the readiness score and the skill-gap score

Proficiency scoring: Beginner = 1, Intermediate = 2, Advanced = 3.
"""
import re
from app.agents.forecasting_agent import get_agent as forecasting
from app.pipeline import dictionary as skilldict
from app.pipeline.requirements import importance_for, role_requirements
from app.pipeline.text_utils import norm
from app.utils.config import LEVELS, LEVEL_NAMES

CURRENT_MIN_SHARE = 35      # at least this % of the role's postings -> a current requirement
FUTURE_MIN_SHARE = 5        # rising skills below CURRENT_MIN_SHARE but at least this %: future requirement
RISING_GROWTH = 15          # predicted growth (%) that counts as "rising"


def clamp(v, lo=0.0, hi=1.0):
    return max(lo, min(hi, v))


def student_levels(skills) -> dict[str, int]:
    amap = skilldict.alias_map()
    out: dict[str, int] = {}
    for s in skills:
        key = norm(s.name)
        names = [amap[key]] if key in amap else None
        if names is None and re.search(r"[/&,]", s.name):          # "HTML/CSS" -> HTML and CSS
            parts = [amap.get(norm(p)) for p in re.split(r"[/&,]", s.name) if p.strip()]
            names = [p for p in parts if p]
        for name in names or [s.name.strip()]:
            out[name] = max(out.get(name, 0), LEVELS[s.level])
    return out


def priority_label(score: float) -> str:
    return "High" if score >= 60 else "Medium" if score >= 40 else "Low"


class SkillGapAgent:
    name = "Skill Gap Agent"

    def analyze(self, role: str, skills) -> dict:
        req = role_requirements(role)
        if not req:
            raise ValueError(f"No job data for role '{role}'")
        fa = forecasting()
        cats = {k: v["category"] for k, v in skilldict.load().items()}
        mine = student_levels(skills)
        log = [dict(step="Receive student profile", detail=f"Target role: {role}; {len(mine)} skills with proficiency levels")]
        log.append(dict(step="Read current job requirements", detail=f"{req['postings']:,} {role} postings analysed; {sum(1 for s in req['skills'] if s['share_pct'] >= CURRENT_MIN_SHARE)} skills appear in {CURRENT_MIN_SHARE}% or more of them"))

        items = []
        for r in req["skills"]:
            out = fa.skill_outlook(r["skill"]) or {}
            growth = out.get("growth_pct")
            rising = growth is not None and (growth >= RISING_GROWTH or out.get("label") == "Emerging")
            current = r["share_pct"] >= CURRENT_MIN_SHARE
            if not current and not rising:
                continue                       # neither required now nor a rising skill
            level = 1 if not current else r["required_level"]     # future skills: awareness level is enough
            have = mine.get(r["skill"], 0)
            status = "have" if have >= level else "below" if have > 0 else "missing"
            sev = {"have": 0.0, "below": 0.6, "missing": 1.0}[status]
            g = growth if growth is not None else 0
            priority = 100 * (0.45 * clamp(r["share_pct"] / 100) + 0.30 * clamp(g / 50) + 0.25 * sev) if status != "have" else 0
            items.append(dict(
                skill=r["skill"], category=cats.get(r["skill"], "Other"), kind="current" if current else "future",
                share_pct=r["share_pct"], importance=importance_for(r["share_pct"]), required_level=level, required_label=LEVEL_NAMES[level],
                student_level=have, student_label=LEVEL_NAMES.get(have, "None"), status=status,
                growth_pct=growth, demand_label=out.get("label"), rising=bool(rising), priority_score=round(priority, 1),
                priority=priority_label(priority) if status != "have" else None))

        log.append(dict(step="Read future skill outlook", detail=f"Growth and demand category of each skill from the Forecasting Agent; {sum(1 for i in items if i['rising'])} relevant skills are rising"))

        cur = [i for i in items if i["kind"] == "current"]
        fut = [i for i in items if i["kind"] == "future"]
        have_ = [i for i in cur if i["status"] == "have"]
        cur_gaps = sorted((i for i in cur if i["status"] != "have"), key=lambda i: -i["priority_score"])
        fut_gaps = sorted((i for i in fut if i["status"] != "have"), key=lambda i: -i["priority_score"])
        log.append(dict(step="Find current gaps", detail=f"{len(have_)} requirements met, {len([i for i in cur_gaps if i['status'] == 'below'])} below the expected level, {len([i for i in cur_gaps if i['status'] == 'missing'])} missing"))
        log.append(dict(step="Find future gaps", detail=f"{len(fut_gaps)} rising skills you do not have yet (not standard today, but growing)"))
        priority = sorted(cur_gaps + fut_gaps, key=lambda i: -i["priority_score"])
        log.append(dict(step="Prioritize gaps", detail="Priority = how common (45%) + how fast growing (30%) + size of the gap (25%)" + (f"; top priority: {priority[0]['skill']}" if priority else "")))

        w = sum(i["share_pct"] for i in cur) or 1
        readiness = sum(i["share_pct"] * min(i["student_level"], i["required_level"]) / i["required_level"] for i in cur) / w * 100
        fw = sum(i["share_pct"] + (i["growth_pct"] or 0) for i in fut) or 1
        future_ready = (sum((i["share_pct"] + (i["growth_pct"] or 0)) * min(i["student_level"], 1) for i in fut) / fw * 100) if fut else None
        log.append(dict(step="Calculate scores", detail=f"Readiness {readiness:.0f}% (weighted by how often each skill is required); skill-gap score {100 - readiness:.0f}"))
        return dict(
            target_role=role, postings_analysed=req["postings"], readiness_score=round(readiness), gap_score=round(100 - readiness),
            future_readiness_score=None if future_ready is None else round(future_ready), match_pct=round(len(have_) / max(len(cur), 1) * 100),
            skills_have=have_, current_gaps=cur_gaps, future_gaps=fut_gaps, priority_skills=priority[:8],
            requirements=sorted(cur, key=lambda i: -i["share_pct"]), extra_skills=[s for s in mine if s not in {i["skill"] for i in items}], log=log)


agent = SkillGapAgent()
