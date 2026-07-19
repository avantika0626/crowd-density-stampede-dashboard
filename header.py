import streamlit as st

def render_header(theme, text_color, sub_text_style):
    if theme == "Dark Mode":
        header_bg = """
        background-image: radial-gradient(rgba(16, 185, 129, 0.18) 1.5px, transparent 0) !important;
        background-size: 14px 14px !important;
        """
    else:
        header_bg = """
        background-image: radial-gradient(rgba(4, 120, 87, 0.12) 1.5px, transparent 0) !important;
        background-size: 14px 14px !important;
        """

    st.markdown(
        f"<div style='text-align: center; padding-top: 60px; padding-bottom: 50px; margin-bottom: 20px; {header_bg}'>"
        f"<h1 style='font-size: 3.8rem; font-weight: 800; line-height: 1.15; color: {text_color}; font-family: \"Outfit\", sans-serif; letter-spacing: -1px; margin-bottom: 15px;'>"
        f"Crowd Density & Stampede Risk Dashboard"
        f"</h1>"
        f"<p style='{sub_text_style} margin: 0 auto; max-width: 750px; line-height: 1.5;'>"
        f"The complete platform to prevent crowd disasters."
        f"</p>"
        f"</div>",
        unsafe_allow_html=True
    )
