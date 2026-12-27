"""Main Flask application for map-based password authentication.

Includes session-protected dashboard routes and an authoritative server-side
geofence endpoint. The browser must POST JSON {"lat": ..., "lon": ...}
to /api/geofence-check while the dashboard is open.
"""

import os
from functools import wraps

from flask import (
    Flask,
    flash,
    jsonify,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

import database
from haversine import haversine_distance, validate_coordinates

app = Flask(__name__)
app.secret_key = os.environ.get(
    "SECRET_KEY", "student_college_project_secret_key_2026"
)

# Prevent authenticated pages and geofence responses from being cached.
app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.environ.get("COOKIE_SECURE", "0") == "1",
)

GEOFENCE_LOGOUT_MESSAGE = (
    "You are outside the prescribed login zone. You have been logged out."
)


def get_current_db():
    """Return the configured SQLite database path."""
    return app.config.get("DB_PATH", database.DEFAULT_DB_PATH)


def _json_response(payload, status=200):
    """Return JSON that browsers/proxies should not cache."""
    response = jsonify(payload)
    response.status_code = status
    response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
    response.headers["Pragma"] = "no-cache"
    return response


def _request_data():
    """Read JSON safely, while allowing ordinary form submissions too."""
    if request.is_json:
        return request.get_json(silent=True) or {}
    return request.form.to_dict()


def login_required(func):
    """Protect pages and return JSON 401 responses for API requests."""
    @wraps(func)
    def decorated_function(*args, **kwargs):
        if "user" not in session:
            if request.path.startswith("/api/") or request.is_json:
                return _json_response(
                    {
                        "success": False,
                        "authenticated": False,
                        "error": "Session expired or unauthorized. Please log in again.",
                        "redirect": url_for("login_page"),
                    },
                    401,
                )
            flash("Please log in to access this page.", "warning")
            return redirect(url_for("login_page"))
        return func(*args, **kwargs)

    return decorated_function


# Create database tables when the application starts.
with app.app_context():
    database.init_db(get_current_db())


@app.after_request
def add_security_headers(response):
    """Avoid caching pages that may contain authenticated session data."""
    if request.endpoint in {"dashboard", "api_geofence_check"}:
        response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
        response.headers["Pragma"] = "no-cache"
    return response


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/register", methods=["GET", "POST"])
def register_page():
    if request.method == "GET":
        return render_template("register.html")

    data = _request_data()
    is_ajax = request.is_json
    username = data.get("username")
    password = data.get("password")
    lat = data.get("lat")
    lon = data.get("lon")
    radius = data.get("radius", 100.0)

    success, message = database.register_user(
        username=username,
        password=password,
        secret_lat=lat,
        secret_lon=lon,
        radius_meters=radius,
        db_path=get_current_db(),
    )

    if is_ajax:
        return _json_response({"success": success, "message": message}, 200 if success else 400)

    if success:
        flash(message + " You can now log in using your location password.", "success")
        return redirect(url_for("login_page"))

    flash(message, "danger")
    return render_template("register.html", username=username, radius=radius)


@app.route("/login", methods=["GET", "POST"])
def login_page():
    if request.method == "GET":
        return render_template("login.html")

    data = _request_data()
    is_ajax = request.is_json
    username = data.get("username")
    password = data.get("password")
    lat = data.get("lat")
    lon = data.get("lon")

    authenticated, message, safe_user = database.verify_user_login(
        username=username,
        password=password,
        claimed_lat=lat,
        claimed_lon=lon,
        db_path=get_current_db(),
    )

    if not authenticated or not safe_user:
        if is_ajax:
            return _json_response({"success": False, "message": message}, 401)
        flash(message, "danger")
        return render_template("login.html", username=username)

    # Never place the secret coordinates or password hash in the session.
    session.clear()
    session["user"] = {
        "id": safe_user["id"],
        "username": safe_user["username"],
        "radius_meters": float(safe_user["radius_meters"]),
        "last_distance": safe_user.get("computed_distance", 0.0),
    }
    session.permanent = False

    if is_ajax:
        return _json_response(
            {"success": True, "message": message, "redirect": url_for("dashboard")}
        )

    flash(message, "success")
    return redirect(url_for("dashboard"))


@app.route("/dashboard")
@login_required
def dashboard():
    logs = database.get_auth_logs(limit=50, db_path=get_current_db())
    current_username = session["user"]["username"].lower()
    user_logs = [log for log in logs if log["username"].lower() == current_username]
    return render_template("dashboard.html", user=session["user"], logs=user_logs)


@app.route("/logout", methods=["GET", "POST"])
def logout():
    session.clear()
    flash("You have been logged out successfully.", "info")
    return redirect(url_for("login_page"))


@app.route("/api/geofence-check", methods=["POST"])
@login_required
def api_geofence_check():
    """Verify the current GPS point against the user's registered geofence.

    Expected request body: {"lat": 12.34, "lon": 56.78}
    The server, not JavaScript, makes the boundary decision.
    """
    data = _request_data()
    lat = data.get("lat")
    lon = data.get("lon")

    valid, error = validate_coordinates(lat, lon)
    if not valid:
        return _json_response(
            {"success": False, "inside": None, "error": f"Invalid coordinates: {error}"},
            400,
        )

    # Convert once so malformed values cannot reach the distance calculation.
    lat = float(lat)
    lon = float(lon)
    username = session["user"]["username"]
    user = database.get_user_by_username(username, db_path=get_current_db())

    if user is None:
        session.clear()
        return _json_response(
            {
                "success": False,
                "authenticated": False,
                "error": "User account not found. Please log in again.",
                "redirect": url_for("login_page"),
            },
            401,
        )

    distance = haversine_distance(
        user["secret_lat"], user["secret_lon"], lat, lon
    )
    tolerance = float(user["radius_meters"])
    inside = distance <= tolerance

    if not inside:
        # Log the breach before clearing the session; do not return secret coordinates.
        database.log_auth_attempt(
            username=username,
            claimed_lat=lat,
            claimed_lon=lon,
            computed_distance=distance,
            tolerance=tolerance,
            status="GEOFENCE_LOGOUT",
            details=(
                f"Automatic Geofence Logout: Device outside zone "
                f"({distance:.1f}m > {tolerance:.1f}m)"
            ),
            db_path=get_current_db(),
        )
        session.clear()
        flash(GEOFENCE_LOGOUT_MESSAGE, "danger")
        return _json_response(
            {
                "success": True,
                "authenticated": False,
                "inside": False,
                "distance": round(distance, 1),
                "tolerance": tolerance,
                "message": GEOFENCE_LOGOUT_MESSAGE,
                "redirect": url_for("login_page"),
            }
        )

    return _json_response(
        {
            "success": True,
            "authenticated": True,
            "inside": True,
            "distance": round(distance, 1),
            "tolerance": tolerance,
            "message": "Device is within the permitted geofence zone.",
        }
    )


if __name__ == "__main__":
    print("Starting Map-Based Password Authentication Server on http://127.0.0.1:5000 ...")
    # Keep host local for development. Use a production WSGI server for deployment.
    app.run(host="127.0.0.1", port=5000, debug=True)
