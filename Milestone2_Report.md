# Milestone 2 Project Report

**Project Title:** CommuteSync – Campus Day-Scholar Commute & Carpool Matcher  
**Course:** `2026CSAE100` — Computational Thinking and Programming (ODD Sem 2026–27)  
**Institution:** Bennett University, Greater Noida  
**Academic Year:** 2026–27 | **Batch:** `B107` | **Section:** `S54`  

| S. No. | Team Member Name | Enrollment Number | Role |
| :--- | :--- | :--- | :--- |
| 1 | **Medhansh Kabadwal** | `S26CSEU3039` | OOP Architecture (`models.py`, EL 6), Core Matching Engine (`matcher.py`) & Exception Handling |
| 2 | **Mohit Kumar** | `S26CSEU3145` | CSV Persistence Layer (`storage.py`), CLI Workflow (`main.py`) & Card Sorting (`EL 4`) |
| 3 | **Shaurya Gautam** | `S26CSEU3625` | Cost/Carbon Calculator & Matplotlib Data Interpretation (`analytics.py`, EL 7) |
| 4 | **Nandini Raj** | `S26CSEU3072` | Problem Decomposition (`EL 3`), 5-Level Decision Tree & Flowcharts (`EL 5`) |
| 5 | **Aarush K Vats** | `S26CSEU3086` | Automated Unit Test Suite (`test_commutesync.py`), Boundary/Safety Verification & Report Compilation |

---

## 1. Problem Statement & Objectives

### Problem Context
Day-scholars commuting daily to **Bennett University, Greater Noida** from Delhi-NCR hubs—including **Ghaziabad (Vasundhara, Indirapuram)**, **Noida (Sector-62, Sector-121)**, **South/East Delhi (Kalkaji, Mayur Vihar)**, and **Aqua Line Metro stations (Pari Chowk, Depot Metro)**—face three recurring problems:
1. **High Solo Commute Costs:** Solo app-based cabs and autos over 28–40 km corridors cost ₹430–₹590 per trip, while unshared last-mile autos from Pari Chowk/Depot Metro cost ₹100+.
2. **Unorganized Peer Carpooling:** Students lack a structured, campus-verified way to align departure times, intermediate corridor stops, and safety preferences (such as spare helmet availability on two-wheelers).
3. **Environmental & Campus Parking Strain:** Single-occupancy vehicles increase per-capita $CO_2$ emissions and campus parking congestion during peak 08:00–10:00 AM arrival and 16:30–17:30 PM departure windows.

### Objectives
1. Design an Object-Oriented Python 3 model (`Commuter`, `Driver`, `Rider`, `RideOffer`, `MatchResult`) demonstrating encapsulation and inheritance.
2. Implement a deterministic, rule-based 5-level decision tree and weighted **Compatibility Score (0–100)** without using ML/DL/AI.
3. Support $O(1)$ set-based waypoint lookup with strict directional ordering relative to `Bennett University`.
4. Persist all commuters, ride offers, and confirmed matches in lightweight CSV files (`commuters.csv`, `ride_offers.csv`, `match_history.csv`) with full `try-except` input validation.
5. Quantify commuter cost savings and $CO_2$ reductions per corridor and visualize peak commute patterns using `matplotlib`.

---

## 2. EL Activity 3 – Problem Decomposition Workshop

We decomposed the campus carpool & last-mile matching problem into **four cohesive sub-problems**, each mapped to a dedicated Python module and isolated functions:

```text
CommuteSync System
├── 1. Domain Modeling (models.py)
│   ├── Commuter (base encapsulation: getters/setters + phone/name validation)
│   ├── Driver(Commuter) & Rider(Commuter) (inheritance)
│   └── RideOffer (immutable tuple waypoints) & MatchResult
│
├── 2. Route & Compatibility Engine (matcher.py)
│   ├── parse_time_to_minutes()       -> 24-hour HH:MM validation
│   ├── validate_waypoint_order()     -> O(1) set lookup + directional index order
│   ├── evaluate_ride_compatibility() -> 5-level decision tree + 0-100 score
│   └── find_best_matches()           -> Ranked top-N MatchResult list
│
├── 3. CSV Persistence & CLI (storage.py & main.py)
│   ├── load_commuters() / save_all_commuters()
│   ├── load_ride_offers() / save_all_ride_offers()
│   ├── load_match_history() / append_match_history()
│   └── main()                        -> 7-option interactive CLI + try-except
│
└── 4. Cost/CO2 Analytics & Charts (analytics.py)
    ├── compute_corridor_stats()
    ├── generate_cost_comparison_chart()
    ├── generate_peak_distribution_chart()
    └── export_summary_report()
```

---

## 3. Main Features / Modules & EL Activity 4 – Card Sorting Activity

### Module Summary Table
| S. No. | Module / Feature | Description |
| :--- | :--- | :--- |
| 1 | `models.py` | Defines `Commuter` base class, `Driver` and `Rider` subclasses, `RideOffer`, and `MatchResult`. |
| 2 | `matcher.py` | Implements $O(1)$ waypoint set validation, 5-level decision tree, solo fare/CO₂ estimators, and 0–100 scoring. |
| 3 | `storage.py` | Reads/writes `commuters.csv`, `ride_offers.csv`, and `match_history.csv` using Python's `csv` module. |
| 4 | `analytics.py` | Computes corridor-wise fare & $CO_2$ savings and generates Matplotlib PNG charts and text summary. |
| 5 | `main.py` | Provides the 7-option CLI menu with `ValueError`, `KeyError`, and `FileNotFoundError` handling. |
| 6 | `test_commutesync.py` | Automated `unittest` suite covering normal, boundary, safety, and invalid input cases. |

### EL Activity 4: Card Sorting Categorization
| Category | Sorted System Elements |
| :--- | :--- |
| **User Inputs** | Role (`Driver`/`Rider`), Name, Enrollment No., Home Sector/Stop, 10-digit Phone, Vehicle Type/Model, Seats, Helmet Flag, Direction (`TO_CAMPUS`/`FROM_CAMPUS`), Target Time (`HH:MM`), Max Buffer (mins), Ordered Waypoints |
| **Core Processes** | Time parsing & validation, Set-based waypoint membership & order check, 5-level decision tree filtering, Weighted 0–100 Compatibility Scoring, Seat decrement & CSV sync, Corridor aggregation |
| **Data Entities** | `Commuter`, `Driver`, `Rider`, `RideOffer`, `MatchResult`, `commuters.csv`, `ride_offers.csv`, `match_history.csv` |
| **Outputs** | Ranked match list with score & savings, Booking confirmation, `cost_comparison_by_corridor.png`, `peak_commute_distribution.png`, `commute_summary_report.txt` |

### Data Structure & Algorithm Justification
| Design Choice | Alternative Considered | Justification |
| :--- | :--- | :--- |
| `set` for waypoint membership + `tuple` for ordered stops | Linear scan over Python `list` | `set` gives $O(1)$ membership check (`rider_stop in waypoint_set`); `tuple` preserves immutable stop order for `TO_CAMPUS` vs. `FROM_CAMPUS` index comparison. |
| `dict` keyed by `user_id` / `ride_id` | Searching a `list` of objects | $O(1)$ lookup when joining `ride.driver_id` to `Driver` objects during matching and analytics. |
| Rule-based 5-level tree + weighted scoring | Brute-force nested loops / unranked filter | Early-exit checks eliminate invalid rides immediately (zero seats, wrong direction, missing helmet), while weighted scoring ranks valid rides objectively. |

---

## 4. Algorithm / Flowchart & EL Activity 5 – Decision Tree Design

### Step-by-Step Pseudocode
```text
START
  1. Display 7-option CLI Menu in a continuous while True loop.
  2. Read user menu choice inside try-except (catch ValueError, KeyError, FileNotFoundError).
  3. Load commuters, ride_offers, and match_history from data/*.csv.
  4. IF choice == 1: Prompt commuter details, validate phone/time, instantiate Driver or Rider, save to commuters.csv.
  5. IF choice == 2: Verify Driver ID, validate waypoints & HH:MM, create RideOffer, save to ride_offers.csv.
  6. IF choice == 3:
       a. Lookup Rider by rider_id.
       b. For each RideOffer in ride_offers:
            - Run 5-level evaluate_ride_compatibility(rider, ride, driver).
            - If compatible, compute 0-100 Compatibility Score and create MatchResult.
       c. Sort compatible MatchResults descending by compatibility_score.
       d. Display top 5 matches; if user confirms booking:
            - Decrement ride.seats_left and driver.available_seats.
            - Append MatchResult to match_history.csv and update CSVs.
  7. IF choice == 4: Print all registered commuters and active ride offers.
  8. IF choice == 5: Run analytics.py to compute corridor stats and save PNG charts + summary report.
  9. IF choice == 6: Run unittest suite in test_commutesync.py.
 10. IF choice == 7: Break loop and exit cleanly.
STOP
```

### Main Application Flowchart
```mermaid
flowchart TD
    A(["Start CommuteSync CLI"]) --> B["Display Menu Options 1-7"]
    B --> C{"Read User Choice (try-except)"}
    C -- "1: Register" --> D["Validate & Save Driver/Rider to CSV"]
    C -- "2: Post Ride" --> E["Validate Driver, Waypoints & Save RideOffer"]
    C -- "3: Find & Book" --> F["Run 5-Level Decision Tree & Rank Matches"]
    F --> G{"Confirm Booking?"}
    G -- "Yes" --> H["Decrement Seats & Append match_history.csv"]
    G -- "No" --> B
    C -- "4: View All" --> I["Print Commuters & Active Rides"]
    C -- "5: Analytics" --> J["Generate PNG Charts & Summary Report"]
    C -- "6: Run Tests" --> K["Execute unittest Suite"]
    C -- "7: Exit" --> L(["Stop"])
    D --> B
    E --> B
    H --> B
    I --> B
    J --> B
    K --> B
```

### EL Activity 5: Nested 5-Level Decision Tree (`evaluate_ride_compatibility`)
```mermaid
flowchart TD
    N0(["Candidate RideOffer + Driver + Rider"]) --> L1{"Level 1: ride.direction == rider.preferred_direction?"}
    L1 -- "No" --> R1["Reject: Direction mismatch"]
    L1 -- "Yes" --> L2{"Level 2: ride.seats_left > 0?"}
    L2 -- "No" --> R2["Reject: No seats left"]
    L2 -- "Yes" --> L3{"Level 3: rider_stop in set(waypoints) AND valid order?"}
    L3 -- "No" --> R3["Reject: Stop not on route in direction order"]
    L3 -- "Yes" --> L4{"Level 4: |ride_time - target_time| <= max_buffer_mins?"}
    L4 -- "No" --> R4["Reject: Time difference exceeds buffer"]
    L4 -- "Yes" --> L5{"Level 5: Bike AND needs_helmet AND NOT helmet_available?"}
    L5 -- "Yes" --> R5["Reject: Safety rule - no spare helmet"]
    L5 -- "No" --> OK["Accept: Compute 0-100 Score & Return MatchResult"]
```

---

## 5. Python Concepts Used & EL Activity 6 – Object Modeling with Paper Cards

### Python Concepts Mapping Table
| Concept | Where Used in CommuteSync |
| :--- | :--- |
| **Variables & Types** | `distance_km` (`float`), `seats_left` (`int`), `helmet_available` (`bool`), `corridor_name` (`str`) |
| **Conditionals (`if-elif-else`)** | 5-level decision tree in `matcher.py`, menu routing in `main.py` |
| **Loops (`for`, `while`)** | Continuous CLI menu (`while True`), iterating over `ride_offers` & `match_history` (`for`) |
| **Lists, Tuples, Sets, Dicts** | `waypoints` (`tuple`), `shared_waypoints` & O(1) lookup (`set`), `commuters`/`rides` (`dict`), ranked matches (`list`) |
| **Functions & Modularity** | `parse_time_to_minutes`, `evaluate_ride_compatibility`, `compute_corridor_stats` |
| **OOP (Encapsulation & Inheritance)** | `Commuter` base class with `_private` attributes & getters/setters; `Driver(Commuter)` & `Rider(Commuter)` |
| **File Handling (`csv`, `os`)** | `csv.DictReader` / `csv.DictWriter` in `storage.py`, `os.makedirs` for `outputs/` |
| **Exception Handling (`try-except`)** | Catching `ValueError`, `KeyError`, `FileNotFoundError` in `main.py` & raising `ValueError` on invalid inputs |
| **Libraries** | Standard library (`csv`, `os`, `unittest`) + `matplotlib.pyplot` |

### EL Activity 6: Object Modeling Paper Cards

```text
+----------------------------------------------------+
| CLASS: Commuter (Base Class - ENCAPSULATION)       |
+----------------------------------------------------+
| Private/Protected Attributes:                      |
|  - _user_id, _name, _enrollment_no                 |
|  - _home_sector, _phone                            |
+----------------------------------------------------+
| Methods:                                           |
|  + get_user_id(), get_name(), set_name()           |
|  + get_home_sector(), set_home_sector()            |
|  + get_phone(), set_phone() [10-digit validation]  |
+----------------------------------------------------+
           ^                              ^
           | INHERITANCE                  | INHERITANCE
+----------------------------+  +----------------------------+
| SUBCLASS: Driver(Commuter) |  | SUBCLASS: Rider(Commuter)  |
+----------------------------+  +----------------------------+
| + vehicle_type             |  | + preferred_direction      |
| + vehicle_model            |  | + target_time (HH:MM)      |
| + total_seats              |  | + max_buffer_mins          |
| + available_seats          |  | + needs_helmet (bool)      |
| + base_fuel_cost_per_km    |  +----------------------------+
| + helmet_available (bool)  |  | + get_role() -> "Rider"    |
+----------------------------+  +----------------------------+
| + get_role() -> "Driver"   |
+----------------------------+

+----------------------------+  +----------------------------+
| CLASS: RideOffer           |  | CLASS: MatchResult         |
+----------------------------+  +----------------------------+
| + ride_id, driver_id       |  | + match_id, rider_id       |
| + direction, corridor_name |  | + ride_id                  |
| + waypoints (tuple)        |  | + compatibility_score      |
| + departure_time (HH:MM)   |  | + shared_waypoints (set)   |
| + distance_km              |  | + cost_per_head            |
| + fare_per_seat            |  | + solo_fare_estimate       |
| + seats_left               |  | + money_saved              |
+----------------------------+  | + co2_saved_kg             |
                                +----------------------------+
```

---

## 6. Computational Feature & EL Activity 7 – Data Interpretation Challenge

### Mathematical Formula for Compatibility Score (0–100)
Each valid match is scored using three deterministic components:

$$\text{Compatibility Score} = \text{Time Score} + \text{Proximity Score} + \text{Cost Score}$$

1. **Time Alignment Score (0–45 pts):**
   $$\text{Time Score} = 45 \times \left(1 - \frac{|\text{ride\_mins} - \text{target\_mins}|}{\text{max\_buffer\_mins}}\right)$$
2. **Route Stop Proximity Score (10–35 pts):**
   $$\text{Proximity Score} = \max\left(10,\; 35 \times \left(1 - \frac{\text{stops\_to\_campus} - 1}{\max(\text{len(waypoints)} - 1,\; 1)}\right)\right)$$
3. **Cost Efficiency Score (0–20 pts):**
   $$\text{Cost Score} = \min\left(20,\; 20 \times \frac{\text{solo\_fare} - \text{fare\_per\_seat}}{\text{solo\_fare}}\right)$$

### Corridor-Wise Summary (Computed from Pre-Populated NCR Dataset)
| Corridor | Active Rides | Completed Matches | Avg Solo Fare (₹) | Avg Shared Fare (₹) | Total Saved (₹) | Total $CO_2$ Reduced (kg) | Peak Window |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Vasundhara/Indirapuram** | 2 | 3 | 534.00 | 140.00 | 1182.00 | 19.44 | 08:00 |
| **Noida Sec-62/121** | 2 | 2 | 429.00 | 92.50 | 673.00 | 7.12 | 16:30 |
| **Pari Chowk Last-Mile** | 3 | 2 | 103.00 | 25.00 | 156.00 | 1.30 | 09:55 |
| **South/East Delhi** | 1 | 1 | 590.00 | 160.00 | 430.00 | 7.20 | 08:15 |
| **Overall Total / Avg** | **8** | **8** | — | — | **2441.00** | **35.07** | **08:00–10:00** |

### Generated Matplotlib Charts
1. **`outputs/cost_comparison_by_corridor.png`** — Grouped bar chart comparing Solo Auto/Cab Fare vs. CommuteSync Shared Fare across all four NCR corridors.
2. **`outputs/peak_commute_distribution.png`** — Bar and line chart showing seat supply vs. completed match demand across `08:00`, `09:00`, `10:00`, `16:30`, and `17:30`.

### Observed Commute Patterns & 4 Actionable Insights
1. **73%–78% Cost Reduction on Long Corridors:** Pooling along Vasundhara/Indirapuram and Noida Sec-62/121 cuts per-trip costs from ₹429–₹534 down to ₹92.50–₹140.
2. **Last-Mile Auto-Share Solves Metro Bottlenecks:** Pari Chowk / Depot Metro Auto-Share splits drop last-mile fares from ₹103 solo to ₹25 per student.
3. **Morning Peak Concentration (08:00–10:00):** 6 of 8 active offers cluster around morning classes, indicating strong potential to incentivize more `16:30` and `17:30` return offers.
4. **Substantial Carbon Footprint Reduction:** Across just 8 sample matches, CommuteSync avoided **35.07 kg of $CO_2$** emissions—scaling to >1,000 kg/month for a single batch.

---

## 7. Important Outputs / Screenshots

*(Capture screenshots of the following outputs for final submission PDF)*
1. **CLI Main Menu & Ranked Match Booking:** Screenshot of `python main.py` Option 3 showing ranked `Compatibility Score` and `[BOOKED]` confirmation.
2. **Cost Comparison Chart:** `outputs/cost_comparison_by_corridor.png`
3. **Peak Commute Distribution Chart:** `outputs/peak_commute_distribution.png`
4. **Automated Test Verification:** Screenshot of `python -m unittest test_commutesync.py -v` showing `Ran 6 tests ... OK`.

```text
Sample Terminal Output (Analytics & Tests):
Ran 6 tests in 0.001s -> OK

Analytics complete!
 - Cost comparison chart : outputs/cost_comparison_by_corridor.png
 - Peak commute chart    : outputs/peak_commute_distribution.png
 - Summary text report   : outputs/commute_summary_report.txt

Total Completed Matches : 8
Average Match Score     : 85.33 / 100
Total Commuter Savings  : INR 2441.00
Total CO2 Reduced       : 35.07 kg
```

---

## 8. Testing

| Test | Input | Expected Output | Actual Output | Result |
| :--- | :--- | :--- | :--- | :---: |
| 1. Normal Match & Ranking | Rider `R01` (`Vasundhara`, `08:30`, `±30m`) vs `RD01` & `RD99` | Both compatible; `RD99` ranked #1 with higher score & positive savings | `RD99` ranked #1 (`score > RD01`), `money_saved > 0`, `co2_saved_kg > 0` | **PASS** |
| 2. Boundary: Zero Seats | `RideOffer` with `seats_left = 0` | Rejected at Level 2 with `"No seats left"` | Returned `(False, "No seats left in this ride", None)` | **PASS** |
| 3. Boundary: Time Buffer | `30`-min diff (`08:00` vs `08:30`) vs `31`-min diff (`07:59` vs `08:30`) | `30`-min accepted; `31`-min rejected at Level 4 | `30`-min returned `True`; `31`-min returned `False` (`"exceeds buffer"`) | **PASS** |
| 4. Safety Rule: Bike Helmet | `Rider(needs_helmet=True)` vs `Driver(Bike, helmet_available=False)` | Rejected at Level 5 with helmet safety message | Returned `(False, "Safety rule: Bike ride rejected...", None)` | **PASS** |
| 5. Invalid Inputs | Time `"25:99"`, `distance_km=-5.0`, phone `"12345"`, missing CSV | Raises `ValueError` / `FileNotFoundError` without crashing | All 4 invalid cases raised expected exceptions | **PASS** |
| 6. CSV Dataset Integrity | Load `data/commuters.csv` & `data/ride_offers.csv` | 12 commuters and ≥8 ride offers loaded cleanly | Loaded 12 commuters and 8 ride offers | **PASS** |

---

## 9. Team Member Contributions

| Team Member | Enrollment No. | Specific Contributions |
| :--- | :--- | :--- |
| **Medhansh Kabadwal** | `S26CSEU3039` | OOP Architecture (`models.py`, EL 6), Core Matching Engine (`matcher.py`), 5-level compatibility scoring, and `try-except` exception handling. |
| **Mohit Kumar** | `S26CSEU3145` | CSV Persistence Layer (`storage.py`), realistic NCR day-scholar & ride datasets (`data/*.csv`), CLI Workflow (`main.py`), and Card Sorting (`EL 4`). |
| **Shaurya Gautam** | `S26CSEU3625` | Cost/Carbon Calculator & Matplotlib Data Interpretation (`analytics.py`, EL 7), corridor summary statistics, and chart generation. |
| **Nandini Raj** | `S26CSEU3072` | Problem Decomposition (`EL 3`), 5-Level Decision Tree & Flowcharts (`EL 5`), and technical documentation. |
| **Aarush K Vats** | `S26CSEU3086` | Automated Unit Test Suite (`test_commutesync.py`), boundary/safety verification, and Milestone 2 Report compilation. |

---

## 10. Challenges Faced, Conclusion, Future Improvements & References

### Challenges Faced
1. **Directional Waypoint Ordering:** Checking only `stop in waypoints` caused false positives for return trips (`FROM_CAMPUS`). We solved this by validating `waypoints.index(stop)` relative to `waypoints.index("Bennett University")`.
2. **CSV State Synchronization:** Keeping `ride_offers.csv` (`seats_left`) and `commuters.csv` (`available_seats`) synchronized after a booking required atomic write-backs after appending to `match_history.csv`.

### Conclusion
**CommuteSync** successfully demonstrates how foundational Computational Thinking concepts—problem decomposition, $O(1)$ set lookups, decision trees, OOP encapsulation/inheritance, CSV file handling, and Matplotlib visualization—can solve a real campus commuting challenge cleanly in pure Python 3.

### Future Improvements
- **Campus Email / OTP Verification:** Restrict registrations to `@bennett.edu.in` IDs.
- **Recurring Weekly Schedules:** Auto-generate ride offers for Monday–Friday timetables.
- **Live Split-Fare UPI QR Export:** Generate UPI payment links for confirmed Auto-Share/Carpool splits.

### References
1. Python 3.15 Standard Library Documentation (`csv`, `os`, `unittest`): https://docs.python.org/3/
2. Matplotlib Official Documentation: https://matplotlib.org/stable/contents.html
3. Course Material — `2026CSAE100: Computational Thinking and Programming`, Bennett University, Greater Noida.

---

### Declaration
We hereby declare that the project **CommuteSync – Campus Day-Scholar Commute & Carpool Matcher** is our original work carried out for **2026CSAE100 (ODD Sem 2026–27)** at **Bennett University, Greater Noida**, and adheres strictly to all course constraints.

- **Medhansh Kabadwal** (`S26CSEU3039`) — *Signature*
- **Mohit Kumar** (`S26CSEU3145`) — *Signature*
- **Shaurya Gautam** (`S26CSEU3625`) — *Signature*
- **Nandini Raj** (`S26CSEU3072`) — *Signature*
- **Aarush K Vats** (`S26CSEU3086`) — *Signature*
