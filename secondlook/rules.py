"""Helps the employer write rules a computer can check fairly."""
from __future__ import annotations
import re
from .models import MET, UNCLEAR, NOT_MET, Result

WARN = [
    (r"strong|excellent|great|good (communicat|people)|team player|self.?starter|passion|rock ?star|ninja|detail.?oriented",
     "Nobody can check this from a resume. Name the work instead, or save it for the interview."),
    (r"culture fit|cultural fit", "This often means \"like us.\" Name the behavior you need."),
    (r"digital native|recent grad|young|energetic|high energy", "This can screen people out by age."),
    (r"no gaps?|continuous(ly)? employ|currently employed", "This hurts caregivers, people who were ill and people who were laid off."),
    (r"native (english )?speaker", "This can discriminate by national origin. Name the language level the work needs."),
    (r"degree|bachelor|master'?s", "Would you turn away someone who has done this exact job for ten years without one?"),
    (r"\b(1[0-9]|[89])\+? years", "High year counts remove a lot of capable people. What should they be able to do?"),
]


def review_rule(text: str) -> list[str]:
    return [msg for pat, msg in WARN if re.search(pat, text, re.I)]


def impact(job: dict, results: list[Result]) -> list[dict]:
    """How many applicants each must-have stops, and how many it stops all by itself."""
    musts = [r for r in job["requirements"] if r["level"] == "must"]
    rows = []
    for r in musts:
        others = [m["id"] for m in musts if m is not r]
        rows.append({
            "Must-have": r["label"],
            "Met": sum(x.check(r["id"]).status == MET for x in results),
            "Unclear": sum(x.check(r["id"]).status == UNCLEAR for x in results),
            "Not met": sum(x.check(r["id"]).status == NOT_MET for x in results),
            "Not met, and it's the only thing missing": sum(
                x.check(r["id"]).status == NOT_MET and all(x.check(o).status == MET for o in others) for x in results),
        })
    return rows
