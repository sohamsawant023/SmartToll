# SmartToll AI

Intelligent Toll Analytics & Traffic Management System.

## Features
- **Phase 1: Deep Vision Core**: Real-time YOLO detection, ByteTrack tracking, seamless database storage.
- **Phase 2: Analytics Engine**: Virtual toll lines, automated dynamic revenue extraction, live lane density heatmaps.
- **Phase 3: Intelligence & Forecasting**: Scikit-Learn Multi-Layer Perceptrons predicting next hour traffic/revenue. Real-time recommendation system. CSV Report generation.
- **Phase 4: Advanced Computer Vision & Production**: Wrong Way, Stopped Vehicle, Emergency Vehicle detection. Auto Lane assignment, Speed parsing, Direction mapping. Frame-skipping optimized (30-60FPS). Fully Dockerized.

## Production Deployment (Phase 4)

### Prerequisites
- Docker & Docker Compose
- Or Python 3.10 & Node.js 18 (for manual start)

### Using Docker (Recommended for Production)
```bash
docker-compose up --build -d
```
Access the Dashboard: http://localhost:5173
API Endpoints: http://localhost:8000/docs

### Manual Windows Start
Just run the provided startup script:
```cmd
start.bat
```

## Architecture
- **Backend**: FastAPI (Python), Ultralytics YOLOv8, ByteTrack, Scikit-Learn
- **Database**: High-speed SQLite (WAL mode)
- **Frontend**: Vite + React, TailwindCSS, Recharts, Framer Motion

*SmartToll AI provides operational intelligence to complement existing systems like FASTag.*
