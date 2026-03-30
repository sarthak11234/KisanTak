<div align="center">

# 🌿 KisanTak

### *SentinelGrid — AI-Powered Crop Disease Diagnostic Platform*

[![Python 3.10+](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![PyTorch](https://img.shields.io/badge/PyTorch-2.0+-EE4C2C?style=for-the-badge&logo=pytorch&logoColor=white)](https://pytorch.org/)
[![React](https://img.shields.io/badge/React-18-61DAFB?style=for-the-badge&logo=react&logoColor=black)](https://react.dev/)
[![WhatsApp](https://img.shields.io/badge/WhatsApp-25D366?style=for-the-badge&logo=whatsapp&logoColor=white)](https://waha.devlikeapro.com/)
[![Supabase](https://img.shields.io/badge/Supabase-3FCF8E?style=for-the-badge&logo=supabase&logoColor=white)](https://supabase.com/)


---

*A farmer sends a photo of a diseased leaf on WhatsApp. Within seconds, they receive an AI-powered diagnosis, a visual heatmap highlighting the affected area, and a localized treatment plan — all in their native language.*

**[Architecture](#-architecture) · [Tech Stack](#-tech-stack) · [Getting Started](#-getting-started) · [API Reference](#-api-reference)**

</div>

---

## 🎯 The Problem

India's smallholder farmers — over **120 million** families — lose an estimated **15–25%** of their crop yield annually to plant diseases. Most farmers lack access to agronomists and rely on trial-and-error treatments. By the time a disease is visually identified, it's often too late.

**KisanTak** (किसानटक — *farmer's shield*) bridges this gap by bringing deep-learning plant pathology directly to the farmer's WhatsApp.

---

## ✨ Key Features

| Feature | Description |
|---|---|
| 🔬 **AGRIFOLD Deep Learning** | VGG16 backbone with ECA (Efficient Channel Attention) for 10-class crop disease classification |
| 🗺️ **Visual Explainability** | JET-colormap heatmaps generated from ECA attention maps — farmers see *exactly* where the disease is |
| 🌐 **Multilingual Support** | Full support for **English**, **Hindi** (हिंदी), and **Marathi** (मराठी) via Bhashini NMT |
| 🤖 **Agentic Pipeline** | LangGraph state machine orchestrates diagnosis → triage → remedy → outbreak scanning autonomously |
| 🛡️ **Confidence-Based Triage** | ≥70% → auto-approve, 40–70% → send + flag, <40% → hold for expert review |
| 🦠 **Outbreak Detection** | Haversine-based geographic clustering detects disease hotspots (5 km radius, 7-day window) |
| 📊 **Command Center Dashboard** | Real-time React dashboard with live diagnostic grid, cluster map, and expert review panel |
| 💬 **WhatsApp-First UX** | Zero app downloads — farmers interact entirely through WhatsApp via WAHA |

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────────────┐
│                        KisanTak · SentinelGrid                        │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│   ┌──────────┐     ┌──────────────────────────────────────────────┐    │
│   │ 📱       │     │  FastAPI Backend (Port 8000)                 │    │
│   │ WhatsApp │────▶│                                              │    │
│   │ (Farmer) │     │  ┌────────────────────────────────────────┐  │    │
│   └──────────┘     │  │    LangGraph Diagnostic Pipeline       │  │    │
│        ▲           │  │                                        │  │    │
│        │           │  │  Image ─▶ AGRIFOLD ─▶ Triage ─▶ Remedy │  │    │
│   ┌────┴─────┐     │  │              │           │        │    │  │    │
│   │ 📱 WAHA  │◀───▶│  │         ECA Heatmap  Confidence  │    │  │    │
│   │ Docker   │     │  │              │       Filtering    │    │  │    │
│   │ Gateway  │     │  │              ▼           │        ▼    │  │    │
│   └──────────┘     │  │         Static File   Expert   Outbreak│  │    │
│                    │  │         Serving        Review   Scanner │  │    │
│                    │  └────────────────────────────────────────┘  │    │
│                    │                    │                          │    │
│                    └────────────────────┼──────────────────────────┘    │
│                                        │                                │
│   ┌──────────┐     ┌──────────┐  ┌─────┴──────┐   ┌──────────────┐    │
│   │ 🧠       │     │ 🗄️       │  │ 📊 React   │   │ 🌐 Bhashini  │    │
│   │ Gemini   │     │ Supabase │  │ Dashboard  │   │ Translation  │    │
│   │ AI       │     │ Postgres │  │ (Vite)     │   │ API          │    │
│   └──────────┘     └──────────┘  └────────────┘   └──────────────┘    │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### 🔁 The Diagnostic Pipeline

```
 Farmer sends               AGRIFOLD                Triage Agent           Remedy Engine
 leaf photo            VGG16 + ECA Attention     Confidence Routing      Localized Treatment
     │                       │                        │                       │
     ▼                       ▼                        ▼                       ▼
 ┌────────┐  download   ┌─────────┐  classify   ┌─────────┐  approved  ┌─────────┐
 │WhatsApp├────────────▶│ 224×224 ├────────────▶│  ≥70%?  ├──────────▶│ Send    │
 │ Image  │  preprocess │ /255    │  softmax    │  40-70% │  +flag    │ Remedy  │
 └────────┘             │ norm    │             │  <40%   ├──hold───▶ │+Heatmap │
                        └─────────┘             └─────────┘           └────┬────┘
                                                                          │
                                                                          ▼
                                                                    ┌─────────┐
                                                                    │Outbreak │
                                                                    │ Scanner │
                                                                    │ (5km    │
                                                                    │ radius) │
                                                                    └─────────┘
```

---

## 🧠 ML Model — AGRIFOLD

KisanTak uses a modified **VGG16** architecture enhanced with **Efficient Channel Attention (ECA)** blocks, ported from the [MODAL-UNINA/AGRIFOLD](https://github.com/MODAL-UNINA/AGRIFOLD) research project.

### Architecture

```
Input (224×224×3)
    │
    ▼
Conv1–Conv2 (64 filters) → ECA Attention
    │
Conv3–Conv4 (128 filters) → ECA Attention
    │
Conv5–Conv7 (256 filters) → ECA Attention
    │
Conv8–Conv10 (512 filters) → ECA Attention
    │
Conv11–Conv13 (512 filters) → ECA Attention
    │
Flatten → FC(4096) → FC(4096) → FC(10)
    │
Softmax → Disease Prediction
```

### Disease Classes (10)

| # | Disease | # | Disease |
|---|---|---|---|
| 0 | ✅ Healthy | 5 | Black Rot |
| 1 | Late Blight | 6 | Rust |
| 2 | Early Blight | 7 | Brown Spot |
| 3 | Bacterial Spot | 8 | Yellow |
| 4 | Powdery Mildew | 9 | Mosaic |

### ECA Heatmaps

After inference, the last ECA block's feature maps are extracted, averaged across channels, normalized, and overlaid on the original image using a **JET colormap** at 40% alpha — giving farmers a visual explanation of *where* the AI detected disease.

---

## 🛠️ Tech Stack

| Layer | Technology | Purpose |
|---|---|---|
| **ML/AI** | PyTorch, VGG16+ECA | Disease classification & heatmap generation |
| **Backend** | FastAPI, Uvicorn | REST API, webhook handling, static file serving |
| **Agents** | LangGraph | Stateful diagnostic pipeline orchestration |
| **Database** | Supabase (PostgreSQL) | Diagnosis records, outbreak alerts, farmer sessions |
| **WhatsApp** | WAHA (Docker) | WhatsApp Web bridge via HTTP API |
| **Translation** | Bhashini NMT API | Hindi/Marathi translation for remedies |
| **Dashboard** | React 18, TypeScript, Vite | Real-time command center for experts |
| **AI Chat** | Google Gemini | Follow-up conversational support |

---

## 📁 Project Structure

```
KisanTak/
├── backend/
│   ├── main.py                  # FastAPI app entry point
│   ├── config.py                # Environment configuration
│   ├── agents/
│   │   ├── graph.py             # LangGraph state machine
│   │   ├── triage.py            # Confidence-based routing agent
│   │   └── outbreak.py          # Geographic cluster detection agent
│   ├── core/
│   │   ├── messaging.py         # WhatsApp provider abstraction (WAHA)
│   │   ├── remedy_engine.py     # Disease → treatment message formatter
│   │   ├── session.py           # Farmer session state manager
│   │   └── translation.py       # Bhashini NMT integration
│   ├── ml/
│   │   ├── model_loader.py      # VGG16WithECA architecture + singleton loader
│   │   ├── inference.py         # Full diagnosis pipeline (preprocess → predict → heatmap)
│   │   └── image_pipeline.py    # Image download, preprocessing, heatmap generation
│   ├── db/
│   │   └── database.py          # Supabase client + CRUD operations
│   ├── routes/
│   │   ├── callback.py          # WAHA webhook (incoming WhatsApp messages)
│   │   └── dashboard.py         # Dashboard API endpoints
│   ├── static/                  # Generated heatmap images (served to WAHA)
│   └── requirements.txt
├── dashboard/
│   └── src/
│       ├── App.tsx              # Command Center layout
│       ├── components/
│       │   ├── LiveGrid.tsx     # Real-time diagnostic data table
│       │   ├── ClusterMap.tsx   # Outbreak cluster visualization
│       │   ├── ExpertPanel.tsx  # Human-in-the-loop review panel
│       │   └── StatsBar.tsx     # Key metric indicators
│       └── hooks/
│           └── useRealtimeDiagnostics.ts  # Live data polling hook
├── data/
│   └── remedies.json            # Disease → treatment knowledge base
└── README.md
```

---

## 🚀 Getting Started

### Prerequisites

| Requirement | Purpose |
|---|---|
| **Python 3.10+** | Backend runtime |
| **Node.js 18+** | Dashboard frontend |
| **Docker** | WAHA WhatsApp gateway |
| **Supabase Project** | Database ([free tier](https://supabase.com/)) |
| **Bhashini API Key** | Hindi/Marathi translation ([register here](https://bhashini.gov.in/)) |
| *Optional:* Gemini API Key | Follow-up AI chat ([free tier](https://aistudio.google.com/apikey)) |

### 1. Clone & Setup

```bash
git clone https://github.com/sarthak11234/KisanTak.git
cd KisanTak

# Create virtual environment
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # macOS/Linux

# Install backend dependencies
pip install -r backend/requirements.txt

# Install dashboard dependencies
cd dashboard && npm install && cd ..
```

### 2. Environment Variables

```bash
cp backend/.env.example backend/.env
```

Edit `backend/.env` with your keys:

```env
# ─── AGRIFOLD Model ───
MODEL_WEIGHTS_PATH=ml/models/agrifold.pth

# ─── WAHA (WhatsApp HTTP API) ───
WAHA_API_URL=http://localhost:3000
WAHA_API_KEY=your-waha-api-key
WAHA_SESSION=default

# ─── Supabase ───
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your-supabase-anon-key
SUPABASE_SERVICE_KEY=your-supabase-service-role-key

# ─── Bhashini Translation ───
BHASHINI_API_KEY=your-bhashini-api-key
BHASHINI_USER_ID=your-bhashini-user-id

# ─── Gemini (optional) ───
GEMINI_API_KEY=your-gemini-api-key
```

### 3. Launch WAHA (WhatsApp Gateway)

```bash
docker run -d \
  --name waha \
  -p 3000:3000 \
  -e WHATSAPP_DEFAULT_ENGINE=WEBJS \
  -e WAHA_API_KEY_PLAIN=your-waha-api-key \
  devlikeapro/waha
```

> **📱 Action Required**: Navigate to `http://localhost:3000` and scan the QR code with WhatsApp to connect your number.

### 4. Supabase Schema

Create the following tables in your Supabase project:

```sql
-- Diagnostics table
CREATE TABLE diagnostics (
  id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
  farmer_id TEXT NOT NULL,
  disease_prediction TEXT NOT NULL,
  confidence_score FLOAT NOT NULL,
  remedy_text TEXT,
  image_url TEXT,
  heatmap_url TEXT,
  location_coord TEXT,
  requires_review BOOLEAN DEFAULT false,
  expert_approved BOOLEAN,
  metadata JSONB,
  created_at TIMESTAMPTZ DEFAULT now()
);

-- Outbreak alerts table
CREATE TABLE outbreak_alerts (
  id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
  disease_name TEXT NOT NULL,
  center_lat FLOAT NOT NULL,
  center_lon FLOAT NOT NULL,
  case_count INT NOT NULL,
  radius_meters FLOAT NOT NULL,
  created_at TIMESTAMPTZ DEFAULT now()
);
```

### 5. Start the Application

**Backend** (Terminal 1):
```bash
cd backend
python main.py
```
> API at `http://localhost:8000` · Swagger at `http://localhost:8000/docs`

**Dashboard** (Terminal 2):
```bash
cd dashboard
npm run dev
```
> Dashboard at `http://localhost:5173`

### 6. Configure Webhook

Register your webhook URL in WAHA so incoming WhatsApp messages reach the backend:

```bash
curl -X POST http://localhost:3000/api/default/webhooks \
  -H "Content-Type: application/json" \
  -H "X-Api-Key: your-waha-api-key" \
  -d '{
    "url": "http://host.docker.internal:8000/callback",
    "events": ["message"]
  }'
```

---

## 📡 API Reference

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/callback` | WAHA webhook — receives incoming WhatsApp messages |
| `GET` | `/health` | Health check |
| `GET` | `/api/diagnostics` | List all diagnosis records |
| `GET` | `/api/diagnostics/review` | Get flagged diagnoses requiring expert review |
| `POST` | `/api/diagnostics/{id}/approve` | Approve a flagged diagnosis |
| `POST` | `/api/diagnostics/{id}/reject` | Reject a flagged diagnosis |
| `GET` | `/static/{filename}` | Serve generated heatmap images |

---

## 🌍 How It Works — Farmer's Perspective

```
1. Farmer opens WhatsApp, sends "hi" to KisanTak number
   → Receives welcome message in their language

2. Farmer sends a photo of a diseased leaf
   → Image is downloaded and preprocessed (224×224, /255)

3. AGRIFOLD model classifies the disease
   → Returns disease name + confidence score

4. Triage agent decides the routing:
   • High confidence (≥70%)  → Auto-send diagnosis
   • Medium (40-70%)        → Send + flag for expert
   • Low (<40%)             → Hold, notify farmer an expert will review

5. Remedy engine formats treatment advice
   → Translated to farmer's language (EN/HI/MR)

6. Heatmap is generated from ECA attention maps
   → Sent as an image showing affected leaf areas

7. Outbreak scanner checks for geographic clusters
   → Alerts agricultural officers if 10+ cases within 5km
```

---

## 🤝 Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'feat: add amazing feature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

<div align="center">

**Built with ❤️ for Indian Farmers**

*FastAPI · PyTorch · LangGraph · WAHA · Supabase · React*

🌾 *KisanTak — किसानटक — Because every farmer deserves an AI agronomist.* 🌾

</div>
