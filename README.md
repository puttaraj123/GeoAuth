# Google Map-Based Password Authentication System
### Using Tolerant Distance and Homomorphic Encryption

A complete, working College Engineering Project (BE / B.Tech) demonstrating dual-credential location-based authentication and genuine Homomorphic Encryption computation.

---

## 1. Project Overview

Traditional text passwords often fall victim to brute-force attacks, credential stuffing, and user forgetfulness. This project implements a **graphical geographical authentication system** where users register a secret geographical location on an interactive map.

Because a human cannot click the exact sub-millimeter coordinate twice, the system incorporates a **Tolerant Distance Algorithm** based on the spherical **Haversine Formula**. If the user clicks within their allowed radius (e.g., 100 meters), authentication succeeds.

In addition, the project features a dedicated **Homomorphic Encryption Laboratory** powered by **TenSEAL (Microsoft SEAL)** and **Paillier**, demonstrating how distance mathematics can be computed directly on **ciphertexts** without the server ever possessing the secret decryption key.

---

## 2. Technologies Used

- **Frontend:** HTML5, CSS3, Vanilla JavaScript (zero heavy frameworks).
- **Map & Geolocation:** [Leaflet.js](https://leafletjs.com/) with OpenStreetMap tiles (100% free, open-source, requires zero billing or API keys) + HTML5 Browser Geolocation API (`getCurrentPosition` & `watchPosition`).
- **Backend:** Python 3 (Flask web framework).
- **Database:** SQLite3 with automated parameterization to prevent SQL injection.
- **Security:** PBKDF2 with HMAC-SHA256 password hashing (Werkzeug).
- **Cryptography:**
  - **TenSEAL (CKKS Scheme):** Vector homomorphic arithmetic for 2D coordinate distance squared $[(x_1-x_2)^2 + (y_1-y_2)^2]$.
  - **Python-Paillier (`phe`):** Additive homomorphic encryption for scalar coordinate shifts.
- **Testing:** Pytest (32 automated unit/integration tests) + Node.js (18 automated frontend tests) = **50 automated test cases**.

---

## 3. Project Directory Structure

```
project/
│
├── app.py                     # Main Flask web application & API routing (incl. /api/geofence-check)
├── database.py                # SQLite database management, hashing & auth logic
├── haversine.py               # Haversine distance formula & coordinate validators
├── homomorphic_crypto.py      # TenSEAL (CKKS) & Paillier Homomorphic Encryption engines
├── seed_demo_data.py          # Seeder script populating test accounts for viva
├── conftest.py                # Pytest path configuration
├── requirements.txt           # Python library dependencies
│
├── templates/                 # Jinja2 HTML Templates
│   ├── base.html              # Responsive layout, simplified navbar & footer
│   ├── index.html             # Clean landing page with Register & Login buttons
│   ├── register.html          # Registration page with Live GPS button & radius slider
│   ├── login.html             # Map-based tolerant login page with Live GPS button
│   └── dashboard.html         # Authenticated dashboard with Live Geofence Monitor
│
├── static/
│   ├── css/
│   │   └── style.css          # Clean, modern, student-friendly CSS styling
│   └── js/
│       ├── map_register.js    # Registration Live GPS detection & Leaflet visualizer
│       ├── map_login.js       # Login Live GPS detection & AJAX verification
│       └── geofence_monitor.js # Continuous background Geofence watcher & auto-logout
│
├── tests/                     # Automated Unit, Integration & Frontend Tests
│   ├── test_haversine.py      # Boundary, inside/outside tolerance & input tests
│   ├── test_auth.py           # Registration, duplicate check, missing coords, login tests
│   ├── test_homomorphic.py    # CKKS & Paillier accuracy & error bounds tests
│   ├── test_web.py            # End-to-end web routes, live GPS login/register, geofence APIs
│   └── test_frontend_geolocation.js # 18 automated tests for register, login GPS & geofence watcher
│
└── README.md                  # Complete project guide and documentation
```

---

## 4. How to Run the Project (Step-by-Step for Students)

### Step 1: Open the Project in VS Code
1. Open Visual Studio Code.
2. Select **File &rarr; Open Folder...** and select `c:\Users\abdes\project`.
3. Open the built-in terminal (**Terminal &rarr; New Terminal** or `Ctrl + ~`).

### Step 2: Install Python Dependencies
In your VS Code terminal, execute:
```bash
pip install -r requirements.txt
```

### Step 3: Seed Pre-configured Demo Accounts (Optional but Recommended)
Run the seeder script to populate sample accounts and audit records for your viva presentation:
```bash
python seed_demo_data.py
```

### Step 4: Run the Flask Web Application
Start the local server:
```bash
python app.py
```
You will see:
```
Starting Map-Based Password Authentication Server on http://127.0.0.1:5000 ...
 * Running on http://127.0.0.1:5000
```

### Step 5: Open in Your Browser
Open your web browser (Chrome, Edge, or Firefox) and navigate to:
**[http://127.0.0.1:5000](http://127.0.0.1:5000)**

---

## 5. Pre-Configured Demo Accounts for Project Viva

If you ran `python seed_demo_data.py`, you can immediately test with these pre-registered users:

| Username | Account Password | Registered Secret Location | Tolerance Radius |
| :--- | :--- | :--- | :--- |
| `student_demo` | `Pass@123` | Bangalore Central (`12.9716, 77.5946`) | 100 meters |
| `faculty_evaluator` | `College@2026` | Gateway of India, Mumbai (`18.9220, 72.8347`) | 200 meters |

---

## 6. Demonstration Walkthrough (What to show the Faculty)

### Demo 1: User Registration with Live GPS Location
1. Click **Register** on the top navigation bar.
2. Enter a new username (e.g. `rohit_kumar`) and password.
3. Click the prominent **“📍 Use My Current Location”** button.
   - The browser prompts for location permission.
   - Upon granting permission, the map smoothly flies and centers on your detected position.
   - A secret pin is placed with a confirmation alert: *“Current location detected successfully! with accuracy within ±15 metres.”*
   - Drag the pin slightly to demonstrate fine-tuning: notice the status badge immediately changes to **✋ Pin Adjusted**!
4. Alternatively, click anywhere on the map or pick a demo landmark (*Bangalore*, *Mumbai*, etc.).
5. Drag the **Tolerance Radius** slider between 10m and 500m. Notice how the blue circle expands and contracts in real-time!
6. Click **Complete Registration**.

### Demo 2: User Login with Live GPS Location or Manual Selection
1. Navigate to **Login** on the top navigation bar.
2. Enter your username and password.
3. Click **“📍 Use My Current Location”**:
   - The browser prompts for location permission (if not already granted).
   - The map centers smoothly on your live device location, places a draggable marker, and reports accuracy in metres (e.g., *“Position detected with accuracy within ±15 metres”*).
   - Alternatively, you can click anywhere on the map or drag the pin manually.
4. Click **Verify & Authenticate**.
5. The server calculates the spherical Haversine distance, validates that $D \le \text{Radius}$, flashes **Access Granted**, and redirects to the **Dashboard**.

### Demo 3: Failed Login (Outside Tolerance)
1. Go to **Login** and enter your credentials.
2. Click a point intentionally far away (e.g., across the city or in another state).
3. Click **Verify & Authenticate**.
4. The system rejects the attempt with:  
   *“Location authentication failed. Selected location is outside your allowed tolerance radius.”*
5. Point out to your faculty: **The system never leaks the user's stored coordinates in the error message!**

### Demo 4: Dashboard & Live Geofence Zone Monitoring (Feature 2)
1. Log in and view the **Dashboard**.
2. Notice the **Live Geofence Zone Monitoring** card:
   - Starts continuous background monitoring via `navigator.geolocation.watchPosition()`.
   - The live status badge shows **🟢 Geofence Active (Inside Zone)**.
   - Shows the allowed zone radius (e.g. `100 meters`) and the measured live distance (e.g. `12.4 m`).
3. Explain the **Automatic Zone Logout**:
   - If the device physically moves beyond the registered radius, the server detects the breach via `/api/geofence-check`.
   - The watcher stops immediately, the server clears the authenticated session, an alert displays:  
     *“You are outside the prescribed login zone. You have been logged out.”*,  
     and the user is redirected to the login page.
   - If GPS signal is temporarily lost, the watcher pauses and displays a warning without falsely logging the user out.

### Demo 5: Homomorphic Encryption Laboratory
1. Click **HE Lab** on the navigation bar.
2. In the **TenSEAL CKKS** tab:
   - Point 1: `[12.9716, 77.5946]`
   - Point 2: `[12.9720, 77.5946]`
   - Click **Execute Encrypted Computation**.
   - Show the faculty:
     - Real base64 polynomial ciphertexts of the vectors.
     - The server calculated $(Enc(v_1) - Enc(v_2))^2$ without possessing the secret key.
     - Show the verification table: Homomorphic Decrypted $D^2$ matches Plaintext Expected $D^2$ within numerical precision ($\text{error} < 10^{-6}$).
3. Switch to the **Paillier** tab to show additive coordinate shift homomorphism.

---

## 7. Running the Automated Test Suite

To demonstrate software quality and reliability to your examiners, run the test suites:

### Backend Python Tests (32 Pytest Tests):
```bash
pytest -v
```
All **32 automated tests** will execute and pass:
- **`tests/test_haversine.py`**: Zero distance, inside radius, outside radius, exact boundary, coordinate boundaries, radius limits.
- **`tests/test_auth.py`**: User registration, duplicate username rejection, password hashing verification, missing coordinates validation, tolerant login, incorrect passwords, audit logging.
- **`tests/test_homomorphic.py`**: CKKS encrypted distance accuracy, zero-distance edge cases, Paillier additive shift correctness.
- **`tests/test_web.py`**: Route accessibility, session protection, unauthorized dashboard redirect, live GPS registration/login, geofence zone checks (inside/outside), automatic session termination, coordinate privacy protection, HTTPS context headers, AJAX login workflows, HE API endpoints.

### Frontend Geolocation Tests (18 Automated Tests):
```bash
node tests/test_frontend_geolocation.js
```
Verifies live GPS detection for registration and login, accuracy in metres, permission denied, timeout, unavailable device, low accuracy warnings, manual pin drag, direct map clicks, form validation, continuous `watchPosition` monitoring, geofence boundary breach alert & logout, error handling without logout, and watcher shutdown on page unload.

---

## 8. Academic Viva Questions & Model Answers

### Q1: Why use "Tolerant Distance" instead of exact coordinates?
> **Answer:** In geographic maps, coordinates have 6 to 8 decimal places. Human fingers or mouse cursors cannot click the exact micrometer twice. A tolerance radius (e.g., 100 meters) accommodates human physical error while preserving security.

### Q2: How does the "Use My Current Location" feature work and protect privacy?
> **Answer:** It uses the standard HTML5 Geolocation API (`navigator.geolocation.getCurrentPosition`) with `enableHighAccuracy: true`. To preserve privacy:
> 1. Location is accessed **only when the user explicitly clicks the button** (never automatically on page load).
> 2. It takes a single one-time position snapshot without background tracking.
> 3. No location history is recorded.
> 4. Browsers enforce that Geolocation requires a secure context (HTTPS or localhost).
> 5. The detected coordinate is saved solely as the user's secret authentication credential and is never exposed in responses or sessions.

### Q3: How does the Automatic Geofence Logout feature work?
> **Answer:** Once the dashboard is active, the browser initializes `navigator.geolocation.watchPosition()`. On position changes, coordinates are sent to the server endpoint `/api/geofence-check`. The server calculates the authoritative Haversine distance against the user's registered secret location and compares it with `radius_meters`. If distance exceeds the radius, the server clears the session (`session.clear()`), logs a `GEOFENCE_LOGOUT` audit record, and triggers an automatic redirect with the alert: *“You are outside the prescribed login zone. You have been logged out.”*

### Q4: What are the security and practical limitations of browser-based geofence monitoring?
> **Answer:**
> 1. **Client-side Active Requirement:** Browser-based monitoring works only while the application tab is active and receiving updates from the OS. It cannot enforce logout after the browser is closed or the device powers off (though the session expires on server inactivity).
> 2. **Authoritative Server Decision:** The client is never trusted to make the logout decision; distance mathematics are evaluated authoritatively on the server without sending secret coordinates to the client.
> 3. **Temporary Signal Loss:** If GPS becomes temporarily unavailable, the system pauses monitoring without falsely claiming the user left the zone.

### Q5: Why is the Haversine formula preferred over Euclidean distance?
> **Answer:** Euclidean distance ($d = \sqrt{\Delta x^2 + \Delta y^2}$) assumes a flat Cartesian plane. Because the Earth is an approximate sphere with radius $\approx 6,371\text{ km}$, calculating distance between latitude and longitude requires the spherical Haversine formula to account for great-circle curvature.

### Q6: What is Homomorphic Encryption?
> **Answer:** Homomorphic Encryption (HE) is a cryptographic paradigm that enables mathematical calculations directly on encrypted data (ciphertexts) without decrypting it first. The decrypted result matches the output of the operation performed on plaintexts.

### Q7: Who holds the decryption key in your HE demonstration?
> **Answer:** The client holds the secret decryption key. The server is provided only with a public evaluation context containing evaluation keys (Galois keys) with the secret key dropped. The server performs polynomial subtraction and squaring blindfolded.

### Q8: Why don't you compute the entire Haversine formula homomorphically for everyday login?
> **Answer:** Haversine involves non-linear transcendental functions ($\sin^2$, $\cos$, $\arcsin$, $\sqrt{}$). In leveled FHE schemes (like CKKS/BFV), non-linear transcendental functions require high-degree Chebyshev polynomial approximations and deep bootstrapping, taking several seconds or minutes of CPU time. Therefore, our project implements a production Haversine engine for instant authentication alongside an HE Lab demonstrating genuine encrypted Euclidean distance squared.

---

## 9. License & Credits

- Built for academic demonstration and BE final-year engineering project evaluation.
- Open-source libraries: Flask, Leaflet.js, OpenStreetMap, TenSEAL, Python-Paillier (`phe`), Werkzeug, Pytest.

