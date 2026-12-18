"""Exact-intent, read-only answers. Any other input abstains."""

from uuid import UUID

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from .imports import status
from .workspace import access

router = APIRouter(prefix="/api/v1/workspaces/{wid}")


class Query(BaseModel):
    run_id: UUID
    question: str = Field(min_length=1, max_length=400)


def answer(run, question):
    result = run["result"] or {}
    summary = run["summary"] or {}
    facts = {
        "what is the recommendation?": (
            "recommendation",
            result.get("recommendation"),
            "This is a synthetic decision for human review. No rollout is executed.",
        ),
        "what is the effect?": (
            "primary",
            result.get("primary"),
            "B minus A per assigned user. Compare the interval with the practical threshold.",
        ),
        "are guardrails safe?": (
            "guardrail",
            result.get("guardrail"),
            "Check the signed bound against the negative margin. Uncertainty does not establish safety.",
        ),
        "what checks failed?": (
            "checks",
            [c for c in summary.get("checks", []) if c["status"] != "PASS"] if summary else None,
            "Investigate failed or unknown validity and wait for incomplete observation.",
        ),
    }
    name, value, explanation = facts.get(question.strip().lower(), ("", None, ""))
    if value is None:
        return {"status": "insufficient_evidence", "claims": []}
    return {
        "status": "answered",
        "claims": [
            {"evidence_id": str(run["id"]) + "/" + name, "value": value, "explanation": explanation}
        ],
    }


@router.post("/copilot/query")
def query(wid: UUID, q: Query, c=Depends(access)):
    return answer(status(wid, q.run_id, c), q.question)
