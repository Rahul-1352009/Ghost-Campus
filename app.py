import sqlite3
from pathlib import Path
from datetime import date, timedelta
import pandas as pd
import streamlit as st

# ============================================================
# GHOST CAMPUS - CAMPUS RESOURCE INTELLIGENCE PROTOTYPE
# Local prototype: SQLite + Streamlit. No live campus integration.
# ============================================================

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "ghost_campus.db"

st.set_page_config(
    page_title="Ghost Campus | Resource Intelligence",
    page_icon="👻",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------- STYLE ----------------------------
st.markdown("""
<style>
.stApp { background: linear-gradient(135deg, #08111f 0%, #101d34 55%, #0b1730 100%); color: #f8fafc; }
[data-testid="stSidebar"] { background: #0c1729; border-right: 1px solid #263b5b; }
[data-testid="stSidebar"] * { color: #e2e8f0; }
h1, h2, h3, h4 { color: #78b7ff !important; font-weight: 750 !important; }
.stMarkdown p, .stCaption, label { color: #d2dbea; }
[data-testid="stMetric"] { background: #142641; border: 1px solid #29476e; padding: 16px; border-radius: 14px; }
[data-testid="stMetricLabel"] { color: #cbd5e1 !important; }
[data-testid="stMetricValue"] { color: #78b7ff !important; }
.stButton > button, .stDownloadButton > button, [data-testid="stFormSubmitButton"] button { border: 0; border-radius: 10px; background: linear-gradient(90deg,#2563eb,#3986f5); color: white; font-weight: 650; }
.stButton > button:hover, .stDownloadButton > button:hover { border: 1px solid #93c5fd; color: white; }
.stTextInput input, .stTextArea textarea, .stNumberInput input, [data-baseweb="select"] { background: #142641; color: white; }
[data-testid="stDataFrame"] { border: 1px solid #29476e; border-radius: 10px; }
[data-testid="stAlert"] { border-radius: 10px; }
[data-testid="stHeader"] { background: transparent; }
#MainMenu, footer { visibility: hidden; }
.hero { background: linear-gradient(115deg,#142b4d,#1d4ed8); padding: 25px 28px; border: 1px solid #477dd1; border-radius: 18px; margin-bottom: 20px; }
.hero h2 { color: white !important; margin: 0; }
.hero p { color: #dbeafe; margin: 8px 0 0 0; }
.small-note { color:#9fb2cc; font-size: 0.85rem; }
/* FORM LABEL VISIBILITY FIX */
[data-testid="stWidgetLabel"] p,
[data-testid="stWidgetLabel"] label,
[data-testid="stWidgetLabel"] div,
[data-testid="stWidgetLabel"] span,
.stTextInput label,
.stTextArea label,
.stSelectbox label,
.stDateInput label,
.stNumberInput label {
    color: #E2E8F0 !important;
    font-weight: 600 !important;
}

/* FORM BACKGROUND */
[data-testid="stForm"] {
    background: rgba(20, 38, 65, 0.35);
    border: 1px solid #365477;
    border-radius: 14px;
    padding: 16px;
}

/* INPUT TEXT */
.stTextInput input,
.stTextArea textarea,
.stNumberInput input {
    color: #FFFFFF !important;
}

/* PLACEHOLDER TEXT */
.stTextInput input::placeholder,
.stTextArea textarea::placeholder {
    color: #94A3B8 !important;
}

/* CAPTION VISIBILITY */
.stCaption,
[data-testid="stCaptionContainer"] {
    color: #AFC4DF !important;
}
</style>
""", unsafe_allow_html=True)

# ---------------------------- DATABASE ----------------------------
def get_connection():
    con = sqlite3.connect(DB_PATH, check_same_thread=False)
    con.execute("PRAGMA foreign_keys = ON")
    return con


def table_columns(con, table_name):
    return {row[1] for row in con.execute(f"PRAGMA table_info({table_name})").fetchall()}


def add_missing_columns(con, table_name, definitions):
    existing = table_columns(con, table_name)
    for column, definition in definitions.items():
        if column not in existing:
            con.execute(f"ALTER TABLE {table_name} ADD COLUMN {column} {definition}")


def init_database():
    with get_connection() as con:
        con.executescript("""
        CREATE TABLE IF NOT EXISTS resources (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            location TEXT NOT NULL,
            capacity INTEGER DEFAULT 0,
            status TEXT DEFAULT 'Available',
            owner TEXT DEFAULT '',
            notes TEXT DEFAULT '',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS usage_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            resource_id INTEGER NOT NULL,
            log_date TEXT NOT NULL,
            slot TEXT NOT NULL,
            planned INTEGER DEFAULT 0,
            actual INTEGER DEFAULT 0,
            hours REAL DEFAULT 0,
            energy_kwh REAL DEFAULT 0,
            note TEXT DEFAULT '',
            FOREIGN KEY(resource_id) REFERENCES resources(id)
        );
        CREATE TABLE IF NOT EXISTS requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            resource_id INTEGER NOT NULL,
            requester TEXT NOT NULL,
            department TEXT DEFAULT '',
            request_date TEXT NOT NULL,
            slot TEXT NOT NULL,
            purpose TEXT DEFAULT '',
            status TEXT DEFAULT 'Pending',
            FOREIGN KEY(resource_id) REFERENCES resources(id)
        );
        CREATE TABLE IF NOT EXISTS maintenance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            resource_id INTEGER NOT NULL,
            issue TEXT NOT NULL,
            reported_by TEXT DEFAULT '',
            priority TEXT DEFAULT 'Medium',
            status TEXT DEFAULT 'Open',
            reported_on TEXT NOT NULL,
            FOREIGN KEY(resource_id) REFERENCES resources(id)
        );
        """)

        # Compatibility checks for an earlier local database.
        add_missing_columns(con, "resources", {
            "name": "TEXT DEFAULT ''",
            "category": "TEXT DEFAULT 'Other'",
            "location": "TEXT DEFAULT ''",
            "capacity": "INTEGER DEFAULT 0",
            "status": "TEXT DEFAULT 'Available'",
            "owner": "TEXT DEFAULT ''",
            "notes": "TEXT DEFAULT ''",
            "created_at": "TEXT"
        })

        add_missing_columns(con, "usage_logs", {
            "resource_id": "INTEGER DEFAULT 0",
            "log_date": "TEXT DEFAULT ''",
            "slot": "TEXT DEFAULT ''",
            "planned": "INTEGER DEFAULT 0",
            "actual": "INTEGER DEFAULT 0",
            "hours": "REAL DEFAULT 0",
            "energy_kwh": "REAL DEFAULT 0",
            "note": "TEXT DEFAULT ''"
        })

        add_missing_columns(con, "requests", {
            "resource_id": "INTEGER DEFAULT 0",
            "requester": "TEXT DEFAULT ''",
            "department": "TEXT DEFAULT ''",
            "request_date": "TEXT DEFAULT ''",
            "slot": "TEXT DEFAULT ''",
            "purpose": "TEXT DEFAULT ''",
            "status": "TEXT DEFAULT 'Pending'"
        })

        add_missing_columns(con, "maintenance", {
            "resource_id": "INTEGER DEFAULT 0",
            "issue": "TEXT DEFAULT ''",
            "reported_by": "TEXT DEFAULT ''",
            "priority": "TEXT DEFAULT 'Medium'",
            "status": "TEXT DEFAULT 'Open'",
            "reported_on": "TEXT DEFAULT ''"
        })

        count = con.execute("SELECT COUNT(*) FROM resources").fetchone()[0]

        if count == 0:
            demo_resources = [
                ("Computer Dept Classroom 302", "Classroom", "Computer Department", 60, "Available", "Computer Department", "Starter label from public facilities information; verify current details."),
                ("Computer Dept Classroom 303", "Classroom", "Computer Department", 60, "Available", "Computer Department", "Starter label from public facilities information; verify current details."),
                ("Computer Dept Classroom 307", "Smart Classroom", "Computer Department", 60, "Available", "Computer Department", "Starter label from public facilities information; verify current details."),
                ("Computer Dept Classroom 309", "Smart Classroom", "Computer Department", 60, "Available", "Computer Department", "Starter label from public facilities information; verify current details."),
                ("Demo Electronics Lab", "Laboratory", "Engineering Block", 30, "Available", "Lab Coordinator", "DEMO RECORD - replace with verified inventory."),
                ("Demo Seminar Hall", "Seminar Hall", "Main Building", 100, "Available", "Admin", "DEMO RECORD - replace with verified inventory."),
                ("Demo Library Reading Area", "Library", "Library", 80, "Available", "Librarian", "DEMO RECORD - replace with verified inventory."),
                ("Demo Projector Kit", "Equipment", "Shared Equipment Store", 1, "Available", "IT Support", "DEMO RECORD - replace with verified inventory."),
                ("Demo Arduino Kit", "Equipment", "Electronics Lab", 10, "Available", "Lab Coordinator", "DEMO RECORD - replace with verified inventory."),
            ]

            con.executemany("""
                INSERT INTO resources
                (name,category,location,capacity,status,owner,notes)
                VALUES (?,?,?,?,?,?,?)
            """, demo_resources)

        con.commit()


def read_df(query, params=()):
    with get_connection() as con:
        return pd.read_sql_query(query, con, params=params)


def execute(query, params=()):
    with get_connection() as con:
        con.execute(query, params)
        con.commit()


init_database()

# Refresh all data on every Streamlit rerun.
resources = read_df("SELECT * FROM resources ORDER BY category, name")
logs = read_df("""
    SELECT u.*, r.name AS resource_name, r.category, r.capacity, r.location
    FROM usage_logs u
    JOIN resources r ON r.id = u.resource_id
    ORDER BY u.log_date DESC, u.id DESC
""")

requests = read_df("""
    SELECT q.*, r.name AS resource_name, r.category
    FROM requests q
    JOIN resources r ON r.id = q.resource_id
    ORDER BY q.id DESC
""")

maintenance = read_df("""
    SELECT m.*, r.name AS resource_name
    FROM maintenance m
    JOIN resources r ON r.id = m.resource_id
    ORDER BY m.id DESC
""")


# ---------------------------- HELPERS ----------------------------
def metric(col, label, value, help_text=None):
    col.metric(label, value, help=help_text)


def occupancy_frame(frame):
    if frame.empty:
        return frame.copy()

    result = frame.copy()

    result["occupancy_pct"] = result.apply(
        lambda row: min(
            100.0,
            (float(row.actual) / float(row.capacity)) * 100
        )
        if pd.notna(row.capacity) and float(row.capacity) > 0
        else 0.0,
        axis=1
    )

    return result


def get_recommendations(res, usage, maint):
    items = []

    if res.empty:
        return [{
            "level": "Data needed",
            "title": "Add campus resources",
            "reason": "The resource directory is empty.",
            "action": "Register verified rooms, labs and equipment."
        }]

    for _, resource in res.iterrows():

        records = (
            usage[usage.resource_id == resource.id]
            if not usage.empty
            else pd.DataFrame()
        )

        if records.empty:
            items.append({
                "level": "Data gap",
                "title": f"Start tracking {resource['name']}",
                "reason": "No usage sessions have been entered for this resource.",
                "action": "Record several sessions before drawing conclusions."
            })
            continue

        capacity = (
            int(resource.capacity)
            if pd.notna(resource.capacity)
            else 0
        )

        average_occupancy = (
            records.actual.mean() / capacity * 100
            if capacity > 0
            else 0
        )

        average_hours = records.hours.mean()

        if (
            resource.category in [
                "Classroom", "Smart Classroom", "Laboratory",
                "Seminar Hall", "Library", "Workshop"
            ]
            and average_occupancy < 35
        ):
            items.append({
                "level": "Review",
                "title": f"Review utilization: {resource['name']}",
                "reason": (
                    f"Average logged occupancy is "
                    f"{average_occupancy:.1f}% across "
                    f"{len(records)} session(s). "
                    "This is only a review signal."
                ),
                "action": (
                    "Check timetable, accessibility, reservations "
                    "and department requirements."
                )
            })

        if average_hours < 1:
            items.append({
                "level": "Review",
                "title": f"Check recorded usage: {resource['name']}",
                "reason": (
                    f"Average recorded use is "
                    f"{average_hours:.1f} hours per session."
                ),
                "action": (
                    "Confirm whether the resource is idle, "
                    "unavailable or missing records."
                )
            })

    if not maint.empty:
        open_count = int((maint.status != "Resolved").sum())

        if open_count:
            items.append({
                "level": "Maintenance",
                "title": f"{open_count} maintenance issue(s) need attention",
                "reason": (
                    "Open or in-progress reports may affect availability."
                ),
                "action": (
                    "Review priority and update each report after inspection."
                )
            })

    if not items:
        items.append({
            "level": "Positive signal",
            "title": "No rule-based alerts right now",
            "reason": (
                "Current entered data did not trigger "
                "the prototype's review rules."
            ),
            "action": (
                "Continue collecting consistent records and review trends."
            )
        })

    return items


def status_emoji(value):
    return {
        "Pending": "🟠",
        "Approved": "🟢",
        "Declined": "🔴",
        "Completed": "🔵",
        "Open": "🟠",
        "In progress": "🔵",
        "Resolved": "🟢"
    }.get(str(value), "⚪")


def csv_bytes(frame):
    return frame.to_csv(index=False).encode("utf-8-sig")


# ---------------------------- SIDEBAR ----------------------------
st.sidebar.markdown("# 👻 Ghost Campus")
st.sidebar.caption("Campus Resource Intelligence Platform")

page = st.sidebar.radio(
    "WORKSPACE",
    [
        "Executive Dashboard",
        "Resource Directory",
        "Space Intelligence",
        "Equipment Exchange",
        "Usage Logger",
        "Booking Requests",
        "Maintenance Desk",
        "AI Insights",
        "Reports & Data",
        "About & Setup"
    ]
)

st.sidebar.divider()
st.sidebar.caption("Hackathon prototype • Local SQLite database")
st.sidebar.caption(
    "Demo data must be verified before operational use."
)


# ---------------------------- HEADER ----------------------------
st.title("👻 Ghost Campus")
st.caption(
    "Find the invisible. Unlock the unused. Build a smarter campus."
)

st.info(
    "Independent hackathon prototype - not an official NMIET "
    "operational system. Data is locally stored and manually entered. "
    "No live timetable, occupancy sensor, energy meter, ERP or "
    "attendance integration is claimed."
)


# ============================================================
# 1. EXECUTIVE DASHBOARD
# ============================================================
if page == "Executive Dashboard":

    st.markdown("""
    <div class="hero">
      <h2>Welcome to Ghost Campus</h2>
      <p>
        Find the Invisible. Unlock the Unused.
        Build a Smarter Campus.
      </p>
      <span style="
        background:#15803d;
        color:white;
        padding:6px 11px;
        border-radius:20px;
        font-size:12px;
      ">● PROTOTYPE ACTIVE</span>
    </div>
    """, unsafe_allow_html=True)

    st.subheader("Campus resource overview")

    open_maintenance = (
        int((maintenance.status != "Resolved").sum())
        if not maintenance.empty else 0
    )

    pending_requests = (
        int((requests.status == "Pending").sum())
        if not requests.empty else 0
    )

    energy_total = (
        float(logs.energy_kwh.sum())
        if not logs.empty else 0.0
    )

    c1, c2, c3, c4, c5 = st.columns(5)

    metric(c1, "Registered resources", len(resources))
    metric(c2, "Usage sessions", len(logs))
    metric(c3, "Pending requests", pending_requests)
    metric(c4, "Open maintenance", open_maintenance)
    metric(c5, "Logged energy", f"{energy_total:.1f} kWh")

    left, right = st.columns([1, 1])

    with left:
        st.markdown("### Resource distribution")

        if resources.empty:
            st.info("No resources registered yet.")
        else:
            distribution = (
                resources.groupby("category")
                .size()
                .reset_index(name="Count")
            )

            st.bar_chart(
                distribution,
                x="category",
                y="Count",
                color="#3B82F6",
                use_container_width=True
            )

    with right:
        st.markdown("### Priority insights")

        for item in get_recommendations(
            resources, logs, maintenance
        )[:4]:

            st.markdown(
                f"**{status_emoji(item['level'])} "
                f"{item['level']} - {item['title']}**"
            )

            st.caption(item["reason"])
            st.write(item["action"])
            st.divider()

    st.markdown("### Recent usage sessions")

    if logs.empty:
        st.info(
            "No usage sessions yet. Add records from Usage Logger."
        )
    else:
        recent = occupancy_frame(logs).head(8)

        st.dataframe(
            recent[[
                "log_date",
                "resource_name",
                "slot",
                "planned",
                "actual",
                "occupancy_pct"
            ]],
            use_container_width=True,
            hide_index=True
        )
        # ============================================================
# 2. RESOURCE DIRECTORY
# ============================================================
elif page == "Resource Directory":

    st.subheader("Resource Directory")
    st.write(
        "View and register campus rooms, facilities and shared equipment."
    )

    c1, c2, c3 = st.columns(3)

    metric(c1, "Total resources", len(resources))

    metric(
        c2,
        "Available",
        int((resources.status == "Available").sum())
        if not resources.empty else 0
    )

    metric(
        c3,
        "Categories",
        int(resources.category.nunique())
        if not resources.empty else 0
    )

    with st.expander("＋ Register a new resource", expanded=False):

        with st.form("add_resource_form", clear_on_submit=True):

            new_name = st.text_input("Resource name *")

            a, b = st.columns(2)

            new_category = a.selectbox(
                "Category",
                [
                    "Classroom",
                    "Smart Classroom",
                    "Laboratory",
                    "Seminar Hall",
                    "Library",
                    "Workshop",
                    "Equipment",
                    "Other"
                ]
            )

            new_location = b.text_input("Location / Department *")

            c, d = st.columns(2)

            new_capacity = c.number_input(
                "Capacity / Quantity",
                min_value=0,
                max_value=10000,
                value=0,
                step=1
            )

            new_status = d.selectbox(
                "Status",
                [
                    "Available",
                    "In use",
                    "Under maintenance",
                    "Unavailable"
                ]
            )

            new_owner = st.text_input(
                "Responsible department / owner"
            )

            new_notes = st.text_area(
                "Notes (mention if this is demo data)"
            )

            add_resource = st.form_submit_button(
                "Add resource",
                type="primary"
            )

            if add_resource:

                if not new_name.strip() or not new_location.strip():
                    st.error(
                        "Resource name and location are required."
                    )

                else:
                    execute(
                        """
                        INSERT INTO resources
                        (name,category,location,capacity,status,owner,notes)
                        VALUES(?,?,?,?,?,?,?)
                        """,
                        (
                            new_name.strip(),
                            new_category,
                            new_location.strip(),
                            int(new_capacity),
                            new_status,
                            new_owner.strip(),
                            new_notes.strip()
                        )
                    )

                    st.success("Resource added successfully.")
                    st.rerun()

    st.markdown("### Registered resources")

    if resources.empty:
        st.warning(
            "No resources found. Register the first resource above."
        )

    else:
        search_text = st.text_input(
            "Search by resource, category or location"
        )

        filtered = resources.copy()

        if search_text.strip():

            mask = filtered.astype(str).apply(
                lambda col: col.str.contains(
                    search_text.strip(),
                    case=False,
                    na=False
                )
            ).any(axis=1)

            filtered = filtered[mask]

        st.dataframe(
            filtered[[
                "id",
                "name",
                "category",
                "location",
                "capacity",
                "status",
                "owner",
                "notes"
            ]],
            use_container_width=True,
            hide_index=True
        )

        st.caption(
            "Resource records are local prototype data. Confirm names, "
            "capacities and availability with authorized campus staff."
        )


# ============================================================
# 3. SPACE INTELLIGENCE
# ============================================================
elif page == "Space Intelligence":

    st.subheader("Space Intelligence")

    st.write(
        "Understand room and facility utilization using "
        "manually entered session records."
    )

    space_categories = [
        "Classroom",
        "Smart Classroom",
        "Laboratory",
        "Seminar Hall",
        "Library",
        "Workshop"
    ]

    spaces = (
        resources[resources.category.isin(space_categories)]
        if not resources.empty
        else resources.copy()
    )

    space_logs = occupancy_frame(logs)

    if not space_logs.empty:
        space_logs = space_logs[
            space_logs.category.isin(space_categories)
        ]

    c1, c2, c3, c4 = st.columns(4)

    metric(c1, "Registered spaces", len(spaces))

    metric(
        c2,
        "Total listed capacity",
        int(spaces.capacity.sum())
        if not spaces.empty else 0
    )

    metric(
        c3,
        "Spaces with logs",
        int(space_logs.resource_name.nunique())
        if not space_logs.empty else 0
    )

    metric(
        c4,
        "Average logged occupancy",
        f"{space_logs.occupancy_pct.mean():.1f}%"
        if not space_logs.empty else "—"
    )

    st.markdown("### Registered campus spaces")

    if spaces.empty:
        st.info(
            "No space records found. Add a room or facility "
            "in Resource Directory."
        )

    else:
        st.dataframe(
            spaces[[
                "id",
                "name",
                "category",
                "location",
                "capacity",
                "status",
                "owner"
            ]],
            use_container_width=True,
            hide_index=True
        )

    st.markdown("### Room utilization status")

    if space_logs.empty:
        st.info(
            "Add usage records in Usage Logger "
            "to view utilization analytics."
        )

    else:
        room_status = (
            space_logs.groupby("resource_name")
            .agg(
                occupancy_pct=("occupancy_pct", "mean"),
                sessions=("id", "count")
            )
            .reset_index()
        )

        def utilization_label(value):

            if value >= 70:
                return "High"

            if value >= 30:
                return "Moderate"

            return "Low"

        room_status["utilization"] = (
            room_status.occupancy_pct.apply(utilization_label)
        )

        st.dataframe(
            room_status,
            use_container_width=True,
            hide_index=True
        )

        st.bar_chart(
            room_status.set_index("resource_name")["occupancy_pct"],
            color="#3B82F6",
            use_container_width=True
        )

        st.caption(
            "Demo thresholds: below 30% = Low, 30-69.9% = Moderate, "
            "70% or above = High. These are calculated from manually "
            "entered data, not live sensors."
        )


# ============================================================
# 4. EQUIPMENT EXCHANGE
# ============================================================
elif page == "Equipment Exchange":

    st.subheader("Equipment Exchange")

    st.write(
        "Browse shared equipment and submit a request "
        "for a required date and time."
    )

    equipment = (
        resources[resources.category == "Equipment"].copy()
        if not resources.empty
        else resources.copy()
    )

    available = (
        int((equipment.status.str.lower() == "available").sum())
        if not equipment.empty else 0
    )

    c1, c2, c3 = st.columns(3)

    metric(c1, "Total equipment", len(equipment))
    metric(c2, "Available equipment", available)
    metric(c3, "Other status", len(equipment) - available)

    st.markdown("### Equipment catalogue")

    if equipment.empty:

        st.warning(
            "No equipment registered. Add equipment in Resource Directory."
        )

    else:

        st.dataframe(
            equipment[[
                "id",
                "name",
                "location",
                "capacity",
                "status",
                "owner",
                "notes"
            ]],
            use_container_width=True,
            hide_index=True
        )

    st.markdown("### Request equipment")

    if equipment.empty:

        st.info(
            "The request form will appear after equipment is registered."
        )

    else:

        with st.form(
            "equipment_request_form",
            clear_on_submit=True
        ):

            equipment_options = {
                f"{row['name']} - {row['location']}": int(row.id)
                for _, row in equipment.iterrows()
            }

            selected_equipment = st.selectbox(
                "Select equipment",
                list(equipment_options.keys())
            )

            requester = st.text_input("Your name / team *")
            department = st.text_input("Department")

            required_date = st.date_input(
                "Required date",
                value=date.today() + timedelta(days=1),
                min_value=date.today()
            )

            time_slot = st.selectbox(
                "Time slot",
                ["Morning", "Afternoon", "Full day", "Other"]
            )

            purpose = st.text_area("Purpose of request *")

            send_request = st.form_submit_button(
                "Submit equipment request",
                type="primary"
            )

            if send_request:

                if not requester.strip():

                    st.error(
                        "Enter a requester or team name."
                    )

                elif not purpose.strip():

                    st.error(
                        "Please enter the purpose of the request."
                    )

                else:

                    execute(
                        """
                        INSERT INTO requests
                        (resource_id,requester,department,request_date,slot,purpose)
                        VALUES(?,?,?,?,?,?)
                        """,
                        (
                            equipment_options[selected_equipment],
                            requester.strip(),
                            department.strip(),
                            str(required_date),
                            time_slot,
                            purpose.strip()
                        )
                    )

                    st.success(
                        "Equipment request submitted. "
                        "It is currently Pending."
                    )

                    st.rerun()

    st.markdown("### Recent equipment requests")

    equipment_requests = (
        requests[requests.category == "Equipment"]
        if not requests.empty
        else pd.DataFrame()
    )

    if equipment_requests.empty:

        st.info("No equipment requests submitted yet.")

    else:

        st.dataframe(
            equipment_requests[[
                "id",
                "resource_name",
                "requester",
                "department",
                "request_date",
                "slot",
                "status"
            ]].head(10),
            use_container_width=True,
            hide_index=True
        )

        st.caption(
            "Open Booking Requests to review or update request status."
        )
        # ============================================================
# 5. USAGE LOGGER
# ============================================================
elif page == "Usage Logger":

    st.subheader("Usage Logger")

    st.write(
        "Enter aggregate session data only. "
        "Do not enter student personal information."
    )

    if resources.empty:

        st.warning(
            "Register a resource first in Resource Directory."
        )

    else:

        with st.form("usage_form", clear_on_submit=True):

            resource_options = {
                f"{row['name']} (capacity: {row['capacity']})": int(row.id)
                for _, row in resources.iterrows()
            }

            selected_resource = st.selectbox(
                "Resource",
                list(resource_options.keys())
            )

            session_date = st.date_input(
                "Session date",
                value=date.today(),
                max_value=date.today()
            )

            slot = st.selectbox(
                "Time slot",
                [
                    "08:00-10:00",
                    "10:00-12:00",
                    "12:00-14:00",
                    "14:00-16:00",
                    "16:00-18:00",
                    "Other"
                ]
            )

            a, b = st.columns(2)

            planned = a.number_input(
                "Planned people",
                min_value=0,
                max_value=2000,
                value=0,
                step=1
            )

            actual = b.number_input(
                "Actual people",
                min_value=0,
                max_value=2000,
                value=0,
                step=1
            )

            c, d = st.columns(2)

            hours = c.number_input(
                "Hours used",
                min_value=0.0,
                max_value=24.0,
                value=2.0,
                step=0.5
            )

            energy = d.number_input(
                "Energy (kWh, optional)",
                min_value=0.0,
                max_value=50000.0,
                value=0.0,
                step=0.5
            )

            note = st.text_input("Notes")

            save_session = st.form_submit_button(
                "Save usage session",
                type="primary"
            )

            if save_session:

                chosen_id = resource_options[selected_resource]

                capacity_value = int(
                    resources.loc[
                        resources.id == chosen_id,
                        "capacity"
                    ].iloc[0]
                )

                if capacity_value > 0 and actual > capacity_value:

                    st.error(
                        f"Actual people ({actual}) cannot exceed "
                        f"the listed capacity ({capacity_value}). "
                        "Verify the capacity if this is expected."
                    )

                elif actual > 2000 or planned > 2000:

                    st.error(
                        "Please enter a valid people count."
                    )

                else:

                    execute(
                        """
                        INSERT INTO usage_logs
                        (resource_id,log_date,slot,planned,actual,
                         hours,energy_kwh,note)
                        VALUES(?,?,?,?,?,?,?,?)
                        """,
                        (
                            chosen_id,
                            str(session_date),
                            slot,
                            int(planned),
                            int(actual),
                            float(hours),
                            float(energy),
                            note.strip()
                        )
                    )

                    st.success(
                        "Usage session saved successfully."
                    )

                    st.rerun()

    if not logs.empty:

        st.markdown("### Session history")

        st.dataframe(
            logs[[
                "log_date",
                "resource_name",
                "slot",
                "planned",
                "actual",
                "hours",
                "energy_kwh",
                "note"
            ]],
            use_container_width=True,
            hide_index=True
        )


# ============================================================
# 6. BOOKING REQUESTS
# ============================================================
elif page == "Booking Requests":

    st.subheader("Booking Requests")

    st.write(
        "Review equipment and resource requests "
        "and update their workflow status."
    )

    if requests.empty:

        st.info(
            "No requests submitted yet. Requests from "
            "Equipment Exchange will appear here."
        )

    else:

        c1, c2, c3, c4 = st.columns(4)

        for col, label, state in zip(
            [c1, c2, c3, c4],
            ["Pending", "Approved", "Declined", "Completed"],
            ["Pending", "Approved", "Declined", "Completed"]
        ):

            metric(
                col,
                label,
                int((requests.status == state).sum())
            )

        st.markdown("### All requests")

        filter_status = st.selectbox(
            "Filter by status",
            [
                "All",
                "Pending",
                "Approved",
                "Declined",
                "Completed"
            ]
        )

        visible = requests.copy()

        if filter_status != "All":

            visible = visible[
                visible.status == filter_status
            ]

        st.dataframe(
            visible[[
                "id",
                "resource_name",
                "category",
                "requester",
                "department",
                "request_date",
                "slot",
                "purpose",
                "status"
            ]],
            use_container_width=True,
            hide_index=True
        )

        st.markdown("### Update request status")

        request_options = {
            f"Request #{row.id} - {row.resource_name} - {row.requester}": int(row.id)
            for _, row in requests.iterrows()
        }

        with st.form("update_request_form"):

            chosen_request = st.selectbox(
                "Select request",
                list(request_options.keys())
            )

            new_status = st.selectbox(
                "New status",
                [
                    "Pending",
                    "Approved",
                    "Declined",
                    "Completed"
                ]
            )

            update_request = st.form_submit_button(
                "Update request",
                type="primary"
            )

            if update_request:

                request_id = request_options[chosen_request]

                execute(
                    "UPDATE requests SET status=? WHERE id=?",
                    (new_status, request_id)
                )

                st.success(
                    f"Request #{request_id} updated to {new_status}."
                )

                st.rerun()


# ============================================================
# 7. MAINTENANCE DESK
# ============================================================
elif page == "Maintenance Desk":

    st.subheader("Maintenance Desk")

    st.write(
        "Report and track facility or equipment issues."
    )

    if resources.empty:

        st.warning(
            "Register a resource before reporting a maintenance issue."
        )

    else:

        with st.form(
            "maintenance_form",
            clear_on_submit=True
        ):

            resource_options = {
                f"{row['name']} (ID {row.id})": int(row.id)
                for _, row in resources.iterrows()
            }

            selected_resource = st.selectbox(
                "Affected resource",
                list(resource_options.keys())
            )

            issue = st.text_area("Describe the issue *")

            reporter = st.text_input(
                "Reported by (name/team)"
            )

            priority = st.selectbox(
                "Priority",
                ["Low", "Medium", "High", "Urgent"]
            )

            report_issue = st.form_submit_button(
                "Report issue",
                type="primary"
            )

            if report_issue:

                if not issue.strip():

                    st.error(
                        "Please describe the issue."
                    )

                else:

                    execute(
                        """
                        INSERT INTO maintenance
                        (resource_id,issue,reported_by,priority,reported_on)
                        VALUES(?,?,?,?,?)
                        """,
                        (
                            resource_options[selected_resource],
                            issue.strip(),
                            reporter.strip(),
                            priority,
                            str(date.today())
                        )
                    )

                    st.success(
                        "Maintenance issue reported successfully."
                    )

                    st.rerun()

    st.markdown("### Issue tracker")

    if maintenance.empty:

        st.info(
            "No maintenance issues reported yet."
        )

    else:

        st.dataframe(
            maintenance[[
                "id",
                "resource_name",
                "issue",
                "reported_by",
                "priority",
                "status",
                "reported_on"
            ]],
            use_container_width=True,
            hide_index=True
        )

        maintenance_options = {
            f"Issue #{row.id} - {row.resource_name}": int(row.id)
            for _, row in maintenance.iterrows()
        }

        with st.form("maintenance_status_form"):

            selected_issue = st.selectbox(
                "Select issue",
                list(maintenance_options.keys())
            )

            new_maintenance_status = st.selectbox(
                "New status",
                ["Open", "In progress", "Resolved"]
            )

            update_issue = st.form_submit_button(
                "Update issue status"
            )

            if update_issue:

                issue_id = maintenance_options[selected_issue]

                execute(
                    "UPDATE maintenance SET status=? WHERE id=?",
                    (new_maintenance_status, issue_id)
                )

                st.success(
                    f"Issue #{issue_id} updated to "
                    f"{new_maintenance_status}."
                )

                st.rerun()


# ============================================================
# 8. AI INSIGHTS
# ============================================================
elif page == "AI Insights":

    st.subheader("AI Insights & Decision Support")

    st.caption(
        "This prototype uses transparent rule-based analysis. "
        "It is not a trained machine-learning model and does not "
        "access live campus systems."
    )

    insights = get_recommendations(
        resources,
        logs,
        maintenance
    )

    for item in insights:

        with st.container(border=True):

            st.markdown(
                f"**{status_emoji(item['level'])} "
                f"{item['level']} - {item['title']}**"
            )

            st.write(item["reason"])

            st.markdown(
                f"**Suggested action:** {item['action']}"
            )

    st.markdown("### How the recommendation rules work")

    st.markdown("""
    1. Calculate logged occupancy using actual attendance count and listed capacity.
    2. Flag average logged occupancy below 35% for human review.
    3. Identify resources that have no usage records.
    4. Highlight unresolved maintenance reports.
    5. Suggest checks for authorized staff; the system does not automatically reallocate resources.
    """)

    st.warning(
        "A low utilization score is not proof that a room is unused. "
        "Check timetables, accessibility, reservations, safety and "
        "department requirements before making any decision."
    )


# ============================================================
# 9. REPORTS & DATA
# ============================================================
elif page == "Reports & Data":

    st.subheader("Reports & Data Export")

    st.write(
        "Download locally stored prototype data as CSV files."
    )

    export_items = [
        ("Resource directory", resources, "resources.csv"),
        ("Usage logs", logs, "usage_logs.csv"),
        ("Booking requests", requests, "booking_requests.csv"),
        ("Maintenance records", maintenance, "maintenance.csv"),
    ]

    for label, frame, filename in export_items:

        st.markdown(
            f"**{label}** - {len(frame)} record(s)"
        )

        st.download_button(
            f"Download {filename}",
            data=csv_bytes(frame),
            file_name=filename,
            mime="text/csv",
            key=f"download_{filename}"
        )

    st.markdown("### Data quality checklist")

    st.checkbox(
        "Resource names and capacities verified by authorized staff",
        key="check_resources"
    )

    st.checkbox(
        "Usage records collected consistently",
        key="check_usage"
    )

    st.checkbox(
        "Demo records replaced or clearly labelled",
        key="check_demo"
    )

    st.checkbox(
        "No personal or sensitive student data included",
        key="check_privacy"
    )

    st.caption(
        "Checklist selections are for this app session "
        "and are not saved as an audit record."
    )


# ============================================================
# 10. ABOUT & SETUP
# ============================================================
elif page == "About & Setup":

    st.subheader("Project overview")

    st.markdown("""
    **Problem:** Campus resources may be distributed across departments,
    making availability, usage and demand difficult to view together.

    **Solution:** A central resource directory, usage logger,
    equipment request workflow, maintenance tracker, reports
    and explainable recommendation dashboard.

    **Primary users:** Facilities/admin staff, department coordinators,
    lab assistants and student project teams, subject to
    appropriate permissions.

    **Hackathon scope:** A local functional prototype using SQLite
    and manually entered data. Live integration requires institutional
    authorization and technical access.
    """)

    st.markdown("### Data and verification")

    st.write(
        "Some starter room labels are based on public-facing campus "
        "information. Capacities, current availability and all demo "
        "records must be confirmed with authorized campus staff. "
        "The sample database is not an official inventory."
    )

    st.markdown("### Privacy and responsible use")

    st.markdown("""
    - Store aggregate usage counts, not student identities.
    - Do not add CCTV, Wi-Fi tracking, biometrics or personal attendance data without formal institutional approval and privacy review.
    - Restrict admin access before any real deployment.
    - Back up the SQLite database and define data-retention rules.
    """)

    st.markdown("### Run locally")

    st.code(
        "python -m venv .venv\n"
        ".venv\\\\Scripts\\\\activate\n"
        "pip install streamlit pandas\n"
        "python -m streamlit run app.py",
        language="bash"
    )

    st.markdown("### Project references")

    st.markdown("""
    - NMIET official website: https://www.nmiet.edu.in/
    - NMIET brochure: https://www.nmiet.edu.in/pdf/nmiet-brochure-2025-26.pdf
    - Public Computer Department classroom facilities document:
      https://nmiet.edu.in/NAAC/CR-4/4.1/4.1.1/02.c%20Classrooms%20and%20Laboratory%20Comp.pdf
    """)


# ---------------------------- FOOTER ----------------------------
st.sidebar.divider()
st.sidebar.caption("Ghost Campus • Hackathon prototype")

st.caption(
    "Ghost Campus | Local prototype build • Verify all data before real-world use."
)