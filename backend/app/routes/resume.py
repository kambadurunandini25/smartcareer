from fastapi import APIRouter, File, HTTPException, UploadFile
from pydantic import BaseModel, Field
from app.services import resume as svc

router = APIRouter(prefix="/api/resume", tags=["resume"])


class ResumeText(BaseModel):
    text: str = Field(min_length=30, max_length=60000)


@router.post("/parse")
async def parse_file(file: UploadFile = File(...)):
    data = await file.read(svc.MAX_BYTES + 1)
    try:
        text = svc.extract_text(file.filename or "", data)
    except svc.ResumeError as e:
        raise HTTPException(status_code=422, detail=str(e))
    return dict(filename=file.filename, **svc.analyze_text(text))


@router.post("/parse-text")
def parse_text(req: ResumeText):
    return dict(filename="pasted text", **svc.analyze_text(req.text))
