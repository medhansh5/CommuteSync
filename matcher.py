"""
matcher.py — Core Matching Engine, Waypoint Validation & Decision Tree
Implements O(1) set-based waypoint lookup, 5-level nested decision tree,
and 0-100 weighted Compatibility Scoring for CommuteSync.
"""

from models import MatchResult

CAMPUS_NAME = "Bennett University"

# CO2 emissions saved per km per pooled passenger (kg CO2 / km)
CO2_SAVINGS_PER_KM = {
    "Car": 0.18,
    "Auto-Share": 0.10,
    "Bike": 0.07,
}


def parse_time_to_minutes(time_str):
    """
    Validates an HH:MM 24-hour time string and converts it to total minutes since midnight.
    Raises ValueError on malformed or out-of-range times (e.g., '25:99').
    """
    cleaned = str(time_str).strip()
    parts = cleaned.split(":")
    if len(parts) != 2:
        raise ValueError(f"Invalid time format '{time_str}'. Expected HH:MM.")

    try:
        hours = int(parts[0])
        minutes = int(parts[1])
    except ValueError:
        raise ValueError(f"Non-numeric time components in '{time_str}'. Expected HH:MM.")

    if hours < 0 or hours > 23 or minutes < 0 or minutes > 59:
        raise ValueError(f"Time '{time_str}' out of valid 24-hour range (00:00–23:59).")

    return hours * 60 + minutes


def estimate_solo_fare(distance_km, corridor_name=""):
    """
    Estimates solo cab/auto fare in Greater Noida / Delhi-NCR for cost-savings comparison.
    Base fare ₹30 + ₹14/km (minimum ₹50 for last-mile auto trips).
    """
    if distance_km <= 0:
        raise ValueError("distance_km must be positive.")

    if "Last-Mile" in corridor_name or distance_km <= 6.0:
        return round(max(50.0, 25.0 + distance_km * 12.0), 2)
    return round(30.0 + distance_km * 14.0, 2)


def calculate_co2_saved(distance_km, vehicle_type):
    """
    Calculates kg of CO2 avoided by sharing a ride instead of taking a solo trip.
    """
    factor = CO2_SAVINGS_PER_KM.get(vehicle_type, 0.12)
    return round(distance_km * factor, 3)


def validate_waypoint_order(waypoints, rider_stop, direction):
    """
    Uses a set for O(1) membership lookup, then verifies that rider_stop
    appears in the correct travel order relative to Bennett University.
    """
    waypoint_set = set(waypoints)  # O(1) lookup
    if rider_stop not in waypoint_set or CAMPUS_NAME not in waypoint_set:
        return False

    stop_idx = waypoints.index(rider_stop)
    campus_idx = waypoints.index(CAMPUS_NAME)

    if direction == "TO_CAMPUS":
        return stop_idx < campus_idx
    elif direction == "FROM_CAMPUS":
        return campus_idx < stop_idx
    return False


def evaluate_ride_compatibility(rider, ride, driver, match_id="M000"):
    """
    5-Level Nested Decision Tree for Ride Compatibility & Scoring (0–100):
      Level 1: Direction check (TO_CAMPUS vs FROM_CAMPUS)
      Level 2: Capacity check (seats_left > 0)
      Level 3: Route overlap & travel-order check (set membership + index order)
      Level 4: Time buffer check (|ride_time - target_time| <= max_buffer_mins)
      Level 5: Safety/Vehicle rule (Bike + needs_helmet requires driver.helmet_available)

    Returns:
      tuple: (is_compatible: bool, reason: str, match_result: MatchResult | None)
    """
    # Level 1: Direction check
    if ride.direction != rider.preferred_direction:
        return False, f"Direction mismatch ({ride.direction} != {rider.preferred_direction})", None

    # Level 2: Capacity check
    if ride.seats_left <= 0:
        return False, "No seats left in this ride", None

    # Level 3: Route overlap & waypoint order check
    rider_stop = rider.get_home_sector()
    if not validate_waypoint_order(ride.waypoints, rider_stop, ride.direction):
        return False, f"Stop '{rider_stop}' not on route in {ride.direction} order", None

    # Level 4: Time buffer check
    ride_mins = parse_time_to_minutes(ride.departure_time)
    rider_mins = parse_time_to_minutes(rider.target_time)
    time_diff = abs(ride_mins - rider_mins)

    if time_diff > rider.max_buffer_mins:
        return (
            False,
            f"Time difference ({time_diff} mins) exceeds buffer ({rider.max_buffer_mins} mins)",
            None,
        )

    # Level 5: Safety / Vehicle Rule
    if driver.vehicle_type == "Bike" and rider.needs_helmet and not driver.helmet_available:
        return False, "Safety rule: Bike ride rejected because rider needs a spare helmet", None

    # --- Compatibility Scoring Algorithm (0–100) ---
    # 1. Time alignment score (up to 45 pts)
    if rider.max_buffer_mins == 0:
        time_score = 45.0
    else:
        time_score = 45.0 * (1.0 - (time_diff / rider.max_buffer_mins))

    # 2. Route stop proximity score (up to 35 pts based on stop index distance to campus)
    stop_idx = ride.waypoints.index(rider_stop)
    campus_idx = ride.waypoints.index(CAMPUS_NAME)
    stops_to_campus = abs(campus_idx - stop_idx)
    max_stops = max(len(ride.waypoints) - 1, 1)
    # Fewer intermediate stops to campus gives higher proximity score (min 15 pts for valid stop)
    proximity_ratio = 1.0 - ((stops_to_campus - 1) / max_stops)
    proximity_score = max(10.0, 35.0 * proximity_ratio)

    # 3. Cost efficiency score (up to 20 pts based on % savings vs solo fare)
    solo_fare = estimate_solo_fare(ride.distance_km, ride.corridor_name)
    cost_per_head = ride.fare_per_seat
    money_saved = max(0.0, solo_fare - cost_per_head)
    if solo_fare > 0:
        cost_score = min(20.0, 20.0 * (money_saved / solo_fare))
    else:
        cost_score = 0.0

    total_score = round(min(100.0, time_score + proximity_score + cost_score), 2)
    co2_saved = calculate_co2_saved(ride.distance_km, driver.vehicle_type)

    match_obj = MatchResult(
        match_id=match_id,
        rider_id=rider.get_user_id(),
        ride_id=ride.ride_id,
        compatibility_score=total_score,
        shared_waypoints={rider_stop, CAMPUS_NAME},
        cost_per_head=cost_per_head,
        solo_fare_estimate=solo_fare,
        money_saved=money_saved,
        co2_saved_kg=co2_saved,
    )

    return True, "Compatible match found", match_obj


def find_best_matches(rider, ride_offers, drivers_by_id, top_n=5):
    """
    Evaluates all active ride offers for a given rider and returns
    the top_n MatchResult objects sorted descending by compatibility_score.
    """
    matches = []
    counter = 1

    for ride in ride_offers.values():
        driver = drivers_by_id.get(ride.driver_id)
        if driver is None:
            continue

        is_ok, _, match_result = evaluate_ride_compatibility(
            rider, ride, driver, match_id=f"CAND-{counter}"
        )
        if is_ok and match_result is not None:
            matches.append(match_result)
            counter += 1

    matches.sort(key=lambda m: m.compatibility_score, reverse=True)
    return matches[:top_n]
