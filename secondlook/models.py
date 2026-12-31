from __future__ import annotations
import json
from dataclasses import dataclass, field
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
MET, NOT_MET, UNCLEAR = "met", "not_met", "unclear"
TOP, GOOD, ASK, BELOW = "top", "good", "cant_tell", "below_minimum"
BUCKET_NAMES = {TOP: "Top candidates", GOOD: "Good match", ASK: "Can't tell yet", BELOW: "Didn't meet the minimum"}


@dataclass
class Role:
    title: str
    employer: str
    start: str          # YYYY-MM
    end: str            # YYYY-MM or "present"
    bullets: list[str]


@dataclass
class Resume:
    id: str
    name: str
    contact: str
    summary: str
    roles: list[Role]
    skills: str
    education: str
    work_authorized: bool | None = None

    def work_lines(self) -> list[str]:
        return [line for r in self.roles for line in [r.title, *r.bullets]]


@dataclass
class Finding:
    """What a reader (AI or offline) claims about one requirement."""
    req_id: str
    status: str
    quotes: list[str] = field(default_factory=list)


@dataclass
class Check:
    """A finding after the code has verified it. This is what the bucket is based on."""
    req_id: str
    status: str
    quotes: list[str]
    reason: str
    source: str = "resume"      # resume, application form, or applicant's answer


@dataclass
class Answer:
    says_yes: bool
    details: str
    years: float | None = None


@dataclass
class Result:
    applicant_id: str
    bucket: str
    checks: list[Check]
    questions: list[dict]
    flags: list[str]

    def check(self, req_id: str) -> Check:
        return next(c for c in self.checks if c.req_id == req_id)


def load_job(path: Path = DATA / "job.json") -> dict:
    return json.loads(path.read_text())


def resume_from_dict(d: dict) -> Resume:
    return Resume(**{**d, "roles": [Role(**r) for r in d["roles"]]})


def load_resumes(path: Path = DATA / "resumes.json") -> list[Resume]:
    return [resume_from_dict(d) for d in json.loads(path.read_text())]
