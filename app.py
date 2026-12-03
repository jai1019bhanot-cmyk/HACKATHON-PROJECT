"""TalentOS AI - autonomous recruiting agency. Streamlit entrypoint."""
from __future__ import annotations

import io
import json
import os
import re
import time
from datetime import datetime
from typing import Any

import streamlit as st
from pypdf import PdfReader

import agents
import sample_data
import ui

st.set_page_config(page_title="TalentOS AI", page_icon="\U0001F9ED", layout="wide",
                   initial_sidebar_state="expanded")
st.markdown(ui.CSS_BLOCK, unsafe_allow_html=True)

for _k, _v in {"jd_text": sample_data.JD_TEXT, "results": [], "req": None, "log": []}.items():
    st.session_state.setdefault(_k, _v)


def get_api_key() -> str:
    key = str(st.session_state.get("api_key_input", "")).strip()
    if key:
        return key
    try:
        key = str(st.secrets.get("GROQ_API_KEY", "")).strip()
    except Exception:
        key = ""
    return key or os.getenv("GROQ_API_KEY", "").strip()


def make_logger(placeholder: Any = None):
    def log(agent: str, msg: str, level: str = "info") -> None:
        st.session_state.log.append(
            {"ts": datetime.now().strftime("%H:%M:%S"), "agent": agent, "msg": msg, "level": level})
        if placeholder is not None:
            placeholder.markdown(ui.terminal_html(st.session_state.log[-16:]), unsafe_allow_html=True)
    return log


def read_upload(f: Any, i: int) -> dict[str, Any] | None:
    try:
        raw = f.getvalue()
        if f.name.lower().endswith(".pdf"):
            text = "\n".join((p.extract_text() or "") for p in PdfReader(io.BytesIO(raw)).pages)
        else:
            text = raw.decode("utf-8", errors="ignore")
    except Exception:
        return None
    text = text.strip()
    if len(text) < 40:
        return None
    first = next((ln.strip() for ln in text.splitlines() if ln.strip()), f.name)
    return {"id": f"u{i}", "name": re.sub(r"\s+", " ", first)[:60], "text": text[:7000], "source": "Uploaded PDF"}


def collect_candidates() -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    if st.session_state.get("use_demo", True):
        out += [dict(c, source="Synthetic") for c in sample_data.CANDIDATES]
    for i, f in enumerate(st.session_state.get("uploads") or []):
        c = read_upload(f, i)
        if c:
            out.append(c)
        else:
            st.warning(f"Could not read {f.name}. Export your LinkedIn profile as a text-based PDF and retry.")
    return out[:15]


def run_pipeline(cands: list[dict[str, Any]]) -> None:
    st.session_state.log, st.session_state.results = [], []
    llm = agents.LLM(get_api_key())
    bar = st.progress(0.0, text="Starting agents")
    term = st.empty()
    log = make_logger(term)
    log("Orchestrator", f"Engagement opened with {len(cands)} candidates", "info")
    req = agents.parse_jd(st.session_state.jd_text, llm, log)
    results = []
    for i, c in enumerate(cands):
        results.append(agents.process_candidate(c, req, llm, log))
        bar.progress((i + 1) / len(cands), text=f"Screened {i + 1} of {len(cands)}")
    waiting = sum(r["status"] == "HUMAN_REVIEW" for r in results)
    log("Orchestrator", f"Run complete. {len(results) - waiting} handled autonomously, "
        f"{waiting} waiting for a partner", "ok")
    st.session_state.req, st.session_state.results = req, results
    time.sleep(0.5)
    st.rerun()


def partner_decide(rid: str, decision: str) -> None:
    rec = next((r for r in st.session_state.results if r["id"] == rid), None)
    if rec is None or rec["status"] != "HUMAN_REVIEW":
        return
    llm, log, req = agents.LLM(get_api_key()), make_logger(), st.session_state.req
    log("Partner", f"{rec['name']}: {decision.upper()} by human partner", "human")
    if decision == "approve":
        agents.execute_approval(rec, req, llm, log, "PARTNER_APPROVED", "Partner")
    else:
        agents.execute_rejection(rec, req, log, "PARTNER_REJECTED", "Partner")


def reset_all() -> None:
    st.session_state.results, st.session_state.log, st.session_state.req = [], [], None


# ---------------------------------------------------------------- sidebar
with st.sidebar:
    st.markdown(ui.brand_html(), unsafe_allow_html=True)
    st.text_input("Groq API key (optional)", type="password", key="api_key_input",
                  help="Free key from console.groq.com. Leave empty to use the offline rules engine.")
    st.markdown(ui.engine_html(bool(get_api_key()), agents.MODEL), unsafe_allow_html=True)
    st.markdown(ui.rules_html(agents.AUTO_THRESHOLD, agents.REVIEW_THRESHOLD), unsafe_allow_html=True)
    st.caption("All demo candidates are synthetic. LinkedIn profiles are read from exported PDFs, never scraped.")

# ------------------------------------------------------------------ header
st.markdown(ui.hero_html(), unsafe_allow_html=True)
rs: list[dict[str, Any]] = st.session_state.results
n = len(rs)
pending = sum(r["status"] == "HUMAN_REVIEW" for r in rs)
human = pending + sum(r["status"].startswith("PARTNER") for r in rs)
kpis = [
    ("Candidates processed", str(n), "per engagement"),
    ("Autonomy rate", f"{round(100 * (n - human) / n)}%" if n else "-", "decided without a human"),
    ("Awaiting partner", str(pending), "judgment calls"),
    ("Outreach ready", str(sum(bool(r.get("outreach")) for r in rs)), "messages with invites"),
    ("Est. hours saved", f"{max(0.0, (n * 25 - human * 4) / 60):.1f}", "25 min vs 4 min per decision"),
]
for col, k in zip(st.columns(5), kpis):
    col.markdown(ui.kpi_html(*k), unsafe_allow_html=True)
st.markdown(ui.flow_html(), unsafe_allow_html=True)

t1, t2, t3, t4, t5 = st.tabs(["Client intake", "Agent pipeline", f"Partner queue ({pending})", "Outbox", "Audit log"])

with t1:
    left, right = st.columns([1.35, 1])
    with left:
        st.text_area("Client job description", key="jd_text", height=360)
    with right:
        st.checkbox("Include 8 synthetic demo candidates", value=True, key="use_demo")
        st.file_uploader("Add exported LinkedIn profile PDFs (or .txt)", type=["pdf", "txt"],
                         accept_multiple_files=True, key="uploads")
        st.caption("Up to 15 candidates per run to stay inside free-tier rate limits.")
    c1, c2, _ = st.columns([1.2, 0.6, 3])
    run = c1.button("Run the agency", type="primary", key="run_btn")
    c2.button("Reset", key="reset_btn", on_click=reset_all)
    if run:
        cands = collect_candidates()
        if len(st.session_state.jd_text.strip()) < 40:
            st.warning("Paste a job description of at least a few lines.")
        elif not cands:
            st.warning("Add at least one candidate or enable the demo candidates.")
        else:
            run_pipeline(cands)

with t2:
    if not rs:
        st.markdown(ui.empty_html("No engagement yet", "Run the agency from Client intake to see scored candidates."),
                    unsafe_allow_html=True)
    else:
        st.markdown(ui.brief_html(st.session_state.req), unsafe_allow_html=True)
        cols = st.columns(2)
        for i, rec in enumerate(sorted(rs, key=lambda r: -r["score"])):
            cols[i % 2].markdown(ui.card_html(rec), unsafe_allow_html=True)

with t3:
    queue = [r for r in rs if r["status"] == "HUMAN_REVIEW"]
    decided = [r for r in rs if r["status"].startswith("PARTNER")]
    if not rs:
        st.markdown(ui.empty_html("Queue is empty", "Edge cases appear here after a run."), unsafe_allow_html=True)
    elif not queue:
        st.markdown(ui.empty_html("Queue clear", "Every judgment call has a partner decision."), unsafe_allow_html=True)
    for rec in queue:
        st.markdown(ui.card_html(rec, show_reason=True), unsafe_allow_html=True)
        b1, b2, _ = st.columns([1.3, 1.3, 3])
        b1.button("Approve and send", key=f"ap_{rec['id']}", type="primary",
                  on_click=partner_decide, args=(rec["id"], "approve"))
        b2.button("Reject and decline", key=f"rj_{rec['id']}",
                  on_click=partner_decide, args=(rec["id"], "reject"))
    if decided:
        st.markdown("**Partner decisions**")
        dcols = st.columns(2)
        for i, rec in enumerate(decided):
            dcols[i % 2].markdown(ui.card_html(rec), unsafe_allow_html=True)

with t4:
    sent = [r for r in rs if r.get("outreach")]
    declined = [r for r in rs if r.get("decline")]
    if not sent and not declined:
        st.markdown(ui.empty_html("Nothing to send yet", "Approved candidates get a LinkedIn message and calendar invite."),
                    unsafe_allow_html=True)
    for rec in sent:
        st.markdown(ui.message_html(rec), unsafe_allow_html=True)
        slug = re.sub(r"[^a-z0-9]+", "-", rec["name"].lower()).strip("-") or "candidate"
        st.download_button("Download calendar invite (.ics)", data=rec["invite"]["ics"], file_name=f"{slug}.ics",
                           mime="text/calendar", key=f"ics_{rec['id']}")
    if declined:
        with st.expander(f"Decline notes ({len(declined)})"):
            for rec in declined:
                st.markdown(f"**{rec['name']}**")
                st.write(rec["decline"])

with t5:
    st.markdown(ui.terminal_html(st.session_state.log), unsafe_allow_html=True)
    if st.session_state.log:
        st.download_button("Download audit log (JSON)", data=json.dumps(st.session_state.log, indent=2),
                           file_name="talentos_audit_log.json", mime="application/json")
