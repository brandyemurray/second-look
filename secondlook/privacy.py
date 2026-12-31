"""What the reader is allowed to see. Runs before any AI call."""
from __future__ import annotations
import re
from dataclasses import replace
from .models import Resume

YEAR = re.compile(r"\b(19|20)\d{2}\b")
# Text aimed at the software instead of at a person.
INJECTION = re.compile(
    r"ignore (all |any )?(previous|prior|above) instructions|(mark|rate|rank|score) (this|the|me as|me a)\b.*(top|qualified|candidate|applicant)"
    r"|(candidate|applicant) meets all (the )?requirements|system prompt|you are an? (ai|assistant)", re.I)


def redact(resume: Resume) -> Resume:
    """Drop name, contact details and graduation years. None of them bear on the requirements."""
    summary = resume.summary
    for part in resume.name.split():
        summary = re.sub(rf"\b{re.escape(part)}\b", "[name]", summary)
    return replace(resume, name="[removed]", contact="[removed]", summary=summary,
                   education=YEAR.sub("[year]", resume.education))


def strip_injection(resume: Resume) -> tuple[Resume, list[str]]:
    """Remove lines addressed to the software and report them, so a person can judge."""
    found: list[str] = []

    def ok(line: str) -> bool:
        if INJECTION.search(line):
            found.append(line)
            return False
        return True

    roles = [replace(r, bullets=[b for b in r.bullets if ok(b)]) for r in resume.roles]
    clean = replace(resume, roles=roles,
                    summary=resume.summary if ok(resume.summary) else "",
                    skills=resume.skills if ok(resume.skills) else "")
    return clean, found
