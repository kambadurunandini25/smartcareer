"""Student journey API (Modules 7-10): options, Skill Gap Agent, Recommendation Agent, roadmap, career paths."""
from fastapi import APIRouter, HTTPException
from app.agents.recommendation_agent import agent as rec_agent
from app.agents.skill_gap_agent import agent as gap_agent
from app.models.schemas import StudentRequest
from app.pipeline import dictionary as skilldict
from app.pipeline.requirements import all_roles
from app.services import learning_roadmap
from app.services.career_paths import career_paths

router = APIRouter(prefix="/api/student", tags=["student-journey"])


def _guard(fn):
    try:
        return fn()
    except ValueError as e:
        raise HTTPException(404, str(e))


@router.get("/options")
def options():
    d = skilldict.load()
    return dict(roles=all_roles(), skills=sorted(d), learning_areas=sorted({v["category"] for v in d.values()}))


@router.post("/skill-gap")
def skill_gap(req: StudentRequest):
    return _guard(lambda: gap_agent.analyze(req.target_role, req.skills))


@router.post("/recommendations")
def recommendations(req: StudentRequest):
    return _guard(lambda: rec_agent.recommend(req.target_role, req.skills, req.interests))


@router.post("/roadmap")
def roadmap(req: StudentRequest):
    return _guard(lambda: learning_roadmap.build(req.target_role, req.skills, req.interests, req.hours_per_week))


@router.post("/career-paths")
def career_paths_route(req: StudentRequest):
    return dict(paths=career_paths(req.skills))
