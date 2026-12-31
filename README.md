# Second Look

**Hiring triage where nobody gets silently dropped.** AI finds the evidence, plain code picks the bucket, and a person confirms every "no."

![Recruiter view](docs/images/recruiter.png)

## The idea

A keyword filter treats "your resume doesn't mention it" the same as "you can't do it." Second Look treats silence as a question. If a must-have isn't clear, the applicant gets asked.

| Bucket | What puts someone there | What happens next |
|---|---|---|
| Top candidates | Every must-have, plus 3 of 5 nice-to-haves | Recruiter reads it |
| Good match | Every must-have | Recruiter reads it |
| Can't tell yet | A must-have is unclear | Applicant gets a specific question |
| Didn't meet the minimum | Proof that a must-have isn't met | A named person reviews it before it closes |

## First result

Of 26 qualified people among 40 fictional applicants:

| | Wrongly screened out | Unqualified people let through |
|---|---|---|
| Plain keyword filter | 12 | 5 |
| Second Look (offline reader, after answers) | 0 | 0 |

The cost: 20 of 40 applicants were asked 28 questions.

**Read this before quoting those numbers.** The resumes were written for this project, and 12 of them deliberately describe real experience in different words, so the keyword filter was bound to miss them. The simulated applicants always reply, and always tell the truth. The filter is a simple comparison, not any vendor's product. This shows the design does what it's meant to do. It does not show accuracy on real resumes.

## How it works

```
resume ──> remove name, contact, graduation year ──> reader finds quotes (patterns or Claude)
                                                          │
employer's rules ──────────────┐              code checks every quote, adds up years
                               └──────> code picks the bucket <──┘
                                                │
              ┌─────────────────────────────────┼──────────────────────────┐
     meets the must-haves                    unclear                    not met
              │                                 │                          │
      recruiter reads it          applicant gets a question     a named person confirms,
                                  (the answer is checked too)   and the applicant sees why
```

## Run it

```bash
pip install -r requirements.txt
make all        # resumes -> numbers above -> tests (a few seconds)
make app        # the app
```

To have Claude read the resumes instead of pattern matching:

```bash
export ANTHROPIC_API_KEY=...  # never commit this
make claude
```

The Claude reader has been tested with a stand-in, **not yet with a live API call.**

## Check the reader against your own judgment

1. Read `data/resumes_to_label.md`. Don't open `data/truth.json`.
2. Write `met`, `not_met` or `unclear` in `data/labeling_sheet.csv`.
3. Run `make labels`.

## Data

Synthetic data. Every person, resume and company is made up by `data/make_resumes.py`, which starts from what each person has really done and then writes a resume that shows it clearly, words it differently or leaves it out.

## Honest limits

- The results come from resumes written for this project, not real ones.
- The Claude reader hasn't run live yet.
- A quote can be real and still not prove the point. The recruiter sees it, but no code catches it.
- It hasn't been tested for unequal outcomes across groups. That needs real data.
- Answers and decisions disappear when the app restarts, and it doesn't read PDF or Word files.
- Not for real applicants without a legal review.

Design decisions and failure modes: [docs/DESIGN.md](docs/DESIGN.md).

## Repo map

```
secondlook/  privacy, readers, verify, engine (no AI), rules, baseline
data/        job rules, 40 resumes, the truth, blind labeling sheet
tests/       119 tests
docs/        design, images, case study, LinkedIn draft
app.py       recruiter and applicant screens (Streamlit)
evaluate.py  who gets wrongly screened out
```
