"""
storage.py — CSV Persistence Layer for CommuteSync
Handles reading and writing commuters, ride offers, and match history
using Python's built-in csv and os modules.
"""

import csv
import os
from models import Driver, Rider, RideOffer, MatchResult


COMMUTER_HEADERS = [
    "user_id",
    "role",
    "name",
    "enrollment_no",
    "home_sector",
    "phone",
    "vehicle_type",
    "vehicle_model",
    "total_seats",
    "available_seats",
    "base_fuel_cost_per_km",
    "helmet_available",
    "preferred_direction",
    "target_time",
    "max_buffer_mins",
    "needs_helmet",
]

RIDE_HEADERS = [
    "ride_id",
    "driver_id",
    "direction",
    "corridor_name",
    "waypoints",
    "departure_time",
    "distance_km",
    "fare_per_seat",
    "seats_left",
]

MATCH_HEADERS = [
    "match_id",
    "rider_id",
    "ride_id",
    "compatibility_score",
    "shared_waypoints",
    "cost_per_head",
    "solo_fare_estimate",
    "money_saved",
    "co2_saved_kg",
]


def _parse_bool(value):
    return str(value).strip().lower() in ("true", "1", "yes")


def load_commuters(filepath):
    """Loads Driver and Rider objects from CSV into a dictionary keyed by user_id."""
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"Commuters file not found: {filepath}")

    commuters = {}
    with open(filepath, mode="r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            role = row["role"].strip()
            if role == "Driver":
                obj = Driver(
                    user_id=row["user_id"],
                    name=row["name"],
                    enrollment_no=row["enrollment_no"],
                    home_sector=row["home_sector"],
                    phone=row["phone"],
                    vehicle_type=row["vehicle_type"],
                    vehicle_model=row["vehicle_model"],
                    total_seats=int(row["total_seats"]),
                    available_seats=int(row["available_seats"]),
                    base_fuel_cost_per_km=float(row["base_fuel_cost_per_km"]),
                    helmet_available=_parse_bool(row["helmet_available"]),
                )
            elif role == "Rider":
                obj = Rider(
                    user_id=row["user_id"],
                    name=row["name"],
                    enrollment_no=row["enrollment_no"],
                    home_sector=row["home_sector"],
                    phone=row["phone"],
                    preferred_direction=row["preferred_direction"],
                    target_time=row["target_time"],
                    max_buffer_mins=int(row["max_buffer_mins"]),
                    needs_helmet=_parse_bool(row["needs_helmet"]),
                )
            else:
                continue
            commuters[obj.get_user_id()] = obj

    return commuters


def save_all_commuters(filepath, commuters):
    """Writes all Driver and Rider objects back to commuters.csv."""
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, mode="w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=COMMUTER_HEADERS)
        writer.writeheader()
        for c in commuters.values():
            base = {
                "user_id": c.get_user_id(),
                "role": c.get_role(),
                "name": c.get_name(),
                "enrollment_no": c.get_enrollment_no(),
                "home_sector": c.get_home_sector(),
                "phone": c.get_phone(),
                "vehicle_type": "",
                "vehicle_model": "",
                "total_seats": "",
                "available_seats": "",
                "base_fuel_cost_per_km": "",
                "helmet_available": "",
                "preferred_direction": "",
                "target_time": "",
                "max_buffer_mins": "",
                "needs_helmet": "",
            }
            if isinstance(c, Driver):
                base.update({
                    "vehicle_type": c.vehicle_type,
                    "vehicle_model": c.vehicle_model,
                    "total_seats": c.total_seats,
                    "available_seats": c.available_seats,
                    "base_fuel_cost_per_km": c.base_fuel_cost_per_km,
                    "helmet_available": c.helmet_available,
                })
            elif isinstance(c, Rider):
                base.update({
                    "preferred_direction": c.preferred_direction,
                    "target_time": c.target_time,
                    "max_buffer_mins": c.max_buffer_mins,
                    "needs_helmet": c.needs_helmet,
                })
            writer.writerow(base)


def load_ride_offers(filepath):
    """Loads RideOffer objects from CSV into a dictionary keyed by ride_id."""
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"Ride offers file not found: {filepath}")

    rides = {}
    with open(filepath, mode="r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            ride = RideOffer(
                ride_id=row["ride_id"],
                driver_id=row["driver_id"],
                direction=row["direction"],
                corridor_name=row["corridor_name"],
                waypoints=row["waypoints"],
                departure_time=row["departure_time"],
                distance_km=float(row["distance_km"]),
                fare_per_seat=float(row["fare_per_seat"]),
                seats_left=int(row["seats_left"]),
            )
            rides[ride.ride_id] = ride

    return rides


def save_all_ride_offers(filepath, rides):
    """Writes all RideOffer objects back to ride_offers.csv."""
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, mode="w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=RIDE_HEADERS)
        writer.writeheader()
        for r in rides.values():
            writer.writerow({
                "ride_id": r.ride_id,
                "driver_id": r.driver_id,
                "direction": r.direction,
                "corridor_name": r.corridor_name,
                "waypoints": " -> ".join(r.waypoints),
                "departure_time": r.departure_time,
                "distance_km": r.distance_km,
                "fare_per_seat": r.fare_per_seat,
                "seats_left": r.seats_left,
            })


def load_match_history(filepath):
    """Loads completed MatchResult records from CSV into a list."""
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"Match history file not found: {filepath}")

    history = []
    with open(filepath, mode="r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            stops = {s.strip() for s in row["shared_waypoints"].split("|") if s.strip()}
            match = MatchResult(
                match_id=row["match_id"],
                rider_id=row["rider_id"],
                ride_id=row["ride_id"],
                compatibility_score=float(row["compatibility_score"]),
                shared_waypoints=stops,
                cost_per_head=float(row["cost_per_head"]),
                solo_fare_estimate=float(row["solo_fare_estimate"]),
                money_saved=float(row["money_saved"]),
                co2_saved_kg=float(row["co2_saved_kg"]),
            )
            history.append(match)

    return history


def append_match_history(filepath, match_result):
    """Appends a single confirmed MatchResult to match_history.csv."""
    file_exists = os.path.exists(filepath)
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, mode="a", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=MATCH_HEADERS)
        if not file_exists:
            writer.writeheader()
        writer.writerow({
            "match_id": match_result.match_id,
            "rider_id": match_result.rider_id,
            "ride_id": match_result.ride_id,
            "compatibility_score": match_result.compatibility_score,
            "shared_waypoints": "|".join(sorted(match_result.shared_waypoints)),
            "cost_per_head": match_result.cost_per_head,
            "solo_fare_estimate": match_result.solo_fare_estimate,
            "money_saved": match_result.money_saved,
            "co2_saved_kg": match_result.co2_saved_kg,
        })
