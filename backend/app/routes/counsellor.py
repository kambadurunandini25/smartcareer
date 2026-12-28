"""Module 11 API: the Career Counsellor Agent (shown as the floating chat window in the app)."""
from fastapi import APIRouter, HTTPException
from app.agents.career_counsellor_agent import agent
from app.models.schemas import CounsellorRequest

router = APIRouter(prefix="/api/counsellor", tags=["career-counsellor"])

STARTERS = ["What are my biggest skill gaps?", "What should I learn first?", "Create a learning plan for me", "Which skills are trending?",
            "Which career suits my skills?", "How can I prepare for interviews?"]


@router.post("/chat")
def chat(req: CounsellorRequest):
    try:
        out = agent.answer(req.message, req.target_role, req.skills, req.interests, req.projects, req.hours_per_week, req.progress, req.context)
    except ValueError as e:
        raise HTTPException(404, str(e))
    return dict(agent=agent.name, **out)


@router.get("/starters")
def starters():
    return dict(starters=STARTERS)
