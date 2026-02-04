"""
Orangetheory Fitness REST API

Serves workout data from PostgreSQL to Home Assistant via REST sensors.
Runs as a lightweight FastAPI service on the Synology NAS.
"""

import os
from datetime import date, timedelta
from typing import Optional

import psycopg2
import psycopg2.extras
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import JSONResponse

load_dotenv()

DB_HOST = os.getenv("DB_HOST", "postgres")
DB_PORT = int(os.getenv("DB_PORT", "5432"))
DB_NAME = os.getenv("DB_NAME", "otf_data")
DB_USER = os.getenv("DB_USER", "otf")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")

app = FastAPI(title="OTF Dashboard API", version="1.0.0")


def get_db():
    return psycopg2.connect(
        host=DB_HOST, port=DB_PORT, dbname=DB_NAME,
        user=DB_USER, password=DB_PASSWORD,
        cursor_factory=psycopg2.extras.RealDictCursor,
    )


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/api/latest-workout")
def latest_workout():
    """Get the most recent workout - primary endpoint for the TAB5 dashboard."""
    conn = get_db()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT w.*, m.first_name, m.last_name
                FROM orangetheory.workouts w
                JOIN orangetheory.members m ON w.member_uuid = m.member_uuid
                ORDER BY w.class_date DESC, w.class_time DESC
                LIMIT 1
                """
            )
            row = cur.fetchone()
            if not row:
                return JSONResponse({"error": "No workouts found"}, status_code=404)
            # Convert date/time/decimal to serializable types
            return _serialize_row(row)
    finally:
        conn.close()


@app.get("/api/today-summary")
def today_summary():
    """Get today's workout summary (or most recent day with data)."""
    conn = get_db()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT ds.*, m.first_name, m.last_name
                FROM orangetheory.daily_summary ds
                JOIN orangetheory.members m ON ds.member_uuid = m.member_uuid
                ORDER BY ds.summary_date DESC
                LIMIT 1
                """
            )
            row = cur.fetchone()
            if not row:
                return JSONResponse({"error": "No summary data"}, status_code=404)
            return _serialize_row(row)
    finally:
        conn.close()


@app.get("/api/weekly-stats")
def weekly_stats(days: int = Query(default=7, ge=1, le=90)):
    """Aggregated stats for the past N days."""
    conn = get_db()
    try:
        with conn.cursor() as cur:
            since = date.today() - timedelta(days=days)
            cur.execute(
                """
                SELECT
                    COUNT(*) as workouts_count,
                    COALESCE(SUM(total_calories), 0) as total_calories,
                    COALESCE(SUM(total_splat_points), 0) as total_splats,
                    COALESCE(AVG(total_calories), 0) as avg_calories,
                    COALESCE(AVG(total_splat_points), 0) as avg_splats,
                    COALESCE(AVG(avg_hr), 0) as avg_heart_rate,
                    COALESCE(MAX(max_hr), 0) as peak_heart_rate,
                    COALESCE(SUM(tread_distance_miles), 0) as total_tread_miles,
                    COALESCE(SUM(rower_distance_meters), 0) as total_rower_meters
                FROM orangetheory.workouts
                WHERE class_date >= %s
                """,
                (since,),
            )
            row = cur.fetchone()
            return _serialize_row(row)
    finally:
        conn.close()


@app.get("/api/lifetime-stats")
def lifetime_stats():
    """Get lifetime stats."""
    conn = get_db()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT ls.*, m.first_name, m.last_name
                FROM orangetheory.lifetime_stats ls
                JOIN orangetheory.members m ON ls.member_uuid = m.member_uuid
                ORDER BY ls.updated_at DESC
                LIMIT 1
                """
            )
            row = cur.fetchone()
            if not row:
                return JSONResponse({"error": "No lifetime stats"}, status_code=404)
            return _serialize_row(row)
    finally:
        conn.close()


@app.get("/api/workouts")
def list_workouts(limit: int = Query(default=10, ge=1, le=100)):
    """List recent workouts."""
    conn = get_db()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT workout_id, class_date, class_time, studio_name, coach_name,
                       class_type, total_calories, total_splat_points,
                       avg_hr, max_hr, tread_distance_miles, rower_distance_meters
                FROM orangetheory.workouts
                ORDER BY class_date DESC, class_time DESC
                LIMIT %s
                """,
                (limit,),
            )
            rows = cur.fetchall()
            return [_serialize_row(r) for r in rows]
    finally:
        conn.close()


@app.get("/api/zone-breakdown")
def zone_breakdown():
    """Zone breakdown for the latest workout (for the TAB5 zone bar)."""
    conn = get_db()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT zone_1_minutes, zone_2_minutes, zone_3_minutes,
                       zone_4_minutes, zone_5_minutes, total_calories,
                       total_splat_points, class_date
                FROM orangetheory.workouts
                ORDER BY class_date DESC, class_time DESC
                LIMIT 1
                """
            )
            row = cur.fetchone()
            if not row:
                return JSONResponse({"error": "No workouts"}, status_code=404)
            return _serialize_row(row)
    finally:
        conn.close()


@app.get("/api/benchmarks")
def benchmarks():
    """List all benchmark results."""
    conn = get_db()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT challenge_name, equipment_type, result_value,
                       result_unit, challenge_date
                FROM orangetheory.benchmarks
                ORDER BY challenge_date DESC
                LIMIT 20
                """
            )
            return [_serialize_row(r) for r in cur.fetchall()]
    finally:
        conn.close()


def _serialize_row(row: dict) -> dict:
    """Convert non-serializable types in a dict row."""
    from decimal import Decimal
    from datetime import date as d, time as t, datetime as dt

    out = {}
    for k, v in row.items():
        if isinstance(v, Decimal):
            out[k] = float(v)
        elif isinstance(v, (d, dt)):
            out[k] = v.isoformat()
        elif isinstance(v, t):
            out[k] = v.strftime("%H:%M")
        else:
            out[k] = v
    return out
