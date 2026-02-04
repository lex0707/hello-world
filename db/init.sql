-- Orangetheory Fitness PostgreSQL Schema
-- Database: otf_data (created by Docker Compose)

CREATE SCHEMA IF NOT EXISTS orangetheory;

-- Member profile snapshot
CREATE TABLE orangetheory.members (
    id SERIAL PRIMARY KEY,
    member_uuid VARCHAR(64) UNIQUE NOT NULL,
    email VARCHAR(255),
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    home_studio_name VARCHAR(255),
    max_hr INTEGER,
    weight_lbs NUMERIC(6,2),
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Individual workout sessions
CREATE TABLE orangetheory.workouts (
    id SERIAL PRIMARY KEY,
    member_uuid VARCHAR(64) NOT NULL REFERENCES orangetheory.members(member_uuid),
    workout_id VARCHAR(128) UNIQUE NOT NULL,
    class_date DATE NOT NULL,
    class_time TIME,
    studio_name VARCHAR(255),
    coach_name VARCHAR(255),
    class_type VARCHAR(100),
    total_calories INTEGER,
    total_splat_points INTEGER,
    avg_hr INTEGER,
    max_hr INTEGER,
    avg_percent_hr NUMERIC(5,2),
    max_percent_hr NUMERIC(5,2),
    zone_1_minutes INTEGER DEFAULT 0,
    zone_2_minutes INTEGER DEFAULT 0,
    zone_3_minutes INTEGER DEFAULT 0,
    zone_4_minutes INTEGER DEFAULT 0,
    zone_5_minutes INTEGER DEFAULT 0,
    tread_distance_miles NUMERIC(6,2),
    tread_avg_speed NUMERIC(5,2),
    tread_max_speed NUMERIC(5,2),
    tread_avg_incline NUMERIC(5,2),
    tread_max_incline NUMERIC(5,2),
    rower_distance_meters NUMERIC(8,2),
    rower_avg_watts NUMERIC(6,2),
    rower_max_watts NUMERIC(6,2),
    rower_avg_stroke_rate NUMERIC(5,2),
    class_rating INTEGER,
    coach_rating INTEGER,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Daily summary (pre-aggregated for fast dashboard queries)
CREATE TABLE orangetheory.daily_summary (
    id SERIAL PRIMARY KEY,
    member_uuid VARCHAR(64) NOT NULL REFERENCES orangetheory.members(member_uuid),
    summary_date DATE NOT NULL,
    total_calories INTEGER DEFAULT 0,
    total_splat_points INTEGER DEFAULT 0,
    total_workouts INTEGER DEFAULT 0,
    avg_hr INTEGER,
    max_hr INTEGER,
    avg_calories_per_workout NUMERIC(6,2),
    avg_splats_per_workout NUMERIC(6,2),
    total_tread_distance_miles NUMERIC(8,2) DEFAULT 0,
    total_rower_distance_meters NUMERIC(10,2) DEFAULT 0,
    UNIQUE(member_uuid, summary_date)
);

-- Lifetime / rolling stats
CREATE TABLE orangetheory.lifetime_stats (
    id SERIAL PRIMARY KEY,
    member_uuid VARCHAR(64) UNIQUE NOT NULL REFERENCES orangetheory.members(member_uuid),
    total_classes_attended INTEGER DEFAULT 0,
    total_calories_burned INTEGER DEFAULT 0,
    total_splat_points INTEGER DEFAULT 0,
    total_tread_distance_miles NUMERIC(10,2) DEFAULT 0,
    total_rower_distance_meters NUMERIC(12,2) DEFAULT 0,
    avg_calories_per_class NUMERIC(6,2),
    avg_splats_per_class NUMERIC(6,2),
    first_class_date DATE,
    last_class_date DATE,
    current_streak INTEGER DEFAULT 0,
    longest_streak INTEGER DEFAULT 0,
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Benchmark / challenge results
CREATE TABLE orangetheory.benchmarks (
    id SERIAL PRIMARY KEY,
    member_uuid VARCHAR(64) NOT NULL REFERENCES orangetheory.members(member_uuid),
    challenge_name VARCHAR(255) NOT NULL,
    equipment_type VARCHAR(50),
    result_value NUMERIC(10,3),
    result_unit VARCHAR(50),
    challenge_date DATE,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(member_uuid, challenge_name, challenge_date)
);

-- Body composition (InBody scans)
CREATE TABLE orangetheory.body_composition (
    id SERIAL PRIMARY KEY,
    member_uuid VARCHAR(64) NOT NULL REFERENCES orangetheory.members(member_uuid),
    scan_date DATE NOT NULL,
    weight_lbs NUMERIC(6,2),
    body_fat_percent NUMERIC(5,2),
    muscle_mass_lbs NUMERIC(6,2),
    bmi NUMERIC(5,2),
    created_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(member_uuid, scan_date)
);

-- Heart rate telemetry (sampled, not second-by-second to save space)
CREATE TABLE orangetheory.hr_telemetry (
    id SERIAL PRIMARY KEY,
    workout_id VARCHAR(128) NOT NULL REFERENCES orangetheory.workouts(workout_id),
    timestamp_offset_sec INTEGER NOT NULL,
    heart_rate INTEGER,
    zone INTEGER,
    calories_cumulative INTEGER,
    splat_points_cumulative INTEGER
);

-- Index for fast lookups
CREATE INDEX idx_workouts_member_date ON orangetheory.workouts(member_uuid, class_date DESC);
CREATE INDEX idx_workouts_class_date ON orangetheory.workouts(class_date DESC);
CREATE INDEX idx_daily_summary_member_date ON orangetheory.daily_summary(member_uuid, summary_date DESC);
CREATE INDEX idx_hr_telemetry_workout ON orangetheory.hr_telemetry(workout_id);
CREATE INDEX idx_benchmarks_member ON orangetheory.benchmarks(member_uuid, challenge_date DESC);
CREATE INDEX idx_body_composition_member ON orangetheory.body_composition(member_uuid, scan_date DESC);

-- Function to update daily summary after workout insert
CREATE OR REPLACE FUNCTION orangetheory.update_daily_summary()
RETURNS TRIGGER AS $$
BEGIN
    INSERT INTO orangetheory.daily_summary (
        member_uuid, summary_date, total_calories, total_splat_points,
        total_workouts, avg_hr, max_hr, avg_calories_per_workout,
        avg_splats_per_workout, total_tread_distance_miles, total_rower_distance_meters
    )
    SELECT
        NEW.member_uuid,
        NEW.class_date,
        SUM(total_calories),
        SUM(total_splat_points),
        COUNT(*),
        AVG(avg_hr)::INTEGER,
        MAX(max_hr),
        AVG(total_calories),
        AVG(total_splat_points),
        SUM(COALESCE(tread_distance_miles, 0)),
        SUM(COALESCE(rower_distance_meters, 0))
    FROM orangetheory.workouts
    WHERE member_uuid = NEW.member_uuid AND class_date = NEW.class_date
    ON CONFLICT (member_uuid, summary_date)
    DO UPDATE SET
        total_calories = EXCLUDED.total_calories,
        total_splat_points = EXCLUDED.total_splat_points,
        total_workouts = EXCLUDED.total_workouts,
        avg_hr = EXCLUDED.avg_hr,
        max_hr = EXCLUDED.max_hr,
        avg_calories_per_workout = EXCLUDED.avg_calories_per_workout,
        avg_splats_per_workout = EXCLUDED.avg_splats_per_workout,
        total_tread_distance_miles = EXCLUDED.total_tread_distance_miles,
        total_rower_distance_meters = EXCLUDED.total_rower_distance_meters;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_update_daily_summary
    AFTER INSERT OR UPDATE ON orangetheory.workouts
    FOR EACH ROW
    EXECUTE FUNCTION orangetheory.update_daily_summary();
