# Orangetheory Fitness Dashboard for M5Stack TAB5

An ESPHome-based dashboard for the M5Stack TAB5 that displays daily Orangetheory Fitness
workout results, integrated with Home Assistant.

## Architecture

```
┌──────────────┐    ┌──────────────────────────────────────────────┐
│  M5Stack     │    │  Synology NAS (Docker)                       │
│  TAB5        │◄──►│  ┌────────────┐  ┌──────────┐  ┌─────────┐  │
│  (ESPHome)   │    │  │ Home       │  │ OTF Data │  │ Postgres│  │
│              │    │  │ Assistant  │◄─┤ Fetcher  ├─►│ DB      │  │
└──────────────┘    │  │            │  │ (cron)   │  │         │  │
                    │  │            │◄─┤ REST API │◄─┤         │  │
                    │  └────────────┘  └──────────┘  └─────────┘  │
                    └──────────────────────────────────────────────┘
```

### Components

| Component | Description |
|-----------|-------------|
| `esphome/` | ESPHome YAML for M5TAB5 with LVGL dashboard UI |
| `fetcher/` | Python service that pulls OTF data via [otf-api](https://github.com/NodeJSmith/otf-api) |
| `api/` | FastAPI REST service exposing workout data to Home Assistant |
| `db/` | PostgreSQL schema and migrations |
| `docker/` | Docker Compose stack for Synology NAS deployment |
| `homeassistant/` | HA configuration package (sensors, automations) |
| `.vscode/` | VS Code workspace settings |

## Prerequisites

- M5Stack TAB5 (ESP32-P4 + ESP32-C6)
- Home Assistant with ESPHome add-on (2025.9.3+)
- Synology NAS with Docker/Container Manager
- Orangetheory Fitness account credentials
- Python 3.11+
- MacBook Pro with VS Code

## Quick Start

1. **Deploy the database and services on Synology NAS:**
   ```bash
   cd docker
   cp .env.example .env
   # Edit .env with your OTF credentials and DB password
   docker-compose up -d
   ```

2. **Add the Home Assistant configuration:**
   ```bash
   cp homeassistant/otf_package.yaml /config/packages/otf_package.yaml
   # Restart Home Assistant
   ```

3. **Flash the M5TAB5:**
   - Open `esphome/m5tab5-otf-dashboard.yaml` in the ESPHome dashboard
   - Update WiFi credentials and API key
   - Flash to the TAB5

## Data Flow

1. **11:30 AM daily** - Cron triggers the Python fetcher
2. Fetcher authenticates with OTF API using your credentials
3. Workout data is parsed and stored in PostgreSQL
4. REST API serves the latest data as JSON
5. Home Assistant polls the REST API every 5 minutes
6. ESPHome TAB5 displays the data via Home Assistant entities
