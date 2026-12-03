# TalentOS AI: the autonomous recruiting firm

Built for **Homingo Hackathon, Edition 01 · Agents track · Statement A2: The Full-Stack AI Firm**.

A client pastes a job description and drops in candidate profiles. A team of agents screens everyone, writes the outreach and schedules the interviews for clear fits, and pauses on judgment calls so a human partner can approve or reject them. People spend time only where judgment is needed.

## How it works

| Agent | Job |
|---|---|
| Intake Agent | Turns the job description into must-haves, nice-to-haves and minimum experience |
| Screening Agent | Scores each profile 0-100 with strengths and risks, using a deterministic tool for years, career gaps and short stints |
| Judgment Router | `AUTO_APPROVED` (80+, no flags), `HUMAN_REVIEW` (55-79, or any judgment flag), `AUTO_REJECTED` (below 55) |
| Outreach Agent | Writes a personalised LinkedIn message, or a polite decline |
| Scheduler Agent | Proposes three slots and generates a downloadable `.ics` invite |
| Partner Review Queue | A human clicks Approve or Reject, which triggers the final action |

Judgment flags: no formal degree, career gap of 9+ months, three or more stints under 14 months. A candidate with strong open-source proof and no degree is escalated, not auto-decided.

Every step is written to an audit log (downloadable as JSON). The sidebar shows whether the live LLM or the offline rules engine is running. If the Groq call fails, the pipeline falls back to the rules engine, so a demo never breaks.

## Safe by design

- LinkedIn profiles are read from **exported profile PDFs**. Nothing is scraped.
- Demo candidates are **synthetic**. No real personal data is in the repo.
- Outreach is generated for you to copy and send. Nothing is posted to LinkedIn automatically.

## Run locally

```bash
python3.11 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export GROQ_API_KEY="gsk_..."   # optional, free key from console.groq.com
streamlit run app.py
```

Without a key, the app runs on the offline rules engine.

## Deploy free on Streamlit Community Cloud

1. Push this folder to a public GitHub repo.
2. At share.streamlit.io choose **New app**, pick the repo and set the main file to `app.py`.
3. Under **Advanced settings**, set **Python 3.11** and paste `GROQ_API_KEY = "gsk_..."` into Secrets.
4. Deploy.

## 2-minute demo script

1. **0:00** Show the pre-loaded Northwind Labs brief and the 8 synthetic candidates. Click **Run the agency**.
2. **0:25** Watch the live agent log. Open **Agent pipeline** to see scores and flags.
3. **0:55** Open **Partner queue**. Approve Rohan Das (open-source maintainer, no degree) and reject one more.
4. **1:25** Open **Outbox** to show the generated messages and download an `.ics` invite.
5. **1:45** Point at the KPIs: autonomy rate, and hours saved (an estimate, assuming 25 minutes per candidate manually versus 4 minutes per partner decision).

## Files

`app.py` (Streamlit UI and flow) · `agents.py` (agents, router, scheduler) · `ui.py` (HTML/CSS) · `sample_data.py` (synthetic data) · `.streamlit/config.toml` (theme)
