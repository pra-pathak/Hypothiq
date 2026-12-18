import os
from collections import deque
from time import monotonic
from uuid import uuid4

from fastapi import FastAPI, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from sqlalchemy.exc import SQLAlchemyError

from .brief import router as brief_router
from .db import database
from .imports import router as imports_router
from .reports import router as report_router
from .workspace import router

app = FastAPI(title="Hypothiq", version="0.6.0")
engine = database()
writes: deque[float] = deque()


@app.middleware("http")
async def limits(request: Request, call_next):
    if request.method in ("POST", "DELETE"):
        now = monotonic()
        while writes and writes[0] < now - 60:
            writes.popleft()
        if len(writes) >= 300:
            return JSONResponse({"detail": "Local write limit reached. Retry in a minute."}, 429)
        writes.append(now)
        length = request.headers.get("content-length", "0" if request.method == "DELETE" else "")
        if not length.isdigit() or len(length) > 12:
            return JSONResponse({"detail": "Content length required"}, 411)
        bound = (
            int(os.getenv("MAX_UPLOAD_BYTES", "50000000")) + 65536
            if "/datasets" in request.url.path
            else 65536
        )
        if int(length) > bound:
            return JSONResponse({"detail": "Request size exceeded"}, 413)
    response = await call_next(request)
    response.headers["Cache-Control"] = "no-store"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Request-ID"] = str(uuid4())
    return response


@app.exception_handler(RequestValidationError)
async def invalid(request: Request, exc: RequestValidationError):
    return JSONResponse(
        {
            "detail": "Invalid input. Check required fields and numeric ranges.",
            "code": "invalid_input",
            "field_errors": [{"field": list(e["loc"]), "type": e["type"]} for e in exc.errors()],
        },
        422,
    )


class Health(BaseModel):
    ok: bool


@app.get("/api/v1/health/live")
def live() -> Health:
    return Health(ok=True)


@app.get("/api/v1/health/ready", responses={503: {"model": Health}})
def ready(response: Response) -> Health:
    try:
        with engine.connect() as conn:
            conn.exec_driver_sql("SELECT id FROM worker_probes LIMIT 0")
            conn.exec_driver_sql("SELECT id FROM runs LIMIT 0")
    except SQLAlchemyError:
        response.status_code = 503
        return Health(ok=False)
    return Health(ok=True)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:" + os.getenv("WEB_PORT", "3000"),
        os.getenv("WEB_ORIGIN", "http://127.0.0.1:3000"),
    ],
    allow_methods=["GET", "POST", "DELETE"],
    allow_headers=["Authorization", "Content-Type", "Idempotency-Key"],
)
for routes in (router, imports_router, report_router, brief_router):
    app.include_router(routes)
