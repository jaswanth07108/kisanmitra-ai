# KisanMitra AI — Smart Farming Platform for Uttar Pradesh

**KisanMitra AI** is a full-stack, mobile-first agricultural software platform built specifically for small and marginal farmers in **Uttar Pradesh, India**. It brings crop disease diagnosis, live district weather alerts, mandi price comparison, soil health guidance, crop tracking, and a voice-enabled multilingual AI assistant (English, Hindi, Telugu) into one farmer-friendly application.

---

## Core Modules

1. **Farmer Dashboard** — Personalized welcome, UP district overview, quick-action buttons, registered crops, crop health chart, live weather summary, recent scans, and mandi highlights.
2. **AI Crop Disease Detection** — Upload or capture leaf photos (camera modal + file upload) for **Tomato, Potato, Rice, Cotton, and Chilli**. Preprocesses images with **OpenCV** (CLAHE lighting normalization, HSV chlorosis/necrotic spot segmentation) and runs **PyTorch MobileNetV2** inference when trained PlantVillage weights are provided, or transparently activates **Development / Demo Mode** (never faking neural predictions or random guesses) with low-confidence uncertainty warnings and KVK expert consultation requests.
3. **Weather & Crop Risk Monitoring** — Live meteorological data and 7-day forecasts for 16 UP districts via **Open-Meteo**, generating heavy rainfall, heat stress, wind, and high-humidity fungal alerts plus UP crop-specific precautions.
4. **Smart Mandi** — Compare minimum, maximum, and modal prices across UP mandis with 7-day trends. Supports live **Agmarknet (`data.gov.in`)** data via `DATA_GOV_API_KEY` and clearly flags sample/reference data when unconfigured.
5. **Soil & Crop Health Advisor** — Evaluates UP soil types (Alluvial/Doab, Clayey, Sandy Loam, Black/Mar, Usar/Alkaline), pH, and NPK levels. Refuses to invent missing lab values and guides farmers to district KVK Soil Health Card testing.
6. **Multilingual AI Farming Assistant** — English, Hindi (`हिन्दी`), and Telugu (`తెలుగు`) text & voice assistant (Web Speech API mic input + text-to-speech playback), powered by **Google Gemini (`gemini-4-hydrogen`)** via backend env var or Guided Offline Advisory Mode.
7. **Farmer Profile, My Crops & Scan History** — Persistent SQLAlchemy storage (SQLite default / PostgreSQL production), crop sowing records, scan observations, and system diagnostics.

---

## Tech Stack

- **Frontend**: React 18, Vite, Tailwind CSS, Lucide React, Recharts, React Router
- **Backend**: Python FastAPI, Pydantic v2, SQLAlchemy, HTTPX
- **AI / ML**: OpenCV (`cv2`), PyTorch + Torchvision (`MobileNetV2`), Scikit-learn, Matplotlib
- **Database**: SQLite (zero-config local) / PostgreSQL (`DATABASE_URL`)

---

## Project Structure

```text
kisanmitra-ai/
  frontend/
    src/
      components/
      context/
      hooks/
      i18n/
      layouts/
      pages/
      services/
  backend/
    app/
      ai/
      database/
      models/
      routes/
      services/
      config.py
      main.py
    tests/
    requirements.txt
    .env.example
  ml/
    dataset/
    training/
    models/
    evaluation/
  docs/
    API.md
    DEPLOYMENT.md
  README.md
```

---

## Quick Start (Local Development)

### 1. Backend Setup
```bash
cd backend
cp .env.example .env
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```
Backend API docs will be available at `http://127.0.0.1:8000/docs`.

### 2. Frontend Setup
```bash
cd frontend
npm install
npm run dev
```
Open `http://127.0.0.1:5173` in your browser.

### 3. Demo Account (For Quick Walkthrough)
Click **"Try Demo Farmer Account (Rajesh Kumar • Lucknow)"** on the login page, or sign in with:
- **Mobile**: `9876543210`
- **Password**: `kisan123`

Or click **Create Account** to register a new farmer profile in any UP district.

---

## ML Training & Evaluation (PlantVillage + Field Photos)

1. Prepare a leakage-safe train/val/test split (groups augmented variants by stem and deduplicates MD5 hashes):
   ```bash
   python ml/dataset/prepare_plantvillage.py --raw-dir path/to/raw_classes --output-dir ml/dataset/processed
   ```
2. Train MobileNetV2 transfer learning model:
   ```bash
   python ml/training/train_mobilenetv2.py --data-dir ml/dataset/processed --output ml/models/kisanmitra_mobilenetv2.pt --epochs 10
   ```
3. Evaluate on held-out test split and independent real-world field photos:
   ```bash
   python ml/evaluation/evaluate.py --weights ml/models/kisanmitra_mobilenetv2.pt --test-dir ml/dataset/processed/test
   ```
   Generates `evaluation_report.json` (accuracy, precision, recall, F1) and `confusion_matrix.png`.

---

## Running Automated Tests

```bash
cd backend
python -m pytest tests/test_api.py -v
```

```bash
cd frontend
npm run build
```

See [`docs/API.md`](docs/API.md) and [`docs/DEPLOYMENT.md`](docs/DEPLOYMENT.md) for full API & deployment instructions.
