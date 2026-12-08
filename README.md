# Ghost Campus — Campus Resource Intelligence

**Tagline:** Find the invisible. Unlock the unused. Build a smarter campus.

A functional Streamlit web application for a campus resource utilization pilot. It combines a resource directory, usage logging, equipment requests, maintenance tracking, explainable recommendations and CSV reports.

## Important truthfulness note
This is an independent hackathon prototype, not an official NMIET application. Public NMIET materials describe campus facilities and a public facilities document lists Computer Department room identifiers 302, 303, 307 and 309. The app uses these as starter labels only. Verify current room details with the institution. Other seeded facilities and equipment are demo placeholders. There is no live timetable, ERP, occupancy, CCTV, Wi-Fi or energy-meter connection.

## Features
- Executive dashboard and resource mix
- Space utilization analytics
- Resource directory (starter records)
- Equipment catalogue and request workflow
- Manual usage logging (planned vs actual people, hours, optional kWh)
- Booking request approval status
- Maintenance issue reporting and status updates
- Explainable recommendation engine
- CSV exports for all major datasets
- SQLite persistence

## Tech stack
- Python 3.10+
- Streamlit
- SQLite
- Pandas

## Run locally
```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Deploy with Streamlit Community Cloud
1. Create a public GitHub repository.
2. Upload the project files to the single `main` branch.
3. Open Streamlit Community Cloud and connect the repository.
4. Select `app.py` as the entry point.
5. Deploy and test the public URL in an incognito browser.
6. Note: SQLite on free cloud hosting may be ephemeral or unsuitable for multi-user production. For a real pilot, use a managed database and authentication.

## Demo flow for judges
1. Open Executive Dashboard.
2. Go to Usage Logger and add a sample session.
3. Open Space Intelligence and show the occupancy chart.
4. Open Equipment Exchange and submit a request.
5. Open Booking Requests and approve/decline it.
6. Open Maintenance Desk and report an issue.
7. Open AI Insights and explain why it generated a review recommendation.
8. Download CSV from Reports & Data.

## Recommendation logic
- Occupancy = actual people / registered capacity × 100.
- A logged average below 35% is flagged for human review.
- Missing usage data is labelled a data gap.
- Open maintenance issues are surfaced.
- Recommendations are advisory, not automatic decisions.

## Responsible data handling
- Use aggregate usage counts only.
- Do not enter student names, phone numbers, IDs, biometric data or individual attendance.
- Get institutional permission before collecting operational data or integrating with campus systems.
- Do not claim measured savings until validated baseline and post-change data exist.

## Suggested real-campus pilot
1. Get permission from administration/facilities.
2. Verify room/equipment inventory, capacity, ownership and constraints.
3. Ask staff to log aggregate usage for 1–2 weeks.
4. Validate anomalies and recommendations with department coordinators.
5. Run a small, reversible scheduling/resource-sharing trial.
6. Compare utilization and costs before/after, with transparent assumptions.
