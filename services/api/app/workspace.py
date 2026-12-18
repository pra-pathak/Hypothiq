import hashlib
import json
import os
from typing import Literal
from uuid import UUID, uuid4

import jwt
from fastapi import APIRouter, Depends, Header, HTTPException, Request
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import text
from stat_engine.power import calculate

from .db import database

router = APIRouter(prefix="/api/v1")
db = database()


def digest(value):
    return hashlib.sha256(
        json.dumps(value, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def identity(request: Request, authorization: str = Header("")):
    token = authorization.removeprefix("Bearer ")
    if not authorization.startswith("Bearer "):
        raise HTTPException(401, "Sign in required")
    if (
        os.getenv("APP_ENV") == "local"
        and request.client
        and request.client.host in ("127.0.0.1", "::1", "testclient")
    ):
        try:
            if len(bytes.fromhex(token)) == 32:
                return "local-" + digest(token)
        except ValueError:
            pass
    elif (
        os.getenv("AUTH_ISSUER")
        and os.getenv("AUTH_AUDIENCE")
        and os.getenv("JWKS_URL", "").startswith("https://")
    ):
        try:
            key = jwt.PyJWKClient(os.environ["JWKS_URL"]).get_signing_key_from_jwt(token)
            claims = jwt.decode(
                token,
                key.key,
                algorithms=["RS256"],
                issuer=os.environ["AUTH_ISSUER"],
                audience=os.environ["AUTH_AUDIENCE"],
                options={"require": ["sub", "exp", "iss", "aud"]},
            )
            return digest([claims["iss"], claims["sub"]])
        except jwt.PyJWTError:
            pass
    raise HTTPException(401, "Invalid credentials")


def scoped(subject=Depends(identity)):
    with db.begin() as c:
        c.execute(text("SET LOCAL ROLE hypothiq_app"))
        c.execute(text("SELECT set_config('app.subject',:s,true)"), {"s": subject})
        yield c


def access(wid: UUID, c=Depends(scoped)):
    if not c.execute(text("SELECT id FROM spaces WHERE id=:w"), {"w": wid}).first():
        raise HTTPException(404, "Workspace unavailable")
    return c


@router.post("/workspaces")
def space(c=Depends(scoped)):
    c.execute(
        text(
            "INSERT INTO spaces(subject) VALUES(current_setting('app.subject')) ON CONFLICT DO NOTHING"
        )
    )
    return {"id": c.execute(text("SELECT id FROM spaces")).scalar_one()}


class Design(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False, str_strip_whitespace=True)
    metric_type: Literal["binary", "continuous"] = "binary"
    baseline: float = 0.10
    mde_absolute: float = Field(0.01, gt=0, le=1e9)
    direction: Literal["higher", "lower"] = "higher"
    alpha: float = Field(0.05, ge=0.0001, lt=0.5)
    power: float = Field(0.8, gt=0.5, lt=0.99999)
    allocation_b: float = Field(0.5, ge=0.01, le=0.99)
    daily_eligible_randomized_units: int | None = Field(None, gt=0)
    outcome_window_days: int = Field(7, ge=1, le=365)
    minimum_enrollment_days: int = Field(14, ge=1)
    sd: float | None = Field(None, gt=0)


class Plan(Design):
    title: str = Field(min_length=1, max_length=120)
    hypothesis: str = Field(min_length=3, max_length=800)
    eligibility: str = Field(min_length=3, max_length=400)
    assignment_source: str = Field(min_length=3, max_length=300)
    practical: float = Field(0.01, ge=0)
    error_margin: float = Field(0.01, gt=0, lt=1)
    retrospective: bool = False
    experiment: UUID | None = None
    previous: int = Field(0, ge=0)
    approved: Literal[True]


@router.post("/power/calculate")
def power(d: Design):
    try:
        return calculate(**d.model_dump(include=set(Design.model_fields)))
    except (ValueError, ArithmeticError, RuntimeError) as exc:
        raise HTTPException(422, "Check probabilities, effect, SD and allocation") from exc


@router.post("/workspaces/{wid}/plans")
def lock(wid: UUID, p: Plan, c=Depends(access)):
    result = power(p)
    exp = p.experiment or uuid4()
    c.execute(text("SELECT pg_advisory_xact_lock(hashtext(:e))"), {"e": str(exp)})
    current = c.execute(
        text("SELECT coalesce(max(version),0) FROM plans WHERE workspace_id=:w AND experiment=:e"),
        {"w": wid, "e": exp},
    ).scalar_one()
    if current != p.previous or (p.experiment and not current):
        raise HTTPException(409, "Stale experiment version")
    spec = p.model_dump(mode="json")
    spec.update(
        experiment=str(exp),
        retrospective=bool(current or p.retrospective),
        target=result,
        unit="user",
        horizon="fixed",
        contrast="B-A",
        primary="converted" if p.metric_type == "binary" else "outcome_value",
        guardrail="guardrail_error",
        missing="block",
        exclusions="none after assignment",
        outlier_policy="no trimming",
        denominator="all assigned eligible users",
        guardrail_direction="lower",
        family_alpha=p.alpha,
        allocation_a=1 - p.allocation_b,
        srm_threshold=0.001,
        pre_covariate="pre_value",
        segments=["device_at_assignment"],
    )
    return dict(
        c.execute(
            text(
                """INSERT INTO plans(workspace_id,experiment,version,spec,digest) VALUES(:w,:e,:v,cast(:s as jsonb),:d) RETURNING *"""
            ),
            {"w": wid, "e": exp, "v": current + 1, "s": json.dumps(spec), "d": digest(spec)},
        )
        .mappings()
        .one()
    )


@router.get("/workspaces/{wid}/experiments")
def library(wid: UUID, c=Depends(access)):
    return [
        dict(r)
        for r in c.execute(
            text("SELECT * FROM plans WHERE workspace_id=:w ORDER BY created_at DESC"), {"w": wid}
        ).mappings()
    ]
