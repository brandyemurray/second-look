<!-- DRAFT. Not on the site yet. Before publishing: add the blind-label agreement and the live Claude reader results, then update every number and the "honest" section. -->
---
title: "Second Look: A Missing Word Isn't a Missing Skill"
kind: build
week: 5
domain: Fair hiring & responsible AI
summary: >-
  Hiring triage where nobody gets silently dropped. AI finds the evidence, plain code picks the
  bucket, unclear becomes a question to the applicant, and a named person confirms every "no."
image: "/img/posts/second-look/results.png"
hide_hero: true
tags: [Responsible AI, Hiring, Human in the Loop, Evaluation, Python, Streamlit, Claude]
facts:
  - A plain keyword filter screened out 12 of 26 qualified fictional applicants; Second Look screened out none
  - The cost was 28 questions sent to 20 applicants
  - No application can be closed without a person's name and a reason
repo: "https://github.com/brandyemurray/second-look"
pipeline_caption: "The numbers from my latest project's test on 40 fictional applicants."
pipeline:
  - stage: Fictional applicants
    count: "40"
    note: 26 of them qualified
  - stage: Lost to a keyword filter
    count: "12"
    note: right experience, different words
  - stage: Lost to Second Look
    count: "0"
    note: unclear means ask
  - stage: Closed without a person
    count: "0"
    note: a name and a reason, every time
---

A resume says "automated the overnight movement of billing records into reporting tables." The job asks for data pipelines. That's the same work, and a keyword filter throws it out.

For week 5 of my build series, I built **Second Look**, a hiring triage tool around one rule: if the resume doesn't settle a must-have, ask. Don't guess. The job, the employer and all 40 applicants are fictional.

**Links:** [code on GitHub](https://github.com/brandyemurray/second-look), [design and failure modes](https://github.com/brandyemurray/second-look/blob/main/docs/DESIGN.md).

## Three buckets weren't enough

Most triage sorts people into top, maybe and no. That leaves nowhere to put "I can't tell," so it lands in "no." I added a fourth bucket.

| Bucket | What puts someone there | What happens next |
|---|---|---|
| Top candidates | Every must-have, plus 3 of 5 nice-to-haves | Recruiter reads it |
| Good match | Every must-have | Recruiter reads it |
| **Can't tell yet** | A must-have is unclear | Applicant gets a specific question |
| Didn't meet the minimum | Proof that a must-have isn't met | A person reviews it before it closes |

![The recruiter's view, with a quote behind every result](/img/posts/second-look/recruiter.png)

## AI finds the evidence. Code decides.

The reader has one job: find the lines in a resume that support each requirement. It never sees a name, contact details or a graduation year, and it never picks a bucket.

Code does the rest. It checks that each quote is really in the resume, adds up the years from the job dates, and applies the employer's rules. An invented quote counts for nothing, and the AI can't reject anyone without proof. The same facts always give the same answer.

## What happened

![Qualified people wrongly screened out](/img/posts/second-look/results.png)

Of 26 qualified applicants, a plain keyword filter lost 12. Second Look lost none. It asked 20 people 28 questions to get there, and that's the real trade: a few minutes of an applicant's time instead of a silent no.

## The bug that proved the point

Testing the applicant's form turned up a flaw: the "years of experience" box started at 0. Anyone who missed it would have been marked "not met" without knowing. The tool built to stop silent rejections had one of its own. A blank box now means "ask again," and a test keeps it that way.

## Employers get checked too

Type "recent grad preferred" and the tool warns that it can screen people out by age. A second table shows how many people each must-have stops all by itself, so a team can see what a rule costs before calling it required.

## What's honest about it

- Twelve resumes were written to use different words on purpose, so the keyword filter was bound to miss them. This shows the design works, not that it's accurate on real resumes.
- The keyword filter is a simple comparison, not any vendor's product.
- The simulated applicants always answer, and always tell the truth.
- It hasn't been tested for unequal outcomes across groups, which needs real data.
- The results use the pattern-matching reader. [Add the Claude reader and blind-label results here.]

## Built with

Python, Streamlit, pytest and the Claude API.
