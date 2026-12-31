DRAFT. Suggested: Mon Jan 4 or Tue Jan 5, morning. Attach docs/images/comparison.png.

---

The smarter AI made the mistake the simpler one didn't.

For week 5 of my build series, I built Second Look: hiring triage where nobody gets silently dropped. If a resume doesn't settle a must-have, the tool asks the applicant instead of guessing.

I tested it on 40 fictional applicants, 26 of them qualified:

~ A plain keyword filter screened out 12 qualified people. They had the experience. They used different words.
~ Second Look screened out none.
~ With simple pattern matching, it had to ask 20 people a question. With Claude reading, only 6.
~ But Claude also gave three data analysts credit for pipeline work they'd never done. The simple version wasn't sure about them, so it asked.

Claude didn't make anything up. A real quote can still be the wrong proof.

So AI only finds the evidence. Plain code picks the bucket. A person puts their name on every "no." And when the system isn't sure about someone, "I don't know" is an allowed answer.

To be fair to the keyword filter, those 12 resumes were written to use different words. This tests a design, not real-world accuracy.

Write-up: https://brandyemurray.github.io/2026/12/31/second-look.html
Code: https://github.com/brandyemurray/second-look

#ResponsibleAI #Hiring #HumanInTheLoop #AI #Python
