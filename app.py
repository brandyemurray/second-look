import os
import streamlit as st
from evaluate import run
from secondlook import rules
from secondlook.engine import applicant_message, close_application, triage
from secondlook.models import *
from secondlook.readers import ClaudeReader, OfflineReader

st.set_page_config(page_title="Second Look", layout="wide")
JOB = load_job()
REQ = {r["id"]: r for r in JOB["requirements"]}
PEOPLE = {p.id: p for p in load_resumes()}
WORD = {MET: ":green[**Met**]", NOT_MET: ":red[**Not met**]", UNCLEAR: ":orange[**Unclear**]"}
S = st.session_state
S.setdefault("answers", {})      # applicant id -> {requirement id: Answer}
S.setdefault("closed", {})
S.setdefault("disputes", {})


@st.cache_data(show_spinner="Reading resumes...")
def findings(applicant_id: str, reader_name: str):
    from secondlook.privacy import redact, strip_injection
    clean, _ = strip_injection(redact(PEOPLE[applicant_id]))
    return (ClaudeReader() if reader_name == "Claude" else OfflineReader()).read(clean, JOB)


class Stored:
    def __init__(self, applicant_id): self.a = applicant_id
    def read(self, resume, job): return findings(self.a, S.get("reader", "Offline"))


def result(aid): return triage(PEOPLE[aid], JOB, Stored(aid), S.answers.get(aid))


def show_checks(res, level):
    for c in res.checks:
        if REQ[c.req_id]["level"] != level:
            continue
        with st.container(border=True):
            a, b = st.columns([3, 1])
            a.markdown(f"**{REQ[c.req_id]['label']}**")
            b.markdown(WORD[c.status])
            for q in c.quotes[:3]:
                st.markdown(f"> {q}")
            st.caption(f"{c.reason} Source: {c.source}.")


with st.sidebar:
    st.title("Second Look")
    view = st.radio("View as", ["Recruiter", "Applicant"], key="view")
    st.divider()
    has_key = bool(os.environ.get("ANTHROPIC_API_KEY"))
    st.radio("Who reads the resumes", ["Offline", "Claude"] if has_key else ["Offline"], key="reader",
             help="The reader only finds quotes. Code decides the bucket either way.")
    if not has_key:
        st.caption("Set ANTHROPIC_API_KEY to turn on the Claude reader.")
    st.caption("Everyone here is fictional.")

if view == "Recruiter":
    st.header(JOB["title"])
    st.caption(f"{JOB['employer']}. {JOB['summary']}")
    results = {i: result(i) for i in PEOPLE}
    t1, t2, t3 = st.tabs(["Applicants", "The rules", "How well it works"])

    with t1:
        for col, b in zip(st.columns(4), [TOP, GOOD, ASK, BELOW]):
            col.metric(BUCKET_NAMES[b], sum(r.bucket == b for r in results.values()), border=True)
        left, right = st.columns([1, 2], gap="large")
        with left:
            b = st.selectbox("Bucket", [TOP, GOOD, ASK, BELOW], format_func=BUCKET_NAMES.get, key="bucket")
            ids = [i for i, r in results.items() if r.bucket == b]
            aid = st.radio("Applicant", ids, key=f"pick_{b}",
                           format_func=lambda i: f"{i}  {PEOPLE[i].roles[0].title}" + (" (closed)" if i in S.closed else "")) if ids else None
        with right:
            if not aid:
                st.info("Nobody is in this bucket.")
            else:
                r = results[aid]
                st.subheader(f"{aid}: {BUCKET_NAMES[r.bucket]}")
                for f in r.flags:
                    st.warning(f)
                if aid in S.disputes:
                    st.info(f"The applicant says we got this wrong: \"{S.disputes[aid]}\"")
                if r.bucket == ASK:
                    st.write("Waiting on the applicant for:")
                    for q in r.questions:
                        st.markdown(f"- {q['question']}")
                if r.bucket == BELOW:
                    if aid in S.closed:
                        d = S.closed[aid]
                        st.success(f"Closed by {d['reviewer']}: {d['reason']}")
                    else:
                        with st.form(f"close_{aid}"):
                            st.write("Nobody is turned down until a person checks the evidence below.")
                            who, why = st.text_input("Your name"), st.text_input("Reason the applicant will see")
                            if st.form_submit_button("Confirm and close"):
                                try:
                                    S.closed[aid] = close_application(r, who, why)
                                    st.rerun()
                                except ValueError as e:
                                    st.error(str(e))
                st.markdown("##### Must-haves")
                show_checks(r, "must")
                st.markdown(f"##### Nice-to-haves (top candidates have {JOB['top_threshold']} or more)")
                show_checks(r, "nice")

    with t2:
        st.subheader("What each must-have costs you")
        st.dataframe(rules.impact(JOB, list(results.values())), hide_index=True, width="stretch")
        st.caption("The last column shows people who'd qualify if you dropped that one rule. Look there before calling something a must-have.")
        st.subheader("Check a rule before you use it")
        text = st.text_input("Requirement", "Strong communicator, recent grad preferred")
        for w in rules.review_rule(text):
            st.warning(w)
        if text and not rules.review_rule(text):
            st.success("Nothing in this wording raised a warning. Make sure a resume could actually prove it.")

    with t3:
        s = run(OfflineReader())[2]
        k, l = s["keyword_filter"], s["second_look"]
        st.subheader(f"Of {s['qualified']} qualified people, how many were wrongly screened out?")
        a, b2 = st.columns(2)
        a.metric("Plain keyword filter", k["qualified_screened_out"], border=True)
        b2.metric("Second Look", l["qualified_screened_out_first_pass"], border=True)
        st.write(f"The cost is questions. Second Look asked {l['applicants_asked']} of {s['applicants']} applicants for more, {l['questions_sent']} questions in all.")
        st.caption("Pattern reader, 40 fictional resumes written for this project, and applicants who always answer honestly. "
                   "This shows the design working. It doesn't prove accuracy on real resumes.")

else:
    mode = st.radio("What would you like to do?", ["See my application", "Check my fit before I apply"], horizontal=True)
    if mode == "See my application":
        ids = list(PEOPLE)
        aid = st.selectbox("Sign in as (demo)", ids, format_func=lambda i: f"{PEOPLE[i].name} ({i})", key="me")
        r = result(aid)
        st.header(JOB["title"])
        if aid in S.closed:
            st.error(f"This application was closed by {S.closed[aid]['reviewer']}. Reason: {S.closed[aid]['reason']}")
        else:
            st.info(applicant_message(r, JOB))
        if r.questions:
            with st.form(f"q_{aid}"):
                got = {}
                for q in r.questions:
                    rid = q["req_id"]
                    st.markdown(f"**{q['question']}**")
                    yes = st.radio("Answer", ["Yes", "No"], index=None, key=f"y{aid}{rid}", horizontal=True, label_visibility="collapsed")
                    yrs = st.number_input("Years", 0.0, 50.0, None, 0.5, key=f"n{aid}{rid}", placeholder="For example, 4") if REQ[rid]["kind"] == "years" else None
                    det = st.text_area("One specific example", key=f"d{aid}{rid}", height=80)
                    if yes:     # a skipped question stays open
                        got[rid] = Answer(yes == "Yes", det, yrs)
                if st.form_submit_button("Send answers"):
                    S.answers.setdefault(aid, {}).update(got)
                    st.rerun()
        st.subheader("What we checked, and what we found")
        show_checks(r, "must")
        with st.form(f"dispute_{aid}"):
            note = st.text_area("Did we get something wrong?", value=S.disputes.get(aid, ""))
            if st.form_submit_button("Tell the recruiter") and note.strip():
                S.disputes[aid] = note.strip()
                st.success("Sent. A person will read this.")
    else:
        st.header("Check your fit first")
        st.write("Two minutes here can save you an hour. Nothing on this page goes to the employer.")
        c1, c2, c3 = st.columns(3)
        yrs = c1.number_input("Years in this line of work", 0.0, 50.0, 4.0, 0.5)
        auth = c2.radio("Authorized to work in the US?", ["Yes", "No"], horizontal=True)
        title = c3.text_input("Most recent job title", "Data Engineer")
        lines = st.text_area("Paste the bullets from your resume, one per line", "Built the ETL jobs that load billing records.\nWrote the SQL behind monthly reporting.", height=140)
        if st.button("Check my fit", type="primary"):
            start = 2026 * 12 + 11 - int(yrs * 12)
            me = Resume("me", "", "", "", [Role(title, "", f"{start // 12}-{start % 12 + 1:02d}", "present", [x.strip(" -") for x in lines.splitlines() if x.strip()])],
                        "", "", auth == "Yes")
            r = triage(me, JOB, OfflineReader())
            st.info({TOP: "You meet every must-have and most of the nice-to-haves.", GOOD: "You meet every must-have. Worth applying.",
                     ASK: "Your resume leaves a must-have unproven. If you've done it, say so plainly before you apply.",
                     BELOW: "You don't meet a must-have for this job as written."}[r.bucket])
            show_checks(r, "must")
