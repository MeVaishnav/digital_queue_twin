# Digital Queue Twin

## Project Summary

A universal digital twin of physical queues: ingest simulated device/sensor telemetry, compute real-time nowcast + short-term forecast of queue length and ETA, allow virtual-hold signups, and provide a business dashboard.

## Tech Stack

- **Backend**: Python 3.10+, FastAPI, Uvicorn
- **DB**: Postgres + TimescaleDB
- **ML**: LightGBM, pandas, scikit-learn
- **Frontend**: PWA (vanilla HTML/JS) & Streamlit Dashboard
- **Containerization**: Docker + docker-compose

## Quick Start (End-to-End Demo)

This project is designed to be run entirely with Docker and a few simple commands.

### Prerequisites

- Docker and Docker Compose installed.

### 1. Setup Environment Variables

Copy the example environment file and update any necessary values. The defaults should work for a local demo.

```bash
cp .env.example .env
# You can edit .env if you need to change ports or database credentials
```
