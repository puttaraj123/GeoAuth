"""
haversine.py - Tolerant Distance Calculation Module

Explanation for Students & Faculty:
-----------------------------------
The Earth is an approximate sphere, so straight-line Euclidean distance
(Pythagoras: sqrt(dx^2 + dy^2)) causes significant geometric distortion over
latitude and longitude degrees.

The Haversine formula calculates the true 'great-circle' distance between two
points on a sphere given their longitudes and latitudes.

Formula:
  Δlat = lat2 - lat1 (in radians)
  Δlon = lon2 - lon1 (in radians)
  a = sin²(Δlat / 2) + cos(lat1) * cos(lat2) * sin²(Δlon / 2)
  c = 2 * atan2(√a, √(1 - a))
  distance = R * c  (where R is Earth's mean radius = 6,371,000 meters)
"""

import math

# Earth's mean radius in meters
EARTH_RADIUS_METERS = 6371000.0


def validate_coordinates(lat, lon):
    """
    Validates that latitude and longitude are valid floating-point numbers
    within the correct geographic limits:
      - Latitude:  -90.0 to +90.0
      - Longitude: -180.0 to +180.0
    Returns: (is_valid: bool, error_message: str or None)
    """
    if lat is None or lon is None or str(lat).strip() == "" or str(lon).strip() == "":
        return False, "Location coordinates are required. Please select your location on the map."

    try:
        lat = float(lat)
        lon = float(lon)
    except (TypeError, ValueError):
        return False, "Coordinates must be valid decimal numbers."

    if not (-90.0 <= lat <= 90.0):
        return False, f"Latitude {lat} is invalid. It must be between -90.0 and +90.0 degrees."

    if not (-180.0 <= lon <= 180.0):
        return False, f"Longitude {lon} is invalid. It must be between -180.0 and +180.0 degrees."

    return True, None


def validate_radius(radius, min_meters=10.0, max_meters=5000.0):
    """
    Validates that the user's tolerance radius is reasonable.
    Default limits:
      - Minimum: 10 meters (prevents impossible exact-coordinate lockout)
      - Maximum: 5000 meters (prevents overly broad, insecure tolerance)
    """
    try:
        r = float(radius)
    except (TypeError, ValueError):
        return False, "Tolerance radius must be a number."

    if r < min_meters or r > max_meters:
        return False, f"Tolerance radius must be between {min_meters}m and {max_meters}m."

    return True, None


def haversine_distance(lat1, lon1, lat2, lon2):
    """
    Calculates great-circle distance between two points in meters.
    Inputs can be floats or convertible strings.
    """
    # 1. Convert decimal degrees to radians
    phi1 = math.radians(float(lat1))
    phi2 = math.radians(float(lat2))
    delta_phi = math.radians(float(lat2) - float(lat1))
    delta_lambda = math.radians(float(lon2) - float(lon1))

    # 2. Haversine step 'a'
    # a represents the square of half the chord length between the points
    a = (math.sin(delta_phi / 2.0) ** 2 +
         math.cos(phi1) * math.cos(phi2) * (math.sin(delta_lambda / 2.0) ** 2))

    # Clamp 'a' to [0.0, 1.0] to guard against tiny floating-point rounding errors
    a = max(0.0, min(1.0, a))

    # 3. Angular distance in radians 'c'
    c = 2.0 * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))

    # 4. Multiply by Earth's radius to get distance in meters
    distance = EARTH_RADIUS_METERS * c
    return round(distance, 2)


def is_within_tolerance(stored_lat, stored_lon, claimed_lat, claimed_lon, radius_meters):
    """
    Tolerant-Distance Authentication Decision Rule:
      - If distance <= radius_meters: return True (Granted)
      - If distance > radius_meters: return False (Denied)
    Returns: (is_authenticated: bool, distance_meters: float)
    """
    distance = haversine_distance(stored_lat, stored_lon, claimed_lat, claimed_lon)
    is_authenticated = distance <= float(radius_meters)
    return is_authenticated, distance

