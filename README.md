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

## Results

40 fictional applicants, 26 of them qualified:

| | Qualified people screened out | Unqualified people let through | Applicants asked |
|---|---|---|---|
| Plain keyword filter | 12 of 26 | 5 of 14 | 0 |
| Second Look, pattern reader | 0 of 26 | 0 of 14 | 20 of 40 |
| Second Look, Claude reader | 0 of 26 | **3 of 14** | 6 of 40 |

![Comparison](docs/images/comparison.png)

**Claude understood more, and overreached.** It cut the questions from 20 people to 6. It also credited three data analysts with 3+ years of pipeline work that they don't have. The pattern reader wasn't sure about them, so it asked, and their answers settled it.

**Blind check.** Brandy labeled 15 resumes (45 answers) before seeing the tool's answer for any of them. The pattern reader agreed with her on 33, and Claude on 39. Claude's one flat contradiction was one of those three analysts, and she was right. The other five were warehouse product names that the labeling instructions hadn't defined.

**Read this before quoting the numbers.** The resumes were written for this project, and 12 of them deliberately describe real experience in different words, so the keyword filter was bound to miss them. The simulated applicants always reply honestly. The filter is a simple comparison, not any vendor's product. The Claude numbers are from [one run](docs/results-claude-2026-12-31.txt).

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
make all        # resumes -> pattern reader numbers -> tests (a few seconds)
make app        # the app
```

To have Claude read the resumes instead of pattern matching:

```bash
export ANTHROPIC_API_KEY=...  # never commit this
make claude
```


## Check the reader against your own judgment

1. Read `data/resumes_to_label.md`. Don't open `data/truth.json`.
2. Write `met`, `not_met` or `unclear` in `data/labeling_sheet.csv`.
3. Run `make labels`.

## Data

Synthetic data. Every person, resume and company is made up by `data/make_resumes.py`, which starts from what each person has really done and then writes a resume that shows it clearly, words it differently or leaves it out.

## Honest limits

- The results come from resumes written for this project, not real ones.
- A quote can be real and still not prove the point. That's how the three analysts got through. The recruiter sees the quote, but no code catches it.
- The Claude reader has been run once, with one model.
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
