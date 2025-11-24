import streamlit as st
import json
import io
import matplotlib.pyplot as plt

from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image as RLImage
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.graphics.shapes import Drawing, Circle, String, Rect
from reportlab.lib import colors

from math import pi, cos, sin
from database.user_data import get_profile_data

st.set_page_config(layout="wide")
st.title("📘 Student Visual PDF Report Generator")

# ---------------------------
# Load profile
# ---------------------------
saved = get_profile_data(st.session_state.username)
if not saved:
    st.warning("No profile saved for this user.")
    st.stop()

try:
    profile = json.loads(saved)
except Exception:
    st.error("Failed to parse saved profile JSON.")
    st.stop()

# ---------------------------
# Chart creators (return BytesIO)
# ---------------------------

def create_bar_chart(labels, values, title="", ylabel="", figsize=(6,3), ylim=None, color="skyblue"):
    n = len(labels)
    if n == 1:
        figsize = (3, 3)
    elif n <= 5:
        figsize = (6, 3)
    else:
        figsize = (max(6, n*1.2), 3.5)

    fig, ax = plt.subplots(figsize=figsize)
    bar_width = 0.6 if n > 1 else 0.4

    if n == 1:
        ax.bar([0], values, width=bar_width, color=color, edgecolor="black")
        ax.set_xticks([0])
        ax.set_xticklabels(labels, rotation=10, ha="right")
    else:
        ax.bar(labels, values, width=bar_width, color=color, edgecolor="black")
        ax.set_xticklabels(labels, rotation=10, ha="right")  # rotate all x-axis labels

    ax.set_title(title, fontsize=12, weight="bold")
    if ylabel:
        ax.set_ylabel(ylabel)
    if ylim:
        ax.set_ylim(ylim)
    else:
        ymax = max(values) if values else 1
        ax.set_ylim(0, ymax * 1.2)

    ax.grid(axis="y", linestyle="--", alpha=0.6)

    plt.tight_layout()
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=150, bbox_inches="tight")
    buf.seek(0)
    plt.close(fig)
    return buf


def create_pie_chart(labels, sizes, title="", figsize=(4,4)):
    fig, ax = plt.subplots(figsize=figsize)
    if sum(sizes) == 0:
        labels = ["No data"]
        sizes = [1]
    ax.pie(sizes, labels=labels, autopct='%1.0f%%', startangle=90)
    ax.set_title(title)
    plt.tight_layout()
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=150, bbox_inches="tight")
    buf.seek(0)
    plt.close(fig)
    return buf

# ---------------------------
# Drawing elements
# ---------------------------
def mk_info_card(title, value, width=120, height=60, bg=colors.whitesmoke):
    d = Drawing(width, height)
    d.add(Rect(0, 0, width, height, rx=10, ry=10, fillColor=bg, strokeColor=colors.lightgrey))
    d.add(String(5, height-20, "* "+title, fontSize=9, fillColor=colors.HexColor("#1B3B6F")))
    d.add(String(10, 20, str(value), fontSize=11, fillColor=colors.black))
    return d

def mk_circle_progress(title, value, max_value=100, size=80):
    try:
        val = float(value)
    except:
        val = 0.0
    pct = min(1, val/max_value)

    if val >= 67: color = colors.HexColor("#2E7D32")
    elif val >= 33: color = colors.HexColor("#EF6C00")
    else: color = colors.HexColor("#C62828")

    d = Drawing(size, size+20)
    d.add(Circle(size/2, size/2, size/2-8, strokeColor=colors.HexColor("#E0E0E0"), fillColor=None, strokeWidth=6))

    steps = int(360 * pct)
    r = size/2 - 8
    for angle in range(0, steps, 3):
        x1 = size/2 + r*cos(angle*pi/180)
        y1 = size/2 + r*sin(angle*pi/180)
        d.add(Circle(x1, y1, 2, fillColor=color, strokeColor=color))

    d.add(String(size/2, size/2-5, f"{val:.0f}%", fontSize=12, fillColor=color, textAnchor="middle"))
    d.add(String(size/2, size+5, title, fontSize=9, fillColor=colors.HexColor("#1B3B6F"), textAnchor="middle"))
    return d

def mk_year_thermometer(year, total_years=4, width=40, height=120):
    try:
        y = int(year)
    except:
        y = 1

    pct = min(1.0, y/total_years)
    fill_height = pct * (height-20)

    if pct >= 0.75: color = colors.HexColor("#2E7D32")
    elif pct >= 0.5: color = colors.HexColor("#F59E0B")
    else: color = colors.HexColor("#1B3B6F")

    d = Drawing(width, height+20)
    d.add(Rect(width/2-10, 10, 20, height-20, strokeColor=colors.HexColor("#444"), fillColor=None, strokeWidth=2))
    d.add(Rect(width/2-10, 10, 20, fill_height, strokeColor=None, fillColor=color))
    d.add(Circle(width/2, 10, 14, strokeColor=colors.HexColor("#444"), fillColor=color))
    d.add(String(width/2, height+5, f"Year {y}", fontSize=10, fillColor=color, textAnchor="middle"))
    return d

def mk_horizontal_thermometer(year, total_years=4, width=250, height=40):
    try:
        y = int(year)
    except:
        y = 1  # fallback

    # Normalize fill percentage
    pct = min(1.0, y / total_years)
    fill_width = pct * (width - 40)  # leave space for the circle at left

    # Color based on year progress
    if pct >= 0.75:
        color = colors.HexColor("#2E7D32")  # green (final year)
    elif pct >= 0.5:
        color = colors.HexColor("#F59E0B")  # orange
    else:
        color = colors.HexColor("#1B3B6F")  # blue

    d = Drawing(width, height + 20)

    # Background track
    d.add(Rect(30, height/2 - 10, width-40, 20, strokeColor=colors.HexColor("#444"), fillColor=colors.HexColor("#E0E0E0"), strokeWidth=2))

    # Fill
    d.add(Rect(30, height/2 - 10, fill_width, 20, strokeColor=None, fillColor=color))

    # Circle (bulb) at start
    d.add(Circle(20, height/2, 14, strokeColor=colors.HexColor("#444"), fillColor=color))

    # Year label
    d.add(String(width/2, height + 5, f"Year {y} Progress", fontSize=10, fillColor=color, textAnchor="middle"))

    return d

# ---------------------------
# Add Strengths & Weaknesses visuals
# ---------------------------
def mk_strength_weakness_boxes(strengths, weaknesses, width=250, box_height=30, padding=5):
    max_len = max(len(strengths), len(weaknesses))
    data = []
    for i in range(max_len):
        row = []
        # Strengths
        if i < len(strengths):
            s_box = Drawing(width/2 - padding, box_height)
            s_box.add(Rect(0, 0, width/2 - padding, box_height, fillColor=colors.HexColor("#4CAF50"), strokeColor=colors.black))
            s_box.add(String((width/2 - padding)/2, box_height/2 - 5, strengths[i], textAnchor="middle", fillColor=colors.white, fontSize=10))
            row.append(s_box)
        else:
            row.append("")  # empty cell
        # Weaknesses
        if i < len(weaknesses):
            w_box = Drawing(width/2 - padding, box_height)
            w_box.add(Rect(0, 0, width/2 - padding, box_height, fillColor=colors.HexColor("#F44336"), strokeColor=colors.black))
            w_box.add(String((width/2 - padding)/2, box_height/2 - 5, weaknesses[i], textAnchor="middle", fillColor=colors.white, fontSize=10))
            row.append(w_box)
        else:
            row.append("")
        data.append(row)
    return data


# ---------------------------
# PDF generation
# ---------------------------
def create_pdf(profile):
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, leftMargin=40, rightMargin=40, topMargin=40, bottomMargin=40)
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("title", parent=styles["Heading1"], alignment=1, fontSize=20, textColor=colors.HexColor("#1B3B6F"), spaceAfter=12)
    subtitle_style = ParagraphStyle("subtitle", parent=styles["Heading2"], fontSize=12, textColor=colors.HexColor("#1B3B6F"), spaceBefore=8, spaceAfter=6)
    normal = styles["Normal"]
    story = []

    # Header
    banner = Table([[Paragraph(f"📘 {st.session_state.username.upper()} Academic Report", title_style)]], colWidths=[doc.width])
    banner.setStyle(TableStyle([("BACKGROUND", (0,0), (-1,-1), colors.HexColor("#DCEBF7")),
                                ("ALIGN", (0,0), (-1,-1), "CENTER"),
                                ("BOTTOMPADDING", (0,0), (-1,-1), 12),
                                ("TOPPADDING", (0,0), (-1,-1), 12)]))
    story.append(banner)
    story.append(Spacer(1, 12))

    # Metrics
    metrics_2 = [
        mk_info_card("Medium", profile.get("Medium", "")),
        mk_info_card("Region", profile.get("Region", "")),
        mk_info_card("Study langualge", profile.get("Language Preference", "")),
        mk_info_card("Learning Mode", ", ".join(profile.get("Learning Modes", "")))
    ]
    metrics_table = Table([metrics_2], colWidths=[doc.width/4.0]*4)
    metrics_table.setStyle(TableStyle([("BACKGROUND", (0,0), (-1,0), colors.whitesmoke),
                                       ("BOX", (0,0), (-1,0), 0.5, colors.grey),
                                       ("VALIGN", (0,0), (-1,0), "MIDDLE")]))
    story.append(metrics_table)
    story.append(Spacer(1, 12))

    # Circle visuals
    score_visuals = [
        mk_circle_progress("10th Marks", profile.get("10th Marks", 0)),
        mk_circle_progress("12th Marks", profile.get("12th Marks", 0)),
        mk_circle_progress("CGPA / %", profile.get("CGPA", 0))
    ]
    score_table = Table([score_visuals], colWidths=[doc.width/3.0]*3)
    score_table.setStyle(TableStyle([("ALIGN",(0,0),(-1,-1),"CENTER"),
                                     ("VALIGN",(0,0),(-1,-1),"MIDDLE")]))
    story.append(score_table)
    story.append(Spacer(1, 16))


    # Centered vertical thermometer
    year_visual = mk_horizontal_thermometer(profile.get("Current Year", 1))
    centered_table = Table([[year_visual]], colWidths=[doc.width])
    centered_table.setStyle(TableStyle([("ALIGN", (0,0), (-1,-1), "CENTER"),
                                        ("VALIGN", (0,0), (-1,-1), "MIDDLE")]))
    story.append(centered_table)
    story.append(Spacer(1, 16))




    # Subject visuals
    if profile.get("Subjects"):
        subject_names = list(profile["Subjects"].keys())
        conf_vals = [profile["Subjects"][s]["Confidence"] for s in subject_names]
        int_vals = [profile["Subjects"][s]["Interest"] for s in subject_names]

        # Create charts
        conf_buf = create_bar_chart(subject_names, conf_vals, title="Confidence by Subject", ylabel="Confidence", ylim=(0,100))
        int_buf = create_bar_chart(subject_names, int_vals, title="Interest by Subject", ylabel="Interest (1-5)", ylim=(0,5), color="green")
        
        # Convert to ReportLab images with reduced height
        img_w = doc.width  # full width
        img_h = 160        # reduced height to fit both charts on same page

        rl_conf = RLImage(conf_buf, width=img_w, height=img_h)
        rl_int = RLImage(int_buf, width=img_w, height=img_h)

        # Center each chart in its own row
        conf_table = Table([[rl_conf]], colWidths=[doc.width])
        conf_table.setStyle(TableStyle([("ALIGN", (0,0), (-1,-1), "CENTER"),
                                        ("VALIGN", (0,0), (-1,-1), "MIDDLE")]))
        
        int_table = Table([[rl_int]], colWidths=[doc.width])
        int_table.setStyle(TableStyle([("ALIGN", (0,0), (-1,-1), "CENTER"),
                                    ("VALIGN", (0,0), (-1,-1), "MIDDLE")]))

        # Add to story with spacing
        story.append(Paragraph("Subject Confidence", subtitle_style))
        story.append(conf_table)
        story.append(Spacer(1, 12))

        story.append(Paragraph("Subject Interest", subtitle_style))
        story.append(int_table)
        story.append(Spacer(1, 12))

            # Strengths & Weaknesses section
        story.append(Spacer(1, 16))
        story.append(Paragraph("Strengths & Weaknesses", subtitle_style))
        sw_data = mk_strength_weakness_boxes(profile.get("Strengths", []), profile.get("Weaknesses", []), width=doc.width)
        if sw_data:
            sw_table = Table(sw_data, colWidths=[doc.width/2, doc.width/2])
            sw_table.setStyle(TableStyle([
                ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
                ("ALIGN", (0,0), (-1,-1), "CENTER"),
                ("LEFTPADDING", (0,0), (-1,-1), 0),
                ("RIGHTPADDING", (0,0), (-1,-1), 0),
                ("TOPPADDING", (0,0), (-1,-1), 2),
                ("BOTTOMPADDING", (0,0), (-1,-1), 2),
            ]))
            story.append(sw_table)



    # Recommendation
    if profile.get("Subjects"):
        weakest = subject_names[conf_vals.index(min(conf_vals))]
        rec_text = f"Recommendation: Focus on <b>{weakest}</b> — improve via short practice sessions, quizzes, and weekly revision."
        story.append(Paragraph("Recommendation", subtitle_style))
        story.append(Paragraph(rec_text, normal))
        story.append(Spacer(1, 12))

    # Border
    def draw_border(canvas, doc):
        canvas.saveState()
        canvas.setStrokeColor(colors.HexColor("#1B3B6F"))
        canvas.setLineWidth(3)
        canvas.rect(25, 25, A4[0] - 50, A4[1] - 50)
        canvas.restoreState()
    
    doc.build(story, onFirstPage=draw_border, onLaterPages=draw_border)
    buffer.seek(0)
    return buffer

