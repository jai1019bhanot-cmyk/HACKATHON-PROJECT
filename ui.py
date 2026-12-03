"""HTML/CSS layer for TalentOS AI (rendered through Streamlit markdown)."""
from __future__ import annotations

import html
from typing import Any

import agents

e = html.escape

STATUS = {
    "AUTO_APPROVED": ("Auto-approved", "#34d399"),
    "HUMAN_REVIEW": ("Needs partner", "#fbbf24"),
    "AUTO_REJECTED": ("Auto-declined", "#f87171"),
    "PARTNER_APPROVED": ("Partner approved", "#2dd4bf"),
    "PARTNER_REJECTED": ("Partner declined", "#fb7185"),
}

CSS_BLOCK = """<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500&display=swap');
html, body, .stApp, [class*="css"] { font-family: 'Plus Jakarta Sans', system-ui, sans-serif; }
.stApp { background: radial-gradient(1100px 560px at 8% -8%, rgba(99,102,241,.30), transparent 60%),
  radial-gradient(900px 520px at 100% 0%, rgba(20,184,166,.16), transparent 55%), #070912; color: #e8eaf6; }
#MainMenu, footer { visibility: hidden; }
header[data-testid="stHeader"] { background: transparent; }
.block-container { padding-top: 3.6rem; max-width: 1240px; }
section[data-testid="stSidebar"] { background: rgba(10,13,28,.85); border-right: 1px solid rgba(255,255,255,.07); }
.hero { display:flex; align-items:center; gap:16px; margin: 4px 0 18px; }
.mark { width:48px; height:48px; border-radius:14px; display:grid; place-items:center; font-size:24px;
  background: linear-gradient(135deg,#6366f1,#14b8a6); box-shadow: 0 8px 28px rgba(99,102,241,.45); }
.hero h1 { margin:0; font-size:2rem; font-weight:800; letter-spacing:-.02em;
  background: linear-gradient(90deg,#fff,#a5b4fc 60%,#5eead4); -webkit-background-clip:text; background-clip:text; color:transparent; }
.hero p { margin:2px 0 0; color:#9aa3c7; font-size:.95rem; }
.pill { margin-left:auto; padding:6px 12px; border-radius:999px; font-size:.78rem; font-weight:600; color:#c7d2fe;
  background: rgba(99,102,241,.14); border:1px solid rgba(129,140,248,.35); white-space:nowrap; }
.glass, .card, .kpi { background: rgba(255,255,255,.045); border:1px solid rgba(255,255,255,.09);
  border-radius:16px; backdrop-filter: blur(14px); -webkit-backdrop-filter: blur(14px); box-shadow: 0 10px 36px rgba(0,0,0,.35); }
.kpi { padding:14px 16px; }
.kpi .l { color:#9aa3c7; font-size:.8rem; font-weight:600; }
.kpi .v { font-size:1.9rem; font-weight:800; letter-spacing:-.02em; margin-top:2px; }
.kpi .s { color:#6f789c; font-size:.74rem; margin-top:2px; }
.flow { display:flex; align-items:stretch; gap:8px; margin:14px 0 6px; flex-wrap:wrap; }
.step { flex:1; min-width:150px; padding:10px 12px; border-radius:12px; background:rgba(255,255,255,.035); border:1px solid rgba(255,255,255,.08); }
.step b { display:block; font-size:.88rem; } .step span { color:#8b94b8; font-size:.76rem; }
.step.gate { border-color: rgba(251,191,36,.5); background: rgba(251,191,36,.07); }
.card { padding:16px 18px; margin-bottom:14px; }
.card-top { display:flex; align-items:center; gap:12px; }
.avatar { width:42px; height:42px; border-radius:12px; display:grid; place-items:center; font-weight:800;
  background: linear-gradient(135deg, rgba(99,102,241,.55), rgba(20,184,166,.45)); }
.who { flex:1; min-width:0; } .name { font-weight:700; font-size:1.02rem; } .src { color:#7d86aa; font-size:.76rem; }
.ring { width:54px; height:54px; border-radius:50%; display:grid; place-items:center; position:relative; }
.ring::before { content:""; position:absolute; inset:5px; border-radius:50%; background:#0e1124; }
.ring span { position:relative; font-weight:800; font-size:.95rem; }
.badge { display:inline-block; margin:10px 0 4px; padding:3px 10px; border-radius:999px; font-size:.76rem; font-weight:700; }
.sum { color:#c3c9e6; font-size:.9rem; margin:6px 0 10px; line-height:1.5; }
.why { font-size:.84rem; color:#fcd34d; background:rgba(251,191,36,.08); border:1px solid rgba(251,191,36,.25);
  padding:8px 10px; border-radius:10px; margin-bottom:10px; }
.cols { display:grid; grid-template-columns:1fr 1fr; gap:14px; }
.cols h5 { margin:0 0 4px; font-size:.8rem; color:#9aa3c7; font-weight:700; }
.cols ul { margin:0; padding-left:16px; color:#d5daf0; font-size:.84rem; line-height:1.45; }
.chips { margin-top:10px; display:flex; gap:6px; flex-wrap:wrap; }
.chip { font-size:.74rem; padding:3px 9px; border-radius:8px; background:rgba(255,255,255,.07); color:#c7cdea; }
.chip.flag { background:rgba(251,191,36,.12); color:#fcd34d; } .chip.good { background:rgba(52,211,153,.12); color:#6ee7b7; }
.msg { white-space:pre-wrap; line-height:1.55; font-size:.92rem; color:#e3e7fb; background:rgba(99,102,241,.09);
  border:1px solid rgba(129,140,248,.25); border-radius:12px; padding:12px 14px; margin:8px 0; }
.slots { display:flex; gap:8px; flex-wrap:wrap; margin-top:6px; }
.term { font-family:'JetBrains Mono', monospace; font-size:.78rem; line-height:1.7; background:#05070f;
  border:1px solid rgba(255,255,255,.08); border-radius:14px; padding:12px 14px; max-height:380px; overflow-y:auto; }
.term .t { color:#556; margin-right:8px; } .term .ag { margin-right:8px; font-weight:500; }
.lv-ok .ag { color:#34d399; } .lv-info .ag { color:#818cf8; } .lv-warn .ag { color:#f87171; } .lv-human .ag { color:#fbbf24; }
.empty { text-align:center; padding:42px 20px; color:#9aa3c7; }
.empty b { display:block; color:#e8eaf6; font-size:1.1rem; margin-bottom:4px; }
.stTabs [data-baseweb="tab-list"] { gap:6px; }
.stTabs [data-baseweb="tab"] { border-radius:10px; padding:8px 14px; background:rgba(255,255,255,.04); }
.stTabs [aria-selected="true"] { background:rgba(99,102,241,.22) !important; }
.stButton > button, .stDownloadButton > button { border-radius:12px; font-weight:700; border:1px solid rgba(255,255,255,.14); }
.stButton > button[kind="primary"] { background:linear-gradient(135deg,#6366f1,#14b8a6); border:none; color:#fff; }
.stTextArea textarea { background:rgba(255,255,255,.04); border-radius:12px; font-size:.9rem; }

.hero2 { margin: 4px 0 26px; max-width: 880px; }
.hero2 .tag { display:inline-flex; align-items:center; gap:8px; padding:6px 13px; border-radius:999px; font-size:.8rem;
  font-weight:600; color:#c7d2fe; background:rgba(99,102,241,.14); border:1px solid rgba(129,140,248,.35); }
.hero2 .tag i { width:7px; height:7px; border-radius:50%; background:#34d399; box-shadow:0 0 10px #34d399; }
.hero2 h1 { margin:16px 0 12px; font-size:clamp(2.2rem,4.8vw,3.7rem); line-height:1.04; letter-spacing:-.035em;
  font-weight:800; color:#fff; }
.hero2 p { margin:0; color:#9aa3c7; font-size:1.06rem; line-height:1.55; max-width:640px; }
.kpi .v { font-size:2.1rem; }
.flow { counter-reset: st; }
.step { counter-increment: st; }
.step b::before { content: counter(st); display:inline-grid; place-items:center; width:20px; height:20px; margin-right:8px;
  border-radius:50%; font-size:.72rem; background:rgba(99,102,241,.3); color:#e0e7ff; }
.step.gate b::before { background:rgba(251,191,36,.3); color:#fde68a; }
.stTabs [data-baseweb="tab-list"] { gap:4px; padding:4px; width:fit-content; background:rgba(255,255,255,.04);
  border:1px solid rgba(255,255,255,.08); border-radius:14px; }
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"] { display:none; }
.stTabs [data-baseweb="tab"] { background:transparent; padding:8px 16px; font-weight:600; }
.stTabs [aria-selected="true"] { background:linear-gradient(135deg,#6366f1,#14b8a6) !important; color:#fff !important; }
.stButton > button[kind="primary"] { padding:.6rem 1.5rem; font-size:1rem; box-shadow:0 8px 26px rgba(99,102,241,.45); }
@media (max-width: 760px) { .cols { grid-template-columns:1fr; } .pill { display:none; } }
</style>"""


def hero_html() -> str:
    return ('<div class="hero2"><span class="tag"><i></i>Homingo Hackathon 01, Agents track, Statement A2</span>'
            '<h1>Hire the right people without running an agency.</h1>'
            '<p>TalentOS AI screens every candidate, writes the outreach and books the calls. '
            'A human partner only decides the edge cases.</p></div>')


def kpi_html(label: str, value: str, sub: str) -> str:
    return (f'<div class="kpi"><div class="l">{e(label)}</div><div class="v">{e(value)}</div>'
            f'<div class="s">{e(sub)}</div></div>')


def flow_html() -> str:
    steps = [("Intake Agent", "Reads the brief"), ("Screening Agent", "Scores every profile"),
             ("Judgment Router", "Auto-act or escalate"), ("Outreach + Scheduler", "Messages and invites"),
             ("Partner gate", "Human approves edge cases")]
    out = "".join(f'<div class="step{" gate" if i == 4 else ""}"><b>{e(a)}</b><span>{e(b)}</span></div>'
                  for i, (a, b) in enumerate(steps))
    return f'<div class="flow">{out}</div>'


def brand_html() -> str:
    return '<div class="hero" style="margin:0 0 10px"><div class="mark">\U0001F9ED</div><div><h1 style="font-size:1.35rem">TalentOS AI</h1></div></div>'


def engine_html(live: bool, model: str) -> str:
    txt = f"Live LLM on Groq ({model})" if live else "Offline rules engine. Add a Groq key for the live LLM."
    cls = "good" if live else "flag"
    return f'<div class="chips"><span class="chip {cls}">{e(txt)}</span></div>'


def rules_html(auto: int, review: int) -> str:
    return ('<div class="glass" style="margin-top:14px;padding:12px 14px;font-size:.84rem;line-height:1.6">'
            f'<b>Routing rules</b><br>Score {auto}+ and no flags: auto-approved<br>'
            f'Score {review}-{auto - 1}, or a judgment flag: partner review<br>Below {review}: auto-declined<br>'
            'Judgment flags: no degree, career gap, job hopping</div>')


def _score_color(s: int) -> str:
    return "#34d399" if s >= agents.AUTO_THRESHOLD else "#fbbf24" if s >= agents.REVIEW_THRESHOLD else "#f87171"


def card_html(rec: dict[str, Any], show_reason: bool = False) -> str:
    label, color = STATUS.get(rec["status"], (rec["status"], "#94a3b8"))
    sc = int(rec["score"])
    initials = "".join(w[0] for w in rec["name"].split()[:2]).upper() or "?"
    li = lambda items: "".join(f"<li>{e(x)}</li>" for x in items) or "<li>None noted</li>"  # noqa: E731
    flags = "".join(f'<span class="chip flag">{e(agents.FLAG_TEXT.get(f, f))}</span>'
                    for f in rec["flags"] if f != "STRONG_OPEN_SOURCE")
    if "STRONG_OPEN_SOURCE" in rec["flags"]:
        flags += f'<span class="chip good">{e(agents.FLAG_TEXT["STRONG_OPEN_SOURCE"])}</span>'
    why = f'<div class="why">{e(rec["reason"])}</div>' if show_reason else ""
    by = f' \u00b7 by {e(rec["decided_by"])} at {e(rec["decided_at"])}' if rec.get("decided_by") else ""
    return (
        f'<div class="card"><div class="card-top"><div class="avatar">{e(initials)}</div>'
        f'<div class="who"><div class="name">{e(rec["name"])}</div>'
        f'<div class="src">{e(rec["source"])} \u00b7 scored by {e(rec["engine"])}</div></div>'
        f'<div class="ring" style="background:conic-gradient({_score_color(sc)} {sc}%, rgba(255,255,255,.1) 0)">'
        f'<span>{sc}</span></div></div>'
        f'<div class="badge" style="color:{color};background:{color}22;border:1px solid {color}66">{e(label)}{by}</div>'
        f'<p class="sum">{e(rec["summary"])}</p>{why}'
        f'<div class="cols"><div><h5>Strengths</h5><ul>{li(rec["strengths"])}</ul></div>'
        f'<div><h5>Risks</h5><ul>{li(rec["risks"])}</ul></div></div>'
        f'<div class="chips">{flags}</div></div>'
    )


def message_html(rec: dict[str, Any]) -> str:
    slots = "".join(f'<span class="chip good">{e(s)}</span>' for s in rec["invite"]["slots"])
    return (f'<div class="card"><div class="name">{e(rec["name"])}'
            f' <span class="src">\u00b7 {e(rec["status"].replace("_", " ").title())}</span></div>'
            f'<div class="msg">{e(rec["outreach"])}</div>'
            f'<div class="src">{e(rec["invite"]["title"])}</div><div class="slots">{slots}</div></div>')


def brief_html(req: dict[str, Any]) -> str:
    must = "".join(f'<span class="chip good">{e(s)}</span>' for s in req["must_have"])
    nice = "".join(f'<span class="chip">{e(s)}</span>' for s in req["nice_to_have"])
    return (f'<div class="glass" style="padding:14px 18px;margin-bottom:14px"><b>{e(req["title"])}</b>'
            f' <span class="src">for {e(req["client"])} \u00b7 {req["min_years"]}+ years</span>'
            f'<div class="chips">{must}{nice}</div></div>')


def terminal_html(entries: list[dict[str, str]]) -> str:
    rows = "".join(f'<div class="lv-{e(x["level"])}"><span class="t">{e(x["ts"])}</span>'
                   f'<span class="ag">[{e(x["agent"])}]</span>{e(x["msg"])}</div>' for x in entries)
    return f'<div class="term">{rows or "No activity yet."}</div>'


def empty_html(title: str, sub: str) -> str:
    return f'<div class="glass empty"><b>{e(title)}</b>{e(sub)}</div>'
