# PCB INSIGHT -- AI Inspection

**An AI-assisted PCB defect inspection application powered by YOLOv8 and
Streamlit.**

PCB INSIGHT allows users to upload PCB images, run automated defect
detection, review visual results, inspect batches of boards, and export
inspection reports.

## Live demo

-   **Application:** https://pcb-insight-dndn.streamlit.app/
-   **GitHub repository:** https://github.com/dewep794/PCB-INSIGHT

## Features

-   **Single-board inspection:** Upload a PCB image and view the
    original image alongside the AI detection overlay.
-   **Six defect classes:** Detects `open`, `short`, `mousebite`,
    `spur`, `copper`, and `pin-hole`.
-   **Adjustable confidence:** Set the YOLO detection-confidence
    threshold. The current default is **0.40**.
-   **Batch inspection:** Inspect multiple PCB images and review
    aggregate results.
-   **Inspection history and workspace:** Review inspection information
    and use the available workspace tools.
-   **Manual annotation:** Add annotations and download the annotated
    image.
-   **Reports:** Export inspection results as PDF reports and detection
    data as CSV files.

## Model and technology

  Component               Technology
  ----------------------- -----------------------------------
  Object detection        YOLOv8
  Model framework         Ultralytics
  Deep learning           PyTorch
  Application interface   Streamlit
  Data handling           NumPy, pandas
  Visualisation           Plotly
  Image processing        Pillow, OpenCV (via dependencies)
  PDF reporting           ReportLab

The application uses the trained weights stored at:

``` text
runs/pcb_yolov8n_clean_v3/weights/best.pt
```

The model was fine-tuned using a dataset containing defective PCB images
and paired clean reference-template images.

## Model evaluation

The following are the recorded held-out test results at a confidence
threshold of **0.40**:

  Metric         Result
  ------------ --------
  Precision      94.88%
  Recall         92.54%
  mAP@50         93.00%
  mAP@50--95     65.44%

On the 500 clean images in the test set, 18 were flagged at this
threshold (3.6% image-level false-positive rate).

**Important evaluation note:** These results describe performance on the
prepared test dataset. The clean images were paired reference templates,
so performance on photographs of real PCBs, different cameras, lighting,
orientations, colours, and board designs still needs broader validation.
A model prediction is an inspection aid, not a certified quality
decision.

## Run locally

### 1. Clone the repository

``` bash
git clone https://github.com/dewep794/PCB-INSIGHT.git
cd PCB-INSIGHT
```

### 2. Create and activate a virtual environment

Windows PowerShell:

``` powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

``` powershell
python -m pip install -r requirements.txt
```

### 4. Start the application

``` powershell
python -m streamlit run pcb_insight_ready.py
```

The app will print a local URL in the terminal, usually
`http://localhost:8501`.

> For GPU-enabled local inference, install a PyTorch build compatible
> with your NVIDIA GPU and CUDA environment. Streamlit Cloud runs in a
> cloud environment and does not use your laptop's GPU.

## Repository structure

``` text
PCB-INSIGHT/
├── pcb_insight_ready.py
├── requirements.txt
├── packages.txt
└── runs/
    └── pcb_yolov8n_clean_v3/
        └── weights/
            └── best.pt
```

## Current scope and limitations

-   The model recognises the six defect classes listed above; it is not
    a general-purpose detector for every possible PCB fault.
-   Image appearance and quality matter. Images that differ
    substantially from the training data may produce missed detections
    or false alarms.
-   The confidence threshold controls which predictions are displayed;
    it does not guarantee that every displayed prediction is a true
    defect.
-   Results should be reviewed by a qualified person before making
    manufacturing or acceptance decisions.

## Acknowledgement

Built as an academic computer-vision project to explore AI-assisted
printed circuit board quality inspection using object detection.
