# COLLEGE ENGINEERING PROJECT REPORT & DOCUMENTATION

**Title:** Google Map-Based Password Authentication System Using Tolerant Distance and Homomorphic Encryption  
**Degree:** Bachelor of Engineering (B.E.) / Bachelor of Technology (B.Tech)  
**Department:** Computer Science & Engineering / Information Science & Engineering  
**Academic Year:** 2025 – 2026  

---

## 1. ABSTRACT
Authentication remains the foremost barrier defending cyber infrastructure against unauthorized penetration. Traditional alphanumeric credentials suffer from severe human cognitive limitations, inducing users to generate simplistic, vulnerable strings or repeat credentials across services. Graphical passwords attempt to exploit human spatial and visual memory but often fail when applied to geographical coordinates due to human physical interaction imprecision.

This project designs, engineers, and verifies a **Dual-Credential Google Map-Based Authentication Platform** utilizing **Tolerant Geodesic Distance Verification** and **Homomorphic Encryption**. The system allows users to secure accounts with an interactive secret geographic pin accompanied by a user-configured error tolerance radius (e.g., 100 meters). During login, the server evaluates spherical great-circle distances via the **Haversine Formula**, approving authentication if the deviation satisfies $D \le R$. Additionally, the project incorporates a dedicated **Homomorphic Cryptographic Laboratory** applying **TenSEAL (CKKS Scheme)** and **Paillier Additive Homomorphism** to demonstrate mathematical distance evaluation executed blindfolded on ciphertexts without server-side decryption keys.

---

## 2. INTRODUCTION
Human memory excels at recalling episodic, spatial experiences—such as one's childhood residence, favorite university bench, or familiar vacation landmark—far better than arbitrary random alphanumeric sequences. Geographical map-based authentication translates this innate cognitive strength into an authentication credential.

However, two profound engineering hurdles arise:
1. **The Precision Conundrum:** Latitude and longitude are continuous floating-point numbers. Clicking a touch screen or dragging a mouse cursor cannot hit the exact micro-coordinate twice. An algorithmic tolerance margin is mandatory.
2. **The Cloud Privacy Dilemma:** Storing or computing location coordinates in the clear exposes personal mobility traces. Homomorphic Encryption provides a modern cryptographic pathway by allowing arithmetic directly on encrypted ciphertexts.

---

## 3. PROBLEM STATEMENT
1. Conventional text passwords fail under brute-force dictionaries, social engineering, and cognitive fatigue.
2. Exact-match authentication logic cannot be applied to spatial map coordinates because human motor imprecision causes guaranteed login failure.
3. Conventional cloud servers require plaintext access in RAM during comparison checks, exposing sensitive location data if memory is scraped.

---

## 4. PROJECT OBJECTIVES
- To design and implement a responsive web application integrating Leaflet.js interactive maps with Python Flask backend.
- To formulate and implement the spherical Haversine algorithm for geodesic distance evaluation with configurable tolerance thresholds.
- To implement genuine Homomorphic Encryption using TenSEAL (CKKS scheme) and Paillier to demonstrate privacy-preserving distance evaluation.
- To protect user credentials using salted PBKDF2-HMAC-SHA256 password hashing.
- To ensure zero location leakage in web API responses, session storage, and security logs.
- To provide automated unit testing and an audit log trail for security review.

---

## 5. EXISTING SYSTEM VS. PROPOSED SYSTEM

| Parameter | Existing System (Text Passwords) | Existing Graphical Passwords | Proposed System (Tolerant GeoAuth + HE) |
| :--- | :--- | :--- | :--- |
| **Input Modality** | Keyboard text | Grid of arbitrary icons/pictures | Interactive global geographical map |
| **Cognitive Basis** | Semantic memory (rote memorization) | Visual recognition | Episodic & spatial autobiographical memory |
| **Error Handling** | Zero tolerance; 1 wrong char fails | Strict coordinate point or sequence | Configurable spherical geodesic tolerance |
| **Dictionary Attacks** | Highly vulnerable to wordlists | Vulnerable to pattern frequency | Immune; continuous 2D coordinate space |
| **Computation Security** | Cleartext plaintext in RAM | Cleartext plaintext in RAM | Homomorphic evaluation directly on ciphertexts |

---

## 6. SYSTEM ARCHITECTURE & DATA FLOW

```
[ USER BROWSER ]
       │
       ├─ (1) Registration: Username, Password, Secret Pin (lat, lon), Tolerance (m)
       ├─ (2) Login: Username, Password, Claimed Pin (lat, lon)
       └─ (3) HE Lab: Encrypted Vectors Enc(P1), Enc(P2)
       │
       ▼ [HTTPS / JSON]
[ FLASK APPLICATION SERVER ]
       │
       ├─ Step 1: Input Validation (Range: -90<=lat<=90, -180<=lon<=180, 10m<=R<=5000m)
       ├─ Step 2: Password Hash Verification (PBKDF2-SHA256)
       ├─ Step 3: Haversine Tolerant Distance Engine
       │          d = 2R · arcsin(√(sin²(Δlat/2) + cos(lat1)·cos(lat2)·sin²(Δlon/2)))
       │          Condition: d <= R ? SUCCESS : FAILED
       ├─ Step 4: Homomorphic Engine (TenSEAL CKKS Blind Vector Subtraction & Squaring)
       │          Enc(Δ²) = (Enc(P1) - Enc(P2))²  [Computed WITHOUT Secret Key]
       └─ Step 5: Audit Logging
       │
       ▼
[ SQLite3 DATABASE ]
       ├── `users` (id, username, password_hash, secret_lat, secret_lon, radius_meters)
       └── `auth_logs` (id, username, claimed_lat, claimed_lon, distance, status, timestamp)
```

---

## 7. ALGORITHMS & METHODOLOGY

### 7.1 The Haversine Formula
The Haversine formula determines the great-circle distance between two points on a sphere given their latitudes and longitudes.
Let:
- $\phi_1, \phi_2$ be the latitudes in radians.
- $\lambda_1, \lambda_2$ be the longitudes in radians.
- $\Delta\phi = \phi_2 - \phi_1$
- $\Delta\lambda = \lambda_2 - \lambda_1$
- $R = 6,371,000\text{ meters}$ (Earth's mean radius)

Equations:
$$a = \sin^2\left(\frac{\Delta\phi}{2}\right) + \cos(\phi_1) \cdot \cos(\phi_2) \cdot \sin^2\left(\frac{\Delta\lambda}{2}\right)$$
$$c = 2 \cdot \operatorname{atan2}\left(\sqrt{a}, \sqrt{1 - a}\right)$$
$$d = R \cdot c$$

### 7.2 Decision Rule for Tolerant Authentication
$$\text{Status} = \begin{cases} \text{AUTHENTICATED}, & \text{if } d \le R_{\text{tolerance}} \\ \text{ACCESS\_DENIED}, & \text{if } d > R_{\text{tolerance}} \end{cases}$$

### 7.3 CKKS Homomorphic Distance Squared
Using Microsoft SEAL via TenSEAL:
1. Client encodes coordinates into polynomials: $v_1 = [x_1, y_1]$ and $v_2 = [x_2, y_2]$.
2. Client encrypts: $C_1 = \operatorname{Enc}(v_1)$, $C_2 = \operatorname{Enc}(v_2)$ using public context.
3. Server receives $C_1, C_2$ and public evaluation keys (no decryption key).
4. Server computes homomorphic difference: $C_{\text{diff}} = C_1 - C_2$.
5. Server computes homomorphic square: $C_{\text{sq}} = C_{\text{diff}} \odot C_{\text{diff}}$.
6. Client decrypts $C_{\text{sq}}$ using secret key:
   $$\operatorname{Dec}(C_{\text{sq}}) \approx \left[(x_1 - x_2)^2, (y_1 - y_2)^2\right]$$
   $$\text{Euclidean Distance Squared} = \operatorname{Dec}(C_{\text{sq}})[0] + \operatorname{Dec}(C_{\text{sq}})[1]$$

---

## 8. SOFTWARE AND HARDWARE REQUIREMENTS

### Software Requirements:
- **Operating System:** Windows 10/11, Ubuntu Linux, or macOS.
- **Language Environment:** Python 3.10+ (tested on Python 3.14).
- **Web Framework:** Flask 3.x.
- **Database Engine:** SQLite 3.
- **Frontend Assets:** HTML5, CSS3, JavaScript (ES6), Leaflet.js 1.9.4.
- **Cryptographic Libraries:** TenSEAL 0.3.x, Python-Paillier (`phe`) 1.5.x, Werkzeug 3.x.
- **Testing Framework:** Pytest 8.x.

### Hardware Requirements:
- **Processor:** Intel Core i3 / AMD Ryzen 3 or higher.
- **RAM:** Minimum 4 GB (8 GB recommended for homomorphic polynomial contexts).
- **Disk Storage:** Minimum 500 MB free space.
- **Display:** Minimum $1024 \times 768$ resolution.

---

## 9. MODULE DESCRIPTIONS
1. **Haversine Distance Engine (`haversine.py`):**
   Encapsulates coordinate trigonometric transformations, boundary clamping, and tolerance threshold tests.
2. **Persistence & Security Layer (`database.py`):**
   Manages SQLite connections via context managers, handles PBKDF2-SHA256 password hashing, user registration, and dual-credential login checks.
3. **Homomorphic Encryption Engine (`homomorphic_crypto.py`):**
   Manages CKKS context generation, public key separation, blind vector subtraction/squaring, and Paillier additive shifts.
4. **Web Controller & REST API (`app.py`):**
   Coordinates HTTP requests, session management, security decorators, JSON API endpoints, and the authoritative `/api/geofence-check` distance verification endpoint.
5. **Interactive Mapping & Live Geolocation Frontend (`templates/`, `static/`):**
   - **Registration & Login Map Controllers (`map_register.js`, `map_login.js`):** Implements Leaflet.js with dynamic radius visualizers, HTML5 Geolocation API (`navigator.geolocation.getCurrentPosition`), accuracy display in metres, manual marker fine-tuning, and insecure HTTP context detection.
   - **Continuous Geofence Monitor (`geofence_monitor.js`):** Monitors device coordinates using `navigator.geolocation.watchPosition()`, performs authoritative background server checks against the user's `radius_meters`, and enforces automatic session termination upon zone exit.

---

## 10. TESTING & VERIFICATION RESULTS

An automated test suite comprising **50 test cases** (32 Pytest backend tests + 18 Node.js frontend tests) was implemented:

| Test Suite | Tests Count | Scope Verified | Result |
| :--- | :--- | :--- | :--- |
| `test_haversine.py` | 6 | Zero distance, inside tolerance, outside tolerance, exact boundary, input range checks | **PASSED (100%)** |
| `test_auth.py` | 8 | User registration, duplicate usernames, password hashing, missing coordinates rejection, valid/invalid logins, audit logs | **PASSED (100%)** |
| `test_homomorphic.py` | 3 | CKKS distance accuracy, zero distance edge cases, Paillier additive shift precision | **PASSED (100%)** |
| `test_web.py` | 15 | Web routes, session protection, unauthorized dashboard redirect, live GPS registration & login workflows, geofence zone checks (inside/outside), automatic session termination, coordinate privacy protection, HTTPS context | **PASSED (100%)** |
| `test_frontend_geolocation.js` | 18 | Live GPS detection for registration and login, accuracy readouts, permission denied, timeouts, position unavailable, low accuracy warnings, manual pin drag, direct map clicks, form validation, continuous `watchPosition` monitoring, geofence boundary breach alert & logout, error handling without logout, watcher shutdown on unload | **PASSED (100%)** |
| **Total** | **50** | **Comprehensive Full-Stack Coverage** | **ALL PASSED (100%)** |

---

## 11. ADVANTAGES & LIMITATIONS

### Advantages:
- High memorability exploiting spatial cognitive memory.
- Immunity to conventional text dictionary attacks.
- Robust to human physical input variation via configurable tolerance.
- Zero server-side plaintext leakage in error responses or logs.
- Genuine cryptographic demonstration of Homomorphic Encryption.

### Practical Limitations & Academic Scope:
- **Landmark Guessing Bias:** Users may choose famous monuments (e.g. India Gate, Eiffel Tower). Dual-factor protection (account password + map pin) is implemented to prevent single-vector guessing.
- **FHE Transcendental Complexity:** Evaluating transcendental trigonometric functions ($\sin, \cos, \arcsin$) homomorphically requires deep bootstrapping and seconds of CPU execution. Hence, the project transparently couples a production Haversine engine with a dedicated vector Homomorphic Encryption lab.

---

## 12. FUTURE ENHANCEMENTS
1. **Multi-Point Trajectory Passwords:** Requiring users to click a sequence of 3 locations in order (e.g., School $\to$ College $\to$ Work).
2. **GPU-Accelerated FHE Bootstrapping:** Integrating CUDA-accelerated SEAL libraries for evaluating complex transcendental functions homomorphically in real time.
3. **Zero-Knowledge Proofs (ZKP):** Using zk-SNARKs so the client can mathematically prove their pin is within $R$ meters of the secret pin without revealing any location data whatsoever.

---

## 13. CONCLUSION & REFERENCES
The Google Map-Based Password Authentication System successfully bridges human-computer interaction, geodesic mathematics, and modern privacy-preserving cryptography. By combining salted PBKDF2 password hashing, spherical Haversine tolerant distance verification, and genuine Homomorphic Encryption vector computation, the project establishes a robust, educational, and secure foundation for next-generation authentication systems.

### References:
1. Sinnott, R. W. (1984). *Virtues of the Haversine*. Sky and Telescope, 68(2), 159.
2. Cheon, J. H., Kim, A., Kim, M., & Song, Y. (2017). *Homomorphic encryption for arithmetic of approximate numbers (CKKS)*. ASIACRYPT 2017.
3. Paillier, P. (1999). *Public-key cryptosystems based on composite degree residuosity classes*. EUROCRYPT 1999.
4. Microsoft Research. *Microsoft SEAL (Simple Encrypted Arithmetic Library)*.
5. OpenStreetMap Foundation & Leaflet.js open-source documentation.

