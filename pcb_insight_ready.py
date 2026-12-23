from pathlib import Path
from datetime import datetime
from collections import Counter
from io import BytesIO
import json
import html

import streamlit as st
import pandas as pd
import plotly.express as px
import numpy as np
from PIL import Image
from ultralytics import YOLO

try:
    from streamlit_drawable_canvas import st_canvas
    CANVAS_AVAILABLE = True
except ImportError:
    CANVAS_AVAILABLE = False

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    Image as RLImage
)

# =========================================================
# 1. PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="PCB INSIGHT | AI Inspection",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =========================================================
# 2. FIXED LIGHT THEME
# =========================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');

:root {
    color-scheme: light !important;
    --ink: #20304A;
    --muted: #68788F;
    --blue: #3978D5;
    --blue-dark: #285FAF;
    --ice: #EAF3FF;
    --teal: #269C98;
    --mint: #EAF7F4;
    --line: #E2EAF3;
    --surface: #FFFFFF;
    --page: #F7FAFE;
}

html, body, .stApp {
    background: var(--page) !important;
    color: var(--ink) !important;
    font-family: 'DM Sans', sans-serif !important;
}

[data-testid="stAppViewContainer"] {
    background:
      radial-gradient(ellipse at 92% 4%, rgba(210,230,255,.42), transparent 28%),
      radial-gradient(ellipse at 2% 35%, rgba(221,244,241,.32), transparent 25%),
      var(--page) !important;
}

[data-testid="stHeader"] {
    background: rgba(247,250,254,.92) !important;
}

.block-container {
    max-width: 1500px;
    padding-top: 2.1rem;
    padding-bottom: 3rem;
}

h1, h2, h3, h4 {
    color: var(--ink) !important;
    font-family: 'Manrope', sans-serif !important;
    letter-spacing: -.45px;
}

p, label, li, [data-testid="stCaptionContainer"] {
    color: var(--muted);
}

small { color: var(--muted); }

[data-testid="stMain"] {
    background-image:
      linear-gradient(90deg, transparent 0 97%, rgba(57,120,213,.035) 97% 97.2%, transparent 97.2%),
      linear-gradient(0deg, transparent 0 97%, rgba(38,156,152,.03) 97% 97.2%, transparent 97.2%);
    background-size: 88px 88px;
}

/* Sidebar */

section[data-testid="stSidebar"] {
    background: #FFFFFF !important;
    border-right: 1px solid var(--line);
}

section[data-testid="stSidebar"] > div {
    background: #FFFFFF !important;
}

section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3 {
    color: var(--ink) !important;
}

/* Brand */

.pcb-brand {
    display:flex;
    align-items:center;
    gap:11px;
    padding: 5px 0 13px 0;
}

.pcb-brand-mark {
    width:42px;
    height:42px;
    border-radius:13px;
    display:flex;
    align-items:center;
    justify-content:center;
    background:linear-gradient(145deg,#EAF3FF,#E9F7F5);
    color:#3978D5;
    font-size:21px;
    font-weight:800;
    border:1px solid #DCEAF9;
}

.pcb-eyebrow {
    color: #3978D5;
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 1.65px;
    text-transform: uppercase;
    margin-bottom: 7px;
}

.pcb-subtitle {
    color:#68788F;
    font-size:14px;
    margin-top:-10px;
}

/* Main hero */

.pcb-hero {
    background: linear-gradient(112deg, #FFFFFF 0%, #F0F6FF 68%, #EFF9F7 100%);
    border:1px solid #DFEAF7;
    border-radius:20px;
    padding:25px 28px;
    position:relative;
    overflow:hidden;
    box-shadow:0 8px 28px rgba(39,83,135,.045);
}

.pcb-hero:after {
    content:"";
    position:absolute;
    right:-38px;
    top:-65px;
    width:230px;
    height:230px;
    border-radius:50%;
    border:1px solid rgba(57,120,213,.12);
    box-shadow:0 0 0 22px rgba(57,120,213,.025), 0 0 0 46px rgba(38,156,152,.025);
    pointer-events:none;
}

.pcb-kicker {
    color:#3978D5;
    font-size:10px;
    font-weight:800;
    letter-spacing:1.5px;
    margin-bottom:8px;
}

.pcb-hero-title {
    color:#20304A;
    font-family:'Manrope',sans-serif;
    font-size:30px;
    line-height:1.2;
    font-weight:800;
    margin:0 0 8px 0;
}

.pcb-hero-copy {
    color:#68788F;
    font-size:14px;
    margin:0;
}

.pcb-pill {
    display:inline-block;
    border-radius:30px;
    padding:6px 11px;
    background:#EAF7F4;
    color:#21847F;
    font-size:11px;
    font-weight:700;
    border:1px solid #D5EEE8;
}

/* Metric cards */

[data-testid="stMetric"] {
    background:#FFFFFF !important;
    border:1px solid var(--line) !important;
    border-radius:15px !important;
    padding:16px 18px !important;
    box-shadow:0 4px 15px rgba(32,62,100,.035);
    transition:transform .18s ease, box-shadow .18s ease, border-color .18s ease;
}

[data-testid="stMetric"]:hover {
    transform:translateY(-2px);
    border-color:#C7DDF7 !important;
    box-shadow:0 9px 22px rgba(57,120,213,.08);
}

[data-testid="stMetricLabel"] p {
    color:#68788F !important;
    font-weight:600;
}

[data-testid="stMetricValue"] {
    color:#20304A !important;
    font-weight:800;
}

div[data-testid="stExpander"] {
    background:#FFFFFF !important;
    border:1px solid var(--line) !important;
    border-radius:13px !important;
}

[data-testid="stDataFrame"], [data-testid="stTable"] {
    border:1px solid var(--line);
    border-radius:12px;
    overflow:hidden;
}

/* Inputs */

input, textarea, [data-baseweb="select"] > div {
    background:#FFFFFF !important;
    color:#20304A !important;
}

[data-testid="stFileUploader"] {
    background:#FFFFFF !important;
    border:1px solid #DFEAF7 !important;
    border-radius:15px !important;
    padding:12px !important;
}

[data-testid="stFileUploaderDropzone"] {
    background:#F4F8FE !important;
    border:1px dashed #AFCBEF !important;
    border-radius:12px !important;
}

[data-testid="stFileUploaderDropzone"] * {
    color:#526780 !important;
}

/* Buttons */

.stButton > button, .stDownloadButton > button {
    border-radius:10px !important;
    min-height:41px;
    border:1px solid #D5E2F1 !important;
    background:#FFFFFF !important;
    color:#2E5F9E !important;
    font-weight:700 !important;
    transition:all .18s ease !important;
}

.stButton > button:hover, .stDownloadButton > button:hover {
    transform:translateY(-2px);
    border-color:#8DB6E9 !important;
    background:#F0F6FF !important;
    color:#285FAF !important;
    box-shadow:0 6px 15px rgba(57,120,213,.10);
}

.stButton > button[kind="primary"] {
    background:linear-gradient(110deg,#3978D5,#4D91E6) !important;
    border-color:#3978D5 !important;
    color:#FFFFFF !important;
    box-shadow:0 5px 13px rgba(57,120,213,.17);
}

.stButton > button[kind="primary"]:hover {
    background:linear-gradient(110deg,#285FAF,#3978D5) !important;
    color:#FFFFFF !important;
}

/* Navigation */

[data-testid="stTabs"] [data-baseweb="tab-list"] {
    gap:7px;
    border-bottom:1px solid #E1EAF4;
}

[data-testid="stTabs"] button {
    color:#61738A !important;
    font-weight:700 !important;
    border-radius:9px 9px 0 0 !important;
    transition:background .18s ease, color .18s ease;
}

[data-testid="stTabs"] button:hover {
    background:#EDF4FD !important;
}

[data-testid="stTabs"] button[aria-selected="true"] {
    color:#2F70C7 !important;
    border-bottom:3px solid #3978D5 !important;
}

/* Animations and general styling */

[data-testid="stAlert"] {
    border-radius:12px !important;
}

[data-testid="stProgressBar"] > div > div {
    background:#3978D5 !important;
}

hr { border-color:#E2EAF3 !important; }
footer { visibility:hidden; }

@keyframes softRise {
    from { opacity:.72; transform:translateY(5px); }
    to { opacity:1; transform:translateY(0); }
}

.pcb-hero {
    animation:softRise .45s ease-out;
}

@media (prefers-reduced-motion: reduce) {
    *, *::before, *::after {
        animation-duration:.01ms !important;
        transition-duration:.01ms !important;
    }
}
</style>
""", unsafe_allow_html=True)

# =========================================================
# 3. SESSION STATE
# =========================================================

DEFAULTS = {
    "history": [],
    "current_inspection": None,
    "batch_results": [],
    "saved_annotations": {},
    "canvas_version": 0,
    "sticky_notes": []
}

for key, value in DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = value

# =========================================================
# 4. MODEL LOADING + DETECTION
# =========================================================

# Prefer the clean-data fine-tuned model stored inside this project.
# Keep the original model paths as fallbacks; no existing weights are changed.
PROJECT_DIR = Path(__file__).resolve().parent
DEFAULT_MODEL_CANDIDATES = [
    PROJECT_DIR / "runs" / "pcb_yolov8n_clean_v3" / "weights" / "best.pt",
    Path.home() / "runs" / "detect" / "outputs" / "pcb_yolov8n" / "weights" / "best.pt",
    PROJECT_DIR / "runs" / "detect" / "outputs" / "pcb_yolov8n" / "weights" / "best.pt",
    PROJECT_DIR / "models" / "best.pt",
    PROJECT_DIR / "best.pt"
]

existing_default = next(
    (str(p.resolve()) for p in DEFAULT_MODEL_CANDIDATES if p.exists()),
    str(DEFAULT_MODEL_CANDIDATES[0])
)


@st.cache_resource(show_spinner="Loading your trained YOLO model...")
def load_model(model_path):
    path = Path(model_path).expanduser()
    if not path.is_file():
        return None
    return YOLO(str(path))


def run_detection(image, yolo_model, confidence):
    results = yolo_model.predict(
        source=image,
        conf=confidence,
        imgsz=640,
        verbose=False
    )

    result = results[0]
    plotted = result.plot()
    annotated = Image.fromarray(
        plotted[:, :, ::-1].copy()
    ).convert("RGB")

    rows = []
    names = yolo_model.names

    if result.boxes is not None:
        for box in result.boxes:
            class_id = int(box.cls[0].item())

            class_name = (
                names.get(class_id, str(class_id))
                if isinstance(names, dict)
                else names[class_id]
            )

            score = float(box.conf[0].item())
            coords = [float(v) for v in box.xyxy[0].tolist()]

            rows.append({
                "Defect": str(class_name),
                "Confidence (%)": round(score * 100, 2),
                "X1": round(coords[0], 1),
                "Y1": round(coords[1], 1),
                "X2": round(coords[2], 1),
                "Y2": round(coords[3], 1)
            })

    return annotated, rows


def summarize(detections):
    counts = Counter(item["Defect"] for item in detections)

    return {
        "total": len(detections),
        "categories": len(counts),
        "counts": dict(counts)
    }


def create_record(filename, original, annotated, detections):
    return {
        "filename": filename,
        "timestamp": datetime.now().strftime("%d %b %Y, %H:%M"),
        "model_name": "YOLO custom weights",
        "original": original.copy(),
        "annotated": annotated.copy(),
        "detections": detections,
        "summary": summarize(detections),
        "notes": ""
    }


def add_history(filename, detections):
    counts = Counter(item["Defect"] for item in detections)

    st.session_state.history.insert(0, {
        "Date": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "Image": filename,
        "Total Defects": len(detections),
        "Categories": len(counts),
        "Summary": ", ".join(
            f"{k}: {v}" for k, v in counts.items()
        ) or "No defects"
    })


def make_csv_bytes(records):
    return pd.DataFrame(records).to_csv(
        index=False
    ).encode("utf-8-sig")


def image_to_png_bytes(image):
    buffer = BytesIO()
    image.save(buffer, format="PNG")
    return buffer.getvalue()



def compose_annotation_image(base_image, canvas_image_data, canvas_background):
    """Overlay only manual canvas strokes on the YOLO-annotated PCB.

    Streamlit Drawable Canvas may return transparent pixels or an opaque
    canvas containing the supplied background. Comparing the returned RGB
    pixels with the exact displayed background handles both cases. Alpha is
    also applied so transparent canvas pixels can never paint black over the
    PCB image.
    """
    base_rgb = base_image.convert("RGB")
    background_rgb_image = canvas_background.convert("RGB")

    if canvas_image_data is None:
        return base_rgb.copy()

    canvas_array = np.asarray(canvas_image_data).astype(np.uint8)
    if canvas_array.ndim != 3 or canvas_array.shape[2] not in (3, 4):
        raise ValueError("The annotation canvas returned an unexpected image format.")

    canvas_layer = Image.fromarray(canvas_array, mode="RGBA" if canvas_array.shape[2] == 4 else "RGB")
    if canvas_layer.size != background_rgb_image.size:
        canvas_layer = canvas_layer.resize(
            background_rgb_image.size, Image.Resampling.LANCZOS
        )

    layer_array = np.asarray(canvas_layer.convert("RGBA")).astype(np.uint8)
    layer_rgb = layer_array[:, :, :3].astype(np.int16)
    alpha = layer_array[:, :, 3].astype(np.float32) / 255.0
    background_array = np.asarray(background_rgb_image).astype(np.int16)

    # Identify pixels changed by the user's drawing, not the PCB background.
    difference = np.max(np.abs(layer_rgb - background_array), axis=2)
    difference_mask = np.clip((difference - 8) * 8, 0, 255).astype(np.float32) / 255.0
    drawing_mask = (difference_mask * alpha * 255).astype(np.uint8)

    if not np.any(drawing_mask):
        return base_rgb.copy()

    drawing_rgb = Image.fromarray(layer_rgb.clip(0, 255).astype(np.uint8), mode="RGB")
    drawing_rgb = drawing_rgb.resize(base_rgb.size, Image.Resampling.LANCZOS)
    mask_image = Image.fromarray(drawing_mask, mode="L").resize(
        base_rgb.size, Image.Resampling.LANCZOS
    )

    return Image.composite(drawing_rgb, base_rgb, mask_image).convert("RGB")

# =========================================================
# 5. PDF REPORT
# =========================================================

def build_pdf_report(record):
    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer, pagesize=A4,
        rightMargin=17 * mm, leftMargin=17 * mm,
        topMargin=16 * mm, bottomMargin=16 * mm
    )

    styles = getSampleStyleSheet()

    styles.add(ParagraphStyle(
        name="PCBTitle", parent=styles["Title"],
        textColor=colors.HexColor("#20304A"),
        fontName="Helvetica-Bold", fontSize=21,
        leading=26, alignment=TA_CENTER, spaceAfter=5
    ))

    styles.add(ParagraphStyle(
        name="PCBSection", parent=styles["Heading2"],
        textColor=colors.HexColor("#3978D5"),
        fontSize=12, leading=16, spaceBefore=12, spaceAfter=7
    ))

    styles.add(ParagraphStyle(
        name="PCBMuted", parent=styles["Normal"],
        textColor=colors.HexColor("#68788F"), fontSize=8, leading=11
    ))

    story = [
        Paragraph("PCB INSIGHT", styles["PCBTitle"]),
        Paragraph("PCB Defect Inspection Report", styles["Heading2"]),
        Paragraph(
            f"Generated: {datetime.now().strftime('%d %B %Y, %H:%M:%S')}",
            styles["PCBMuted"]
        ),
        Spacer(1, 10)
    ]

    summary = record["summary"]

    meta = [
        ["Image", html.escape(record["filename"])],
        ["Inspection date", record["timestamp"]],
        ["Model", record.get("model_name", "YOLO")],
        ["Total defects", str(summary["total"])],
        ["Defect categories", str(summary["categories"])]
    ]

    table = Table(meta, colWidths=[42 * mm, 125 * mm])

    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#EAF3FF")),
        ("TEXTCOLOR", (0, 0), (0, -1), colors.HexColor("#20304A")),
        ("TEXTCOLOR", (1, 0), (1, -1), colors.HexColor("#334155")),
        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#DCE4EC")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7)
    ]))

    story.append(table)

    story.append(Paragraph(
        "Defect distribution", styles["PCBSection"]
    ))

    distribution = [["Defect category", "Count"]]

    distribution.extend([
        [str(name), str(count)]
        for name, count in summary["counts"].items()
    ])

    if len(distribution) == 1:
        distribution.append(["No defects detected", "0"])

    dist_table = Table(
        distribution,
        colWidths=[125 * mm, 42 * mm]
    )

    dist_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#3978D5")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#DCE4EC")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [
            colors.white, colors.HexColor("#F4F8FE")
        ]),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6)
    ]))

    story.append(dist_table)

    story.append(Paragraph(
        "Detection details", styles["PCBSection"]
    ))

    detail_data = [
        ["Defect", "Confidence", "X1", "Y1", "X2", "Y2"]
    ]

    for item in record["detections"]:
        detail_data.append([
            html.escape(item["Defect"]),
            f'{item["Confidence (%)"]:.2f}%',
            str(item["X1"]),
            str(item["Y1"]),
            str(item["X2"]),
            str(item["Y2"])
        ])

    if len(detail_data) == 1:
        detail_data.append([
            "No detections", "-", "-", "-", "-", "-"
        ])

    detail_table = Table(
        detail_data,
        colWidths=[
            45 * mm, 28 * mm, 20 * mm,
            20 * mm, 20 * mm, 20 * mm
        ],
        repeatRows=1
    )

    detail_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#269C98")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 7.5),
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#DCE4EC")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [
            colors.white, colors.HexColor("#F4F8FE")
        ]),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5)
    ]))

    story.append(detail_table)

    story.append(Paragraph(
        "Visual evidence", styles["PCBSection"]
    ))

    visual_cells = []

    for image_key, caption in [
        ("original", "Original PCB image"),
        ("annotated", "YOLO detection overlay")
    ]:
        image_buffer = BytesIO()

        record[image_key].convert("RGB").save(
            image_buffer, format="PNG"
        )

        image_buffer.seek(0)

        visual = RLImage(
            image_buffer,
            width=78 * mm,
            height=58 * mm
        )

        visual._preserveAspectRatio = True
        visual.hAlign = "CENTER"

        visual_cells.append([
            visual,
            Paragraph(caption, styles["PCBMuted"])
        ])

    visual_table = Table(
        [
            [visual_cells[0][0], visual_cells[1][0]],
            [visual_cells[0][1], visual_cells[1][1]]
        ],
        colWidths=[83 * mm, 83 * mm]
    )

    visual_table.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ALIGN", (0, 0), (-1, -1), "CENTER")
    ]))

    story.append(visual_table)

    if record.get("notes", "").strip():
        story.append(Paragraph(
            "Inspector notes", styles["PCBSection"]
        ))

        safe_notes = html.escape(
            record["notes"]
        ).replace("\n", "<br/>")

        story.append(
            Paragraph(safe_notes, styles["BodyText"])
        )

    story.append(Spacer(1, 12))

    story.append(Paragraph(
        "Model-generated detections are intended to support inspection. "
        "Final acceptance decisions should be made by a qualified inspector.",
        styles["PCBMuted"]
    ))

    doc.build(story)
    buffer.seek(0)

    return buffer.getvalue()


# =========================================================
# 6. REPORT DISPLAY
# =========================================================

def show_report(record, key_prefix):

    summary = record["summary"]

    avg_conf = (
        sum(x["Confidence (%)"] for x in record["detections"])
        / len(record["detections"])
        if record["detections"] else 0
    )

    c1, c2, c3 = st.columns(3)

    c1.metric("Total defects", summary["total"])
    c2.metric("Defect categories", summary["categories"])

    c3.metric(
        "Average confidence",
        f"{avg_conf:.1f}%" if record["detections"] else "—"
    )

    left, right = st.columns(2)

    with left:
        st.markdown("**Original PCB**")
        st.image(
            record["original"],
            use_container_width=True
        )

    with right:
        st.markdown("**AI detection overlay**")
        st.image(
            record["annotated"],
            use_container_width=True
        )

    st.markdown("#### Defect analysis")

    if summary["counts"]:

        chart_df = pd.DataFrame([
            {"Defect": name, "Count": count}
            for name, count in summary["counts"].items()
        ])

        chart_col1, chart_col2 = st.columns([1, 1.25])

        with chart_col1:

            fig = px.pie(
                chart_df,
                names="Defect",
                values="Count",
                hole=0.62,
                color_discrete_sequence=[
                    "#3978D5", "#269C98", "#F0B45B",
                    "#D87979", "#8297B2", "#8B7CC3"
                ]
            )

            fig.update_layout(
                margin=dict(l=5, r=5, t=12, b=5),
                paper_bgcolor="rgba(0,0,0,0)",
                font_color="#34445B",
                legend_title_text="Defect"
            )

            st.plotly_chart(
                fig,
                use_container_width=True,
                key=f"{key_prefix}_pie"
            )

        with chart_col2:

            fig2 = px.bar(
                chart_df,
                x="Defect",
                y="Count",
                color="Defect",
                color_discrete_sequence=[
                    "#3978D5", "#269C98", "#F0B45B",
                    "#D87979", "#8297B2", "#8B7CC3"
                ]
            )

            fig2.update_layout(
                showlegend=False,
                margin=dict(l=5, r=5, t=12, b=5),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font_color="#34445B",
                xaxis_title="Defect category",
                yaxis_title="Count"
            )

            st.plotly_chart(
                fig2,
                use_container_width=True,
                key=f"{key_prefix}_bar"
            )

    else:
        st.success(
            "No defects were detected at the selected confidence threshold."
        )

    st.markdown("#### Detection details")

    if record["detections"]:
        st.dataframe(
            pd.DataFrame(record["detections"]),
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No detection rows to display.")

    note_key = f"report_note_{key_prefix}"

    note_value = st.text_area(
        "Inspection observations",
        value=record.get("notes", ""),
        placeholder="Record observations or follow-up actions...",
        height=95,
        key=note_key
    )

    record["notes"] = note_value

    csv_bytes = make_csv_bytes(record["detections"])
    pdf_bytes = build_pdf_report(record)

    d1, d2 = st.columns(2)

    with d1:
        st.download_button(
            "Download PDF report",
            data=pdf_bytes,
            file_name=f"{Path(record['filename']).stem}_inspection_report.pdf",
            mime="application/pdf",
            key=f"{key_prefix}_pdf"
        )

    with d2:
        st.download_button(
            "Download detection CSV",
            data=csv_bytes,
            file_name=f"{Path(record['filename']).stem}_detections.csv",
            mime="text/csv",
            key=f"{key_prefix}_csv"
        )
    # =========================================================
# 7. SIDEBAR SETTINGS
# =========================================================

with st.sidebar:

    st.markdown("""
    <div class="pcb-brand">
      <div class="pcb-brand-mark">⌁</div>
      <div>
        <div style="font-family:Manrope;font-size:18px;font-weight:800;color:#20304A;">
            PCB INSIGHT
        </div>
        <div style="font-size:11px;color:#718198;">
            AI inspection workspace
        </div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    st.markdown("### Inspection settings")

    model_path = st.text_input(
        "YOLO model weights",
        value=existing_default,
        help="Select the trained best.pt file."
    )

    confidence = st.slider(
        "Detection confidence",
        min_value=0.05,
        max_value=0.95,
        value=0.40,
        step=0.05,
        help="Default 0.40 is the threshold selected during validation; adjust it when needed."
    )

    st.divider()

    try:
        model = load_model(model_path.strip())
    except Exception as exc:
        model = None
        st.error(f"Could not load model: {exc}")

    if model is not None:
        st.success("YOLO model ready")
    else:
        st.warning("Model not loaded. Check the weights path.")

    st.caption("Inference runs locally on this computer.")

    st.markdown(
        '<div style="font-size:10px;color:#8A99AC;letter-spacing:.7px;margin-top:18px;">PCB INSIGHT · QUALITY INTELLIGENCE</div>',
        unsafe_allow_html=True
    )


# =========================================================
# 8. MAIN HEADER
# =========================================================

st.markdown("""
<div class="pcb-hero">
  <div class="pcb-kicker">
    COMPUTER VISION · QUALITY INSPECTION
  </div>

  <div class="pcb-hero-title">
    PCB Inspection Workspace
  </div>

  <p class="pcb-hero-copy">
    Inspect, understand and document printed circuit board
    quality with your trained AI model.
  </p>

  <div style="margin-top:15px;">
    <span class="pcb-pill">✦ AI-assisted inspection</span>
  </div>
</div>
""", unsafe_allow_html=True)

st.write("")


# =========================================================
# 9. NAVIGATION
# =========================================================

tab_inspect, tab_batch, tab_history, tab_workspace = st.tabs([
    "◈  Inspect PCB",
    "▦  Batch inspection",
    "◷  Inspection history",
    "✎  Workspace"
])


# =========================================================
# 10. SINGLE INSPECTION — UPLOAD OR CAMERA
# =========================================================

with tab_inspect:

    st.subheader("New inspection")

    st.caption(
        "Upload a PCB image or capture one directly with your device camera."
    )

    input_tab_upload, input_tab_camera = st.tabs([
        "Upload image",
        "Use camera"
    ])

    uploaded_file = None
    camera_file = None

    with input_tab_upload:

        uploaded_file = st.file_uploader(
            "Choose a PCB image",
            type=["png", "jpg", "jpeg", "bmp"],
            key="single_pcb_upload"
        )

    with input_tab_camera:

        camera_file = st.camera_input(
            "Capture a PCB image",
            key="pcb_camera_capture"
        )

    selected_file = (
        camera_file
        if camera_file is not None
        else uploaded_file
    )

    if selected_file is not None:

        try:

            original = Image.open(selected_file).convert("RGB")

            st.markdown("#### Image preview")

            st.image(
                original,
                use_container_width=True
            )

            if st.button(
                "Run AI inspection",
                type="primary",
                key="run_single"
            ):

                if model is None:

                    st.error(
                        "The YOLO model is not loaded. "
                        "Check the model weights path in the sidebar."
                    )

                else:

                    with st.spinner("Analysing PCB image..."):

                        annotated, detections = run_detection(
                            original,
                            model,
                            confidence
                        )

                        record = create_record(
                            getattr(
                                selected_file,
                                "name",
                                "camera_capture.jpg"
                            ),
                            original,
                            annotated,
                            detections
                        )

                        st.session_state.current_inspection = record

                        add_history(
                            record["filename"],
                            detections
                        )

                    if hasattr(st, "toast"):
                        st.toast("Inspection completed successfully.", icon="✅")
                    else:
                        st.success("Inspection completed.")
                    st.rerun()

        except Exception as exc:

            st.error(
                f"Could not read or inspect this image: {exc}"
            )

    if st.session_state.current_inspection is not None:

        st.divider()

        st.subheader("Latest inspection report")

        show_report(
            st.session_state.current_inspection,
            "current"
        )


# =========================================================
# 11. BATCH INSPECTION
# =========================================================

with tab_batch:

    st.subheader("Batch inspection")

    st.caption(
        "Run the same trained model across multiple PCB images "
        "and export one summary."
    )

    batch_uploads = st.file_uploader(
        "Choose multiple PCB images",
        type=["png", "jpg", "jpeg", "bmp"],
        accept_multiple_files=True,
        key="batch_pcb_upload"
    )

    if batch_uploads:
        st.caption(
            f"{len(batch_uploads)} image(s) selected."
        )

    if st.button(
        "Run batch inspection",
        type="primary",
        key="run_batch"
    ):

        if model is None:

            st.error(
                "The YOLO model is not loaded. "
                "Check the weights path in the sidebar."
            )

        elif not batch_uploads:

            st.warning(
                "Upload at least one PCB image first."
            )

        else:

            batch_records = []
            progress = st.progress(0)

            for idx, file in enumerate(batch_uploads):

                try:

                    image = Image.open(file).convert("RGB")

                    annotated, detections = run_detection(
                        image,
                        model,
                        confidence
                    )

                    record = create_record(
                        file.name,
                        image,
                        annotated,
                        detections
                    )

                    batch_records.append(record)

                    add_history(
                        file.name,
                        detections
                    )

                except Exception as exc:

                    st.warning(
                        f"Skipped {file.name}: {exc}"
                    )

                progress.progress(
                    (idx + 1) / len(batch_uploads)
                )

            st.session_state.batch_results = batch_records

            if hasattr(st, "toast"):
                st.toast(f"Batch inspection completed: {len(batch_records)} image(s).", icon="✅")
            else:
                st.success(f"Completed {len(batch_records)} image(s).")

    if st.session_state.batch_results:

        records = st.session_state.batch_results

        summary_rows = [{
            "Image": rec["filename"],
            "Date": rec["timestamp"],
            "Total defects": rec["summary"]["total"],
            "Categories": rec["summary"]["categories"],
            "Defect summary": json.dumps(
                rec["summary"]["counts"]
            )
        } for rec in records]

        batch_df = pd.DataFrame(summary_rows)

        st.markdown("#### Batch results")

        total_images = len(records)

        total_defects = sum(
            r["summary"]["total"] for r in records
        )

        m1, m2, m3 = st.columns(3)

        m1.metric(
            "Images inspected",
            total_images
        )

        m2.metric(
            "Total defects",
            total_defects
        )

        m3.metric(
            "Boards with detections",
            sum(
                r["summary"]["total"] > 0
                for r in records
            )
        )

        st.dataframe(
            batch_df,
            use_container_width=True,
            hide_index=True
        )
        # MOST COMMON DEFECTS

        st.markdown("#### Most Common Defects Across All Boards")

        all_defects = Counter()
        for rec in records:
            all_defects.update(rec["summary"]["counts"])

        if all_defects:
            common_df = pd.DataFrame(
                all_defects.most_common(),
                columns=["Defect", "Occurrences"]
            )

            col1, col2 = st.columns([1.6, 1])

            with col1:
                fig = px.bar(
                    common_df,
                    x="Defect",
                    y="Occurrences",
                    color="Occurrences",
                    color_continuous_scale=["#DCEBFF", "#3978D5"],
                    text="Occurrences"
                )
                fig.update_layout(
                    title="Most Frequently Detected Defects",
                    showlegend=False,
                    coloraxis_showscale=False,
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    font_color="#34445B"
                )
                fig.update_traces(textposition="outside")
                st.plotly_chart(
                    fig,
                    use_container_width=True,
                    key="batch_common_defects"
                )

            with col2:
                st.markdown("**Defect Ranking**")
                for rank, (name, count) in enumerate(
                    all_defects.most_common(5), 1
                ):
                    st.write(f"**#{rank} {name}**")
                    st.progress(count / max(all_defects.values()))
                    st.caption(f"{count} occurrences")
        else:
            st.success("No defects detected across the inspected boards.")

        st.download_button(
            "Download batch CSV",
            data=make_csv_bytes(summary_rows),
            file_name="pcb_batch_inspection_summary.csv",
            mime="text/csv",
            key="batch_summary_download"
        )

        for i, rec in enumerate(records):
            with st.expander(
                f"{rec['filename']} · {rec['summary']['total']} defect(s)"
            ):
                show_report(rec, f"batch_{i}")


# =========================================================
# 12. INSPECTION HISTORY
# =========================================================

with tab_history:

    st.subheader("Inspection history")

    st.caption(
        "Records are retained during the current Streamlit session."
    )

    if st.session_state.history:

        history_df = pd.DataFrame(
            st.session_state.history
        )

        h1, h2 = st.columns(2)

        h1.metric(
            "Total inspections",
            len(history_df)
        )

        h2.metric(
            "Total defects recorded",
            int(history_df["Total Defects"].sum())
        )

        st.dataframe(
            history_df,
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "Download history CSV",
            data=history_df.to_csv(
                index=False
            ).encode("utf-8-sig"),
            file_name="pcb_inspection_history.csv",
            mime="text/csv",
            key="history_download"
        )

        with st.popover("Clear inspection history"):
            st.warning("This clears the inspection history for the current session.")
            if st.button(
                "Yes, clear history",
                type="primary",
                key="confirm_clear_history"
            ):
                st.session_state.history = []
                if hasattr(st, "toast"):
                    st.toast("Inspection history cleared.", icon="🧹")
                st.rerun()

    else:

        st.info(
            "No inspections have been recorded in this session yet."
        )
    # =========================================================
# 13. WORKSPACE — STICKY NOTES + ANNOTATION
# =========================================================

with tab_workspace:

    st.subheader("Inspection workspace")

    st.caption(
        "Keep quick sticky notes and annotate your latest inspected PCB in one place."
    )

    notes_tab, annotate_tab = st.tabs([
        "▤  Sticky notes",
        "✎  Image annotation"
    ])

    # -----------------------------------------------------
    # STICKY NOTES
    # -----------------------------------------------------

    with notes_tab:

        st.markdown("#### Quick notes")

        st.caption(
            "Use this space for inspection reminders, observations and follow-up tasks."
        )

        with st.form(
            "add_sticky_note_form",
            clear_on_submit=True
        ):

            note_title = st.text_input(
                "Note title",
                placeholder="e.g. Connector area review"
            )

            note_body = st.text_area(
                "Your note",
                placeholder="Write an observation, reminder or action item...",
                height=115
            )

            note_submit = st.form_submit_button(
                "＋ Add sticky note",
                type="primary"
            )

        if note_submit:

            if note_body.strip():

                st.session_state.sticky_notes.insert(0, {
                    "title": note_title.strip() or "Inspection note",
                    "body": note_body.strip(),
                    "created": datetime.now().strftime(
                        "%d %b %Y · %H:%M"
                    )
                })

                if hasattr(st, "toast"):
                    st.toast("Sticky note added.", icon="📝")
                else:
                    st.success("Note added to this session.")

            else:

                st.warning(
                    "Write something in the note before saving."
                )

        if st.session_state.sticky_notes:

            st.markdown("#### Your notes")

            for idx, note in enumerate(
                st.session_state.sticky_notes
            ):

                with st.container(border=True):

                    c1, c2 = st.columns([5, 1])

                    with c1:

                        st.markdown(
                            f"**{note['title']}**"
                        )

                        st.caption(note["created"])

                    with c2:

                        if st.button(
                            "Delete",
                            key=f"delete_note_{idx}"
                        ):

                            st.session_state.sticky_notes.pop(idx)
                            st.rerun()

                    st.write(note["body"])

        else:

            st.info(
                "Your sticky notes will appear here after you add one."
            )

        st.caption(
            "Notes are currently stored for this active Streamlit session."
        )

    # -----------------------------------------------------
    # IMAGE ANNOTATION
    # -----------------------------------------------------

    with annotate_tab:

        st.markdown("#### Annotate an inspected PCB")

        record = st.session_state.current_inspection

        if record is None:

            st.info(
                "Run a single PCB inspection first. "
                "Its detection image will appear here."
            )

        elif not CANVAS_AVAILABLE:

            st.warning(
                "The drawing component is not installed. "
                "In the VS Code terminal run: "
                "python -m pip install streamlit-drawable-canvas"
            )

        else:

            st.caption(
                "Mark areas, circle defects, draw arrows/lines "
                "and save the annotated image."
            )

            tool_col1, tool_col2, tool_col3 = st.columns(3)

            with tool_col1:

                drawing_mode = st.selectbox(
                    "Drawing tool",
                    [
                        "freedraw",
                        "line",
                        "rect",
                        "circle",
                        "transform"
                    ],
                    format_func=lambda x: {
                        "freedraw": "Pen",
                        "line": "Line",
                        "rect": "Rectangle",
                        "circle": "Circle",
                        "transform": "Move / select"
                    }[x],
                    key="annotation_tool"
                )

            with tool_col2:

                color_options = {
                    "Blue": "#3978D5",
                    "Teal": "#269C98",
                    "Coral": "#E06D72",
                    "Amber": "#E8A640",
                    "Violet": "#8067B5",
                    "White": "#FFFFFF"
                }

                color_name = st.selectbox(
                    "Pen colour",
                    list(color_options.keys()),
                    key="annotation_color"
                )

                stroke_color = color_options[color_name]

            with tool_col3:

                stroke_width = st.slider(
                    "Brush size",
                    min_value=1,
                    max_value=18,
                    value=4,
                    key="annotation_width"
                )

            base_image = record["annotated"]

            max_width = 920

            scale = min(
                1.0,
                max_width / base_image.width
            )

            canvas_width = max(
                1,
                int(base_image.width * scale)
            )

            canvas_height = max(
                1,
                int(base_image.height * scale)
            )

            canvas_background = base_image.resize(
                (canvas_width, canvas_height)
            )

            canvas_result = st_canvas(
                fill_color="rgba(57, 120, 213, 0.10)",
                stroke_width=stroke_width,
                stroke_color=stroke_color,
                background_image=canvas_background,
                update_streamlit=True,
                height=canvas_height,
                width=canvas_width,
                drawing_mode=drawing_mode,
                key=f"pcb_canvas_{st.session_state.canvas_version}",
                return_image_data=True,
            )

            annotation_note = st.text_area(
                "Annotation note",
                value=record.get("notes", ""),
                placeholder="Example: Recheck this region under magnification...",
                height=85,
                key="annotation_note_editor"
            )

            record["notes"] = annotation_note

            save_col, reset_col = st.columns(2)

            with save_col:

                if st.button(
                    "Save annotated image",
                    type="primary",
                    key="save_annotation"
                ):

                    try:
                        final_image = compose_annotation_image(
                            base_image=record["annotated"],
                            canvas_image_data=canvas_result.image_data,
                            canvas_background=canvas_background
                        )

                        saved_png = image_to_png_bytes(final_image)
                        st.session_state.saved_annotations[
                            record["filename"]
                        ] = saved_png

                        st.toast(
                            "Annotated PCB image saved successfully.",
                            icon="✅"
                        )

                    except Exception as exc:
                        st.error(f"Could not save the annotation: {exc}")

            with reset_col:

                if st.button(
                    "Reset drawing",
                    key="reset_annotation"
                ):

                    st.session_state.canvas_version += 1
                    st.rerun()

            saved = st.session_state.saved_annotations.get(
                record["filename"]
            )

            if saved:
                st.markdown("#### Saved annotation preview")
                try:
                    saved_preview = Image.open(BytesIO(saved)).convert("RGB")
                    st.image(
                        saved_preview,
                        caption="This is the exact image that will be downloaded.",
                        use_container_width=True
                    )
                except Exception as exc:
                    st.error(f"Could not display the saved preview: {exc}")

                st.download_button(
                    "Download annotated PCB image",
                    data=saved,
                    file_name=f"{Path(record['filename']).stem}_annotated.png",
                    mime="image/png",
                    key="download_annotation",
                    type="primary"
                )


# =========================================================
# 14. FOOTER
# =========================================================

st.divider()

st.markdown("""
<div style="text-align:center;padding:12px 0 4px 0;">
  <span style="font-size:10px;color:#8795A8;letter-spacing:1.25px;font-weight:700;">
    PCB INSIGHT · AI-ASSISTED QUALITY INSPECTION
  </span>
</div>
""", unsafe_allow_html=True)