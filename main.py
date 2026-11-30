"""
main.py — Interactive CLI Menu, Input Validation & Exception Handling
Entry point for CommuteSync: Campus Day-Scholar Commute & Carpool Matcher
Bennett University, Greater Noida | 2026CSAE100
"""

import os
import unittest

from models import Driver, Rider, RideOffer
from matcher import find_best_matches, parse_time_to_minutes
from storage import (
    load_commuters,
    save_all_commuters,
    load_ride_offers,
    save_all_ride_offers,
    load_match_history,
    append_match_history,
)
from analytics import run_analytics

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
COMMUTERS_CSV = os.path.join(DATA_DIR, "commuters.csv")
RIDES_CSV = os.path.join(DATA_DIR, "ride_offers.csv")
MATCHES_CSV = os.path.join(DATA_DIR, "match_history.csv")


def _generate_next_id(prefix, existing_ids):
    """Generates sequential IDs like D07, R07, RD09, M009."""
    nums = []
    for item_id in existing_ids:
        if item_id.startswith(prefix):
            suffix = item_id[len(prefix):]
            if suffix.isdigit():
                nums.append(int(suffix))
    next_num = max(nums, default=0) + 1
    width = 3 if prefix == "M" else 2
    return f"{prefix}{next_num:0{width}d}"


def register_commuter_cli(commuters):
    """Option 1: Register a new Driver or Rider with full input validation."""
    print("\n--- Register New Commuter ---")
    role = input("Enter role (Driver / Rider): ").strip().capitalize()
    if role not in ("Driver", "Rider"):
        raise ValueError("Role must be 'Driver' or 'Rider'.")

    name = input("Full Name: ").strip()
    enrollment_no = input("Enrollment No (e.g., S26CSEU3039): ").strip()
    home_sector = input("Home Sector / Pickup Stop (e.g., Indirapuram, Pari Chowk): ").strip()
    phone = input("10-digit Phone Number: ").strip()

    if role == "Driver":
        vehicle_type = input("Vehicle Type (Car / Bike / Auto-Share): ").strip()
        vehicle_model = input("Vehicle Model (e.g., Hyundai i20): ").strip()
        total_seats = int(input("Total Passenger Seats Available (e.g., 3): ").strip())
        fuel_cost = float(input("Base Fuel Cost per km in INR (e.g., 6.0): ").strip())
        helmet = False
        if vehicle_type == "Bike":
            helmet = input("Spare Helmet Available? (yes/no): ").strip().lower() == "yes"

        user_id = _generate_next_id("D", commuters.keys())
        new_user = Driver(
            user_id=user_id,
            name=name,
            enrollment_no=enrollment_no,
            home_sector=home_sector,
            phone=phone,
            vehicle_type=vehicle_type,
            vehicle_model=vehicle_model,
            total_seats=total_seats,
            available_seats=total_seats,
            base_fuel_cost_per_km=fuel_cost,
            helmet_available=helmet,
        )
    else:
        direction = input("Preferred Direction (TO_CAMPUS / FROM_CAMPUS): ").strip().upper()
        target_time = input("Target Time in 24h format (HH:MM, e.g., 08:30): ").strip()
        parse_time_to_minutes(target_time)  # Validate HH:MM immediately
        max_buffer = int(input("Max Time Buffer in minutes (e.g., 30): ").strip())
        needs_helmet = input("Require Spare Helmet if matched with Bike? (yes/no): ").strip().lower() == "yes"

        user_id = _generate_next_id("R", commuters.keys())
        new_user = Rider(
            user_id=user_id,
            name=name,
            enrollment_no=enrollment_no,
            home_sector=home_sector,
            phone=phone,
            preferred_direction=direction,
            target_time=target_time,
            max_buffer_mins=max_buffer,
            needs_helmet=needs_helmet,
        )

    commuters[user_id] = new_user
    save_all_commuters(COMMUTERS_CSV, commuters)
    print(f"\n[SUCCESS] Registered {role}: {new_user}")


def post_ride_cli(commuters, rides):
    """Option 2: Post a new Ride or Last-Mile Shuttle Offer."""
    print("\n--- Post New Ride / Last-Mile Shuttle Offer ---")
    driver_id = input("Enter Driver ID (e.g., D01): ").strip().upper()
    if driver_id not in commuters or commuters[driver_id].get_role() != "Driver":
        raise KeyError(f"Driver ID '{driver_id}' not found.")

    direction = input("Direction (TO_CAMPUS / FROM_CAMPUS): ").strip().upper()
    corridor = input("Corridor Name (e.g., Pari Chowk Last-Mile, Noida Sec-62/121): ").strip()
    waypoints_str = input(
        "Ordered Waypoints separated by '->' (must include Bennett University): "
    ).strip()
    dep_time = input("Departure Time (HH:MM): ").strip()
    parse_time_to_minutes(dep_time)
    distance_km = float(input("Total Route Distance (km): ").strip())
    fare_per_seat = float(input("Fare per Seat (INR): ").strip())
    seats_left = int(input("Seats Offered: ").strip())

    ride_id = _generate_next_id("RD", rides.keys())
    new_ride = RideOffer(
        ride_id=ride_id,
        driver_id=driver_id,
        direction=direction,
        corridor_name=corridor,
        waypoints=waypoints_str,
        departure_time=dep_time,
        distance_km=distance_km,
        fare_per_seat=fare_per_seat,
        seats_left=seats_left,
    )

    rides[ride_id] = new_ride
    save_all_ride_offers(RIDES_CSV, rides)
    print(f"\n[SUCCESS] Ride Posted: {new_ride}")


def find_and_book_cli(commuters, rides, match_history):
    """Option 3: Find top ranked matches for a Rider and optionally book one."""
    print("\n--- Find & Book Best Commute Matches ---")
    rider_id = input("Enter Rider ID (e.g., R01): ").strip().upper()
    if rider_id not in commuters or commuters[rider_id].get_role() != "Rider":
        raise KeyError(f"Rider ID '{rider_id}' not found.")

    rider = commuters[rider_id]
    drivers = {uid: c for uid, c in commuters.items() if c.get_role() == "Driver"}

    print(f"\nSearching matches for {rider.get_name()} ({rider.preferred_direction} @ {rider.target_time}, Stop: {rider.get_home_sector()})...")
    matches = find_best_matches(rider, rides, drivers, top_n=5)

    if not matches:
        print("\n[INFO] No compatible rides found matching all route, time, capacity, and safety constraints.")
        return

    print(f"\nTop {len(matches)} Compatible Ride(s):")
    for idx, m in enumerate(matches, start=1):
        ride = rides[m.ride_id]
        driver = drivers[ride.driver_id]
        print(f"  {idx}. {m}")
        print(f"     Driver: {driver.get_name()} ({driver.vehicle_type} - {driver.vehicle_model}) | Departure: {ride.departure_time}")

    choice = input("\nEnter match number to book (or press Enter to cancel): ").strip()
    if not choice:
        print("Booking cancelled.")
        return

    idx = int(choice) - 1
    if idx < 0 or idx >= len(matches):
        raise ValueError("Selected match number is out of range.")

    selected = matches[idx]
    selected_ride = rides[selected.ride_id]
    selected_driver = drivers[selected_ride.driver_id]

    # Assign official Match ID and update seat inventory
    selected.match_id = _generate_next_id("M", [m.match_id for m in match_history])
    selected_ride.seats_left -= 1
    if selected_driver.available_seats > 0:
        selected_driver.available_seats -= 1

    match_history.append(selected)
    append_match_history(MATCHES_CSV, selected)
    save_all_ride_offers(RIDES_CSV, rides)
    save_all_commuters(COMMUTERS_CSV, commuters)

    print(f"\n[BOOKED] Seat confirmed! {selected}")


def view_all_cli(commuters, rides):
    """Option 4: Display all registered commuters and active ride offers."""
    print("\n--- Registered Commuters ---")
    for c in commuters.values():
        print(" ", c)

    print("\n--- Active Ride Offers ---")
    for r in rides.values():
        print(" ", r)


def run_analytics_cli():
    """Option 5: Generate corridor analytics, PNG charts, and summary report."""
    print("\n--- Running Commute Analytics (EL Activity 7) ---")
    summary, cost_chart, peak_chart, report_txt = run_analytics(
        DATA_DIR, os.path.join(BASE_DIR, "outputs")
    )
    for corridor, s in summary.items():
        print(
            f"  * {corridor}: {s['match_count']} matches | "
            f"Avg Solo: ₹{s['avg_solo_fare']:.0f} vs Shared: ₹{s['avg_shared_fare']:.0f} | "
            f"Saved: ₹{s['total_money_saved']:.0f} | CO2 Reduced: {s['total_co2_saved']:.2f} kg"
        )
    print(
        "\nCharts & report saved to:\n"
        "  - outputs/cost_comparison_by_corridor.png\n"
        "  - outputs/peak_commute_distribution.png\n"
        "  - outputs/commute_summary_report.txt"
    )


def run_tests_cli():
    """Option 6: Run automated unittest suite."""
    print("\n--- Running Automated Test Suite ---")
    loader = unittest.TestLoader()
    suite = loader.discover(BASE_DIR, pattern="test_commutesync.py")
    runner = unittest.TextTestRunner(verbosity=2)
    runner.run(suite)


def main():
    """Main interactive CLI loop with centralized exception handling."""
    print("============================================================")
    print("  CommuteSync: Bennett University Day-Scholar Carpool Matcher ")
    print("============================================================")

    while True:
        print("\nMenu:")
        print("  1. Register New Commuter (Driver or Rider)")
        print("  2. Post a New Ride / Last-Mile Shuttle Offer")
        print("  3. Find & Book Best Commute Matches (Ranked by Score)")
        print("  4. View All Active Rides & Commuters")
        print("  5. Run Commute Analytics & Generate Charts (EL Activity 7)")
        print("  6. Run Automated Test Suite Verification")
        print("  7. Exit")

        try:
            choice = int(input("\nSelect an option (1-7): ").strip())

            if choice == 7:
                print("Thank you for using CommuteSync. Safe travels!")
                break

            commuters = load_commuters(COMMUTERS_CSV)
            rides = load_ride_offers(RIDES_CSV)
            match_history = load_match_history(MATCHES_CSV)

            if choice == 1:
                register_commuter_cli(commuters)
            elif choice == 2:
                post_ride_cli(commuters, rides)
            elif choice == 3:
                find_and_book_cli(commuters, rides, match_history)
            elif choice == 4:
                view_all_cli(commuters, rides)
            elif choice == 5:
                run_analytics_cli()
            elif choice == 6:
                run_tests_cli()
            else:
                print("[WARNING] Please enter a number between 1 and 7.")

        except ValueError as ve:
            print(f"[INPUT ERROR] {ve}")
        except KeyError as ke:
            print(f"[NOT FOUND] {ke}")
        except FileNotFoundError as fe:
            print(f"[FILE ERROR] {fe}")
        except Exception as exc:
            print(f"[UNEXPECTED ERROR] {exc}")


if __name__ == "__main__":
    main()
