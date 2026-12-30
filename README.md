# TerraMind
### AI-assisted Environmental Monitoring & Risk Awareness Platform

TerraMind is a web-based environmental monitoring prototype that brings weather information, climate indicators, map visualisation and environmental risk summaries into one interface. The project combines a React frontend with a Python/Flask API and includes a separate YOLO training workspace.

> **Project status:** Prototype / ongoing development. Some displayed environmental outputs are simulated or generated fallback data. They should not be treated as verified emergency alerts or operational hazard predictions.

## Overview

TerraMind is designed to help users explore environmental conditions for a selected location. The current backend exposes endpoints for weather, climate summaries, satellite-style visualisation, risk forecasts and action alerts.

## Current capabilities

- **Weather and air quality:** Retrieves current weather and air-quality information through the OpenWeather API.
- **Climate history view:** Returns generated fallback climate indicators; live NOAA integration is not implemented yet.
- **Map visualisation:** Uses Leaflet/OpenStreetMap and related map layers to display geographic context.
- **Satellite-style view:** Provides a placeholder image and simulated detection markers. Live satellite imagery ingestion and model inference are not currently connected to this endpoint.
- **Risk forecast and alerts:** Exposes forecast and alert API routes. Forecast generation currently includes fallback/demo logic and should be validated before any real-world use.
- **YOLO training workspace:** Contains scripts and supporting assets for model-training experiments under `yolo_training/`.

## Architecture

```text
TerraMind/
├── backend/                 # Flask REST API and data services
│   ├── app.py
│   ├── requirements.txt
│   └── ml_models/            # Model-related files
├── frontend/                # React user interface
│   ├── public/
│   └── src/
├── my-website-project/      # Additional frontend/prototype workspace
├── yolo_training/           # YOLO training scripts, data and reports
├── .gitignore
└── README.md
```

### High-level data flow

1. The React application collects a location or map coordinates from the user.
2. The frontend calls the Flask API on `http://localhost:5000`.
3. The backend requests supported live weather data from OpenWeather and generates fallback data for services that are not integrated.
4. The API returns JSON responses for the frontend to display.
5. The separate YOLO workspace supports model-training experiments; it is not currently wired into the satellite endpoint's live inference path.

## Technology stack

| Layer | Technologies |
|---|---|
| Frontend | React 18, JavaScript, Leaflet, React-Leaflet |
| Backend | Python, Flask, Flask-CORS |
| Data/API | OpenWeather API, generated climate fallback data |
| Mapping | Leaflet, OpenStreetMap |
| ML workspace | YOLO training assets and scripts |
| Python libraries | Requests, NumPy, Pandas, scikit-learn, Joblib |

## Getting started

### Prerequisites

- Python installed
- Node.js and npm installed
- An OpenWeather API key

### 1. Clone the repository

```bash
git clone https://github.com/parthg2106/Terramind.git
cd Terramind
```

### 2. Configure and run the backend

From the repository root:

```bash
cd backend
python -m venv .venv
```

Activate the environment:

**Windows Command Prompt**
```bat
.venv\Scripts\activate
```

**macOS / Linux**
```bash
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create a file named `backend/.env` and add your own API key:

```env
OPENWEATHER_API_KEY=your_openweather_api_key
```

Start the Flask server:

```bash
python app.py
```

The backend runs at `http://localhost:5000` in the current development configuration.

**Security:** Keep `.env` out of Git. Never commit API keys or place private API credentials in frontend code. If a key has ever been committed or exposed, revoke it and create a replacement.

### 3. Run the React frontend

Open a second terminal at the repository root:

```bash
cd frontend
npm install
npm start
```

The React development server normally runs at `http://localhost:3000`. The backend CORS configuration currently allows this local origin.

## Backend API

The Flask application currently defines these routes:

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | Backend health/status response |
| GET | `/api/weather/<location>` | Current weather, air quality and risk summary for a location |
| GET | `/api/climate/<location>` | Climate indicators for a named location |
| GET | `/api/climate/coordinates?lat=<lat>&lon=<lon>` | Climate indicators for coordinates |
| GET | `/api/satellite?lat=<lat>&lon=<lon>` | Satellite-style placeholder image and simulated detections |
| GET | `/api/risk-forecast?lat=<lat>&lon=<lon>&days=7` | Risk forecast (use `days=7` or `days=30`) |
| GET | `/api/alerts?lat=<lat>&lon=<lon>` | Action-alert response for coordinates |

Example health check:

```bash
curl http://localhost:5000/
```

Example risk forecast:

```bash
curl "http://localhost:5000/api/risk-forecast?lat=18.5204&lon=73.8567&days=7"
```

## Configuration notes

- The backend reads `OPENWEATHER_API_KEY` from `backend/.env`.
- The frontend code and backend CORS settings are configured for local development. Update the API base URL and CORS allowlist before deployment.
- The NOAA key is not currently used for a live NOAA data request; climate history is generated fallback data.
- Satellite imagery retrieval and detections in the current backend are simulated placeholders, not verified satellite analysis.
- Do not use prototype outputs for emergency response or safety-critical decisions.

## Roadmap

- [ ] Connect a real satellite imagery provider and document data provenance.
- [ ] Integrate and validate trained detection/segmentation models in the backend.
- [ ] Replace generated climate history with a supported live data source.
- [ ] Add automated tests for API routes and model outputs.
- [ ] Add frontend screenshots and a deployment guide.
- [ ] Configure production hosting, environment variables and CORS.

## Contributing

Contributions, bug reports and suggestions are welcome. For substantial changes, open an issue first to discuss the proposed update.

## License

No license has been specified yet. All rights remain with the respective copyright holders unless a license is added to this repository.
