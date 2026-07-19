import streamlit as st
from services.analytics import get_plotly_heatmap, run_what_if_scenario, get_ai_recommendations

def render_telemetry_view(selected_view, r, show_plotly, percentage_full, safe_limit, thresholds, total_area_m2, grid_size, idx):
    if selected_view == "Risk by Area":
        st.markdown("### Risk by Area Details")
        for z in sorted(r["zones"], key=lambda z: -z["density"]):
            st.markdown(
                f"Zone **({z['row']},{z['col']})** &mdash; "
                f"Density: **{z['density_per_m2']:.2f} people/m²** &mdash; "
                f"Risk Level: **{z['tier']}**"
            )
        
    elif selected_view == "Crowd Heatmap":
        st.markdown("### Crowd Heatmap View")
        if show_plotly:
            plotly_fig = get_plotly_heatmap(r, grid_size)
            st.plotly_chart(plotly_fig, use_container_width=True)
        else:
            st.info("Interactive Plotly Map is disabled in Display Settings.")
        
    elif selected_view == "Exit Guidance":
        st.markdown("### Redirect Guidance Vectors")
        st.markdown(
            f"**Primary Safe Vector (Solid White Arrow):**<br>"
            f"Redirect flow from high-density Zone **({r['highest_zone']['row']},{r['highest_zone']['col']})** &rarr; "
            f"Safest zone **({r['primary_target']['row']},{r['primary_target']['col']})**",
            unsafe_allow_html=True
        )
        if r['alternative_target']:
            st.markdown(
                f"**Secondary Safe Vector (Thin Yellow Arrow):**<br>"
                f"Divert flow from Zone **({r['highest_zone']['row']},{r['highest_zone']['col']})** &rarr; "
                f"Target spot **({r['alternative_target']['row']},{r['alternative_target']['col']})**",
                unsafe_allow_html=True
            )
        
    elif selected_view == "Capacity Status":
        st.markdown("### Safety Assessment Status")
        if percentage_full < 80:
            st.success(f"SAFE STATUS: Venue capacity is currently under safe parameters ({percentage_full:.1f}%).")
        elif percentage_full <= 100:
            st.warning(f"WARNING: NEAR CAPACITY: Crowd size is closing in on limits ({percentage_full:.1f}%). Entry restriction recommended.")
        else:
            st.error(f"CRITICAL OVER CAPACITY: Venue exceeds critical capacity limits ({percentage_full:.1f}%). Stop entry and activate exit routing protocols immediately!")
        
        st.markdown("---")
        st.markdown("### Predictive Capacity Simulator")
        add_people = st.slider(
            "Simulate additional entrants to venue:",
            min_value=0, max_value=500, value=0, step=50, key=f"what_if_slider_{idx}"
        )
        if add_people > 0:
            proj_zones = run_what_if_scenario(r["zones"], add_people, thresholds, total_area_m2, grid_size)
            proj_max_zone = max(proj_zones, key=lambda z: z["density"])
            proj_total_count = r["count"] + add_people
            proj_percentage = (proj_total_count / safe_limit) * 100
            
            st.markdown(f"**Projected Total Headcount:** {proj_total_count:.0f} people")
            st.markdown(f"**Projected Capacity Used:** {proj_percentage:.1f}%")
            st.markdown(f"**Projected Highest Risk Zone:** Zone ({proj_max_zone['row']},{proj_max_zone['col']}) &mdash; **{proj_max_zone['tier']}**")
            
            if proj_max_zone["tier"] == "Critical":
                st.error(f"CRITICAL ALERT: Adding {add_people} more people will push Zone ({proj_max_zone['row']},{proj_max_zone['col']}) into CRITICAL danger!")
            elif proj_percentage > 100.0:
                st.warning(f"CAPACITY WARNING: Adding {add_people} people will push the venue over capacity limit ({proj_percentage:.1f}%).")
            else:
                st.success("Projected levels remain within manageable bounds.")
        
    elif selected_view == "AI Insights":
        st.markdown("### Actionable AI Safety Recommendations")
        recs = get_ai_recommendations(r["zones"], overall_percentage_full=percentage_full)
        for rec in recs:
            st.info(rec)
