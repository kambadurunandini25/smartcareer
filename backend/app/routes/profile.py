from fastapi import APIRouter, Depends, HTTPException
from app.models.schemas import Profile
from app.pipeline.requirements import all_roles
from app.services.profile_store import load_profile, save_profile
from app.utils.auth import require_student

router = APIRouter(prefix="/api/profile", tags=["profile"])


@router.get("", response_model=Profile, dependencies=[Depends(require_student)])
def get_profile():
    return load_profile()


@router.post("", response_model=Profile, dependencies=[Depends(require_student)])
def post_profile(profile: Profile):
    role = next((r for r in all_roles() if r.lower() == profile.target_role.strip().lower()), None)
    if role is None:
        raise HTTPException(status_code=422, detail=f"Unknown target role '{profile.target_role}'")
    profile.target_role = role
    return save_profile(profile)
