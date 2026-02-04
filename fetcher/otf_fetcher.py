"""
Orangetheory Fitness Data Fetcher

Pulls workout data from the OTF API (https://github.com/NodeJSmith/otf-api)
and stores it in PostgreSQL. Designed to run daily at 11:30 AM via cron.
"""

import os
import sys
import logging
from datetime import date, timedelta
from decimal import Decimal

import pendulum
import psycopg2
from psycopg2.extras import execute_values
from dotenv import load_dotenv
from otf_api import Otf, OtfUser

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)],
)
log = logging.getLogger("otf_fetcher")

DB_HOST = os.getenv("DB_HOST", "postgres")
DB_PORT = int(os.getenv("DB_PORT", "5432"))
DB_NAME = os.getenv("DB_NAME", "otf_data")
DB_USER = os.getenv("DB_USER", "otf")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")

OTF_EMAIL = os.getenv("OTF_EMAIL", "")
OTF_PASSWORD = os.getenv("OTF_PASSWORD", "")

LOOKBACK_DAYS = int(os.getenv("LOOKBACK_DAYS", "7"))


def get_db_connection():
    return psycopg2.connect(
        host=DB_HOST,
        port=DB_PORT,
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
    )


def upsert_member(conn, otf: Otf):
    """Sync member profile to the database."""
    member = otf.members.get_member_detail()
    with conn.cursor() as cur:
        cur.execute(
            """
            INSERT INTO orangetheory.members (member_uuid, email, first_name, last_name, home_studio_name, max_hr)
            VALUES (%s, %s, %s, %s, %s, %s)
            ON CONFLICT (member_uuid) DO UPDATE SET
                email = EXCLUDED.email,
                first_name = EXCLUDED.first_name,
                last_name = EXCLUDED.last_name,
                home_studio_name = EXCLUDED.home_studio_name,
                max_hr = EXCLUDED.max_hr,
                updated_at = NOW()
            RETURNING member_uuid
            """,
            (
                str(member.member_uuid),
                member.email,
                member.first_name,
                member.last_name,
                getattr(member, "home_studio", {}).get("studio_name", None)
                if isinstance(getattr(member, "home_studio", None), dict)
                else None,
                getattr(member, "max_hr", None),
            ),
        )
    conn.commit()
    log.info("Member profile synced: %s %s", member.first_name, member.last_name)
    return str(member.member_uuid)


def fetch_and_store_workouts(conn, otf: Otf, member_uuid: str):
    """Fetch recent workouts and upsert into the database."""
    start_date = pendulum.today().subtract(days=LOOKBACK_DAYS)
    end_date = pendulum.today()

    log.info("Fetching workouts from %s to %s", start_date.to_date_string(), end_date.to_date_string())
    workouts = otf.workouts.get_workouts(start_date=start_date, end_date=end_date)
    log.info("Retrieved %d workouts", len(workouts))

    if not workouts:
        log.info("No workouts found in date range")
        return 0

    inserted = 0
    for w in workouts:
        workout_data = w.model_dump(exclude_none=True)

        # Extract zone times from the performance data
        zones = {}
        if hasattr(w, "zones") and w.zones:
            for zone in w.zones:
                zone_num = getattr(zone, "zone", None)
                minutes = getattr(zone, "minutes", 0)
                if zone_num is not None:
                    zones[f"zone_{zone_num}_minutes"] = minutes

        # Extract treadmill data
        tread = {}
        if hasattr(w, "treadmill") and w.treadmill:
            t = w.treadmill
            tread = {
                "tread_distance_miles": getattr(t, "total_distance", None),
                "tread_avg_speed": getattr(t, "avg_speed", None),
                "tread_max_speed": getattr(t, "max_speed", None),
                "tread_avg_incline": getattr(t, "avg_incline", None),
                "tread_max_incline": getattr(t, "max_incline", None),
            }

        # Extract rower data
        rower = {}
        if hasattr(w, "rower") and w.rower:
            r = w.rower
            rower = {
                "rower_distance_meters": getattr(r, "total_distance", None),
                "rower_avg_watts": getattr(r, "avg_watts", None),
                "rower_max_watts": getattr(r, "max_watts", None),
                "rower_avg_stroke_rate": getattr(r, "avg_stroke_rate", None),
            }

        workout_id = str(getattr(w, "performance_summary_id", None) or getattr(w, "id", None) or "")
        if not workout_id:
            log.warning("Skipping workout with no ID")
            continue

        class_date = getattr(w, "class_date", None) or getattr(w, "start_date", None)
        if hasattr(class_date, "date"):
            class_date = class_date.date()

        class_time = getattr(w, "class_time", None) or getattr(w, "start_time", None)

        try:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO orangetheory.workouts (
                        member_uuid, workout_id, class_date, class_time,
                        studio_name, coach_name, class_type,
                        total_calories, total_splat_points,
                        avg_hr, max_hr, avg_percent_hr, max_percent_hr,
                        zone_1_minutes, zone_2_minutes, zone_3_minutes,
                        zone_4_minutes, zone_5_minutes,
                        tread_distance_miles, tread_avg_speed, tread_max_speed,
                        tread_avg_incline, tread_max_incline,
                        rower_distance_meters, rower_avg_watts, rower_max_watts,
                        rower_avg_stroke_rate
                    ) VALUES (
                        %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s,
                        %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s
                    )
                    ON CONFLICT (workout_id) DO UPDATE SET
                        total_calories = EXCLUDED.total_calories,
                        total_splat_points = EXCLUDED.total_splat_points,
                        avg_hr = EXCLUDED.avg_hr,
                        max_hr = EXCLUDED.max_hr,
                        avg_percent_hr = EXCLUDED.avg_percent_hr,
                        max_percent_hr = EXCLUDED.max_percent_hr,
                        zone_1_minutes = EXCLUDED.zone_1_minutes,
                        zone_2_minutes = EXCLUDED.zone_2_minutes,
                        zone_3_minutes = EXCLUDED.zone_3_minutes,
                        zone_4_minutes = EXCLUDED.zone_4_minutes,
                        zone_5_minutes = EXCLUDED.zone_5_minutes
                    """,
                    (
                        member_uuid,
                        workout_id,
                        class_date,
                        class_time,
                        getattr(w, "studio_name", None),
                        getattr(w, "coach_name", None),
                        getattr(w, "class_type", None),
                        getattr(w, "total_calories", None),
                        getattr(w, "total_splat_points", None),
                        getattr(w, "avg_hr", None),
                        getattr(w, "max_hr", None),
                        getattr(w, "avg_percent_hr", None),
                        getattr(w, "max_percent_hr", None),
                        zones.get("zone_1_minutes", 0),
                        zones.get("zone_2_minutes", 0),
                        zones.get("zone_3_minutes", 0),
                        zones.get("zone_4_minutes", 0),
                        zones.get("zone_5_minutes", 0),
                        tread.get("tread_distance_miles"),
                        tread.get("tread_avg_speed"),
                        tread.get("tread_max_speed"),
                        tread.get("tread_avg_incline"),
                        tread.get("tread_max_incline"),
                        rower.get("rower_distance_meters"),
                        rower.get("rower_avg_watts"),
                        rower.get("rower_max_watts"),
                        rower.get("rower_avg_stroke_rate"),
                    ),
                )
            conn.commit()
            inserted += 1
        except psycopg2.IntegrityError:
            conn.rollback()
            log.debug("Workout %s already exists, skipped", workout_id)
        except Exception as e:
            conn.rollback()
            log.error("Error inserting workout %s: %s", workout_id, e)

    log.info("Upserted %d workouts", inserted)
    return inserted


def update_lifetime_stats(conn, otf: Otf, member_uuid: str):
    """Update lifetime stats from the API and local aggregation."""
    try:
        stats = otf.workouts.get_member_lifetime_stats_in_studio()
        stats_data = stats.model_dump(exclude_none=True)
    except Exception as e:
        log.warning("Could not fetch lifetime stats from API: %s. Aggregating locally.", e)
        stats_data = {}

    with conn.cursor() as cur:
        # Aggregate from local workout data
        cur.execute(
            """
            SELECT
                COUNT(*) as total_classes,
                COALESCE(SUM(total_calories), 0) as total_cal,
                COALESCE(SUM(total_splat_points), 0) as total_splats,
                COALESCE(SUM(tread_distance_miles), 0) as total_tread,
                COALESCE(SUM(rower_distance_meters), 0) as total_rower,
                AVG(total_calories) as avg_cal,
                AVG(total_splat_points) as avg_splats,
                MIN(class_date) as first_class,
                MAX(class_date) as last_class
            FROM orangetheory.workouts
            WHERE member_uuid = %s
            """,
            (member_uuid,),
        )
        row = cur.fetchone()

        cur.execute(
            """
            INSERT INTO orangetheory.lifetime_stats (
                member_uuid, total_classes_attended, total_calories_burned,
                total_splat_points, total_tread_distance_miles,
                total_rower_distance_meters, avg_calories_per_class,
                avg_splats_per_class, first_class_date, last_class_date,
                updated_at
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, NOW())
            ON CONFLICT (member_uuid) DO UPDATE SET
                total_classes_attended = EXCLUDED.total_classes_attended,
                total_calories_burned = EXCLUDED.total_calories_burned,
                total_splat_points = EXCLUDED.total_splat_points,
                total_tread_distance_miles = EXCLUDED.total_tread_distance_miles,
                total_rower_distance_meters = EXCLUDED.total_rower_distance_meters,
                avg_calories_per_class = EXCLUDED.avg_calories_per_class,
                avg_splats_per_class = EXCLUDED.avg_splats_per_class,
                first_class_date = EXCLUDED.first_class_date,
                last_class_date = EXCLUDED.last_class_date,
                updated_at = NOW()
            """,
            (
                member_uuid,
                row[0],
                row[1],
                row[2],
                row[3],
                row[4],
                row[5],
                row[6],
                row[7],
                row[8],
            ),
        )
    conn.commit()
    log.info("Lifetime stats updated: %d classes, %d total calories", row[0], row[1])


def fetch_benchmarks(conn, otf: Otf, member_uuid: str):
    """Fetch benchmark/challenge data."""
    try:
        from otf_api.models.workouts import EquipmentType

        for et in EquipmentType:
            benchmarks = otf.workouts.get_benchmarks_by_equipment(et)
            for b in benchmarks:
                if not b.challenge_histories:
                    continue
                for hist in b.challenge_histories:
                    try:
                        with conn.cursor() as cur:
                            cur.execute(
                                """
                                INSERT INTO orangetheory.benchmarks
                                    (member_uuid, challenge_name, equipment_type, result_value, result_unit, challenge_date)
                                VALUES (%s, %s, %s, %s, %s, %s)
                                ON CONFLICT (member_uuid, challenge_name, challenge_date) DO UPDATE SET
                                    result_value = EXCLUDED.result_value,
                                    result_unit = EXCLUDED.result_unit
                                """,
                                (
                                    member_uuid,
                                    b.challenge_name,
                                    str(et),
                                    getattr(hist, "result", None),
                                    getattr(hist, "unit", None),
                                    getattr(hist, "challenge_date", None),
                                ),
                            )
                        conn.commit()
                    except Exception as e:
                        conn.rollback()
                        log.debug("Benchmark insert error: %s", e)
        log.info("Benchmarks synced")
    except Exception as e:
        log.warning("Could not fetch benchmarks: %s", e)


def fetch_body_composition(conn, otf: Otf, member_uuid: str):
    """Fetch body composition (InBody) data."""
    try:
        compositions = otf.workouts.get_body_composition_list()
        for bc in compositions:
            scan_date = getattr(bc, "scan_date", None) or getattr(bc, "date", None)
            if hasattr(scan_date, "date"):
                scan_date = scan_date.date()
            try:
                with conn.cursor() as cur:
                    cur.execute(
                        """
                        INSERT INTO orangetheory.body_composition
                            (member_uuid, scan_date, weight_lbs, body_fat_percent, muscle_mass_lbs, bmi)
                        VALUES (%s, %s, %s, %s, %s, %s)
                        ON CONFLICT (member_uuid, scan_date) DO UPDATE SET
                            weight_lbs = EXCLUDED.weight_lbs,
                            body_fat_percent = EXCLUDED.body_fat_percent,
                            muscle_mass_lbs = EXCLUDED.muscle_mass_lbs,
                            bmi = EXCLUDED.bmi
                        """,
                        (
                            member_uuid,
                            scan_date,
                            getattr(bc, "weight", None),
                            getattr(bc, "body_fat_percentage", None),
                            getattr(bc, "muscle_mass", None),
                            getattr(bc, "bmi", None),
                        ),
                    )
                conn.commit()
            except Exception as e:
                conn.rollback()
                log.debug("Body composition insert error: %s", e)
        log.info("Body composition data synced")
    except Exception as e:
        log.warning("Could not fetch body composition: %s", e)


def main():
    log.info("=== OTF Data Fetch Starting ===")

    if not OTF_EMAIL or not OTF_PASSWORD:
        log.error("OTF_EMAIL and OTF_PASSWORD must be set")
        sys.exit(1)

    # Authenticate with OTF API
    log.info("Authenticating with OTF API...")
    otf = Otf(user=OtfUser(OTF_EMAIL, OTF_PASSWORD))
    log.info("Authentication successful")

    # Connect to PostgreSQL
    log.info("Connecting to PostgreSQL at %s:%s/%s", DB_HOST, DB_PORT, DB_NAME)
    conn = get_db_connection()

    try:
        member_uuid = upsert_member(conn, otf)
        fetch_and_store_workouts(conn, otf, member_uuid)
        update_lifetime_stats(conn, otf, member_uuid)
        fetch_benchmarks(conn, otf, member_uuid)
        fetch_body_composition(conn, otf, member_uuid)
        log.info("=== OTF Data Fetch Complete ===")
    except Exception as e:
        log.error("Fatal error: %s", e, exc_info=True)
        sys.exit(1)
    finally:
        conn.close()


if __name__ == "__main__":
    main()
