import streamlit as st
import requests
import math

# ---------------------------------
# CONFIG
# ---------------------------------
BACKEND_URL = "http://127.0.0.1:8000"

st.set_page_config(page_title="AI Skill Gap Analyzer", layout="wide", page_icon="🎯")

# ---------------------------------
# CSS
# ---------------------------------
def inject_css():
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;700;800&display=swap');
    html, body, [class*="css"] { font-family: 'DM Sans', sans-serif !important; }
    .stApp {
        background: linear-gradient(135deg, #e0f2fe 0%, #f0fdf4 55%, #fef9c3 100%) !important;
    }
    #MainMenu, footer, header { visibility: hidden; }
    .block-container {
        padding-top: 2.5rem !important;
        padding-left: 2rem !important;
        padding-right: 2rem !important;
        max-width: 960px !important;
    }
    div[data-testid="stSelectbox"] label {
        font-size: 13px !important; font-weight: 700 !important; color: #6366f1 !important;
    }
    div[data-testid="stSelectbox"] > div > div {
        border-radius: 12px !important; border: 1.5px solid #e5e7eb !important;
        background: white !important; font-size: 14px !important;
    }
    div[data-testid="stFileUploader"] label {
        font-size: 13px !important; font-weight: 700 !important; color: #6366f1 !important;
    }
    div[data-testid="stFileUploaderDropzone"] {
        border-radius: 12px !important; border: 1.5px dashed #cbd5e1 !important;
        background: #f8faff !important;
    }
    div[data-testid="stButton"] > button {
        background: linear-gradient(90deg, #6366f1, #818cf8) !important;
        color: white !important; border: none !important; border-radius: 14px !important;
        padding: 12px 30px !important; font-size: 16px !important; font-weight: 700 !important;
        font-family: 'DM Sans', sans-serif !important;
        box-shadow: 0 4px 14px rgba(99,102,241,0.3) !important;
        transition: opacity 0.2s !important;
    }
    div[data-testid="stButton"] > button:hover { opacity: 0.88 !important; }
    div[data-testid="column"] { padding: 0 6px !important; }
    </style>
    """, unsafe_allow_html=True)

inject_css()

# ---------------------------------
# CONSTANTS
# ---------------------------------
CARD = (
    "background:#ffffff;"
    "border-radius:20px;"
    "padding:26px 30px;"
    "box-shadow:0 4px 28px rgba(0,0,0,0.08);"
    "margin-bottom:18px;"
)

# ---------------------------------
# HTML HELPERS
# ---------------------------------
def tag(label, bg):
    style = (
        "display:inline-block;padding:5px 14px;margin:4px;"
        f"border-radius:20px;font-size:13px;font-weight:500;color:#374151;background:{bg};"
    )
    return f"<span style='{style}'>{label}</span>"

def tags_row(skills, bg):
    if not skills:
        return "<p style='color:#9ca3af;font-size:13px;margin:0;'>None</p>"
    return "".join(tag(s, bg) for s in skills)

def sec_title(icon, text, color="#1e293b"):
    return (
        f"<p style='font-size:15px;font-weight:700;color:{color};"
        f"margin:0 0 14px 0;'>{icon}&nbsp;{text}</p>"
    )

def metric_box(label, value, val_color, border_color):
    return (
        f"<div style='flex:1;min-width:120px;background:#f9fafb;"
        f"border-radius:16px;padding:20px 24px;border:1.5px solid {border_color};"
        f"display:flex;flex-direction:column;gap:6px;'>"
        f"<span style='font-size:11px;font-weight:700;text-transform:uppercase;"
        f"letter-spacing:0.7px;color:#9ca3af;'>{label}</span>"
        f"<span style='font-size:38px;font-weight:800;line-height:1;color:{val_color};'>{value}</span>"
        f"</div>"
    )

def badge(text, bg, color):
    return (
        f"<span style='display:inline-block;padding:3px 10px;border-radius:8px;"
        f"font-size:12px;font-weight:500;background:{bg};color:{color};margin-right:6px;'>{text}</span>"
    )

def internship_card_html(rec):
    return (
        f"<div style='background:#f0fdf4;border:1px solid #bbf7d0;"
        f"border-radius:14px;padding:18px 22px;margin-bottom:14px;'>"
        f"<div style='font-weight:700;font-size:15px;color:#1e293b;margin-bottom:8px;'>"
        f"&#128188;&nbsp;{rec['role']}&nbsp;"
        f"{badge(rec['mode'], '#dcfce7', '#16a34a')}"
        f"</div>"
        f"<p style='font-size:13px;color:#475569;margin:0;'>{rec['reason']}</p>"
        f"</div>"
    )

# ---------------------------------
# PIE CHART SVG
# ---------------------------------
def pie_chart_svg(matched, missing):
    total = matched + missing
    if total == 0:
        return ""
    matched_pct = round((matched / total) * 100, 1)
    missing_pct = round((missing / total) * 100, 1)
    cx, cy, r = 70, 70, 62

    def polar(deg, radius=r):
        a = math.radians(deg - 90)
        return cx + radius * math.cos(a), cy + radius * math.sin(a)

    matched_angle = (matched / total) * 360
    missing_angle = 360 - matched_angle
    x1, y1   = polar(0)
    x2, y2   = polar(matched_angle)
    large1    = 1 if matched_angle > 180 else 0
    p_matched = f"M {cx} {cy} L {x1:.2f} {y1:.2f} A {r} {r} 0 {large1} 1 {x2:.2f} {y2:.2f} Z"
    large2    = 1 if missing_angle > 180 else 0
    p_missing = f"M {cx} {cy} L {x2:.2f} {y2:.2f} A {r} {r} 0 {large2} 1 {x1:.2f} {y1:.2f} Z"
    lx1, ly1  = polar(matched_angle / 2, r * 0.62)
    lx2, ly2  = polar(matched_angle + missing_angle / 2, r * 0.62)
    m_label = (
        f"<text x='{lx1:.1f}' y='{ly1:.1f}' text-anchor='middle' dominant-baseline='middle' "
        f"fill='white' font-size='11' font-weight='700'>{matched_pct}%</text>"
        if matched_pct >= 8 else ""
    )
    mi_label = (
        f"<text x='{lx2:.1f}' y='{ly2:.1f}' text-anchor='middle' dominant-baseline='middle' "
        f"fill='white' font-size='11' font-weight='700'>{missing_pct}%</text>"
        if missing_pct >= 8 else ""
    )
    return (
        "<div style='display:flex;flex-direction:column;align-items:center;padding:8px 24px;'>"
        "<svg width='140' height='140' viewBox='0 0 140 140'>"
        f"<path d='{p_matched}' fill='#22c55e' opacity='0.92'/>"
        f"<path d='{p_missing}' fill='#ef4444' opacity='0.92'/>"
        f"{m_label}{mi_label}"
        "</svg>"
        "<div style='display:flex;gap:20px;margin-top:10px;'>"
        f"<div style='display:flex;flex-direction:column;align-items:center;gap:2px;'>"
        f"<span style='color:#22c55e;font-weight:800;font-size:18px;'>{matched_pct}%</span>"
        f"<span style='color:#6b7280;font-size:11px;font-weight:600;'>&#9679; Matched</span></div>"
        "<div style='width:1px;background:#e5e7eb;'></div>"
        f"<div style='display:flex;flex-direction:column;align-items:center;gap:2px;'>"
        f"<span style='color:#ef4444;font-weight:800;font-size:18px;'>{missing_pct}%</span>"
        f"<span style='color:#6b7280;font-size:11px;font-weight:600;'>&#9679; Missing</span></div>"
        "</div></div>"
    )

# ---------------------------------
# LOAD JOB ROLES FROM BACKEND
# ---------------------------------
try:
    job_list = requests.get(f"{BACKEND_URL}/jobs", timeout=5).json()
except Exception:
    st.markdown(
        f"<div style='{CARD}max-width:560px;margin:80px auto;text-align:center;'>"
        "<p style='font-size:28px;margin:0 0 8px;'>&#9888;&#65039;</p>"
        "<p style='color:#ef4444;font-weight:700;font-size:16px;margin:0 0 6px;'>Backend not running</p>"
        "<p style='color:#6b7280;margin:0;'>Please start your FastAPI server at http://127.0.0.1:8000</p>"
        "</div>",
        unsafe_allow_html=True,
    )
    st.stop()

# ---------------------------------
# SESSION STATE
# ---------------------------------
for k, v in [
    ("page", "home"),
    ("result", None),
    ("selected_job", ""),
    ("file_name", ""),
    ("course_levels", {}),
]:
    if k not in st.session_state:
        st.session_state[k] = v


# =============================================================================
# PAGE 1 — HOME
# =============================================================================
def page_home():
    st.markdown(
        "<div style='text-align:center;margin-bottom:32px;'>"
        "<div style='display:inline-flex;background:#3b82f6;border-radius:16px;"
        "padding:10px 16px;margin-bottom:16px;'>"
        "<span style='font-size:30px;'>&#127919;</span></div>"
        "<h1 style='font-size:38px;font-weight:800;color:#0f172a;"
        "letter-spacing:-1px;margin:0 0 12px;'>AI-Based Resume Skill Gap Analyzer</h1>"
        "<p style='font-size:16px;color:#64748b;max-width:520px;"
        "margin:0 auto;line-height:1.6;'>"
        "Upload your resume and select your target job role to instantly discover "
        "your skill gaps. Get personalized course and internship recommendations "
        "to bridge those gaps.</p>"
        "</div>",
        unsafe_allow_html=True,
    )

    st.markdown(f"<div style='{CARD}'>", unsafe_allow_html=True)
    col1, col2 = st.columns(2)
    with col1:
        selected_job = st.selectbox(
            "Select Target Job Role",
            [""] + job_list,
            format_func=lambda x: "Choose a role..." if x == "" else x,
        )
    with col2:
        uploaded_file = st.file_uploader(
            "Upload Resume (PDF/Image)",
            type=["pdf", "png", "jpg", "jpeg"],
        )
    st.markdown("</div>", unsafe_allow_html=True)

    _, btn_col, _ = st.columns([2, 2, 2])
    with btn_col:
        if st.button("✨  Analyze Resume", use_container_width=True):
            if not selected_job:
                st.warning("Please select a job role.")
            elif uploaded_file is None:
                st.warning("Please upload a resume.")
            else:
                with st.spinner("Analyzing your resume..."):
                    try:
                        response = requests.post(
                            f"{BACKEND_URL}/analyze",
                            files={"file": uploaded_file},
                            data={"job_title": selected_job},
                        )
                        if response.status_code == 200:
                            st.session_state.result        = response.json()
                            st.session_state.page          = "results"
                            st.session_state.selected_job  = selected_job
                            st.session_state.file_name     = uploaded_file.name
                            st.session_state.course_levels = {}
                            st.rerun()
                        else:
                            st.error(f"Backend error {response.status_code}: {response.text}")
                    except Exception as e:
                        st.error(f"Connection error: {e}")


# =============================================================================
# PAGE 2 — ANALYSIS RESULTS
# =============================================================================
def page_results():
    result = st.session_state.result

    if st.button("← Back to Analyzer"):
        st.session_state.page   = "home"
        st.session_state.result = None
        st.rerun()

    st.markdown(
        f"<h2 style='font-weight:800;font-size:28px;color:#1e293b;margin:4px 0 4px;'>"
        f"Analysis Results</h2>"
        f"<p style='font-size:13px;color:#64748b;margin:0 0 20px;'>"
        f"Target role:&nbsp;<strong style='color:#6366f1;'>{st.session_state.selected_job}</strong>"
        f"&nbsp;&middot;&nbsp;Resume:&nbsp;<strong>{st.session_state.file_name}</strong></p>",
        unsafe_allow_html=True,
    )

    matched_n = len(result["matched_skills"])
    missing_n = len(result["missing_skills"])
    gap_pct   = result["gap_percentage"]

    # Metrics + Pie
    st.markdown(
        f"<div style='{CARD}'>"
        "<div style='display:flex;gap:14px;align-items:center;flex-wrap:wrap;'>"
        f"{metric_box('Matched Skills', matched_n, '#22c55e', '#22c55e44')}"
        f"{metric_box('Missing Skills', missing_n, '#ef4444', '#ef444444')}"
        f"{metric_box('Skill Gap',      f'{gap_pct}%', '#f59e0b', '#f59e0b44')}"
        f"{pie_chart_svg(matched_n, missing_n)}"
        "</div></div>",
        unsafe_allow_html=True,
    )

    # Detected | Missing side by side
    col1, col2 = st.columns(2)
    with col1:
        st.markdown(
            f"<div style='{CARD}'>"
            f"{sec_title('&#9989;', 'Detected Skills')}"
            f"<div>{tags_row(result['detected_resume_skills'], '#dbeafe')}</div>"
            "</div>",
            unsafe_allow_html=True,
        )
    with col2:
        st.markdown(
            f"<div style='{CARD}'>"
            f"{sec_title('&#10060;', 'Missing Skills', '#dc2626')}"
            f"<div>{tags_row(result['missing_skills'], '#fee2e2')}</div>"
            "</div>",
            unsafe_allow_html=True,
        )

    # Required Skills full-width
    st.markdown(
        f"<div style='{CARD}'>"
        f"{sec_title('&#128203;', 'Required Skills', '#0369a1')}"
        f"<div>{tags_row(result['required_skills'], '#dcfce7')}</div>"
        "</div>",
        unsafe_allow_html=True,
    )

    st.markdown("<br>", unsafe_allow_html=True)

    _, btn_col, _ = st.columns([2, 3, 2])
    with btn_col:
        if st.button("📚  View Course Recommendations →", use_container_width=True):
            st.session_state.page = "recommendations"
            st.rerun()


# =============================================================================
# PAGE 3 — COURSE RECOMMENDATIONS + INTERNSHIPS
# =============================================================================
def page_recommendations():
    result = st.session_state.result

    if st.button("← Back to Analysis Results"):
        st.session_state.page = "results"
        st.rerun()

    st.markdown(
        "<h2 style='font-weight:800;font-size:28px;color:#1e293b;margin:4px 0 16px;'>"
        "&#127891; Course Recommendations</h2>",
        unsafe_allow_html=True,
    )

    # ── Courses grouped by platform ───────────────────────────────────────────
    courses = [r for r in result["recommendations"] if r["type"] == "course"]

    if not courses:
        st.info("No course recommendations returned by the backend.")
    else:
        # Group by platform preserving order
        platforms = {}
        for i, rec in enumerate(courses):
            platform = rec.get("platform", "Other")
            if platform not in platforms:
                platforms[platform] = []
            platforms[platform].append((i, rec))

        for platform, course_list in platforms.items():

            # Open platform card
            st.markdown(
                f"<div style='background:#ffffff;border:1.5px solid #e0e7ef;"
                f"border-radius:20px;padding:24px 28px;margin-bottom:20px;"
                f"box-shadow:0 4px 20px rgba(0,0,0,0.07);'>",
                unsafe_allow_html=True,
            )

            # Platform name header
            st.markdown(
                f"<div style='font-size:18px;font-weight:800;color:#6366f1;margin-bottom:4px;'>"
                f"🎓&nbsp;{platform}</div>"
                f"<hr style='border:none;border-top:1.5px solid #e0e7ef;margin:12px 0 16px;'>",
                unsafe_allow_html=True,
            )

            # Each course row — no buttons, explanation always visible
            for i, rec in course_list:
                desc = rec.get("reason") or "No description available."
                st.markdown(
                    f"<div style='margin-bottom:4px;'>"
                    f"<div style='font-weight:600;font-size:14px;color:#1e293b;margin-bottom:6px;'>"
                    f"&#128216;&nbsp;{rec['course_name']}</div>"
                    f"<div style='background:linear-gradient(135deg,#eff6ff,#f5f3ff);"
                    f"border-left:4px solid #6366f1;border-radius:0 10px 10px 0;"
                    f"padding:12px 16px;font-size:13px;color:#1e40af;line-height:1.6;'>"
                    f"{desc}</div>"
                    f"</div>"
                    f"<hr style='border:none;border-top:1px solid #f1f5f9;margin:14px 0;'>",
                    unsafe_allow_html=True,
                )
            # Close platform card
            st.markdown("</div>", unsafe_allow_html=True)

    # ── Internships ───────────────────────────────────────────────────────────
    internships = [r for r in result["recommendations"] if r["type"] == "internship"]

    if internships:
        st.markdown("---")
        st.markdown(
            "<h2 style='font-weight:800;font-size:24px;color:#1e293b;margin:16px 0 16px;'>"
            "&#128188; Internship Recommendations</h2>",
            unsafe_allow_html=True,
        )
        for rec in internships:
            st.markdown(internship_card_html(rec), unsafe_allow_html=True)


# =============================================================================
# ROUTER
# =============================================================================
if st.session_state.page == "home":
    page_home()
elif st.session_state.page == "results" and st.session_state.result:
    page_results()
elif st.session_state.page == "recommendations" and st.session_state.result:
    page_recommendations()
else:
    st.session_state.page = "home"
    st.rerun()