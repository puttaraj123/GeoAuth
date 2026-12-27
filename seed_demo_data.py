"""
seed_demo_data.py - Populates sample user and audit logs for project viva & faculty demo.

Run this script if you want pre-configured demo users:
  python seed_demo_data.py
"""

from database import init_db, register_user, log_auth_attempt, DEFAULT_DB_PATH


def seed():
    print("Initializing database and inserting demo accounts...")
    init_db(DEFAULT_DB_PATH)

    # Demo User 1: Bangalore Campus (Tolerance: 100 meters)
    u1, m1 = register_user(
        username="student_demo",
        password="Pass@123",
        secret_lat=12.9716,
        secret_lon=77.5946,
        radius_meters=100.0,
        db_path=DEFAULT_DB_PATH
    )
    print(f"User 'student_demo': {m1}")

    # Insert a few sample audit logs for student_demo
    log_auth_attempt(
        username="student_demo",
        claimed_lat=12.9718,
        claimed_lon=77.5946,
        computed_distance=22.2,
        tolerance=100.0,
        status="SUCCESS",
        details="Authenticated (dist: 22.2m <= 100.0m)",
        db_path=DEFAULT_DB_PATH
    )
    log_auth_attempt(
        username="student_demo",
        claimed_lat=12.9740,
        claimed_lon=77.5946,
        computed_distance=266.8,
        tolerance=100.0,
        status="FAILED_DISTANCE",
        details="Distance (266.8m) exceeded radius (100.0m)",
        db_path=DEFAULT_DB_PATH
    )

    # Demo User 2: Mumbai Gateway (Tolerance: 200 meters)
    u2, m2 = register_user(
        username="faculty_evaluator",
        password="College@2026",
        secret_lat=18.9220,
        secret_lon=72.8347,
        radius_meters=200.0,
        db_path=DEFAULT_DB_PATH
    )
    print(f"User 'faculty_evaluator': {m2}")

    print("\n--- Pre-configured Demo Accounts for Viva Demo ---")
    print("1. Username: student_demo")
    print("   Password: Pass@123")
    print("   Secret Location: Bangalore Central (12.9716, 77.5946)")
    print("   Tolerance Radius: 100 meters")
    print("\n2. Username: faculty_evaluator")
    print("   Password: College@2026")
    print("   Secret Location: Gateway of India, Mumbai (18.9220, 72.8347)")
    print("   Tolerance Radius: 200 meters")
    print("--------------------------------------------------")


if __name__ == "__main__":
    seed()

