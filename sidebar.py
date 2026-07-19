import streamlit as st

def render_sidebar():
    # 1. Navigation Panel
    with st.sidebar:
        st.markdown("## Analysis Center")
        selected_view = st.radio(
            "Select Page Label", 
            ["Risk by Area", "Crowd Heatmap", "Exit Guidance", "Capacity Status", "AI Insights"], 
            label_visibility="collapsed"
        )

    # 2. Display Settings Panel
    with st.sidebar:
        st.markdown("---")
        st.markdown("## Display Settings")
        show_density_numbers = st.checkbox("Show Density Numbers", value=True)
        show_zone_borders = st.checkbox("Show Zone Borders", value=True)
        show_safe_path_arrows = st.checkbox("Show Safe Path Arrows", value=True)
        show_plotly = st.checkbox("Show Interactive Plotly Map", value=True)
        include_confidence = st.checkbox("Include Confidence Indicator", value=True)
        
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("### Theme")
        theme = st.radio(
            "Theme Style Selector",
            ["Dark Mode", "Light Mode"],
            label_visibility="collapsed"
        )

    return {
        "selected_view": selected_view,
        "show_density_numbers": show_density_numbers,
        "show_zone_borders": show_zone_borders,
        "show_safe_path_arrows": show_safe_path_arrows,
        "show_plotly": show_plotly,
        "include_confidence": include_confidence,
        "theme": theme
    }
