"""TalentOS AI - multi-agent recruiting logic (Python 3.11)."""
from __future__ import annotations

import json
import os
import re
import time
from datetime import datetime, timedelta
from typing import Any, Callable

MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
AUTO_THRESHOLD = 80
REVIEW_THRESHOLD = 55
JUDGMENT_FLAGS = ("NO_DEGREE", "CAREER_GAP", "JOB_HOPPING")
LLM_FLAGS = ("STRONG_OPEN_SOURCE", "LOCATION_MISMATCH")
FLAG_TEXT = {
    "NO_DEGREE": "No formal degree listed",
    "CAREER_GAP": "Career gap of 9+ months",
    "JOB_HOPPING": "3+ stints under 14 months",
    "STRONG_OPEN_SOURCE": "Strong open-source proof",
    "LOCATION_MISMATCH": "Location or timezone mismatch",
}
LogFn = Callable[[str, str, str], None]

SKILLS: dict[str, list[str]] = {
    "python": ["python"], "fastapi": ["fastapi"], "django": ["django"], "flask": ["flask"],
    "postgresql": ["postgresql", "postgres"], "mysql": ["mysql"], "sql": ["sql"],
    "redis": ["redis"], "kafka": ["kafka"], "aws": ["aws", "amazon web services"],
    "gcp": ["gcp", "google cloud"], "azure": ["azure"], "docker": ["docker"],
    "kubernetes": ["kubernetes", "k8s"], "terraform": ["terraform"], "pytest": ["pytest"],
    "microservices": ["microservices", "microservice"],
    "rest": ["rest api", "rest apis", "restful"], "graphql": ["graphql"],
    "celery": ["celery"], "react": ["react"], "typescript": ["typescript"],
    "javascript": ["javascript"], "node": ["node.js", "nodejs", "node"],
    "java": ["java"], "spring": ["spring", "spring boot"],
    "machine learning": ["machine learning"], "pytorch": ["pytorch"],
}
MONTHS = ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"]
_MON = "(?:" + "|".join(MONTHS) + ")"
_RANGE = re.compile(
    rf"({_MON})[a-z]*\.?\s+(\d{{4}})\s*[-\u2013\u2014]\s*(present|current|{_MON}[a-z]*\.?\s+\d{{4}})",
    re.I,
)
DEGREE_RE = re.compile(
    r"\b(b\.tech|btech|b\.sc|bsc|bachelor|m\.tech|mtech|m\.sc|msc|master|mba|ph\.?d|diploma)\b", re.I
)
OSS_RE = re.compile(r"maintainer|\d+(?:\.\d+)?k\+?\s*(?:github\s*)?stars", re.I)


# ----------------------------------------------------------------- LLM wrapper
class LLM:
    """Thin Groq wrapper. `live` is False when no key is set; callers then fall back."""

    def __init__(self, api_key: str | None) -> None:
        self.client: Any = None
        if api_key:
            try:
                from groq import Groq

                self.client = Groq(api_key=api_key)
            except Exception:
                self.client = None

    @property
    def live(self) -> bool:
        return self.client is not None

    def json(self, system: str, user: str) -> Any:
        if not self.client:
            return None
        for attempt in range(2):
            try:
                r = self.client.chat.completions.create(
                    model=MODEL,
                    temperature=0.2,
                    response_format={"type": "json_object"},
                    messages=[
                        {"role": "system", "content": system},
                        {"role": "user", "content": user},
                    ],
                )
                return json.loads(r.choices[0].message.content or "{}")
            except Exception:
                if attempt == 0:
                    time.sleep(2.0)
        return None


# ------------------------------------------------------------------ helpers
def has(text: str, skill: str) -> bool:
    t = text.lower()
    for alias in SKILLS.get(skill, [skill]):
        if re.search(r"(?<![a-z0-9])" + re.escape(alias) + r"(?![a-z0-9])", t):
            return True
    return False


def skills_in(text: str) -> list[str]:
    return [s for s in SKILLS if has(text, s)]


def _idx(mon: str, year: str) -> int:
    return int(year) * 12 + MONTHS.index(mon[:3].lower()) + 1


def career_facts(text: str) -> dict[str, Any]:
    """Deterministic 'tool' the Screening Agent calls: years, gaps, short stints."""
    now = datetime.now()
    now_idx = now.year * 12 + now.month
    ranges: list[tuple[int, int]] = []
    for m in _RANGE.finditer(text):
        s = _idx(m.group(1), m.group(2))
        end = m.group(3).lower()
        if end in ("present", "current"):
            e = now_idx
        else:
            mm = re.match(rf"({_MON})[a-z]*\.?\s+(\d{{4}})", end)
            e = _idx(mm.group(1), mm.group(2)) if mm else s
        if e >= s:
            ranges.append((s, e))
    if not ranges:
        found = [int(x) for x in re.findall(r"(\d+)\+?\s*years", text, re.I)]
        return {"years": float(max(found)) if found else 0.0, "max_gap_months": 0, "short_stints": 0}
    ranges.sort()
    merged: list[list[int]] = []
    max_gap = 0
    for s, e in ranges:
        if merged and s <= merged[-1][1] + 1:
            merged[-1][1] = max(merged[-1][1], e)
        else:
            if merged:
                max_gap = max(max_gap, s - merged[-1][1] - 1)
            merged.append([s, e])
    months = sum(e - s + 1 for s, e in merged)
    short = sum(1 for s, e in ranges if (e - s + 1) < 14)
    return {"years": round(months / 12, 1), "max_gap_months": max_gap, "short_stints": short}


def det_flags(text: str, facts: dict[str, Any]) -> list[str]:
    flags: list[str] = []
    if not DEGREE_RE.search(text):
        flags.append("NO_DEGREE")
    if facts["max_gap_months"] >= 9:
        flags.append("CAREER_GAP")
    if facts["short_stints"] >= 3:
        flags.append("JOB_HOPPING")
    if OSS_RE.search(text):
        flags.append("STRONG_OPEN_SOURCE")
    return flags


# ------------------------------------------------------------- Intake Agent
def _heuristic_jd(jd: str) -> dict[str, Any]:
    lines = [ln.strip() for ln in jd.splitlines() if ln.strip()]
    head = lines[0] if lines else "Open role"
    parts = re.split(r"\s[-\u2013\u2014]\s", head, maxsplit=1)
    title = parts[0].strip() or "Open role"
    client = parts[1].strip() if len(parts) > 1 else "our client"
    m = re.search(r"nice[\s-]*to[\s-]*have", jd, re.I)
    must_text, nice_text = (jd[: m.start()], jd[m.end():]) if m else (jd, "")
    must = skills_in(must_text) or skills_in(jd)[:6]
    nice = [s for s in skills_in(nice_text) if s not in must]
    y = re.search(r"(\d+)\+?\s*years", jd, re.I)
    return {
        "title": title, "client": client, "min_years": int(y.group(1)) if y else 3,
        "must_have": must, "nice_to_have": nice, "engine": "rules",
    }


def parse_jd(jd: str, llm: LLM, log: LogFn) -> dict[str, Any]:
    req = _heuristic_jd(jd)
    if llm.live:
        res = llm.json(
            "You are the Intake Agent of an AI recruiting firm. Extract hiring requirements. "
            "Return JSON only with keys: title (string), client (string, or 'our client'), "
            "min_years (integer), must_have (3-8 concrete skills or tools, 1-2 words, lowercase), "
            "nice_to_have (up to 6, same style).",
            jd[:6000],
        )
        if isinstance(res, dict):
            must = [str(x).lower().strip() for x in (res.get("must_have") or []) if str(x).strip()][:8]
            if must:
                nice = [str(x).lower().strip() for x in (res.get("nice_to_have") or []) if str(x).strip()][:6]
                try:
                    years = int(res.get("min_years") or req["min_years"])
                except (TypeError, ValueError):
                    years = req["min_years"]
                req.update(
                    title=str(res.get("title") or req["title"])[:90],
                    client=str(res.get("client") or req["client"])[:60],
                    min_years=years, must_have=must, nice_to_have=nice, engine="llm",
                )
                log("Intake Agent", f"Brief parsed by LLM: {req['title']} @ {req['client']}, "
                    f"{len(must)} must-haves, {years}+ yrs", "ok")
                return req
        log("Intake Agent", "LLM unavailable, switching to rule-based parser", "warn")
    log("Intake Agent", f"Brief parsed: {req['title']} @ {req['client']}, "
        f"{len(req['must_have'])} must-haves, {req['min_years']}+ yrs", "ok")
    return req


# ---------------------------------------------------------- Screening Agent
SCREEN_SYSTEM = (
    "You are the Screening Agent of an AI recruiting firm. Score the candidate against the "
    "requirements using only evidence in the profile. Return JSON only: "
    '{"score": integer 0-100, "summary": one sentence, "strengths": [max 3 short strings], '
    '"risks": [max 3 short strings], "flags": subset of ["STRONG_OPEN_SOURCE","LOCATION_MISMATCH"]}. '
    "Be calibrated: 80+ only for clear fits on all must-haves and experience; below 55 when core skills are missing."
)


def heuristic_eval(text: str, req: dict[str, Any], facts: dict[str, Any], det: list[str]) -> dict[str, Any]:
    must, nice = req["must_have"], req["nice_to_have"]
    hit = [s for s in must if has(text, s)]
    miss = [s for s in must if s not in hit]
    nhit = [s for s in nice if has(text, s)]
    ms = len(hit) / max(len(must), 1)
    ns = len(nhit) / len(nice) if nice else 0.0
    ys = min(facts["years"] / max(req["min_years"], 1), 1.0)
    score = round(100 * (0.55 * ms + 0.15 * ns + 0.30 * ys))
    strengths = []
    if hit:
        strengths.append("Hands-on with " + ", ".join(hit[:4]))
    if facts["years"]:
        strengths.append(f"{facts['years']} years of dated experience")
    if nhit:
        strengths.append("Bonus skills: " + ", ".join(nhit[:3]))
    if "STRONG_OPEN_SOURCE" in det:
        strengths.append("Public open-source track record")
    risks = []
    if miss:
        risks.append("No evidence of: " + ", ".join(miss[:4]))
    if facts["years"] < req["min_years"]:
        risks.append(f"Below {req['min_years']}+ years requirement")
    for f in det:
        if f in JUDGMENT_FLAGS:
            risks.append(FLAG_TEXT[f])
    return {
        "score": max(0, min(100, score)),
        "summary": f"Matches {len(hit)} of {len(must)} must-haves with {facts['years']} years of experience.",
        "strengths": strengths[:3], "risks": risks[:3], "flags": [],
    }


def evaluate(text: str, req: dict[str, Any], llm: LLM) -> dict[str, Any]:
    facts = career_facts(text)
    det = det_flags(text, facts)
    if llm.live:
        payload = json.dumps({
            "requirements": {k: req[k] for k in ("title", "min_years", "must_have", "nice_to_have")},
            "computed_facts": facts,
        }) + "\n\nPROFILE:\n" + text[:5500]
        res = llm.json(SCREEN_SYSTEM, payload)
        if isinstance(res, dict):
            try:
                score = max(0, min(100, int(round(float(res["score"])))))
                ev = {
                    "score": score,
                    "summary": str(res.get("summary", ""))[:220],
                    "strengths": [str(x)[:120] for x in (res.get("strengths") or [])][:3],
                    "risks": [str(x)[:120] for x in (res.get("risks") or [])][:3],
                    "flags": [f for f in (res.get("flags") or []) if f in LLM_FLAGS],
                    "engine": "LLM",
                }
                ev["flags"] = list(dict.fromkeys(det + ev["flags"]))
                return ev
            except (KeyError, TypeError, ValueError):
                pass
    ev = heuristic_eval(text, req, facts, det)
    ev["flags"] = list(dict.fromkeys(det + ev["flags"]))
    ev["engine"] = "rules"
    return ev


# ---------------------------------------------------------- Judgment Router
def route(score: int, flags: list[str]) -> tuple[str, str]:
    judgment = [f for f in flags if f in JUDGMENT_FLAGS]
    if score < REVIEW_THRESHOLD:
        return "AUTO_REJECTED", f"Score {score} is below the {REVIEW_THRESHOLD} fit threshold"
    if judgment:
        return "HUMAN_REVIEW", "Judgment call: " + "; ".join(FLAG_TEXT[f] for f in judgment)
    if score >= AUTO_THRESHOLD:
        return "AUTO_APPROVED", f"Score {score} with no judgment flags"
    return "HUMAN_REVIEW", f"Borderline fit ({REVIEW_THRESHOLD}-{AUTO_THRESHOLD - 1}) needs a human call"


# ------------------------------------------------- Outreach + Scheduler Agents
def _first(name: str) -> str:
    return name.split()[0] if name.split() else "there"


def write_outreach(rec: dict[str, Any], req: dict[str, Any], llm: LLM) -> str:
    strength = (rec["strengths"][0] if rec["strengths"] else "your background").rstrip(".")
    if llm.live:
        res = llm.json(
            "You are the Outreach Agent of an AI recruiting firm. Write a LinkedIn message. "
            'Return JSON only: {"message": string}. Max 80 words, warm and specific, reference one real '
            "strength from the input, no emojis, no invented facts, end by asking about a 30-minute intro call.",
            json.dumps({"candidate": rec["name"], "role": req["title"], "client": req["client"],
                        "strengths": rec["strengths"], "summary": rec["summary"]}),
        )
        if isinstance(res, dict) and str(res.get("message", "")).strip():
            return str(res["message"]).strip()[:900]
    return (f"Hi {_first(rec['name'])}, I'm reaching out on behalf of {req['client']}, who are hiring a "
            f"{req['title']}. Your profile stood out: {strength}. The team would love a 30-minute intro "
            f"call to share the role and hear what you're looking for. I've held a few slots below. "
            f"Would any of them suit you?")


def write_decline(rec: dict[str, Any], req: dict[str, Any]) -> str:
    return (f"Hi {_first(rec['name'])}, thank you for your time and interest in the {req['title']} role at "
            f"{req['client']}. After careful review we are moving forward with candidates whose experience is a "
            f"closer match for this opening. We will keep your profile on file for future roles and wish you "
            f"the very best.")


def next_slots(n: int = 3) -> list[datetime]:
    day = datetime.now().replace(minute=0, second=0, microsecond=0)
    days: list[datetime] = []
    while len(days) < n:
        day += timedelta(days=1)
        if day.weekday() < 5:
            days.append(day)
    return [d.replace(hour=15 if i == 1 else 11) for i, d in enumerate(days)]


def make_ics(summary: str, start: datetime, description: str) -> str:
    utc = start - timedelta(hours=5, minutes=30)  # slots are in IST
    fmt = "%Y%m%dT%H%M%SZ"
    uid = f"{int(start.timestamp())}-{abs(hash(summary)) % 10**8}@talentos.ai"
    esc = lambda s: s.replace("\\", "\\\\").replace(",", "\\,").replace(";", "\\;").replace("\n", "\\n")  # noqa: E731
    return "\r\n".join([
        "BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//TalentOS AI//EN", "METHOD:PUBLISH", "BEGIN:VEVENT",
        f"UID:{uid}", f"DTSTAMP:{datetime.utcnow().strftime(fmt)}", f"DTSTART:{utc.strftime(fmt)}",
        f"DTEND:{(utc + timedelta(minutes=30)).strftime(fmt)}", f"SUMMARY:{esc(summary)}",
        f"DESCRIPTION:{esc(description)}", "END:VEVENT", "END:VCALENDAR", "",
    ])


def build_invite(rec: dict[str, Any], req: dict[str, Any]) -> dict[str, Any]:
    slots = next_slots()
    title = f"Intro call: {req['title']} at {req['client']}"
    desc = f"30-minute intro call with {rec['name']} arranged by TalentOS AI."
    return {
        "title": title,
        "slots": [s.strftime("%a %d %b, %I:%M %p IST") for s in slots],
        "ics": make_ics(title, slots[0], desc),
    }


def execute_approval(rec: dict[str, Any], req: dict[str, Any], llm: LLM, log: LogFn,
                     final_status: str, actor: str) -> None:
    log("Outreach Agent", f"Drafting personalised LinkedIn message for {rec['name']}", "info")
    rec["outreach"] = write_outreach(rec, req, llm)
    rec["invite"] = build_invite(rec, req)
    rec.update(status=final_status, decided_by=actor, decided_at=datetime.now().strftime("%H:%M:%S"))
    log("Scheduler Agent", f"Invite with 3 slots and .ics ready for {rec['name']}", "ok")


def execute_rejection(rec: dict[str, Any], req: dict[str, Any], log: LogFn,
                      final_status: str, actor: str) -> None:
    rec["decline"] = write_decline(rec, req)
    rec.update(status=final_status, decided_by=actor, decided_at=datetime.now().strftime("%H:%M:%S"))
    log("Outreach Agent", f"Polite decline note prepared for {rec['name']}", "info")


# ------------------------------------------------------------------ Pipeline
def process_candidate(cand: dict[str, Any], req: dict[str, Any], llm: LLM, log: LogFn) -> dict[str, Any]:
    log("Screening Agent", f"Evaluating {cand['name']} against the brief", "info")
    ev = evaluate(cand["text"], req, llm)
    status, reason = route(ev["score"], ev["flags"])
    level = {"AUTO_APPROVED": "ok", "HUMAN_REVIEW": "human", "AUTO_REJECTED": "warn"}[status]
    log("Judgment Router", f"{cand['name']}: score {ev['score']} -> {status}. {reason}", level)
    rec: dict[str, Any] = {
        "id": cand["id"], "name": cand["name"], "source": cand.get("source", "Synthetic"),
        "score": ev["score"], "summary": ev["summary"], "strengths": ev["strengths"],
        "risks": ev["risks"], "flags": ev["flags"], "status": status, "reason": reason,
        "engine": ev["engine"], "outreach": None, "invite": None, "decline": None,
        "decided_by": None, "decided_at": None,
    }
    if status == "AUTO_APPROVED":
        execute_approval(rec, req, llm, log, "AUTO_APPROVED", "Autopilot")
    elif status == "AUTO_REJECTED":
        execute_rejection(rec, req, log, "AUTO_REJECTED", "Autopilot")
    else:
        log("Judgment Router", f"{cand['name']} paused and queued for partner review", "human")
    return rec
