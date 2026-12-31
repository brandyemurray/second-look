"""Who gets wrongly screened out?   python evaluate.py [--reader claude] [--labels data/labeling_sheet.csv]"""
import argparse, csv, json
from collections import Counter
from pathlib import Path
from secondlook.baseline import keyword_filter
from secondlook.engine import triage
from secondlook.models import Answer, ASK, BELOW, BUCKET_NAMES, DATA, GOOD, TOP, load_job, load_resumes
from secondlook.readers import ClaudeReader, OfflineReader


class Cached:
    """Reads each resume once, so the before/after comparison uses identical evidence."""
    def __init__(self, reader): self.reader, self.name, self.memo = reader, reader.name, {}
    def read(self, resume, job):
        if resume.id not in self.memo:
            self.memo[resume.id] = self.reader.read(resume, job)
        return self.memo[resume.id]


def run(reader):
    reader = Cached(reader)
    job, resumes = load_job(), load_resumes()
    truth = {t["id"]: t for t in json.loads((DATA / "truth.json").read_text())}
    good = {i for i, t in truth.items() if t["qualified"]}
    first = {r.id: triage(r, job, reader) for r in resumes}
    final = {r.id: triage(r, job, reader, {k: Answer(**v) for k, v in truth[r.id]["answers"].items()
                                          if k in {q["req_id"] for q in first[r.id].questions}}) for r in resumes}
    b1, b2 = ({i: x.bucket for i, x in d.items()} for d in (first, final))
    kw_out = {r.id for r in resumes if not keyword_filter(r)}
    asked = [len(x.questions) for x in first.values() if x.bucket == ASK]
    return first, final, {
        "reader": reader.name, "applicants": len(resumes), "qualified": len(good),
        "keyword_filter": {"qualified_screened_out": len(good & kw_out), "unqualified_let_through": len(set(truth) - good - kw_out)},
        "second_look": {
            "qualified_screened_out_first_pass": sum(b1[i] == BELOW for i in good),
            "qualified_waiting_on_a_question": sum(b1[i] == ASK for i in good),
            "qualified_screened_out_after_answers": sum(b2[i] == BELOW for i in good),
            "unqualified_let_through_after_answers": sum(b2[i] in (TOP, GOOD) for i in set(truth) - good),
            "applicants_asked": len(asked), "questions_sent": sum(asked)},
        "buckets_first_pass": {BUCKET_NAMES[b]: Counter(b1.values())[b] for b in BUCKET_NAMES},
        "buckets_after_answers": {BUCKET_NAMES[b]: Counter(b2.values())[b] for b in BUCKET_NAMES}}


def against_labels(first, path):
    """Compares the reader with a person's blind labels."""
    cols = {"M1_3yr_pipelines": "M1", "M2_cloud_warehouse": "M2", "M3_sql": "M3"}
    same = total = 0
    misses = []
    for row in csv.DictReader(open(path)):
        for col, rid in cols.items():
            label = row[col].strip().lower()
            if label:
                got = first[row["id"]].check(rid).status
                total += 1
                same += got == label
                if got != label:
                    misses.append(f"{row['id']} {rid}: you said {label}, reader said {got}")
    print(f"\nAgreement with your labels: {same} of {total}" if total else "\nNo labels filled in yet.")
    print("\n".join(misses))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--reader", choices=["offline", "claude"], default="offline")
    p.add_argument("--labels")
    a = p.parse_args()
    first, _, summary = run(ClaudeReader() if a.reader == "claude" else OfflineReader())
    Path("out").mkdir(exist_ok=True)
    (Path("out") / f"results_{a.reader}.json").write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary, indent=2))
    print("\nEach person: pipelines / warehouse / SQL, then the bucket")
    for i, r in first.items():
        print(i, " / ".join(r.check(m).status for m in ("M1", "M2", "M3")), "->", r.bucket)
    if a.labels:
        against_labels(first, a.labels)
