"""Turns a reader's claims into checked facts. No quote, no credit. No quote, no rejection either."""
from __future__ import annotations
import re
from datetime import date
from .models import Answer, Check, Finding, Resume, MET, NOT_MET, UNCLEAR

AS_OF = date(2026, 12, 31)      # fixed so results repeat


# Product names mean nothing to a reviewer who hasn't used them, so say what they are.
GLOSSARY = {
    "M2": {"snowflake": "Snowflake is a cloud data warehouse.", "bigquery": "BigQuery is Google's cloud data warehouse.",
           "redshift": "Redshift is Amazon's cloud data warehouse.", "databricks": "Databricks is a cloud data platform that includes a data warehouse.",
           "synapse": "Synapse is Microsoft's cloud data warehouse."},
}


def explain(req_id: str, quotes: list[str]) -> str:
    text = " ".join(quotes).lower()
    return " ".join(note for word, note in GLOSSARY.get(req_id, {}).items() if word in text)


def _norm(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip(" -•").lower()


def _in(quote: str, lines: list[str]) -> bool:
    q = _norm(quote)
    return len(q) >= 3 and any(q in _norm(line) for line in lines)


def _month(s: str, as_of: date) -> int:
    if s == "present":
        return as_of.year * 12 + as_of.month
    y, m = s.split("-")
    return int(y) * 12 + int(m)


def years_in(roles, as_of: date = AS_OF) -> float:
    """Total time across jobs. Overlaps count once, and gaps are ignored, never penalized."""
    total, last_end = 0, 0
    for a, b in sorted((_month(r.start, as_of), _month(r.end, as_of)) for r in roles):
        a = max(a, last_end)
        if b > a:
            total, last_end = total + b - a, b
    return total / 12


def verify(resume: Resume, job: dict, findings: list[Finding], as_of: date = AS_OF) -> list[Check]:
    by_id = {f.req_id: f for f in findings}
    checks = []
    for req in job["requirements"]:
        rid = req["id"]
        if req["kind"] == "form":
            v = getattr(resume, req["field"])
            status = UNCLEAR if v is None else MET if v else NOT_MET
            quotes = [] if v is None else [f"Application form: {'Yes' if v else 'No'}"]
            checks.append(Check(rid, status, quotes, "From the application form.", "application form"))
            continue
        f = by_id.get(rid) or Finding(rid, UNCLEAR)
        allowed = resume.work_lines()
        if req.get("proof") == "any":
            allowed = allowed + [resume.skills, resume.summary]
        elif f.status == NOT_MET:
            allowed = allowed + [resume.summary]
        good = [q for q in f.quotes if _in(q, allowed)]
        if req["kind"] == "years":
            checks.append(_years_check(resume, req, good, as_of))
        elif f.status == UNCLEAR:
            checks.append(Check(rid, UNCLEAR, [], "The resume doesn't say."))
        elif not good:
            checks.append(Check(rid, UNCLEAR, [], "The reader's quote isn't in the resume, so it doesn't count."))
        else:
            checks.append(Check(rid, f.status, good, f"Shown in the resume. {explain(rid, good)}".strip() if f.status == MET else "The resume says otherwise."))
    return checks


def _years_check(resume: Resume, req: dict, quotes: list[str], as_of: date) -> Check:
    need = req["minimum_years"]
    roles = [r for r in resume.roles if any(_in(q, [r.title, *r.bullets]) for q in quotes)]
    shown, career = years_in(roles, as_of), years_in(resume.roles, as_of)
    if shown >= need:
        return Check(req["id"], MET, quotes, f"{shown:.1f} years across {len(roles)} job(s).")
    if resume.roles and career < need:
        span = [f"{r.title}, {r.employer}: {r.start} to {r.end}" for r in resume.roles]
        return Check(req["id"], NOT_MET, span, f"Every job listed adds up to {career:.1f} years, and {need} are required.")
    return Check(req["id"], UNCLEAR, quotes, f"{shown:.1f} years are clear, but other jobs might count too.")


def apply_answer(check: Check, req: dict, answer: Answer) -> Check:
    """An applicant's own words settle an open question. A bare 'yes' isn't enough to count."""
    quote = answer.details.strip()
    src = "applicant's answer"
    if not answer.says_yes:
        return Check(check.req_id, NOT_MET, [quote or "Answered: No"], "The applicant said no.", src)
    if len(quote) < 15:
        return Check(check.req_id, UNCLEAR, check.quotes, "Answered yes, but we need a specific example.", src)
    if req["kind"] == "years":
        if answer.years is None:
            return Check(check.req_id, UNCLEAR, check.quotes, "We still need the number of years.", src)
        ok = answer.years >= req["minimum_years"]
        return Check(check.req_id, MET if ok else NOT_MET, [quote], f"The applicant reports {answer.years:g} years.", src)
    return Check(check.req_id, MET, [quote], "The applicant gave an example. Confirm it in the interview.", src)
