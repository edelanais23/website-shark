import streamlit as st
import pandas as pd
from datetime import datetime

# ─── Page Config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="SmartFishing Med",
    page_icon="🎣",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700;900&family=Source+Sans+3:wght@300;400;600&display=swap');

html, body, [class*="css"] {
    font-family: 'Source Sans 3', sans-serif;
}
h1, h2, h3 {
    font-family: 'Playfair Display', serif;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: linear-gradient(160deg, #0a2342 0%, #1a4a6b 100%);
}
[data-testid="stSidebar"] * {
    color: #e8f4f8 !important;
}
[data-testid="stSidebar"] .stRadio label {
    font-size: 1rem;
    padding: 6px 0;
    cursor: pointer;
}

/* Main header banner */
.hero-banner {
    background: linear-gradient(135deg, #0a2342 0%, #1565a8 50%, #0d7c8c 100%);
    border-radius: 16px;
    padding: 2rem 2.5rem;
    margin-bottom: 2rem;
    color: white;
    position: relative;
    overflow: hidden;
}
.hero-banner::before {
    content: "🌊";
    font-size: 8rem;
    position: absolute;
    right: 1.5rem;
    top: -1rem;
    opacity: 0.12;
}
.hero-title {
    font-family: 'Playfair Display', serif;
    font-size: 2.4rem;
    font-weight: 900;
    margin: 0 0 0.3rem 0;
    line-height: 1.15;
}
.hero-sub {
    font-size: 1.05rem;
    opacity: 0.85;
    margin: 0;
    font-weight: 300;
}

/* Cards */
.info-card {
    background: #f0f7ff;
    border-left: 4px solid #1565a8;
    border-radius: 8px;
    padding: 1rem 1.2rem;
    margin: 0.6rem 0;
}
.warn-card {
    background: #fff8e1;
    border-left: 4px solid #f9a825;
    border-radius: 8px;
    padding: 1rem 1.2rem;
    margin: 0.6rem 0;
}
.danger-card {
    background: #fce4ec;
    border-left: 4px solid #c62828;
    border-radius: 8px;
    padding: 1rem 1.2rem;
    margin: 0.6rem 0;
}
.ok-card {
    background: #e8f5e9;
    border-left: 4px solid #2e7d32;
    border-radius: 8px;
    padding: 1rem 1.2rem;
    margin: 0.6rem 0;
}
.card-title {
    font-weight: 700;
    font-size: 1rem;
    margin-bottom: 0.3rem;
}
.card-body {
    font-size: 0.92rem;
    color: #333;
}

/* Section titles */
.section-title {
    font-family: 'Playfair Display', serif;
    font-size: 1.6rem;
    font-weight: 700;
    color: #0a2342;
    border-bottom: 2px solid #1565a8;
    padding-bottom: 0.4rem;
    margin-bottom: 1rem;
}

/* Result box */
.result-box {
    background: white;
    border: 1px solid #cde;
    border-radius: 12px;
    padding: 1.5rem;
    box-shadow: 0 2px 12px rgba(21,101,168,0.08);
    margin-top: 1rem;
}

/* Competitor table */
.comp-table {
    width: 100%;
    border-collapse: collapse;
    font-size: 0.9rem;
}
.comp-table th {
    background: #0a2342;
    color: white;
    padding: 10px 14px;
    text-align: left;
    font-weight: 600;
}
.comp-table td {
    padding: 9px 14px;
    border-bottom: 1px solid #e0e9f5;
}
.comp-table tr:nth-child(even) td { background: #f5f9ff; }
.comp-table tr:hover td { background: #e6f0ff; }

/* Badge */
.badge {
    display: inline-block;
    border-radius: 20px;
    padding: 3px 12px;
    font-size: 0.78rem;
    font-weight: 700;
    letter-spacing: 0.03em;
    text-transform: uppercase;
}
.badge-green { background: #c8e6c9; color: #1b5e20; }
.badge-yellow { background: #fff9c4; color: #f57f17; }
.badge-red { background: #ffcdd2; color: #b71c1c; }
.badge-blue { background: #bbdefb; color: #0d47a1; }
</style>
""", unsafe_allow_html=True)

# ─── Dataset ────────────────────────────────────────────────────────────────────

AREAS = [
    "Marseille Calanques",
    "Gulf of Lion",
    "Côte Bleue",
    "Camargue Coast",
    "Port-Cros Marine Reserve",
    "Cap d'Antibes",
    "Open Sea Mediterranean",
]

MONTHS = ["January","February","March","April","May","June",
          "July","August","September","October","November","December"]

FISHING_TYPES = [
    "Shore fishing (surf casting)",
    "Boat fishing (amateur)",
    "Spearfishing / freediving",
    "Fly fishing (freshwater only)",
    "Longline (amateur)",
]

# Species database: name → dict of rules
SPECIES_DB = {
    "European Sea Bass (Loup / Bar)": {
        "status": "restricted",
        "min_size_cm": 42,
        "daily_limit": 3,
        "protected_months": [],
        "closed_months": [],
        "areas_restricted": ["Port-Cros Marine Reserve"],
        "notes": "Minimum landing size 42 cm. Bag limit 3 fish/day for recreational fishers. Night fishing with lights is prohibited.",
        "sustainability": "medium",
    },
    "Gilt-head Bream (Daurade royale)": {
        "status": "restricted",
        "min_size_cm": 25,
        "daily_limit": 5,
        "protected_months": [],
        "closed_months": ["March","April"],
        "areas_restricted": ["Port-Cros Marine Reserve", "Camargue Coast"],
        "notes": "Closed season March–April (spawning). Min size 25 cm. Handle with care and release undersized fish.",
        "sustainability": "medium",
    },
    "Bluefin Tuna (Thon rouge)": {
        "status": "prohibited",
        "min_size_cm": None,
        "daily_limit": 0,
        "protected_months": list(MONTHS),
        "closed_months": list(MONTHS),
        "areas_restricted": list(AREAS),
        "notes": "Strictly prohibited for recreational fishing. Any accidental catch must be released immediately. ICCAT-regulated.",
        "sustainability": "critical",
    },
    "Common Octopus (Poulpe)": {
        "status": "allowed",
        "min_size_cm": None,
        "daily_limit": 3,
        "protected_months": [],
        "closed_months": [],
        "areas_restricted": ["Port-Cros Marine Reserve"],
        "notes": "No minimum size but bag limit 3 kg/day per diver. Avoid juveniles (< 600 g). Traps and pots regulated locally.",
        "sustainability": "good",
    },
    "Red Mullet (Rouget barbet)": {
        "status": "allowed",
        "min_size_cm": 11,
        "daily_limit": None,
        "protected_months": [],
        "closed_months": [],
        "areas_restricted": [],
        "notes": "Min size 11 cm. Generally abundant in the Med. Best caught shore fishing on sandy/rocky bottoms.",
        "sustainability": "good",
    },
    "Grouper (Mérou brun)": {
        "status": "protected",
        "min_size_cm": None,
        "daily_limit": 0,
        "protected_months": list(MONTHS),
        "closed_months": list(MONTHS),
        "areas_restricted": list(AREAS),
        "notes": "FULLY PROTECTED in France. Catch-and-release only. Population recovering — spearing strictly forbidden.",
        "sustainability": "critical",
    },
    "Saddled Seabream (Sar)": {
        "status": "allowed",
        "min_size_cm": 23,
        "daily_limit": None,
        "protected_months": [],
        "closed_months": [],
        "areas_restricted": [],
        "notes": "Popular shore target. Min size 23 cm. Best on rocky shores and Calanques walls.",
        "sustainability": "good",
    },
    "Dentex (Denté)": {
        "status": "restricted",
        "min_size_cm": 25,
        "daily_limit": 5,
        "protected_months": [],
        "closed_months": ["April","May"],
        "areas_restricted": ["Port-Cros Marine Reserve"],
        "notes": "Spawning closure April–May. Min size 25 cm. Deep-water boat fishing; release carefully — barotrauma risk.",
        "sustainability": "medium",
    },
    "European Pilchard / Sardine": {
        "status": "allowed",
        "min_size_cm": 11,
        "daily_limit": None,
        "protected_months": [],
        "closed_months": [],
        "areas_restricted": [],
        "notes": "No bag limit for recreational fishing. Sabiki rigs and cast nets commonly used. Very abundant near Marseille.",
        "sustainability": "good",
    },
    "Swordfish (Espadon)": {
        "status": "prohibited",
        "min_size_cm": None,
        "daily_limit": 0,
        "protected_months": list(MONTHS),
        "closed_months": list(MONTHS),
        "areas_restricted": list(AREAS),
        "notes": "Prohibited for recreational fishing. Any accidental catch must be released. Report incidental catches to authorities.",
        "sustainability": "critical",
    },
    "Bogues": {
        "status": "allowed",
        "min_size_cm": None,
        "daily_limit": None,
        "protected_months": [],
        "closed_months": [],
        "areas_restricted": [],
        "notes": "No restrictions. Very common schooling fish. Great for beginners and as live bait.",
        "sustainability": "good",
    },
    "Cuttlefish (Seiche)": {
        "status": "restricted",
        "min_size_cm": None,
        "daily_limit": 3,
        "protected_months": [],
        "closed_months": ["February","March"],
        "areas_restricted": [],
        "notes": "Closed Feb–March (egg laying). Bag limit 3 kg/day. Night jigging popular but check local port rules.",
        "sustainability": "medium",
    },
}

# Season best-catch suggestions: month → list of species
SEASONAL_BEST = {
    "January":   ["European Pilchard / Sardine", "Red Mullet (Rouget barbet)", "Bogues"],
    "February":  ["European Sea Bass (Loup / Bar)", "Red Mullet (Rouget barbet)", "Bogues"],
    "March":     ["European Sea Bass (Loup / Bar)", "Saddled Seabream (Sar)", "Bogues"],
    "April":     ["Saddled Seabream (Sar)", "Common Octopus (Poulpe)", "Bogues"],
    "May":       ["Common Octopus (Poulpe)", "Saddled Seabream (Sar)", "Red Mullet (Rouget barbet)"],
    "June":      ["European Sea Bass (Loup / Bar)", "Gilt-head Bream (Daurade royale)", "Common Octopus (Poulpe)"],
    "July":      ["Gilt-head Bream (Daurade royale)", "Dentex (Denté)", "Cuttlefish (Seiche)"],
    "August":    ["Dentex (Denté)", "Gilt-head Bream (Daurade royale)", "Common Octopus (Poulpe)"],
    "September": ["European Sea Bass (Loup / Bar)", "Dentex (Denté)", "Cuttlefish (Seiche)"],
    "October":   ["Cuttlefish (Seiche)", "European Sea Bass (Loup / Bar)", "Red Mullet (Rouget barbet)"],
    "November":  ["Red Mullet (Rouget barbet)", "European Pilchard / Sardine", "European Sea Bass (Loup / Bar)"],
    "December":  ["European Pilchard / Sardine", "Red Mullet (Rouget barbet)", "Bogues"],
}

# Area-specific tips
AREA_TIPS = {
    "Marseille Calanques": "Rocky limestone shores with rich biodiversity. Watch for swimming zones (June–Sept). No boat engines in core Calanques NP zone. Best for shore fishing and freediving.",
    "Gulf of Lion": "Open sea. Good for boat fishing year-round. Mind the Tramontane wind (force 5+). VHF radio required on boats > 7m.",
    "Côte Bleue": "Côte Bleue Marine Reserve — some zones fully protected. Check zone boundaries before fishing. Excellent for sea bass and bream.",
    "Camargue Coast": "Shallow sandy/muddy bottom. Great for flatfish and sea bass. Some coastal zones overlap with nature reserves.",
    "Port-Cros Marine Reserve": "⚠️ STRICT RESERVE — fishing is largely prohibited. Only the 200m peripheral zone allows limited fishing. Check official maps before going.",
    "Cap d'Antibes": "Good boat fishing. Rocky headlands for shore fishing. Popular for dentex in deeper water.",
    "Open Sea Mediterranean": "Beyond 6 nautical miles. Boat fishing only. Check weather forecasts (Météo France Marine). VHF mandatory.",
}

# Fishing type tips
FISHING_TYPE_TIPS = {
    "Shore fishing (surf casting)": "No licence required for shore fishing in France. Respect local access rules and swimming areas in summer.",
    "Boat fishing (amateur)": "No licence needed for recreational boat fishing in France, but boat registration and safety equipment are mandatory. Notify port harbour master.",
    "Spearfishing / freediving": "Must be 18+. Cannot fish within 150m of bathing areas (June–Sept). Night spearfishing is PROHIBITED. Never use a scuba tank with a spear gun.",
    "Fly fishing (freshwater only)": "Rivers require a freshwater fishing licence (carte de pêche). Not applicable in the Mediterranean sea.",
    "Longline (amateur)": "Maximum 100 hooks in French territorial waters. Must declare lines with float and flag. Check local port regulations.",
}

def get_sustainability_badge(level):
    badges = {
        "good": '<span class="badge badge-green">✅ Sustainable</span>',
        "medium": '<span class="badge badge-yellow">⚠️ Caution</span>',
        "critical": '<span class="badge badge-red">🚫 Avoid / Protected</span>',
    }
    return badges.get(level, "")

def get_status_badge(status):
    badges = {
        "allowed": '<span class="badge badge-green">Allowed</span>',
        "restricted": '<span class="badge badge-yellow">Restricted</span>',
        "protected": '<span class="badge badge-red">Fully Protected</span>',
        "prohibited": '<span class="badge badge-red">Prohibited</span>',
    }
    return badges.get(status, status)

# ─── Sidebar Navigation ────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🎣 SmartFishing Med")
    st.markdown("*Your sustainable Mediterranean fishing guide*")
    st.markdown("---")
    page = st.radio(
        "Navigate",
        ["🗺️ Trip Planner", "📋 Species & Rules", "📊 Project Overview"],
        label_visibility="collapsed",
    )
    st.markdown("---")
    st.markdown(
        "<small>🇫🇷 Data based on French & EU regulations (2024). "
        "Always verify with official sources before fishing.</small>",
        unsafe_allow_html=True,
    )

# ═══════════════════════════════════════════════════════════════════════════════
# PAGE 1 — TRIP PLANNER
# ═══════════════════════════════════════════════════════════════════════════════
if page == "🗺️ Trip Planner":
    st.markdown("""
    <div class="hero-banner">
        <p class="hero-title">🗺️ Fishing Trip Planner</p>
        <p class="hero-sub">Plan your next Mediterranean fishing trip — legally and sustainably.</p>
    </div>
    """, unsafe_allow_html=True)

    with st.form("trip_form"):
        st.markdown('<div class="section-title">Your Trip Details</div>', unsafe_allow_html=True)
        col1, col2 = st.columns(2)
        with col1:
            area = st.selectbox("📍 Fishing Area", AREAS)
            month = st.selectbox("📅 Month", MONTHS, index=datetime.now().month - 1)
        with col2:
            fishing_type = st.selectbox("🎣 Fishing Method", FISHING_TYPES)
            target = st.multiselect(
                "🐟 Target Species (select up to 4)",
                list(SPECIES_DB.keys()),
                max_selections=4,
            )
        submitted = st.form_submit_button("🔍 Check My Trip", use_container_width=True)

    if submitted:
        st.markdown('<div class="section-title">Trip Assessment</div>', unsafe_allow_html=True)

        # ── Area info ──
        tip = AREA_TIPS.get(area, "")
        if "STRICT RESERVE" in tip or "prohibited" in tip.lower():
            st.markdown(f'<div class="danger-card"><div class="card-title">📍 {area}</div><div class="card-body">{tip}</div></div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="info-card"><div class="card-title">📍 {area}</div><div class="card-body">{tip}</div></div>', unsafe_allow_html=True)

        # ── Fishing method ──
        method_tip = FISHING_TYPE_TIPS.get(fishing_type, "")
        st.markdown(f'<div class="info-card"><div class="card-title">🎣 {fishing_type}</div><div class="card-body">{method_tip}</div></div>', unsafe_allow_html=True)

        # ── Seasonal suggestions ──
        suggested = SEASONAL_BEST.get(month, [])
        st.markdown(f'<div class="ok-card"><div class="card-title">🌤️ Best catches in {month}</div><div class="card-body">'
                    + " &nbsp;|&nbsp; ".join(suggested)
                    + "</div></div>", unsafe_allow_html=True)

        # ── Species checks ──
        if target:
            st.markdown("#### Species Legal & Sustainability Check")
            for sp in target:
                data = SPECIES_DB[sp]
                closed = month in data["closed_months"]
                area_restricted = area in data["areas_restricted"]
                status = data["status"]
                sustainability = data["sustainability"]

                # Determine card type
                if status in ("prohibited", "protected") or closed:
                    card_class = "danger-card"
                    icon = "🚫"
                elif area_restricted or sustainability == "medium":
                    card_class = "warn-card"
                    icon = "⚠️"
                else:
                    card_class = "ok-card"
                    icon = "✅"

                size_txt = f"Min size: **{data['min_size_cm']} cm**" if data["min_size_cm"] else "No minimum size"
                limit_txt = f"Daily bag limit: **{data['daily_limit']}**" if data["daily_limit"] is not None else "No bag limit"
                closed_txt = f"🔴 **Closed season includes {month}!**" if closed else f"✅ Open season in {month}"
                area_txt = f"🔴 **Restricted or prohibited in {area}**" if area_restricted else f"✅ No area restriction for {area}"

                badge_status = get_status_badge(status)
                badge_sust = get_sustainability_badge(sustainability)

                st.markdown(f"""
                <div class="{card_class}">
                    <div class="card-title">{icon} {sp} &nbsp; {badge_status} &nbsp; {badge_sust}</div>
                    <div class="card-body">
                        {size_txt} &nbsp;|&nbsp; {limit_txt}<br>
                        {closed_txt}<br>
                        {area_txt}<br>
                        <em>{data['notes']}</em>
                    </div>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("💡 No target species selected. Add species above to get detailed legal and sustainability checks.")

        # ── General tips ──
        st.markdown("---")
        st.markdown("""
        <div class="info-card">
        <div class="card-title">📌 General Good Practice Reminders</div>
        <div class="card-body">
        • Always release undersized fish gently — wet your hands first.<br>
        • Use barbless or single hooks to reduce injury to released fish.<br>
        • Do not discard fishing line or hooks — they entangle seabirds.<br>
        • Respect marine reserves — anchoring on Posidonia seagrass beds is illegal.<br>
        • Check Météo France Marine before any boat trip.<br>
        • Report illegal fishing to the DDTM (Direction Départementale des Territoires et de la Mer).
        </div>
        </div>
        """, unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════════════════════
# PAGE 2 — SPECIES & RULES CHECKER
# ═══════════════════════════════════════════════════════════════════════════════
elif page == "📋 Species & Rules":
    st.markdown("""
    <div class="hero-banner">
        <p class="hero-title">📋 Species & Rules Checker</p>
        <p class="hero-sub">Look up any Mediterranean species to see its legal status, size limits, and sustainability rating.</p>
    </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns([2, 1])
    with col1:
        selected_species = st.selectbox("Select a species", list(SPECIES_DB.keys()))
    with col2:
        selected_area = st.selectbox("Check for area", ["(Any area)"] + AREAS)

    data = SPECIES_DB[selected_species]
    status = data["status"]
    sust = data["sustainability"]

    st.markdown('<div class="result-box">', unsafe_allow_html=True)

    # Header badges
    badge_s = get_status_badge(status)
    badge_sus = get_sustainability_badge(sust)
    st.markdown(f"### {selected_species} &nbsp; {badge_s} &nbsp; {badge_sus}", unsafe_allow_html=True)

    col_a, col_b, col_c = st.columns(3)
    col_a.metric("Minimum Size", f"{data['min_size_cm']} cm" if data['min_size_cm'] else "—")
    col_b.metric("Daily Bag Limit", str(data['daily_limit']) if data['daily_limit'] is not None else "None")
    col_c.metric("Closed Months", str(len(data['closed_months'])) + " months" if data['closed_months'] else "None")

    st.markdown("---")

    # Season calendar
    st.markdown("#### 📅 Monthly Calendar")
    cal_cols = st.columns(12)
    for i, m in enumerate(MONTHS):
        short = m[:3]
        if m in data["closed_months"]:
            cal_cols[i].markdown(f"<div style='text-align:center;background:#ffcdd2;border-radius:6px;padding:4px 2px;font-size:0.75rem;font-weight:700;color:#b71c1c'>{short}<br>❌</div>", unsafe_allow_html=True)
        elif m in data.get("protected_months", []) and data["status"] in ("protected","prohibited"):
            cal_cols[i].markdown(f"<div style='text-align:center;background:#ffcdd2;border-radius:6px;padding:4px 2px;font-size:0.75rem;font-weight:700;color:#b71c1c'>{short}<br>🚫</div>", unsafe_allow_html=True)
        else:
            cal_cols[i].markdown(f"<div style='text-align:center;background:#c8e6c9;border-radius:6px;padding:4px 2px;font-size:0.75rem;font-weight:700;color:#1b5e20'>{short}<br>✅</div>", unsafe_allow_html=True)

    st.markdown("---")

    # Area check
    if selected_area != "(Any area)":
        if selected_area in data["areas_restricted"]:
            st.markdown(f'<div class="danger-card"><div class="card-title">📍 Area: {selected_area}</div><div class="card-body">This species is <strong>restricted or prohibited</strong> in this area. Do not target it here.</div></div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="ok-card"><div class="card-title">📍 Area: {selected_area}</div><div class="card-body">No specific area restriction for this species here. Standard national rules apply.</div></div>', unsafe_allow_html=True)

    # Notes
    st.markdown(f"""
    <div class="info-card">
    <div class="card-title">📝 Rules & Notes</div>
    <div class="card-body">{data['notes']}</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)

    # ── Full species table ──
    st.markdown("---")
    st.markdown('<div class="section-title">All Species at a Glance</div>', unsafe_allow_html=True)

    rows = []
    for sp, d in SPECIES_DB.items():
        rows.append({
            "Species": sp,
            "Status": d["status"].capitalize(),
            "Min Size (cm)": d["min_size_cm"] if d["min_size_cm"] else "—",
            "Daily Limit": d["daily_limit"] if d["daily_limit"] is not None else "None",
            "Closed Months": ", ".join(d["closed_months"]) if d["closed_months"] else "None",
            "Sustainability": d["sustainability"].capitalize(),
        })

    df = pd.DataFrame(rows)

    def color_status(val):
        colors = {"Prohibited": "background-color:#ffcdd2", "Protected": "background-color:#ffcdd2",
                  "Restricted": "background-color:#fff9c4", "Allowed": "background-color:#c8e6c9"}
        return colors.get(val, "")

    def color_sust(val):
        colors = {"Critical": "background-color:#ffcdd2", "Medium": "background-color:#fff9c4", "Good": "background-color:#c8e6c9"}
        return colors.get(val, "")

    styled = df.style.applymap(color_status, subset=["Status"]).applymap(color_sust, subset=["Sustainability"])
    st.dataframe(styled, use_container_width=True, hide_index=True)

# ═══════════════════════════════════════════════════════════════════════════════
# PAGE 3 — PROJECT OVERVIEW
# ═══════════════════════════════════════════════════════════════════════════════
elif page == "📊 Project Overview":
    st.markdown("""
    <div class="hero-banner">
        <p class="hero-title">📊 SmartFishing AI — Project Overview</p>
        <p class="hero-sub">Academic presentation · Value proposition · Competitive positioning</p>
    </div>
    """, unsafe_allow_html=True)

    tab1, tab2, tab3, tab4 = st.tabs(["🎯 Concept & Vision", "👤 Target Segment", "⚔️ Competitive Positioning", "💡 Value Proposition"])

    with tab1:
        st.markdown('<div class="section-title">The SmartFishing AI Concept</div>', unsafe_allow_html=True)
        st.markdown("""
        **SmartFishing Med** is a decision-support app for recreational marine fishers in the Mediterranean, 
        combining local regulation databases with sustainability guidance to help everyday fishers make 
        better, legal, and more responsible decisions — directly from their smartphone or computer.

        #### 🔍 The Problem We Solve
        """)
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("""
            <div class="danger-card">
            <div class="card-title">❌ Current Pain Points</div>
            <div class="card-body">
            • Fishing rules scattered across government websites in complex legal language<br>
            • Recreational fishers unaware of protected species or closed seasons<br>
            • Risk of fines (up to €22,500 in France for serious violations)<br>
            • No easy tool combining regulations + sustainability + local conditions<br>
            • Fish stocks declining partly due to uninformed recreational pressure
            </div>
            </div>
            """, unsafe_allow_html=True)
        with col2:
            st.markdown("""
            <div class="ok-card">
            <div class="card-title">✅ What SmartFishing Does</div>
            <div class="card-body">
            • Centralises French & EU fishing rules in a simple interface<br>
            • Provides instant legal/sustainability checks by species + area<br>
            • Recommends best target species by season and location<br>
            • Uses plain language — no legal expertise required<br>
            • Promotes catch-and-release and sustainable practices
            </div>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("#### 🌊 Why the Mediterranean?")
        st.markdown("""
        The Mediterranean Sea is one of the world's most overfished regions, with 
        over 70% of commercial stocks fished beyond sustainable levels (FAO, 2022). 
        Recreational fishing accounts for an estimated **10–30%** of total catches 
        for some key species like sea bass and sea bream. Yet most recreational 
        fishers receive no formal training on regulations. SmartFishing targets 
        this gap — starting with the **Marseille / Provence-Alpes-Côte d'Azur** 
        region, home to 150,000+ recreational fishers.
        """)

    with tab2:
        st.markdown('<div class="section-title">Target User Segment</div>', unsafe_allow_html=True)

        col1, col2, col3 = st.columns(3)
        with col1:
            st.markdown("""
            <div class="info-card">
            <div class="card-title">👨‍👧 Primary Segment</div>
            <div class="card-body">
            <strong>Recreational shore & boat fishers</strong><br>
            • Age 25–65, mostly male<br>
            • Weekend / holiday fishing<br>
            • Own a rod or small boat<br>
            • Based in PACA & Occitanie<br>
            • Moderate tech literacy<br>
            • Motivated by compliance fear
            </div>
            </div>
            """, unsafe_allow_html=True)
        with col2:
            st.markdown("""
            <div class="info-card">
            <div class="card-title">🤿 Secondary Segment</div>
            <div class="card-body">
            <strong>Spearfishers & freedivers</strong><br>
            • Age 20–45<br>
            • High environmental awareness<br>
            • More rules apply to them<br>
            • Already use dive apps<br>
            • Willing to pay for quality tools<br>
            • Strong word-of-mouth networks
            </div>
            </div>
            """, unsafe_allow_html=True)
        with col3:
            st.markdown("""
            <div class="info-card">
            <div class="card-title">🎓 Tertiary Segment</div>
            <div class="card-body">
            <strong>Eco-conscious beginners</strong><br>
            • Age 18–35<br>
            • New to fishing<br>
            • Sustainability-driven<br>
            • Mobile-first users<br>
            • Influenced by social media<br>
            • No prior knowledge of rules
            </div>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("#### 📊 Market Size Estimate")
        col_a, col_b, col_c = st.columns(3)
        col_a.metric("Recreational fishers in France", "1.5 million", help="Source: FNP 2023")
        col_b.metric("Mediterranean region (TAM)", "~400,000", help="PACA + Occitanie + Corsica")
        col_c.metric("Serviceable segment (SAM)", "~80,000", help="Regular fishers with smartphones")

    with tab3:
        st.markdown('<div class="section-title">Competitive Positioning</div>', unsafe_allow_html=True)

        st.markdown("""
        <table class="comp-table">
            <tr>
                <th>Competitor / Alternative</th>
                <th>Type</th>
                <th>Strengths</th>
                <th>Weaknesses vs SmartFishing</th>
            </tr>
            <tr>
                <td>🐟 <strong>Fishbrain</strong></td>
                <td>Social + GPS app</td>
                <td>Large community, catch logging, spot maps</td>
                <td>No regulation checks, focused on freshwater & US/Nordic markets</td>
            </tr>
            <tr>
                <td>📱 <strong>iAngler</strong></td>
                <td>Tournament & log app</td>
                <td>Catch diary, tournament features</td>
                <td>No sustainability guidance, no Mediterranean rules</td>
            </tr>
            <tr>
                <td>🇫🇷 <strong>DPMA / Légipêche</strong></td>
                <td>Official government portal</td>
                <td>Authoritative source, always up to date</td>
                <td>Complex legal language, no planning tool, desktop-only format</td>
            </tr>
            <tr>
                <td>📖 <strong>Local fishing clubs</strong></td>
                <td>Community knowledge</td>
                <td>Local expertise, mentorship</td>
                <td>Not scalable, advice can be outdated or biased</td>
            </tr>
            <tr>
                <td>🌊 <strong>Navionics / C-MAP</strong></td>
                <td>Marine navigation</td>
                <td>Excellent charts, sonar maps</td>
                <td>Navigation only, no regulation or species database</td>
            </tr>
            <tr style="background:#e8f5e9 !important">
                <td>🎣 <strong>SmartFishing Med ✨</strong></td>
                <td><strong>Regulation + Sustainability app</strong></td>
                <td><strong>Mediterranean-specific, legal compliance, sustainability, beginner-friendly, free</strong></td>
                <td><em>Currently no real-time data; community features in roadmap</em></td>
            </tr>
        </table>
        """, unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("""
        <div class="info-card">
        <div class="card-title">📌 Positioning Statement</div>
        <div class="card-body">
        For recreational fishers in the Mediterranean who want to fish legally and responsibly, 
        <strong>SmartFishing Med</strong> is the only planning tool that combines French & EU fishing regulations, 
        sustainability ratings, and seasonal guidance in plain language — unlike government portals 
        (complex, inaccessible) or social fishing apps (entertainment-first, no compliance focus).
        </div>
        </div>
        """, unsafe_allow_html=True)

    with tab4:
        st.markdown('<div class="section-title">Value Proposition Canvas</div>', unsafe_allow_html=True)

        col1, col2 = st.columns(2)
        with col1:
            st.markdown("#### 😤 Customer Pains")
            pains = [
                ("😰", "Fear of accidental illegal fishing & fines"),
                ("😕", "Regulations hard to find and understand"),
                ("🐟", "Uncertainty about which species to target, when"),
                ("📍", "Unsure if a specific area is protected or restricted"),
                ("♻️", "Wanting to fish sustainably but not knowing how"),
            ]
            for icon, pain in pains:
                st.markdown(f'<div class="warn-card"><div class="card-body">{icon} {pain}</div></div>', unsafe_allow_html=True)

        with col2:
            st.markdown("#### 🎁 Our Gain Creators & Pain Relievers")
            gains = [
                ("✅", "Instant legal check for any species + area combination"),
                ("🗓️", "Seasonal planner shows what to fish this month"),
                ("🚦", "Clear green/yellow/red visual status — no law degree needed"),
                ("🌿", "Sustainability ratings help fishers make eco-conscious choices"),
                ("📲", "Free, accessible from any device, no account required"),
            ]
            for icon, gain in gains:
                st.markdown(f'<div class="ok-card"><div class="card-body">{icon} {gain}</div></div>', unsafe_allow_html=True)

        st.markdown("---")
        st.markdown("#### 🚀 Future Roadmap")
        roadmap = {
            "Phase 1 — MVP (Now)": "Static regulation database, trip planner, species checker",
            "Phase 2 — Q3 2025": "Real-time weather + sea conditions integration (Météo France API)",
            "Phase 3 — Q1 2026": "Community catch reporting, spot sharing (anonymised)",
            "Phase 4 — 2026+": "AI chatbot for complex regulation questions + mobile app",
        }
        for phase, desc in roadmap.items():
            st.markdown(f'<div class="info-card"><div class="card-title">🔵 {phase}</div><div class="card-body">{desc}</div></div>', unsafe_allow_html=True)

        st.markdown("---")
        st.markdown("""
        <div class="ok-card">
        <div class="card-title">💰 Monetisation Strategy</div>
        <div class="card-body">
        <strong>Freemium model:</strong> Core features free forever (regulations, basic planner).<br>
        <strong>Premium (€4.99/month):</strong> Advanced spot maps, offline mode, real-time alerts for regulation changes.<br>
        <strong>B2B:</strong> White-label version for fishing clubs, marine parks, and regional tourism boards.<br>
        <strong>Partnerships:</strong> Fishing gear brands (affiliate), marine conservation NGOs (grants).
        </div>
        </div>
        """, unsafe_allow_html=True)
