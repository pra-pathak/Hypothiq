import csv
import json
import os
from uuid import UUID

from fastapi import APIRouter, Depends, Form, HTTPException, Request, UploadFile
from sqlalchemy import text

from .ingest import parse
from .workspace import access, digest

router = APIRouter(prefix="/api/v1/workspaces/{wid}")


def plan(c, wid, pid):
    spec = c.execute(
        text("SELECT spec FROM plans WHERE workspace_id=:w AND id=:p"), {"w": wid, "p": pid}
    ).scalar()
    if not spec:
        raise HTTPException(404, "Plan unavailable")
    return spec


def enqueue(c, wid, pid, payload):
    key = digest([str(pid), payload])
    args = {"w": wid, "p": pid, "k": key, "v": json.dumps(payload)}
    c.execute(
        text("""INSERT INTO jobs(workspace_id,plan_id,key,payload) VALUES(:w,:p,:k,cast(:v as jsonb))
                ON CONFLICT DO NOTHING"""),
        args,
    )
    return {
        "id": c.execute(
            text("SELECT id FROM jobs WHERE workspace_id=:w AND key=:k"), args
        ).scalar_one()
    }


@router.post("/datasets/preview")
@router.post("/datasets", status_code=202)
def upload(
    wid: UUID,
    file: UploadFile,
    plan_id: UUID = Form(),
    synthetic_permission: bool = Form(),
    attested: bool = Form(False),
    mapping: str = Form("{}"),
    confirmation: str = Form(""),
    c=Depends(access),
    *,
    request: Request,
):
    if not synthetic_permission:
        raise HTTPException(403, "Only permitted fictional data")
    limit = int(os.getenv("MAX_UPLOAD_BYTES", "50000000"))
    raw = file.file.read(limit + 1)
    if len(raw) > limit:
        raise HTTPException(413, "File size limit exceeded")
    try:
        aliases = json.loads(mapping)
        if not isinstance(aliases, dict) or not all(isinstance(x, str) for x in aliases.values()):
            raise ValueError
        payload = parse(raw, plan(c, wid, plan_id), str(wid), aliases, attested)
    except (ValueError, csv.Error, TypeError, OverflowError) as exc:
        raise HTTPException(422, "Invalid UTF-8 CSV, headers, mapping or row limit") from exc
    payload["summary"]["source"] = "user-supplied synthetic CSV"
    payload["summary"]["gate"] = (
        "EXPLORATORY" if payload["summary"]["gate"] == "READY" else payload["summary"]["gate"]
    )
    token = digest([str(wid), str(plan_id), payload["summary"]])
    if request.url.path.endswith("/preview"):
        return dict(**payload["summary"], confirmation=token)
    if confirmation != token:
        raise HTTPException(409, "Preview changed. Review again.")
    return enqueue(c, wid, plan_id, payload)


@router.get("/jobs/{jid}")
def status(wid: UUID, jid: UUID, c=Depends(access)):
    row = (
        c.execute(
            text("""SELECT j.id,j.plan_id,j.state,j.attempt,r.result,r.snapshot->'summary' AS summary
    FROM jobs j LEFT JOIN runs r ON r.id=j.id AND r.workspace_id=j.workspace_id WHERE j.workspace_id=:w AND j.id=:j"""),
            {"w": wid, "j": jid},
        )
        .mappings()
        .first()
    )
    if not row:
        raise HTTPException(404, "Job unavailable")
    return dict(row)
