# Problem Statement

## Theme
AI for Public Safety / Smart Cities

## Problem
Large crowds at concerts, festivals, stadiums, and religious gatherings can become dangerous when density rises in certain zones. Human operators monitoring CCTV often miss early warning signs, and existing crowd-monitoring tools do not provide actionable exit guidance or zone-specific risk assessment.

## Who It Affects
- Event organizers
- Security teams
- Venue safety managers
- Attendees in high-density environments

## Existing Solutions Fail Because
- They rely on manual observation rather than automated analysis.
- They do not quantify risk by zone or provide safe routing.
- They lack predictive simulation for additional incoming crowd flow.
- They are not designed for rapid decision-making during large events.

## AI-powered Approach
This project uses computer vision and crowd counting AI to:
- estimate the number of people in each uploaded image,
- divide the venue into a grid of zones,
- classify zone risk using both relative crowd intensity and absolute density thresholds,
- generate safe path guidance from high-risk areas to lower-density zones,
- provide interactive visual analysis through a Streamlit dashboard.

## Impact
The solution helps safety teams detect congestion early, identify hotspots, and make quicker evacuation or diversion decisions. It turns passive CCTV monitoring into proactive crowd-risk management.

## Implementation
- AI Model: `lwcc` with CSRNet for crowd counting.
- Frontend: Streamlit dashboard for uploads, analysis, and visualization.
- Visualization: Plotly heatmaps and annotated crowd snapshots.
- Safety logic: zone-based risk tiers, capacity percentage, and action recommendations.
