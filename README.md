# Image Transformation Service

A full-stack application that lets users **upload an image**, **remove its background**, **flip it horizontally**, and **host the result online** with a shareable URL.

---

## Features

| Feature | Detail |
|---|---|
| **Background Removal** | Third-party integration with [remove.bg](https://www.remove.bg/api) API (50 free calls/month) |
| **Horizontal Flip** | Local processing with Pillow |
| **Cloud Hosting** | Processed images uploaded to [ImgBB](https://api.imgbb.com) — each image gets a unique public URL |
| **Image Deletion** | Delete hosted images via the UI or API |
| **Polished UI** | Dark elegant theme, loading states, toast notifications, animations |

---

## Tech Stack

| Layer | Technology |
|---|---|
| **Frontend** | React + Vite + TypeScript |
| **Backend** | Python, FastAPI |
| **Image Processing** | Pillow (horizontal flip) |
| **Background Removal** | remove.bg REST API |
| **Cloud Storage** | ImgBB API |
| **Deployment** | Google Cloud App Engine |

---

## Project Structure

```
Image_Transformation_Service/
├── backend/
│   ├── app/
│   │   ├── config.py              # Centralised settings (Pydantic BaseSettings)
│   │   ├── main.py                # FastAPI app factory, CORS, static serving
│   │   ├── models/
│   │   │   └── schemas.py         # Pydantic response/request models
│   │   ├── routes/
│   │   │   └── images.py          # POST/GET/DELETE /api/images endpoints
│   │   └── services/
│   │       ├── background_removal.py   # remove.bg API integration
│   │       ├── cloud_storage.py        # ImgBB upload/list/delete + local registry
│   │       └── image_processing.py     # Pillow horizontal flip
│   ├── requirements.txt
│   ├── .env.example               # Template for environment variables
│   └── app.yaml                   # GCP App Engine config (git-ignored)
├── frontend/
│   ├── src/
│   │   ├── App.tsx                # Main app with upload + gallery
│   │   ├── components/
│   │   │   ├── UploadZone.tsx     # Drag-and-drop upload area
│   │   │   ├── ImageGallery.tsx   # Grid of processed images
│   │   │   └── ImageCard.tsx      # Individual image card with actions
│   │   └── ...
│   ├── package.json
│   └── vite.config.ts
├── deploy.sh                      # One-command build & deploy script
└── README.md
```

---

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/api/images` | Upload image → remove background → flip → host → return URL |
| `GET` | `/api/images` | List all processed images |
| `DELETE` | `/api/images/{id}` | Delete a processed image from cloud storage |
| `GET` | `/api/health` | Health check |

---

## Getting Started

### Prerequisites

- **Python 3.12+**
- **Node.js 18+** and npm
- API keys for [remove.bg](https://www.remove.bg/api) and [ImgBB](https://api.imgbb.com)

### 1. Clone the repo

```bash
git clone https://github.com/<your-username>/Image_Transformation_Service.git
cd Image_Transformation_Service
```

### 2. Backend setup

```bash
cd backend

# Create and activate virtual environment
python3 -m venv .venv
source .venv/bin/activate        # macOS/Linux
# .venv\Scripts\activate         # Windows

# Install dependencies
pip install -r requirements.txt

# Configure environment variables
cp .env.example .env
# Edit .env and add your actual API keys:
#   REMOVE_BG_API_KEY=your_key_here
#   IMGBB_API_KEY=your_key_here

# Start the backend
uvicorn app.main:app --reload --port 8000
```

The API will be available at **http://localhost:8000** and Swagger docs at **http://localhost:8000/docs**.

### 3. Frontend setup

```bash
cd frontend

# Install dependencies
npm install

# Start the dev server
npm run dev
```

The frontend will be available at **http://localhost:5173**.

---

## Deployment (Google Cloud App Engine)

1. Install the [Google Cloud SDK](https://cloud.google.com/sdk/docs/install)
2. Authenticate: `gcloud auth login`
3. Set your project: `gcloud config set project YOUR_PROJECT_ID`
4. Copy `app.yaml.example` or create `backend/app.yaml` with your API keys
5. Run the deploy script:

```bash
chmod +x deploy.sh
./deploy.sh
```

This builds the frontend, copies it into `backend/static/`, and deploys everything as a single App Engine service.

---

## Environment Variables

| Variable | Description | Required |
|---|---|---|
| `REMOVE_BG_API_KEY` | remove.bg API key (50 free calls/month) | Yes |
| `IMGBB_API_KEY` | ImgBB API key (free, no strict limit) | Yes |
| `ENVIRONMENT` | `development` or `production` | No (defaults to `development`) |

---

## How It Works

```
User uploads image
        │
        ▼
  ┌─────────────┐     ┌──────────────┐     ┌─────────────┐
  │  remove.bg   │ ──▶ │ Pillow Flip  │ ──▶ │   ImgBB     │
  │  (bg removal)│     │ (horizontal) │     │  (hosting)  │
  └─────────────┘     └──────────────┘     └─────────────┘
                                                  │
                                                  ▼
                                          Public URL returned
                                          to user in the UI
```

---

## License

MIT
