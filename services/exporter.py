from fpdf import FPDF
from datetime import datetime
import tempfile
import os
import cv2

from core.detector import get_zone_densities

class CrowdReportPDF(FPDF):
    def header(self):
        self.set_fill_color(20, 24, 33)
        self.rect(0, 0, 210, 26, 'F')
        self.set_text_color(255, 255, 255)

        self.set_font('Helvetica', 'B', 14)
        self.set_y(5)
        self.cell(0, 8, 'CROWD DENSITY & STAMPEDE RISK ANALYSIS REPORT', border=0, align='C')
        self.set_font('Helvetica', 'I', 8)
        self.cell(0, 4, 'Preventive Decision Support Dashboard - Hackathon Prototype', border=0, align='C')
        self.set_y(28)

    def footer(self):
        self.set_y(-18)
        self.set_font('Helvetica', 'I', 8)
        self.set_text_color(128, 128, 128)
        self.cell(0, 5, 'Disclaimer: Prototype analysis only. Not certified for lifesafety operations.', border=0, align='C')
        self.ln(4)
        self.cell(0, 5, f'Page {self.page_no()}', border=0, align='R')

def generate_pdf_report(results, safe_limit, grid_size):
    pdf = CrowdReportPDF()

    for r in results:
        pdf.add_page()

        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        pdf.set_text_color(40, 40, 40)
        pdf.set_font('Helvetica', 'B', 12)
        pdf.cell(0, 8, f"Target Image: {r['name']}", ln=1)
        pdf.set_font('Helvetica', '', 9)
        pdf.cell(0, 5, f"Report Generated: {now_str}", ln=1)
        pdf.cell(0, 5, f"Analysis Resolution: {grid_size}x{grid_size} grid zones", ln=1)
        pdf.ln(3)

        percentage_full = (r["count"] / safe_limit) * 100
        if percentage_full < 80:
            status_text = "Safe"
        elif percentage_full <= 100:
            status_text = "Near Capacity"
        else:
            status_text = "OVER CAPACITY"

        pdf.set_font('Helvetica', 'B', 10)
        pdf.set_fill_color(240, 240, 245)

        col_w_label = 80
        col_w_val = 100

        pdf.cell(col_w_label, 7, "Security Metrics", border=1, fill=True)
        pdf.cell(col_w_val, 7, "Current Reading", border=1, fill=True)
        pdf.ln(7)

        pdf.set_font('Helvetica', '', 9)
        pdf.cell(col_w_label, 6, "Estimated Crowd Headcount", border=1)
        pdf.cell(col_w_val, 6, f"{r['count']:.0f} people", border=1)
        pdf.ln(6)

        pdf.cell(col_w_label, 6, "Safe limit Limit", border=1)
        pdf.cell(col_w_val, 6, f"{safe_limit} people", border=1)
        pdf.ln(6)

        pdf.cell(col_w_label, 6, "Safe Limit Percentage Used", border=1)
        pdf.cell(col_w_val, 6, f"{percentage_full:.1f}%", border=1)
        pdf.ln(6)

        pdf.cell(col_w_label, 6, "Venue Safety Assessment", border=1)
        pdf.cell(col_w_val, 6, status_text, border=1)
        pdf.ln(6)

        pdf.cell(col_w_label, 6, "Maximum Risk Zone Location", border=1)
        pdf.cell(col_w_val, 6, f"Zone ({r['highest_zone']['row']},{r['highest_zone']['col']}) - {r['highest_zone']['tier']}", border=1)
        pdf.ln(8)

        pdf.set_font('Helvetica', 'B', 10)
        pdf.set_text_color(180, 50, 50)
        pdf.cell(0, 6, "PREVENTIVE CROWD ROUTING PROTOCOL:", ln=1)
        pdf.set_text_color(40, 40, 40)
        pdf.set_font('Helvetica', '', 9)

        primary_msg = f"  * Primary Route suggestion (Standout White Arrow): Move from ({r['highest_zone']['row']},{r['highest_zone']['col']}) -> Safest Zone ({r['primary_target']['row']},{r['primary_target']['col']})"
        pdf.cell(0, 5, primary_msg, ln=1)

        if r['alternative_target']:
            alt_msg = f"  * Secondary Route suggestion (Thin Yellow Arrow): Move from ({r['highest_zone']['row']},{r['highest_zone']['col']}) -> Zone ({r['alternative_target']['row']},{r['alternative_target']['col']})"
            pdf.cell(0, 5, alt_msg, ln=1)

        pdf.ln(4)

        temp_img_fd, temp_img_path = tempfile.mkstemp(suffix=".jpg")
        os.close(temp_img_fd)
        try:
            cv2.imwrite(temp_img_path, cv2.cvtColor(r["annotated_rgb"], cv2.COLOR_RGB2BGR))
            pdf.image(temp_img_path, x=35, w=140)
        finally:
            try:
                os.remove(temp_img_path)
            except:
                pass
        pdf.ln(5)

    if len(results) > 1:
        pdf.add_page()
        pdf.set_font('Helvetica', 'B', 12)
        pdf.cell(0, 8, "CROWD TREND ANALYSIS ACROSS SNAPSHOTS", ln=1)
        pdf.set_font('Helvetica', '', 9)
        pdf.cell(0, 5, "Zone-by-zone trend metrics comparing chronological sequences:", ln=1)
        pdf.ln(3)

        for idx in range(len(results) - 1):
            before, after = results[idx], results[idx + 1]
            pdf.set_font('Helvetica', 'B', 10)
            pdf.cell(0, 6, f"Timeline Transition: {before['name']} -> {after['name']}", ln=1)
            pdf.set_font('Helvetica', '', 9)

            zones_before = get_zone_densities(before["density_map"], grid_size)
            zones_after = get_zone_densities(after["density_map"], grid_size)

            rising_fast_count = 0
            for zb, za in zip(zones_before, zones_after):
                change = za["density"] - zb["density"]
                if change > 20:
                    trend = "RISING FAST"
                    rising_fast_count += 1
                elif change > 0:
                    trend = "Rising"
                elif change < 0:
                    trend = "Falling"
                else:
                    trend = "Stable"
                pdf.cell(0, 4.5, f"  - Zone ({za['row']},{za['col']}): Density {zb['density']:.1f} -> {za['density']:.1f} ({trend})", ln=1)

            if rising_fast_count > 0:
                pdf.ln(2)
                pdf.set_font('Helvetica', 'B', 9)
                pdf.set_text_color(220, 0, 0)
                pdf.cell(0, 5, f"  [STAMPEDE ESCALATION RISK] {rising_fast_count} zones are accumulating crowd flow rapidly.", ln=1)
                pdf.set_text_color(40, 40, 40)
            pdf.ln(4)

    return pdf.output()
