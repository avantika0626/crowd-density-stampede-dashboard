import os
import builtins
import shutil

# ---- Redirect lwcc's hardcoded /.lwcc path to a writable location on cloud servers ----
_LWCC_FROM = "/.lwcc"
_LWCC_TO = "/tmp/.lwcc"

def _redirect(path):
    path_str = str(path)
    if path_str.startswith(_LWCC_FROM):
        return _LWCC_TO + path_str[len(_LWCC_FROM):]
    return path_str

_original_mkdir = os.mkdir
os.mkdir = lambda path, *a, **k: _original_mkdir(_redirect(path), *a, **k)

_original_makedirs = os.makedirs
os.makedirs = lambda path, *a, **k: _original_makedirs(_redirect(path), *a, **k)

_original_isfile = os.path.isfile
os.path.isfile = lambda path: _original_isfile(_redirect(path))

_original_isdir = os.path.isdir
os.path.isdir = lambda path: _original_isdir(_redirect(path))

_original_exists = os.path.exists
os.path.exists = lambda path: _original_exists(_redirect(path))

_original_listdir = os.listdir
os.listdir = lambda path=".": _original_listdir(_redirect(path))

_original_stat = os.stat
os.stat = lambda path, *a, **k: _original_stat(_redirect(path), *a, **k)

_original_remove = os.remove
os.remove = lambda path, *a, **k: _original_remove(_redirect(path), *a, **k)

_original_rename = os.rename
os.rename = lambda src, dst, *a, **k: _original_rename(_redirect(src), _redirect(dst), *a, **k)

_original_replace = os.replace
os.replace = lambda src, dst, *a, **k: _original_replace(_redirect(src), _redirect(dst), *a, **k)

_original_move = shutil.move
shutil.move = lambda src, dst, *a, **k: _original_move(_redirect(src), _redirect(dst), *a, **k)

_original_open = builtins.open
def _patched_open(path, *a, **k):
    if isinstance(path, (str, os.PathLike)) and str(path).startswith(_LWCC_FROM):
        path = _redirect(path)
    return _original_open(path, *a, **k)
builtins.open = _patched_open

_original_os_open = os.open
def _patched_os_open(path, flags, mode=0o777, *a, **k):
    if isinstance(path, str) and path.startswith(_LWCC_FROM):
        path = _redirect(path)
    return _original_os_open(path, flags, mode, *a, **k)
os.open = _patched_os_open

os.makedirs(_LWCC_TO, exist_ok=True)
os.makedirs('/.lwcc/weights', exist_ok=True)
# ---- End redirect ----

import streamlit as st
import pandas as pd
from datetime import datetime
import streamlit.components.v1 as components

# Import modular components
from config.settings import VENUE_THRESHOLDS
from components.header import render_header
from components.sidebar import render_sidebar
from components.telemetry_views import render_telemetry_view
from core.detector import analyze_photo
from services.exporter import generate_pdf_report
from services.analytics import get_confidence_score, calculate_flow_velocity, get_ai_recommendations

# Set page config
st.set_page_config(
    page_title="Crowd Density & Stampede Risk Dashboard",
    layout="wide"
)

# Render navigation and sidebar controls
controls = render_sidebar()
selected_view = controls["selected_view"]
show_density_numbers = controls["show_density_numbers"]
show_zone_borders = controls["show_zone_borders"]
show_safe_path_arrows = controls["show_safe_path_arrows"]
show_plotly = controls["show_plotly"]
include_confidence = controls["include_confidence"]
theme = controls["theme"]

# Initialize Session State History
if 'analysis_history' not in st.session_state:
    st.session_state.analysis_history = []

# Theme-dependent text and highlight colors
if theme == "Dark Mode":
    text_color = "#ffffff"
    sub_text_style = "color: #10b981; font-weight: 700; font-size: 1.4rem;"
else:
    text_color = "#0f172a"
    sub_text_style = "color: #047857; font-weight: 700; font-size: 1.4rem;"

# Render the page header
render_header(theme, text_color, sub_text_style)
st.divider()

# Generous space before the upload box
st.markdown("<br><br>", unsafe_allow_html=True)

# ---------- File Uploader (Main Panel below Heading) ----------
uploaded_files = st.file_uploader(
    "Upload crowd snapshots:",
    type=["jpg", "jpeg", "png"], accept_multiple_files=True
)

st.markdown("<br>", unsafe_allow_html=True)

# ---------- Analysis Settings (Below Uploader) ----------
st.markdown("### Analysis Settings")
set_col1, set_col2, set_col3 = st.columns(3)

# Default to Concert/Festival threshold settings
thresholds = VENUE_THRESHOLDS["Concert / Festival"]

with set_col1:
    safe_limit = st.number_input("Safe Capacity Limit (People)", min_value=1, value=400)
with set_col2:
    total_area_m2 = st.number_input("Monitored Venue Area (sq. meters)", min_value=10.0, value=120.0, step=10.0)
with set_col3:
    grid_size = st.slider("Zone Grid Resolution (NxN)", min_value=2, max_value=5, value=3)

# ---------- Dynamic CSS Style Injection ----------
if theme == "Dark Mode":
    bg_style = """
    background-color: #05080c !important;
    background-image: radial-gradient(rgba(16, 185, 129, 0.18) 1.5px, transparent 0) !important;
    background-size: 14px 14px !important;
    background-position: 0 0 !important;
    """
        
    st.markdown(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;700&display=swap');
    
    html, body, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {{
        {bg_style}
        color: #e2e8f0 !important;
        font-family: 'Outfit', sans-serif !important;
    }}
    [data-testid="stSidebar"] {{
        background-color: #171c26 !important;
        border-right: 1px solid #2d3748 !important;
    }}
    div[data-testid="stMetric"] {{
        background-color: #1a202c !important;
        border: 1px solid #2d3748 !important;
        border-radius: 10px !important;
        padding: 15px !important;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.2) !important;
    }}
    div[data-testid="stMetricValue"] {{
        color: #ffffff !important;
        font-size: 1.8rem !important;
        font-weight: 700 !important;
    }}
    div[data-testid="stMetricLabel"] {{
        color: #cbd5e0 !important;
        font-size: 0.95rem !important;
    }}
    h1, h2, h3, h4, h5, h6 {{
        color: #ffffff !important;
        font-family: 'Outfit', sans-serif !important;
    }}
    button[data-baseweb="tab"] {{
        color: #a0aec0 !important;
        background-color: transparent !important;
        font-weight: 600 !important;
    }}
    button[data-baseweb="tab"][aria-selected="true"] {{
        color: #10b981 !important;
        border-bottom-color: #10b981 !important;
    }}
    
    /* Styled Clickable Cards for Radio options (FIRST radio widget ONLY) */
    div[data-testid="stRadio"]:first-of-type [role="radiogroup"] {{
        display: flex !important;
        flex-direction: column !important;
        gap: 8px !important;
    }}
    div[data-testid="stRadio"]:first-of-type [role="radiogroup"] label {{
        background-color: #1b2230 !important;
        border: 1px solid #2d3748 !important;
        border-radius: 8px !important;
        padding: 12px 20px !important;
        margin: 0 !important;
        display: flex !important;
        flex-direction: row !important;
        justify-content: flex-start !important;
        align-items: center !important;
        gap: 14px !important;
        cursor: pointer !important;
        width: 100% !important;
        transition: all 0.2s ease !important;
    }}
    div[data-testid="stRadio"]:first-of-type [role="radiogroup"] label:hover {{
        background-color: #242f42 !important;
        border-color: #4a5568 !important;
    }}
    div[data-testid="stRadio"]:first-of-type [role="radiogroup"] label:has(input:checked) {{
        border-color: #10b981 !important;
        background-color: rgba(16, 185, 129, 0.1) !important;
        color: #10b981 !important;
        font-weight: 600 !important;
    }}
    
    /* Perfect vertical alignment for markdown label strings inside first radio container */
    div[data-testid="stRadio"]:first-of-type [role="radiogroup"] label div[data-testid="stMarkdownContainer"] {{
        margin-left: 0 !important;
        padding-left: 0 !important;
        display: flex !important;
        align-items: center !important;
    }}
    </style>
    """, unsafe_allow_html=True)
else:
    bg_style = """
    background-color: #f8fafc !important;
    background-image: radial-gradient(rgba(4, 120, 87, 0.12) 1.5px, transparent 0) !important;
    background-size: 14px 14px !important;
    background-position: 0 0 !important;
    """
        
    st.markdown(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;700&display=swap');
    
    html, body, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {{
        {bg_style}
        color: #000000 !important;
        font-family: 'Outfit', sans-serif !important;
    }}
    [data-testid="stSidebar"] {{
        background-color: #ffffff !important;
        border-right: 1px solid #e2e8f0 !important;
    }}
    
    /* Explicitly force black text for settings labels, headings, checkbox texts, and sidebar elements in Light Mode */
    h1, h2, h3, h4, h5, h6,
    [data-testid="stSidebar"] *,
    .stCheckbox label span,
    .stRadio label,
    div[data-testid="stMarkdownContainer"] p,
    [data-testid="stWidgetLabel"] p,
    label {{
        color: #000000 !important;
    }}
    
    /* Style file uploader dropzone and its button in Light Mode */
    [data-testid="stFileUploaderDropzone"] {{
        background-color: #ffffff !important;
        border: 1px dashed #cbd5e1 !important;
    }}
    [data-testid="stFileUploaderDropzone"] button {{
        background-color: #f1f5f9 !important;
        border: 1px solid #cbd5e1 !important;
    }}
    [data-testid="stFileUploader"] button,
    [data-testid="stFileUploader"] button *,
    [data-testid="stFileUploaderDropzone"] button,
    [data-testid="stFileUploaderDropzone"] button *,
    [data-testid="stFileUploaderDropzone"] label,
    [data-testid="stFileUploaderDropzone"] p,
    [data-testid="stFileUploaderDropzone"] span,
    [data-testid="stFileUploaderDropzone"] svg {{
        color: #000000 !important;
        fill: #000000 !important;
    }}
    
    /* Force download buttons text and icon to be white in Light Mode */
    div[data-testid="stDownloadButton"] button,
    div[data-testid="stDownloadButton"] button * {{
        color: #ffffff !important;
        fill: #ffffff !important;
    }}
    
    div[data-testid="stMetric"] {{
        background-color: #ffffff !important;
        border: 1px solid #e2e8f0 !important;
        border-radius: 10px !important;
        padding: 15px !important;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05) !important;
    }}
    div[data-testid="stMetricValue"] {{
        color: #000000 !important;
        font-size: 1.8rem !important;
        font-weight: 700 !important;
    }}
    div[data-testid="stMetricLabel"] {{
        color: #475569 !important;
        font-size: 0.95rem !important;
    }}
    button[data-baseweb="tab"] {{
        color: #475569 !important;
        background-color: transparent !important;
        font-weight: 600 !important;
    }}
    button[data-baseweb="tab"][aria-selected="true"] {{
        color: #10b981 !important;
        border-bottom-color: #10b981 !important;
    }}
    
    /* Styled Clickable Cards for Radio options - Light Mode (FIRST radio widget ONLY) */
    div[data-testid="stRadio"]:first-of-type [role="radiogroup"] {{
        display: flex !important;
        flex-direction: column !important;
        gap: 8px !important;
    }}
    div[data-testid="stRadio"]:first-of-type [role="radiogroup"] label {{
        background-color: #ffffff !important;
        border: 1px solid #cbd5e1 !important;
        color: #000000 !important;
        border-radius: 8px !important;
        padding: 12px 20px !important;
        margin: 0 !important;
        display: flex !important;
        flex-direction: row !important;
        justify-content: flex-start !important;
        align-items: center !important;
        gap: 14px !important;
        cursor: pointer !important;
        width: 100% !important;
        transition: all 0.2s ease !important;
    }}
    div[data-testid="stRadio"]:first-of-type [role="radiogroup"] label:hover {{
        background-color: #f8fafc !important;
        border-color: #94a3b8 !important;
    }}
    div[data-testid="stRadio"]:first-of-type [role="radiogroup"] label:has(input:checked) {{
        border-color: #10b981 !important;
        background-color: rgba(16, 185, 129, 0.08) !important;
        color: #10b981 !important;
        font-weight: 600 !important;
    }}
    
    /* Make sure selected radio options in cards have green text */
    div[data-testid="stRadio"]:first-of-type [role="radiogroup"] label:has(input:checked) *,
    div[data-testid="stRadio"]:first-of-type [role="radiogroup"] label:has(input:checked) div[data-testid="stMarkdownContainer"] p {{
        color: #10b981 !important;
    }}
    
    /* Perfect vertical alignment for markdown label strings inside first radio container - Light Mode */
    div[data-testid="stRadio"]:first-of-type [role="radiogroup"] label div[data-testid="stMarkdownContainer"] {{
        margin-left: 0 !important;
        padding-left: 0 !important;
        display: flex !important;
        align-items: center !important;
    }}
    </style>
    """, unsafe_allow_html=True)

# ---------- Process analysis and show outputs ----------
if uploaded_files:
    results = []
    
    # Progress indicator
    progress_bar = st.progress(0)
    for idx, f in enumerate(uploaded_files):
        try:
            r = analyze_photo(f, grid_size, thresholds, total_area_m2, 
                              show_density_numbers, show_zone_borders, show_safe_path_arrows)
            results.append(r)
        except Exception as e:
            st.error(f"Inference error on {f.name}: {str(e)}")
            st.stop()
        progress_bar.progress((idx + 1) / len(uploaded_files))
    progress_bar.empty()

    # Append to History Log
    for r in results:
        if not any(h['name'] == r['name'] and h['count'] == r['count'] for h in st.session_state.analysis_history):
            st.session_state.analysis_history.append({
                'name': r['name'],
                'timestamp': datetime.now(),
                'count': r['count'],
                'max_risk': r['highest_zone']['tier']
            })

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("### Analysis Results")

    # Render results in tabs for each uploaded image
    img_names = [r['name'] for r in results]
    if len(results) > 1 and selected_view in ["AI Insights", "Exit Guidance"]:
        img_names.append("Dynamics Trend")
        
    image_tabs = st.tabs(img_names)

    for idx, r in enumerate(results):
        with image_tabs[idx]:
            percentage_full = (r["count"] / safe_limit) * 100
            confidence = get_confidence_score(r["density_map"])

            # Common Hero KPI row
            if include_confidence:
                h1, h2, h3, h4 = st.columns(4)
                h1.metric("Estimated Headcount", f"{r['count']:.0f} people")
                h2.metric("Capacity Used", f"{percentage_full:.1f}%")
                h3.metric("Highest Zone Status", f"({r['highest_zone']['row']},{r['highest_zone']['col']})", r['highest_zone']['tier'])
                h4.metric("Model Confidence", f"{confidence:.1f}%")
            else:
                h1, h2, h3 = st.columns(3)
                h1.metric("Estimated Headcount", f"{r['count']:.0f} people")
                h2.metric("Capacity Used", f"{percentage_full:.1f}%")
                h3.metric("Highest Zone Status", f"({r['highest_zone']['row']},{r['highest_zone']['col']})", r['highest_zone']['tier'])

            # Handle Audio Alarm
            if r["highest_zone"]["tier"] == "Critical":
                components.html(
                    """
                    <audio autoplay>
                        <source src="https://www.soundjay.com/button/sounds/alarm-01.mp3" type="audio/mpeg">
                    </audio>
                    """,
                    height=0, width=0
                )
                st.error("CRITICAL RISK DETECTED: localized density exceedances observed.")

            # Display image inside the allocated centered area
            col_space1, col_img_container, col_space2 = st.columns([1.2, 2.0, 1.2])
            with col_img_container:
                st.image(r["annotated_rgb"], caption="Live Camera Feed & Routing Vectors", use_container_width=True)

            st.markdown("<br>", unsafe_allow_html=True)
            st.divider()

            # Dynamic View Telemetry Data
            render_telemetry_view(selected_view, r, show_plotly, percentage_full, safe_limit, 
                                  thresholds, total_area_m2, grid_size, idx)

            st.divider()
            
            # Export controls
            col_ex1, col_ex2 = st.columns(2)
            with col_ex1:
                zone_data = []
                for z in r["zones"]:
                    zone_data.append({
                        'Zone Row': z['row'],
                        'Zone Col': z['col'],
                        'Estimated Headcount': z['density'],
                        'Density (People/m2)': z['density_per_m2'],
                        'Assessed Risk Level': z['tier']
                    })
                df = pd.DataFrame(zone_data)
                csv = df.to_csv(index=False).encode('utf-8')
                st.download_button(
                    label="Download Zone Density Breakdown (CSV)",
                    data=csv,
                    file_name=f"crowd_analysis_{r['name']}_{datetime.now().strftime('%Y%m%d_%H%M')}.csv",
                    mime="text/csv",
                    key=f"csv_btn_{idx}",
                    use_container_width=True
                )
            with col_ex2:
                try:
                    single_pdf_bytes = generate_pdf_report([r], safe_limit, grid_size)
                    st.download_button(
                        label="Export Report for this snapshot (PDF)",
                        data=single_pdf_bytes,
                        file_name=f"report_{r['name']}.pdf",
                        mime="application/pdf",
                        key=f"pdf_btn_{idx}",
                        use_container_width=True
                    )
                except Exception:
                    pass

            with st.expander("Complete Zone Density Breakdown"):
                for z in sorted(r["zones"], key=lambda z: -z["density"]):
                    st.write(f"Zone ({z['row']},{z['col']}) &mdash; Risk: **{z['tier']}** &mdash; Headcount: **{z['density']:.1f}** &mdash; Density: **{z['density_per_m2']:.2f} people/m²**")

    # Flow Dynamics Tab for multiple files
    if len(results) > 1 and selected_view in ["AI Insights", "Exit Guidance"]:
        with image_tabs[-1]:
            st.subheader("Crowd Flow Velocity & Inflow Estimation")
            time_elapsed_min = st.selectbox(
                "Select time interval elapsed between snapshots:",
                options=[5, 15, 30, 60],
                format_func=lambda x: f"{x} minutes"
            )
            for i_trans in range(len(results) - 1):
                before, after = results[i_trans], results[i_trans + 1]
                st.markdown(f"#### Timeline Transition: {before['name']} &rarr; {after['name']}")
                
                velocity_res = calculate_flow_velocity(before["zones"], after["zones"], time_elapsed_min)
                
                col_tr_left, col_tr_right = st.columns(2)
                with col_tr_left:
                    st.markdown("**Zone Status Transitions:**")
                    for v in velocity_res:
                        st.markdown(
                            f"Zone ({v['row']},{v['col']}): rate: **{v['rate']:.2f} people/min** &mdash; {v['status']}",
                            unsafe_allow_html=True
                        )
                with col_tr_right:
                    st.markdown("**Transition Safety Assessment:**")
                    recs_trans = get_ai_recommendations(after["zones"], velocity_results=velocity_res)
                    for rec in recs_trans:
                        st.info(rec)
                st.divider()