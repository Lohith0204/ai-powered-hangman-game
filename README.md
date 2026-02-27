# AI-Powered Hangman Game

**Production-Ready Serverless Gameplay & Business Analytics Platform**

---

### 🌐 Live Deployment
- **Game Engine**: Deployment in progress — links will be updated soon.
- **Analytics Dashboard**: Deployment in progress — links will be updated soon.

---

## Why This Project?
Modern applications are not just interactive — they are observable.

This project transforms a classic Hangman game into a data-driven platform capable of tracking player behavior, generating live analytics, and demonstrating production-grade serverless architecture patterns.

It showcases how gameplay telemetry can power business intelligence workflows.

---

## Overview

**AI-Powered Hangman Game** is a full-stack cloud application built around a stateless gameplay engine and real-time analytics workflow.

Instead of a coupled monolithic script, the system separates:
- **Player Interface**: A responsive, vanilla JS glassmorphism frontend.
- **Game Engine**: A stateless, serverless Python API for game logic and validation.
- **Persistent Storage**: A cloud-hosted PostgreSQL database.
- **Business Intelligence**: Real-time analytics dashboard visualizing gameplay telemetry.

---

## Features

- Stateless serverless gameplay engine.
- Persistent game session tracking.
- Difficulty-weighted scoring system.
- Letter-by-letter telemetry collection.
- Leaderboard ranking system.
- Real-time analytics dashboard.
- Rate limiting and backend abuse prevention.
- Secure environment variable configuration.

---

## Architecture

### System Flow
```mermaid
graph TD
    A[Player UI Frontend] -->|API Requests| B[Flask Serverless Backend]
    B -->|Game Engine Logic| C{Input Valid?}
    C -->|No| A
    C -->|Yes| D[Supabase PostgreSQL]
    D -->|Insert Session/Guess| E[Database]
    F[Analyst Dashboard] -->|Read Aggregations| E
```

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/start-game` | Creates a new session |
| POST | `/api/guess` | Processes player guess |
| GET | `/api/leaderboard` | Retrieves top scores |
| GET | `/api/health` | API health check |

---

## Database Design

The relational schema separates session lifecycle tracking from granular player actions.

```mermaid
erDiagram
    games ||--o{ guesses : contains

    games {
        uuid id
        text player_name
        text difficulty
        int attempts_used
        text result
        int score
    }

    guesses {
        uuid id
        uuid game_id
        text letter
        boolean correct
    }
```

---

## Security & Abuse Prevention

- Secrets isolated using environment variables.
- Dashboard password protection.
- Backend-only database access.
- Rate limiting per active session.
- Input validation and duplicate guess rejection.

---

## Demo

### Gameplay
![Gameplay GIF](docs/demo/Gameplay.gif)

### Analytics Dashboard
![Dashboard GIF](docs/demo/Dashboard.gif)

---

## Engineering Decisions & Design Rationale

### Why Flask over FastAPI?
While FastAPI is powerful, the Flask framework offers significantly lower configuration friction when deploying to Vercel's serverless Python environment, avoiding unnecessary ASGI complexity.

### Abuse Prevention Strategy
Backend validation ensures duplicate guess rejection and safe input handling, returned through standardized JSON response envelopes.

---

## Tech Stack

- **Backend API**: Python, Flask (Serverless Runtime)
- **Frontend**: HTML5, CSS3, JavaScript
- **Database**: Supabase PostgreSQL (`supabase-py`)
- **Analytics**: Streamlit, Pandas, Plotly Express

---

## Project Structure

```text
ai-powered-hangman-game/
├── analytics/            # Business Intelligence Dashboard
│   ├── charts.py         # Plotly Visualization Components
│   ├── dashboard.py      # Streamlit Entry Point & Auth
│   └── queries.py        # Database Data Retrieval
├── docs/                 # Project Documentation & Media
│   └── demo/             # Demo GIFs
├── static/               # Frontend Assets
│   ├── css/style.css     # Glassmorphism UI
│   └── js/app.js         # API Integration & DOM Logic
├── templates/            # Frontend Pages
│   ├── game.html
│   ├── index.html
│   └── leaderboard.html
├── app.py                # Serverless Flask API Routes
├── database.py           # Supabase Connection Helper
├── game.py               # Core Game Validation Engine
├── schema.sql            # Postgres Table & Index Definitions
├── vercel.json           # Cloud Deployment Config
└── requirements.txt      # Dependency Manifest
```

---

## Local Development

1. **Clone and Install**:
```bash
git clone https://github.com/Lohith0204/ai-powered-hangman-game.git
cd ai-powered-hangman-game
python -m venv venv
source venv/bin/activate  # venv\Scripts\activate on Windows
pip install -r requirements.txt
```

2. **Configuration**:
Create a `.env` file in the root directory:
```env
SUPABASE_URL=your_actual_supabase_url
SUPABASE_SECRET_KEY=your_actual_service_role_key
DASHBOARD_PASSWORD=admin123
```

3. **Run Services**:
In terminal 1 (Backend & Game UI):
```bash
python app.py
```
In terminal 2 (Analytics Dashboard):
```bash
streamlit run analytics/dashboard.py
```

---

## Deployment

### Vercel (Game Application)
The application is pre-configured for Vercel Serverless deployment via `vercel.json`. 
You must define `SUPABASE_URL` and `SUPABASE_SECRET_KEY` in your Vercel Environment Variables.

### Streamlit Cloud (Analytics)
The dashboard can be deployed instantly by connecting the repository to Streamlit Cloud.
You must define `SUPABASE_URL`, `SUPABASE_SECRET_KEY`, and `DASHBOARD_PASSWORD` in the Streamlit App Secrets.

---

## Future Roadmap

- AI-powered hint recommendation engine.
- Multiplayer game mode.
- OAuth authentication.
- Docker container deployment.
- Real-time websocket analytics.

---

## Author

**Sundhara Murthy Sreelohith**

Building cloud-native systems, intelligent data platforms, and analytics-driven applications with a focus on scalable backend engineering and applied AI.
