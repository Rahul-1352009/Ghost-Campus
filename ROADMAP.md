# Ghost Campus — Step-by-step Hackathon Roadmap

## Phase 1 — Validate the problem (Day 1)
- [ ] Speak to at least 2 students, 1 faculty member and 1 lab/l facilities coordinator if access is permitted.
- [ ] Ask: how are rooms/equipment booked today? Where is availability recorded? What causes double-booking or idle time?
- [ ] Write down 3 verified pain points.
- [ ] Get permission before collecting any campus operational data.
- [ ] Do not assume a room is unused based on one observation.

**Output:** one-page problem validation note.

## Phase 2 — Define the MVP (Day 1)
Build only the workflow needed to prove the concept:
1. Register resources.
2. Record usage.
3. Calculate utilization.
4. Submit and review resource requests.
5. Generate explainable recommendations.
6. Export evidence.

**Output:** working app scope; avoid adding unnecessary chatbot features.

## Phase 3 — Prepare the environment (Day 1)
- [ ] Install Python 3.10 or later.
- [ ] Install Git.
- [ ] Create a GitHub account/repository.
- [ ] Download and unzip the project.
- [ ] Open the project folder in VS Code.
- [ ] Create a virtual environment and install requirements.
- [ ] Run `streamlit run app.py`.

**Output:** app opens on your computer.

## Phase 4 — Understand the application (Day 2)
- [ ] Explore Executive Dashboard.
- [ ] Add a usage record.
- [ ] Check Space Intelligence.
- [ ] Add an equipment request.
- [ ] Change its status in Booking Requests.
- [ ] Create a maintenance issue.
- [ ] Read AI Insights and explain the rule behind each suggestion.
- [ ] Export CSV reports.

**Output:** you can explain every screen and demonstrate every workflow.

## Phase 5 — Replace assumptions with evidence (Day 2–3)
- [ ] Confirm actual resource names and capacities with authorized staff.
- [ ] Label all unverified records as demo.
- [ ] Collect aggregate planned/actual counts and hours for multiple sessions.
- [ ] Record the date, time slot and data collector role (not student personal identity).
- [ ] If real data is unavailable, keep the demo dataset and clearly disclose that it is simulated.

**Output:** trustworthy demo data and a clear data limitations statement.

## Phase 6 — Improve product quality (Day 3)
- [ ] Add a clear demo banner.
- [ ] Check empty states and invalid inputs.
- [ ] Test all forms and status changes.
- [ ] Test CSV downloads.
- [ ] Test app restart and database persistence locally.
- [ ] Remove personal or sensitive data.
- [ ] Ask a teammate to use the app without instructions and note confusion.

**Output:** stable and understandable demo.

## Phase 7 — GitHub and deployment (Day 3)
- [ ] Create one public repository.
- [ ] Keep only one branch (for example `main`).
- [ ] Add `app.py`, `requirements.txt`, `README.md`, `.gitignore`.
- [ ] Commit and push code.
- [ ] Deploy on Streamlit Community Cloud.
- [ ] Test the deployed link from a private/incognito browser.
- [ ] Check repository size is below 10 MB.
- [ ] Ensure the database file and secrets are not committed.

**Output:** public GitHub link and working public app URL.

## Phase 8 — Prepare the pitch (Day 4)
Use this order:
1. Problem: resource availability and utilization are fragmented.
2. Evidence: show what you verified and what remains unknown.
3. Product: show resource directory and usage logging.
4. Intelligence: show occupancy and explainable recommendations.
5. Impact: show a calculation only if supported by real data; otherwise present it as a scenario.
6. Future: approved timetable integration, managed database, role-based access and energy meter integration.

**Output:** 3-minute demo and 5-slide deck.

## Suggested 3-minute demo
- 0:00–0:25 — Explain the resource visibility problem.
- 0:25–0:55 — Show dashboard and resource directory.
- 0:55–1:25 — Log a room usage session.
- 1:25–1:55 — Show occupancy analytics and AI Insights.
- 1:55–2:25 — Submit an equipment request and update its status.
- 2:25–2:45 — Show maintenance reporting and CSV export.
- 2:45–3:00 — Explain impact, limitations and next pilot step.

## What not to claim
- Do not say the app is officially connected to NMIET.
- Do not claim real-time occupancy or live room availability.
- Do not claim a specific amount of money or electricity saved without verified data.
- Do not call rule-based recommendations a trained AI model.
- Do not use CCTV, Wi-Fi tracking or biometrics without formal approval and privacy safeguards.

## Future versions
- Timetable integration with approved APIs.
- Role-based access for admin, department coordinator and requester.
- Managed cloud database and audit log.
- QR code check-in for authorized aggregate session counts (avoid personal tracking).
- Approved energy meter data integration.
- Forecasting only after enough clean historical data exists.
