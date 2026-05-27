# Offline Intelligent Document Form-Filling Platform

An enterprise-grade, fully local AI-powered platform for extracting, classifying, explaining, and filling bank documents. The application runs entirely offline on local hardware with **zero cloud dependencies** (no OpenAI, Gemini, or paid SaaS API keys required), ensuring 100% data privacy and security.

The platform features a stunning, cyber-dark glassmorphic user interface built with a soothing slate-indigo color palette, an interactive split-pane document preview canvas, and a local speech-to-text input system.

---

## 🚀 Core Technology Stack

* **Frontend:** Next.js 15 (React 19, TypeScript), styled with Tailwind CSS, custom dark-glassmorphism panels, and Framer Motion micro-animations.
* **Backend:** FastAPI (Python 3.13) and Uvicorn.
* **Semantic LLM Reasoning:** Local **Ollama** server (supporting CPU-friendly models like `phi3:mini`, `llama3.2:3b`, or `gemma:2b`).
* **Computer Vision (CV):** **OpenCV** (`opencv-python-headless`) for adaptive threshold binarization, horizontal Morphological Open filters, and empty rectangular contour detection.
* **Optical Character Recognition (OCR):** **EasyOCR** (local neural-network text extractor for photos and scans).
* **Vector Document Parser:** **pdfplumber** (extracts high-fidelity text and exact vector layout rectangles/lines from digital PDFs).
* **Local Speech-to-Text (STT):** **Whisper** running locally via **faster-whisper** (highly optimized for local CPU execution).
* **Database & Persistence:** **SQLite** (local database for metadata, answers, and chat logs) and local filesystem storage.
* **Export Engine:** **ReportLab** for final PDF packet generation, and structured JSON output.

---

## 🏛️ System Architecture

The platform operates on a local decoupling boundary. The frontend speaks to a unified FastAPI service, which orchestrates local sub-services to process visual documents, execute NLP classification, and run speech-to-text mapping.

```mermaid
graph TD
    A[Frontend React UI] -- Uploads File --> B[FastAPI Gateway]
    B -- Original Document File --> C[Storage Service]
    B -- Layout Parsing --> D[OCR & CV Pipeline]
    B -- Semantic Classification --> E[AI LLM Service]
    
    subgraph Local OCR & Layout Canvas Engine
        D --> D1[pdfplumber Vector Extraction]
        D --> D2[OpenCV Morphological Contour Analyzer]
        D1 --> D3[Physical Bounding Boxes]
        D2 --> D3
    end
    
    subgraph Local LLM Reasoning Engine
        E --> E1[Ollama Server]
        E1 --> E2[Semantic Field Detection]
        E1 --> E3[Multilingual Explanation]
        E1 --> E4[Speech-to-Field Mapping]
    end
    
    D3 --> F[CvService Coordinate Zipping]
    E2 --> F
    F -- FormDocument with page bboxes --> B
    B -- FormDocument Metadata & Coordinates --> A
```

---

## 🛠️ Key Implementation Highlights

### 1. Hybrid CV & Digital PDF Layout coordinate Engine
To render gray-scale bounding boxes over form inputs on the UI, the backend extracts actual spatial locations (`bbox`) from two distinct document profiles:
* **Digital PDF Vector Extraction:** Uses `pdfplumber` to inspect the document structure, extracting exact vector dimensions of rectangular outlines (`page.rects`) and fillable lines (`page.lines`). For lines, a virtual text box is projected `22px` above the line.
* **Scanned Image Contour Detection:** Uses OpenCV to convert photos/scans to grayscale, applies Gaussian adaptive thresholding, and filters outer contours by size, height, and aspect ratio. This identifies physical checkboxes and write-in boxes.
* **Coordinate Mapping Heuristic:** We sort the physical bounding boxes vertically (top-to-bottom) and horizontally (left-to-right) and zip them with the semantic fields detected by the local LLM. Unmapped fields are stacked relatively using page margins. Bounding box coordinates are fully normalized between `0.0` and `1.0` so they scale perfectly regardless of screen size.

### 2. Dual-Directional Selection & Live Form Overlays
The frontend implements a high-fidelity 60/40 split-pane workspace coordinator:
* **Interactive Bounding Boxes:** Clicking a physical box on the document preview immediately focuses and scrolls to the corresponding checklist input field on the right.
* **Checklist Navigation:** Focusing or editing an input field on the right highlights the corresponding bounding box in the preview with a glowing cyan overlay.
* **Dynamic Overlay Fill:** The user's active answers are overlaid *directly on top of their physical coordinates* in the document preview canvas, giving the visual effect of the paper form being filled in real-time.

### 3. Local Multilingual Speech Input
* Powered by `faster-whisper` and local Ollama, the user can record audio answers in their preferred language (English, Hindi, Tamil, Telugu, Kannada).
* During recording, the voice pill displays custom CSS-animated soundwaves reflecting active recording states.
* Local Whisper transcribes the speech, and the local LLM maps the transcript values semantically to the target form fields, performing instant translation when needed (e.g., spoken Hindi translates to English form values).

---

## 🔄 Core User Workflow

1. **Upload Document:** User drops a bank PDF or photo scan in the cyber dropzone.
2. **Analysis Pipeline:** The backend runs OCR, executes OpenCV/PDFPlumber layout extraction, and prompts local Ollama to output semantic fields.
3. **Interactive Workspace:** The document is displayed on the left pane with gray-scale bounding boxes. Semantic fields are listed as input cards on the right.
4. **Active Filling:** User clicks on any box or card to start. 
   * **Voice Mode:** Speak the answer. Local Whisper transcribes and Ollama maps the response.
   * **Chat Mode:** Prompt the floating AI assistant to explain fields or draft custom responses.
5. **Autofill Heuristics:** Clicking "Autofill" propagates repeated canonical values (like Name, Phone, Account) safely across fields.
6. **Rule-Based Validation:** Clicking "Validate" triggers SQLite/regex checks for IFSC, PAN, Aadhaar, Phone, and Emails, highlighting active issues.
7. **Export & Print:** Once valid, the user exports a structured JSON packet and compiles a high-fidelity PDF form packet.

---

## 💻 Local Development Setup

### Prerequisite: Ollama
1. Download and install [Ollama](https://ollama.com).
2. Pull a CPU-friendly local model:
   ```powershell
   ollama pull phi3:mini
   ```

### 1. Backend Setup
1. Navigate to the backend directory:
   ```powershell
   cd backend
   ```
2. Create a virtual environment and activate it:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
3. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```
4. Start the FastAPI backend server:
   ```powershell
   python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
   ```

### 2. Frontend Setup
1. Navigate to the frontend directory:
   ```powershell
   cd ../frontend
   ```
2. Install npm dependencies:
   ```powershell
   npm.cmd install
   ```
3. Launch the Next.js development server:
   ```powershell
   npm.cmd run dev -- --hostname 127.0.0.1 --port 3000
   ```

4. Open [http://127.0.0.1:3000](http://127.0.0.1:3000) in your browser.

---

## 🔒 Security & Offline Compliance

* **100% Zero Egress:** No cloud webhooks, external analytics, or remote API queries.
* **Encrypted Sandbox:** Documents and SQLite records are kept under the `backend/data/` directories, protected by local filesystem permission boundaries.
* **Strict Masking:** Highly sensitive inputs (like government IDs, PINs, or account details) are handled inside memory boundaries and never stored in persistent LLM logs.
