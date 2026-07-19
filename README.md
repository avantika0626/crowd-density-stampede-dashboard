# Crowd Density & Stampede Risk Dashboard

## Overview

Crowd Density & Stampede Risk Dashboard is an AI-powered web application that helps identify overcrowded areas from crowd images and provides early risk assessment for event organizers and safety personnel.

The system uses Artificial Intelligence to estimate crowd density, divide the scene into zones, classify risk levels, and recommend safer movement directions. It is designed as a decision-support prototype for large gatherings such as concerts, festivals, railway stations, religious events, and stadiums.

---

## Problem Statement

Stampedes and crowd congestion are major safety concerns at public gatherings. Monitoring CCTV footage manually is time-consuming and may delay critical decisions.

This project aims to provide an AI-assisted dashboard that quickly analyzes crowd images and highlights potentially dangerous areas before the situation escalates.

---

## Solution

The application allows users to upload one or more crowd images and automatically performs:

- Crowd counting using AI
- Density map generation
- Zone-wise crowd risk analysis
- Safe movement recommendations
- Capacity utilization analysis
- Interactive crowd heatmap
- Multi-image crowd trend comparison

The dashboard presents the results through a simple and easy-to-understand interface.

---

## Features

- Upload single or multiple crowd images
- AI-based crowd counting using CSRNet (LWCC)
- Relative risk classification (Safe, Caution, High Risk, Critical)
- Zone-wise crowd density visualization
- Interactive crowd heatmap
- Safe exit guidance
- Capacity status monitoring
- Crowd change analysis across multiple images
- Light and Dark mode support
- Modern Streamlit dashboard interface

---

## Tech Stack

### Frontend
- Streamlit

### Backend
- Python

### AI Model
- CSRNet (via LWCC)

### Libraries Used
- OpenCV
- NumPy
- Plotly
- Matplotlib
- Pillow
- LWCC
- Torch
- Torchvision

---

## Project Structure

```
crowd-density-dashboard/
│
├── app.py
├── requirements.txt
├── README.md
├── assets/
├── components/
├── core/
├── services/
├── config/
└── sample_images/
```

---

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/crowd-density-dashboard.git
```

### 2. Move into the project folder

```bash
cd crowd-density-dashboard
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

### 4. Activate the virtual environment

Windows

```powershell
.\venv\Scripts\Activate.ps1
```

Mac/Linux

```bash
source venv/bin/activate
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the application

```bash
python -m streamlit run app.py
```

---

## How It Works

1. Upload one or more crowd images.
2. The AI model estimates the crowd count.
3. A density map is generated.
4. The image is divided into multiple zones.
5. Each zone is classified based on relative crowd density.
6. The dashboard displays:
   - Estimated Crowd
   - Highest Risk Zone
   - Capacity Status
   - Crowd Heatmap
   - Safe Exit Guidance
   - AI Insights
   - Crowd Change Analysis

---

## Future Improvements

- Live CCTV integration
- Real-time video analysis
- SMS or email alerts
- Historical crowd trend analytics
- Multi-camera monitoring

---

## Disclaimer

This project was developed as a hackathon prototype for educational purposes.

The risk classifications are based on relative crowd density estimated by the AI model and should not be considered a replacement for official crowd management systems.

---

## Developed For

Hackathon Project

**Crowd Density & Stampede Risk Dashboard**

AI-powered Crowd Monitoring and Stampede Risk Assessment System