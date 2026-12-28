"""Smart Career API entry point.   Run:  uvicorn app.main:app --reload"""
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.ml.registry import warm_up
from app.pipeline.runner import ensure_loaded
from app.routes import auth, counsellor, data, profile, resume, student, trends
from app.utils.config import ALLOWED_ORIGINS

@asynccontextmanager
async def lifespan(app: FastAPI):
    warm_up()          # train / load all ML models once at start-up
    ensure_loaded()    # load the sample CSV through the pipeline if the database is empty
    yield


app = FastAPI(title="Smart Career API", version="0.4.0", lifespan=lifespan,
              description="Prototype API - all data is simulated sample data.")

app.add_middleware(CORSMiddleware, allow_origins=ALLOWED_ORIGINS, allow_methods=["*"], allow_headers=["*"])

for module in (data, trends, student, counsellor, resume, profile, auth):
    app.include_router(module.router)


@app.get("/api/health", tags=["health"])
def health():
    return {"status": "ok"}


@app.exception_handler(RequestValidationError)
async def validation_handler(request: Request, exc: RequestValidationError):
    msgs = [f"{'.'.join(str(p) for p in e['loc'][1:])}: {e['msg']}" for e in exc.errors()]
    return JSONResponse(status_code=422, content={"detail": "Invalid input - " + "; ".join(msgs)})


@app.exception_handler(Exception)
async def unexpected_handler(request: Request, exc: Exception):
    return JSONResponse(status_code=500, content={"detail": "Something went wrong on the server."})
