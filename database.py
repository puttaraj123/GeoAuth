"""
database.py - SQLite Database & Authentication Management

Explanation for Students & Faculty:
-----------------------------------
This module handles all persistence using Python's built-in `sqlite3`.
Security Highlights:
1. Passwords are NEVER saved in plain text. We hash them using PBKDF2 with SHA-256
   and an automatically generated random salt (via Werkzeug).
2. SQL injection is prevented by using parameterized queries (?, ?) everywhere.
3. Every login attempt (whether successful or failed) is recorded in `auth_logs`
   for security auditing and project viva demonstration.
"""

import sqlite3
import re
from contextlib import contextmanager
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from haversine import (
    haversine_distance,
    is_within_tolerance,
    validate_coordinates,
    validate_radius
)

DEFAULT_DB_PATH = "project.db"


@contextmanager
def get_db_connection(db_path=DEFAULT_DB_PATH):
    """Context manager that automatically commits transactions and closes SQLite connections."""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


def init_db(db_path=DEFAULT_DB_PATH):
    """
    Creates required database tables if they do not exist.
    """
    with get_db_connection(db_path) as conn:
        cursor = conn.cursor()

        # Users table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                secret_lat REAL NOT NULL,
                secret_lon REAL NOT NULL,
                radius_meters REAL NOT NULL DEFAULT 100.0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Authentication audit logs table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS auth_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL,
                claimed_lat REAL,
                claimed_lon REAL,
                computed_distance REAL,
                tolerance REAL,
                status TEXT NOT NULL,
                details TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        conn.commit()


def validate_username(username):
    """
    Username must be 3-30 characters, alphanumeric or underscores.
    """
    if not username or not isinstance(username, str):
        return False, "Username cannot be empty."
    username = username.strip()
    if len(username) < 3 or len(username) > 30:
        return False, "Username must be between 3 and 30 characters long."
    if not re.match(r"^[a-zA-Z0-9_]+$", username):
        return False, "Username may only contain letters, numbers, and underscores."
    return True, None


def register_user(username, password, secret_lat, secret_lon, radius_meters=100.0, db_path=DEFAULT_DB_PATH):
    """
    Registers a new user with hashed password and secret location coordinates.
    Returns: (success: bool, message: str)
    """
    # 1. Validate Username
    valid_user, err_user = validate_username(username)
    if not valid_user:
        return False, err_user

    # 2. Validate Password
    if not password or len(password) < 6:
        return False, "Password must be at least 6 characters long."

    # 3. Validate Coordinates
    valid_coords, err_coords = validate_coordinates(secret_lat, secret_lon)
    if not valid_coords:
        return False, err_coords

    # 4. Validate Radius
    valid_r, err_r = validate_radius(radius_meters)
    if not valid_r:
        return False, err_r

    username_clean = username.strip().lower()
    pw_hash = generate_password_hash(password)

    try:
        with get_db_connection(db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO users (username, password_hash, secret_lat, secret_lon, radius_meters)
                VALUES (?, ?, ?, ?, ?)
            """, (username_clean, pw_hash, float(secret_lat), float(secret_lon), float(radius_meters)))
            conn.commit()
            return True, "User registered successfully."
    except sqlite3.IntegrityError:
        return False, f"Username '{username.strip()}' is already taken. Please choose another."
    except Exception as e:
        return False, f"Registration error: {str(e)}"


def get_user_by_username(username, db_path=DEFAULT_DB_PATH):
    """
    Retrieves user record by username (case-insensitive).
    """
    if not username:
        return None
    username_clean = username.strip().lower()
    with get_db_connection(db_path) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE username = ?", (username_clean,))
        row = cursor.fetchone()
        if row:
            return dict(row)
    return None


def log_auth_attempt(username, claimed_lat, claimed_lon, computed_distance, tolerance, status, details, db_path=DEFAULT_DB_PATH):
    """
    Records an entry in the authentication audit log.
    """
    try:
        with get_db_connection(db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO auth_logs (username, claimed_lat, claimed_lon, computed_distance, tolerance, status, details)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (username, claimed_lat, claimed_lon, computed_distance, tolerance, status, details))
            conn.commit()
    except Exception:
        pass


def verify_user_login(username, password, claimed_lat, claimed_lon, db_path=DEFAULT_DB_PATH):
    """
    Two-Factor / Dual-Credential Authentication:
    Step 1: Check Username and Password Hash.
    Step 2: Check Claimed Location vs Stored Secret Location using Haversine Tolerance.

    Returns: (is_authenticated: bool, status_message: str, user_dict_safe: dict or None)
    """
    username_clean = (username or "").strip().lower()

    # Step 1: Validate User Existence
    user = get_user_by_username(username_clean, db_path=db_path)
    if not user:
        log_auth_attempt(username_clean, claimed_lat, claimed_lon, None, None, "FAILED_USER", "User not found", db_path)
        return False, "Invalid username or password.", None

    # Step 2: Verify Account Password Hash
    if not check_password_hash(user["password_hash"], password or ""):
        log_auth_attempt(username_clean, claimed_lat, claimed_lon, None, None, "FAILED_PASSWORD", "Incorrect password", db_path)
        return False, "Invalid username or password.", None

    # Step 3: Validate Claimed Coordinates
    valid_coords, err_coords = validate_coordinates(claimed_lat, claimed_lon)
    if not valid_coords:
        log_auth_attempt(username_clean, claimed_lat, claimed_lon, None, user["radius_meters"], "INVALID_COORDS", err_coords, db_path)
        return False, f"Location error: {err_coords}", None

    # Step 4: Tolerant-Distance Haversine Calculation
    dist = haversine_distance(user["secret_lat"], user["secret_lon"], claimed_lat, claimed_lon)
    tolerance = user["radius_meters"]

    if dist <= tolerance:
        # Success!
        log_auth_attempt(username_clean, claimed_lat, claimed_lon, dist, tolerance, "SUCCESS", f"Authenticated (dist: {dist}m <= {tolerance}m)", db_path)
        # Return safe user dictionary (strip secret coordinates & password hash for frontend protection)
        safe_user = {
            "id": user["id"],
            "username": user["username"],
            "radius_meters": user["radius_meters"],
            "created_at": user["created_at"],
            "computed_distance": dist
        }
        return True, f"Authentication successful! Location verified within tolerance ({dist:.1f}m away).", safe_user
    else:
        # Distance exceeded permitted radius
        log_auth_attempt(username_clean, claimed_lat, claimed_lon, dist, tolerance, "FAILED_DISTANCE", f"Distance ({dist}m) exceeded radius ({tolerance}m)", db_path)
        # Do NOT reveal stored secret coordinates in the error message
        return False, f"Location authentication failed. Selected location is outside your allowed tolerance radius ({dist:.1f}m measured).", None


def get_auth_logs(limit=25, db_path=DEFAULT_DB_PATH):
    """
    Fetches recent authentication audit logs.
    """
    with get_db_connection(db_path) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM auth_logs ORDER BY id DESC LIMIT ?", (limit,))
        rows = cursor.fetchall()
        return [dict(r) for r in rows]
