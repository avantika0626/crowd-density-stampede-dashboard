import numpy as np
import plotly.graph_objects as go
from core.detector import classify_zones

def get_confidence_score(density_map):
    density_std = np.std(density_map)
    density_mean = np.mean(density_map)
    if density_mean == 0:
        return 100.0
    confidence = max(0.0, min(100.0, 100.0 - (density_std / (density_mean + 1e-5) * 50.0)))
    return confidence

def get_ai_recommendations(zones, velocity_results=None, overall_percentage_full=0.0):
    triggered = []
    critical_zones = [z for z in zones if z["tier"] == "Critical"]
    
    stagnant_critical_count = 0
    if velocity_results:
        for z in critical_zones:
            vel = next((v for v in velocity_results if v["row"] == z["row"] and v["col"] == z["col"]), None)
            if vel and vel["rate"] >= -1.0:
                stagnant_critical_count += 1
    else:
        stagnant_critical_count = len(critical_zones)

    if stagnant_critical_count > 0:
        triggered.append("stagnant_critical")

    if velocity_results and any(v["rate"] > 10.0 for v in velocity_results):
        triggered.append("rapid_inflow")

    if len(critical_zones) >= 2 or overall_percentage_full > 110.0:
        triggered.append("multi_point_failure")

    if len(zones) > 1:
        densities = [z["density"] for z in zones]
        avg_density = np.mean(densities)
        max_z = max(zones, key=lambda z: z["density"])
        if max_z["density"] > avg_density * 2.0 and max_z["tier"] in ["High Risk", "Critical"]:
            triggered.append("single_bottleneck")

    rec_texts = []
    rec_map = {
        "stagnant_critical": """**CRUSH RISK DETECTED**
- People are trapped with no outflow escaping.
- Deploy security to create physical relief corridors.
- Open emergency exits immediately.""",
        "rapid_inflow": """**BOTTLENECK FORMING**
- Rapid crowd accumulation (>10 people/min) detected in entry zones.
- Divert flow to adjacent lower-density paths.
- Deploy staff to restrict inbound gate congestion.""",
        "multi_point_failure": """**SYSTEM-WIDE RISK (CRITICAL)**
- Multiple zones are at critical capacity limit.
- Trigger audible warning systems immediately.
- Initiate facility evacuation protocol and call emergency services.""",
        "single_bottleneck": """**LOCALIZED BOTTLENECK**
- Hotspot zone density exceeds area average by more than 2x.
- Redirect flow around this sector.
- Deploy staff to guide bypass routing."""
    }

    for trig in triggered:
        if trig in rec_map:
            rec_texts.append(rec_map[trig])

    if not rec_texts:
        rec_texts.append("""**NORMAL STATUS**
- All crowd metrics are within safety boundaries.
- Continue routine automated monitoring.""")

    return rec_texts

def calculate_flow_velocity(zones_before, zones_after, time_elapsed_min):
    velocity_results = []
    for zb, za in zip(zones_before, zones_after):
        change = za["density"] - zb["density"]
        rate = change / time_elapsed_min

        if rate > 10.0:
            status = "Rapid Inflow (Bottleneck forming)"
            color = "red"
        elif rate >= 5.0:
            status = "Moderate Inflow"
            color = "orange"
        elif rate >= 0.0:
            status = "Stable"
            color = "green"
        else:
            status = "Outflow (Clearing)"
            color = "blue"

        velocity_results.append({
            "row": za["row"],
            "col": za["col"],
            "change": change,
            "rate": rate,
            "status": status,
            "color": color
        })
    return velocity_results

def run_what_if_scenario(zones, additional_people, thresholds, total_area_m2=100.0, grid_size=3):
    total_current = sum(z["density"] for z in zones) or 1
    projected_zones = []
    for z in zones:
        proportion = z["density"] / total_current
        extra = additional_people * proportion
        new_density = z["density"] + extra
        projected_zones.append({
            "row": z["row"],
            "col": z["col"],
            "density": new_density
        })
    projected_zones = classify_zones(projected_zones, thresholds, total_area_m2, grid_size)
    return projected_zones

def get_plotly_heatmap(r, grid_size):
    grid = np.zeros((grid_size, grid_size))
    hover_text = []

    for i in range(grid_size):
        row_hover = []
        for j in range(grid_size):
            z = next(x for x in r["zones"] if x["row"] == i and x["col"] == j)
            grid[i, j] = z["density"]

            tag = ""
            if (i, j) == (r["highest_zone"]["row"], r["highest_zone"]["col"]):
                tag = " CRITICAL RISK"
            elif (i, j) == (r["primary_target"]["row"], r["primary_target"]["col"]):
                tag = " PRIMARY SAFE ROUTE"
            elif r["alternative_target"] and (i, j) == (r["alternative_target"]["row"], r["alternative_target"]["col"]):
                tag = " ALT SAFE ROUTE"

            row_hover.append(
                f"<b>Zone ({i}, {j})</b><br>"
                f"Risk Tier: {z['tier']}{tag}<br>"
                f"Estimated Density Score: {z['density']:.2f}"
            )
        hover_text.append(row_hover)

    fig = go.Figure(data=go.Heatmap(
        z=grid,
        x=[f"Col {j}" for j in range(grid_size)],
        y=[f"Row {i}" for i in range(grid_size)],
        hoverinfo="text",
        hovertext=hover_text,
        colorscale=[
            [0.0, 'rgb(34, 139, 34)'],
            [0.25, 'rgb(50, 205, 50)'],
            [0.5, 'rgb(255, 215, 0)'],
            [0.75, 'rgb(255, 140, 0)'],
            [1.0, 'rgb(255, 0, 0)']
        ],
        zmin=0,
        zmax=max(z["density"] for z in r["zones"]) or 1,
        showscale=True,
        colorbar=dict(title="Density", thickness=15, len=0.8)
    ))

    fig.update_yaxes(autorange="reversed")
    fig.update_layout(
        margin=dict(l=30, r=30, t=30, b=30),
        height=400,
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(family="Outfit, sans-serif"),
        xaxis=dict(showgrid=True, gridcolor='rgba(128,128,128,0.2)'),
        yaxis=dict(showgrid=True, gridcolor='rgba(128,128,128,0.2)')
    )
    return fig
