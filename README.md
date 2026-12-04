# CommuteSync – Campus Day-Scholar Commute, Carpool & Last-Mile Shuttle Matcher

**Course:** `2026CSAE100` — Computational Thinking and Programming (ODD Sem 2026–27)  
**Institution:** Bennett University, Greater Noida  
**Batch / Section:** `B107` / `S54`  

## Team Members
| S. No. | Name | Enrollment No. | Primary Responsibility |
| :--- | :--- | :--- | :--- |
| 1 | **Medhansh Kabadwal** | `S26CSEU3039` | OOP Architecture (`models.py`, EL 6), Core Matching Engine (`matcher.py`) & Exception Handling |
| 2 | **Mohit Kumar** | `S26CSEU3145` | CSV Persistence Layer (`storage.py`), CLI Workflow (`main.py`) & Card Sorting (`EL 4`) |
| 3 | **Shaurya Gautam** | `S26CSEU3625` | Cost/Carbon Calculator & Matplotlib Data Interpretation (`analytics.py`, EL 7) |
| 4 | **Nandini Raj** | `S26CSEU3072` | Problem Decomposition (`EL 3`), 5-Level Decision Tree & Flowcharts (`EL 5`) |
| 5 | **Aarush K Vats** | `S26CSEU3086` | Automated Unit Test Suite (`test_commutesync.py`), Boundary/Safety Verification & Report Compilation |

---

## Overview
**CommuteSync** is a pure Python 3 CLI application designed to solve daily commuting and last-mile connectivity challenges for day-scholars traveling to **Bennett University, Greater Noida** from across Delhi-NCR (Vasundhara/Indirapuram, Noida Sec-62/121, South/East Delhi, and Pari Chowk/Depot Metro).

### Summary of EL Activities (3–7)
- **EL Activity 3 (Problem Decomposition):** Decomposed the system into 4 modular files (`models.py`, `matcher.py`, `storage.py`, `analytics.py`).
- **EL Activity 4 (Card Sorting):** Categorized User Inputs, Core Processes, Data Entities, and Outputs; justified $O(1)$ `set`/`dict` lookups and immutable `tuple` waypoints.
- **EL Activity 5 (Decision Tree Design):** Implemented a 5-level nested decision tree (`evaluate_ride_compatibility`) validating direction, capacity, route order, time buffer, and bike-helmet safety, followed by a 0–100 Compatibility Score.
- **EL Activity 6 (Object Modeling):** Modeled `Commuter` (encapsulation via `_` attributes & getters/setters), `Driver(Commuter)`, `Rider(Commuter)` (inheritance), `RideOffer`, and `MatchResult`.
- **EL Activity 7 (Data Interpretation):** Computed per-corridor fare & $CO_2$ savings (`INR 2441.00` saved and `35.07 kg` $CO_2$ reduced across 8 sample matches) and generated Matplotlib visualizations.

---

## Project Structure
```text
CommuteSync/
├── main.py                              # Interactive CLI menu loop & exception handling
├── models.py                            # Commuter, Driver, Rider, RideOffer, MatchResult
├── matcher.py                           # Waypoint set lookup, 5-level decision tree & 0-100 scoring
├── storage.py                           # CSV read/write handlers
├── analytics.py                         # Cost/CO2 stats & Matplotlib chart generator                          (Shaurya 3625)
├── test_commutesync.py                  # Automated unit & boundary test suite
├── data/
│   ├── commuters.csv                    # 12 pre-populated NCR day-scholars (6 Drivers, 6 Riders)
│   ├── ride_offers.csv                  # Active Car, Bike & Last-Mile Auto-Share offers
│   └── match_history.csv                # Pre-populated completed matches
├── outputs/
│   ├── cost_comparison_by_corridor.png  # Solo vs. Shared Fare chart
│   ├── peak_commute_distribution.png    # Peak demand & seat utilization chart
│   └── commute_summary_report.txt       # Formatted corridor summary report
├── Milestone2_Report.md                 # Complete Milestone 2 Report (Markdown)
├── CommuteSync_Milestone2_Report.docx   # Formatted Milestone 2 Report (Word)
└── README.md
```

---

## Setup & Usage

### Prerequisites
- Python 3.8+
- `matplotlib` (`pip install matplotlib`)

### Run Interactive CLI
```bash
python main.py
```

### Run Automated Test Suite
```bash
python test_commutesync.py
```

### Run Analytics & Chart Generation
```bash
python analytics.py
```

---

## Analytics Previews

### Solo vs. CommuteSync Shared Fare by NCR Corridor
![Solo vs. Shared Fare by NCR Corridor](outputs/cost_comparison_by_corridor.png)

### Peak Campus Commute Demand & Seat Utilization
![Peak Campus Commute Demand & Seat Utilization](outputs/peak_commute_distribution.png)


### Main Menu
<img width="751" height="322" alt="image" src="https://github.com/user-attachments/assets/0aae4e38-f86b-4b73-b249-3ea4f6cbc727" />

### Option 3 (Ride matching)
<img width="1020" height="158" alt="image" src="https://github.com/user-attachments/assets/1beb8848-acd3-4127-80c6-3335533e07a4" />

### Option 4 (Running commutes)
<img width="1020" height="194" alt="image" src="https://github.com/user-attachments/assets/09ebb07a-88a2-4340-9f88-2043482b5910" />

### Option 6 (Automated tests)
<img width="1020" height="237" alt="image" src="https://github.com/user-attachments/assets/fcb8bd75-146f-42b4-b544-1f729e44e2c5" />
