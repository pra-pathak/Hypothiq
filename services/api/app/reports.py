import csv
import io
import json
from typing import Literal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Response
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import text

from .imports import enqueue, plan, status
from .workspace import access

router = APIRouter(prefix="/api/v1/workspaces/{wid}")


class Simulation(BaseModel):
    plan_id: UUID
    scenario: Literal[
        "aa",
        "ab",
        "srm",
        "missing",
        "harm",
        "error",
        "short",
        "conflict",
        "immature",
        "small",
        "filtered",
    ]
    seed: int = Field(42, ge=0, le=2**32 - 1)
    n: int = Field(32000, ge=100, le=100000)


@router.post("/simulations", status_code=202)
def simulate(wid: UUID, d: Simulation, c=Depends(access)):
    spec = plan(c, wid, d.plan_id)
    if spec["metric_type"] == "binary" and not 0.001 <= spec["baseline"] <= 0.999:
        raise HTTPException(422, "Simulator baseline outside supported range")
    return enqueue(c, wid, d.plan_id, {"simulation": d.model_dump(mode="json")})


@router.get("/plans/{pid}/runs")
def history(wid: UUID, pid: UUID, c=Depends(access)):
    return [
        dict(r)
        for r in c.execute(
            text(
                """SELECT id,state,created_at FROM jobs WHERE workspace_id=:w AND plan_id=:p ORDER BY created_at DESC"""
            ),
            {"w": wid, "p": pid},
        ).mappings()
    ]


class Review(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    action: Literal["phased", "ship", "iterate", "stop", "investigate", "inconclusive", "defer"]
    rationale: str = Field(min_length=4, max_length=2000)
    override: str = Field("", max_length=1000)


@router.post("/analyses/{jid}/decisions")
def review(wid: UUID, jid: UUID, d: Review, c=Depends(access)):
    run = status(wid, jid, c)
    if not run["result"]:
        raise HTTPException(409, "Analysis unfinished")
    recommendation = run["result"]["recommendation"]
    if (
        d.action in ("ship", "phased")
        and recommendation != "CONSIDER_PHASED_ROLLOUT"
        and len(d.override) < 4
    ):
        raise HTTPException(422, "Provide a separate override explanation")
    return dict(
        c.execute(
            text(
                """INSERT INTO reviews(workspace_id,run_id,decision) VALUES(:w,:j,cast(:d as jsonb)) RETURNING id,created_at"""
            ),
            {
                "w": wid,
                "j": jid,
                "d": json.dumps(
                    dict(**d.model_dump(), recommendation=recommendation, reviewer=str(wid))
                ),
            },
        )
        .mappings()
        .one()
    )


@router.get("/analyses/{jid}/decisions")
def decisions(wid: UUID, jid: UUID, c=Depends(access)):
    return [
        dict(r)
        for r in c.execute(
            text(
                "SELECT id,created_at,decision FROM reviews WHERE workspace_id=:w AND run_id=:j ORDER BY created_at DESC"
            ),
            {"w": wid, "j": jid},
        ).mappings()
    ]


@router.get("/analyses/{jid}/report")
def report(wid: UUID, jid: UUID, format: Literal["md", "csv"] = "md", c=Depends(access)):
    run = status(wid, jid, c)
    if not run["result"]:
        raise HTTPException(409, "No completed run")
    data = {
        "label": "Synthetic demonstration only. No real rollout.",
        "run_id": str(jid),
        "plan": plan(c, wid, run["plan_id"]),
        "diagnostics": run["summary"],
        "analysis": run["result"],
        "reviews": decisions(wid, jid, c),
        "limitations": "Fixed horizon, assigned users. Segments exploratory. Effects B minus A. Inputs supplied by users are unverified.",
    }
    if format == "md":
        body = "# Hypothiq · Synthetic experiment\n\n" + "\n\n".join(
            "## "
            + k
            + "\n\n    "
            + json.dumps(v, indent=2, default=str, ensure_ascii=False).replace("\n", "\n    ")
            for k, v in data.items()
        )
    else:
        buf = io.StringIO()
        writer = csv.writer(buf)
        writer.writerow(["Synthetic experiment field", "Value"])

        def flatten(prefix, v):
            if isinstance(v, dict):
                for k, val in v.items():
                    flatten(prefix + "." + k, val)
            else:
                cell = json.dumps(v, default=str, ensure_ascii=False)
                writer.writerow(
                    [prefix, "'" + cell if cell.lstrip().startswith(("=", "-", "+", "@")) else cell]
                )

        flatten("run", data)
        body = buf.getvalue()
    return Response(
        body,
        media_type="text/csv" if format == "csv" else "text/markdown",
        headers={
            "Content-Disposition": f'attachment; filename="synthetic-{jid}.{format}"',
            "Cache-Control": "no-store",
        },
    )


@router.delete("/workspace")
def purge(wid: UUID, confirm: UUID, c=Depends(access)):
    if wid != confirm:
        raise HTTPException(409, "Workspace confirmation required")
    c.execute(text("DELETE FROM spaces WHERE id=:w"), {"w": wid})
    return {"deleted": True}
