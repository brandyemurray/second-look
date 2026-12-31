# Design

```mermaid
flowchart LR
  R[Resume] --> P[Remove identity and lines aimed at the software]
  P --> A[Reader finds quotes]
  A --> V[Code checks quotes and adds up years]
  J[Employer's rules] --> E
  V --> E[Code picks the bucket]
  E -->|meets must-haves| H[Recruiter]
  E -->|unclear| Q[Ask the applicant]
  Q --> V
  E -->|not met| C[Person confirms, applicant sees why]
```

## Decisions

**1. Code decides. AI only finds evidence.**
The same facts always give the same bucket, and every result can be explained. The trade-off is that employers must write rules a computer can check.

**2. Silence is a question, not a "no."**
A must-have is "not met" only with proof: the form says no, the applicant says no, the resume says no, or every job added together is too short. The trade-off is more questions.

**3. No quote, no credit, and no quote, no rejection.**
A reader that invents a quote can't help or hurt anyone. The claim becomes "unclear."

**4. Software can't turn anyone down.**
`close_application` needs a person's name and a reason. It refuses to close anyone who is only unclear.

**5. Career gaps don't count.**
Years are the time spent in relevant jobs. Gaps are never measured, shown or scored.

## What could go wrong

| Problem | What happens now | Still open |
|---|---|---|
| AI misses real experience | Applicant gets a question | Too many questions wear people out |
| AI invents a quote | Quote check rejects it | None known |
| AI picks a real quote that doesn't prove the point | Quote is shown to the recruiter. **This happened:** Claude credited 3 analysts with pipeline work | **No automatic check.** Next to try: when Claude says yes and the pattern reader isn't sure, ask |
| Resume tells the AI to rank it first | Known phrasings are removed and flagged | New phrasings can get through. The quote check still applies |
| Applicant doesn't answer | Stays in "Can't tell yet" | Needs a deadline and a person to look |
| Applicant exaggerates | Marked as their own claim, to confirm in the interview | Can't be detected here |
| Reviewer clicks through every "no" | Name and reason are recorded | Needs a random second review |
| Rule is unfair to a group | Rule warnings catch some wording | **Needs outcome testing across groups on real data** |
| Employer or school name hints at identity | Not removed | Decide whether to hide them |

## Not built yet

- Saved data. Answers and decisions disappear when the app restarts.
- Real logins. "Sign in as" is a demo.
- Reading PDF or Word resumes.
- Legal review. Hiring software is regulated in several states. Don't use this on real applicants without a lawyer.
