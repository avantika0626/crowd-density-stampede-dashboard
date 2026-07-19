import streamlit as st
from lwcc import LWCC
import cv2
import numpy as np
import tempfile
import os

from core.visualizer import draw_zone_overlay, draw_redirect_arrows

# ---------- Load the model ONCE and reuse it (cached via st.cache_resource) ----------
@st.cache_resource
def load_crowd_model():
    return LWCC.load_model(model_name="CSRNet", model_weights="SHA")

model = load_crowd_model()

# ---------- Helper Functions ----------
def get_zone_densities(density_map, grid_size=3):
    rows, cols = density_map.shape
    zone_height = rows // grid_size
    zone_width = cols // grid_size
    zone_results = []
    for i in range(grid_size):
        for j in range(grid_size):
            row_start = i * zone_height
            row_end = row_start + zone_height
            col_start = j * zone_width
            col_end = col_start + zone_width
            zone = density_map[row_start:row_end, col_start:col_end]
            zone_results.append({"row": i, "col": j, "density": float(zone.sum())})
    return zone_results

def classify_zones(zones, thresholds=None, total_area_m2=100.0, grid_size=3):
    if thresholds is None:
        thresholds = {"Safe": 1.5, "Caution": 2.5, "High": 4.0}  # Fallback defaults

    max_density = max(z["density"] for z in zones) or 1
    zone_area_m2 = total_area_m2 / (grid_size ** 2)

    # Threshold mapping keys to match settings
    critical_threshold = thresholds.get("High", 4.0)
    high_threshold = thresholds.get("Caution", 2.5)
    caution_threshold = thresholds.get("Safe", 1.5)

    for z in zones:
        # 1. Relative risk level
        ratio = z["density"] / max_density
        if ratio < 0.25:
            rel_tier = "Safe"
        elif ratio < 0.5:
            rel_tier = "Caution"
        elif ratio < 0.75:
            rel_tier = "High Risk"
        else:
            rel_tier = "Critical"

        # 2. Absolute risk level
        density_per_m2 = z["density"] / zone_area_m2
        if density_per_m2 >= critical_threshold:
            abs_tier = "Critical"
        elif density_per_m2 >= high_threshold:
            abs_tier = "High Risk"
        elif density_per_m2 >= caution_threshold:
            abs_tier = "Caution"
        else:
            abs_tier = "Safe"

        # Combined tier: worst of both
        tier_order = {"Safe": 0, "Caution": 1, "High Risk": 2, "Critical": 3}
        combined_tier = rel_tier if tier_order[rel_tier] > tier_order[abs_tier] else abs_tier
        
        z["tier"] = combined_tier
        z["density_per_m2"] = density_per_m2

        if combined_tier == "Safe":
            z["color"] = (0, 200, 0)
        elif combined_tier == "Caution":
            z["color"] = (0, 255, 255)
        elif combined_tier == "High Risk":
            z["color"] = (0, 140, 255)
        else:
            z["color"] = (0, 0, 255)
    return zones

def analyze_photo(file, grid_size, thresholds=None, total_area_m2=100.0,
                  show_density_numbers=True, show_zone_borders=True, show_safe_path_arrows=True):
    suffix = os.path.splitext(file.name)[1] or ".jpg"
    fd, path = tempfile.mkstemp(suffix=suffix)
    os.close(fd)

    with open(path, "wb") as f:
        f.write(file.getbuffer())
        f.flush()
        os.fsync(f.fileno())

    count, density_map = LWCC.get_count(path, model=model, return_density=True)
    original_image = cv2.imread(path)

    if original_image is None:
        try:
            os.remove(path)
        except:
            pass
        raise ValueError(
            f"Could not read back the uploaded image '{file.name}'. "
            f"This usually means the file is corrupted, in an unsupported format, "
            f"or was interrupted while saving. Try re-uploading it."
        )

    zones = classify_zones(get_zone_densities(density_map, grid_size), thresholds, total_area_m2, grid_size)
    highest_zone = max(zones, key=lambda z: z["density"])

    sorted_zones = sorted(zones, key=lambda z: z["density"])
    safe_targets = [z for z in sorted_zones if (z["row"], z["col"]) != (highest_zone["row"], highest_zone["col"])]

    primary_target = safe_targets[0] if len(safe_targets) > 0 else highest_zone
    alternative_target = safe_targets[1] if len(safe_targets) > 1 else None

    annotated = draw_zone_overlay(original_image, zones, grid_size, primary_target, alternative_target, 
                                  show_density_numbers, show_zone_borders)
    if show_safe_path_arrows:
        annotated = draw_redirect_arrows(annotated, highest_zone, primary_target, alternative_target, grid_size)
    annotated_rgb = cv2.cvtColor(annotated, cv2.COLOR_BGR2RGB)

    try:
        os.remove(path)
    except:
        pass

    return {
        "name": file.name, "count": count, "density_map": density_map,
        "zones": zones, "highest_zone": highest_zone,
        "primary_target": primary_target, "alternative_target": alternative_target,
        "annotated_rgb": annotated_rgb
    }
