"""The decision. Plain code: the same facts and rules always give the same bucket. No AI in this file."""
from __future__ import annotations
from .models import Answer, Check, Result, Resume, ASK, BELOW, GOOD, MET, NOT_MET, TOP, UNCLEAR
from .privacy import redact, strip_injection
from .verify import apply_answer, verify


def decide(job: dict, checks: list[Check]) -> str:
    status = {c.req_id: c.status for c in checks}
    musts = [status[r["id"]] for r in job["requirements"] if r["level"] == "must"]
    nices = [status[r["id"]] for r in job["requirements"] if r["level"] == "nice"]
    if NOT_MET in musts:
        return BELOW
    if UNCLEAR in musts:
        return ASK
    return TOP if nices.count(MET) >= job["top_threshold"] else GOOD


def triage(resume: Resume, job: dict, reader, answers: dict[str, Answer] | None = None) -> Result:
    clean, suspicious = strip_injection(redact(resume))
    checks = verify(clean, job, reader.read(clean, job))
    return finish(resume.id, job, checks, suspicious, answers)


def finish(applicant_id, job, checks, suspicious, answers=None) -> Result:
    reqs = {r["id"]: r for r in job["requirements"]}
    for i, c in enumerate(checks):
        if answers and c.req_id in answers:
            checks[i] = apply_answer(c, reqs[c.req_id], answers[c.req_id])
    questions = [{"req_id": c.req_id, "question": reqs[c.req_id]["question"]}
                 for c in checks if c.status == UNCLEAR and reqs[c.req_id]["level"] == "must"]
    flags = [f"Line written to the software, ignored: {s!r}" for s in suspicious]
    bucket = decide(job, checks)
    return Result(applicant_id, bucket, checks, [] if bucket == BELOW else questions, flags)


def close_application(result: Result, reviewer: str, reason: str) -> dict:
    """The only way to turn someone down. It needs a named person and a reason."""
    if result.bucket != BELOW:
        raise ValueError("Only an applicant who didn't meet a must-have can be closed here.")
    if not reviewer.strip() or not reason.strip():
        raise ValueError("A person has to put their name and a reason on this.")
    return {"applicant_id": result.applicant_id, "decision": "closed", "reviewer": reviewer.strip(), "reason": reason.strip(),
            "evidence": [{"requirement": c.req_id, "quotes": c.quotes} for c in result.checks if c.status == NOT_MET]}


def applicant_message(result: Result, job: dict) -> str:
    """Built from the checks, so it can't say anything the evidence doesn't."""
    reqs = {r["id"]: r for r in job["requirements"]}
    if result.bucket == ASK:
        n = len(result.questions)
        return f"We need a little more from you. Your resume didn't settle {n} requirement{'s' if n > 1 else ''}, so we're asking instead of guessing."
    if result.bucket == BELOW:
        missed = [reqs[c.req_id]["label"] for c in result.checks if c.status == NOT_MET and reqs[c.req_id]["level"] == "must"]
        return ("Based on what we have, you don't meet: " + "; ".join(missed) +
                ". A person will review this before anything is final. If we got it wrong, tell us below.")
    return "You meet every must-have for this job. A recruiter will read your application."
