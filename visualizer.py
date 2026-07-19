import cv2
import numpy as np

def draw_zone_overlay(image, zones, grid_size, primary_target=None, alternative_target=None, 
                      show_density_numbers=True, show_zone_borders=True):
    img_h, img_w = image.shape[:2]
    zone_h, zone_w = img_h // grid_size, img_w // grid_size
    output = image.copy()
    
    if not show_zone_borders and not show_density_numbers:
        return output
        
    for z in zones:
        y1, y2 = z["row"] * zone_h, (z["row"] + 1) * zone_h
        x1, x2 = z["col"] * zone_w, (z["col"] + 1) * zone_w
        
        if show_zone_borders:
            cv2.rectangle(output, (x1, y1), (x2, y2), z["color"], 2)

        label = f"{z['tier']}"
        if show_density_numbers:
            label += f": {z['density']:.0f}"
            
        if primary_target and (z["row"], z["col"]) == (primary_target["row"], primary_target["col"]):
            label += " [S1]"
        elif alternative_target and (z["row"], z["col"]) == (alternative_target["row"], alternative_target["col"]):
            label += " [S2]"

        cv2.putText(output, label, (x1 + 8, y1 + 25),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.45, z["color"], 2)
    return output

def draw_redirect_arrows(image, highest_zone, primary_target, alternative_target, grid_size):
    img_h, img_w = image.shape[:2]
    zone_h, zone_w = img_h // grid_size, img_w // grid_size

    start = (highest_zone["col"] * zone_w + zone_w // 2, highest_zone["row"] * zone_h + zone_h // 2)
    end_primary = (primary_target["col"] * zone_w + zone_w // 2, primary_target["row"] * zone_h + zone_h // 2)
    cv2.arrowedLine(image, start, end_primary, (255, 255, 255), 4, tipLength=0.15)

    if alternative_target:
        end_alt = (alternative_target["col"] * zone_w + zone_w // 2, alternative_target["row"] * zone_h + zone_h // 2)
        cv2.arrowedLine(image, start, end_alt, (0, 255, 255), 2, tipLength=0.15)

    return image
