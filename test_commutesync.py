"""
test_commutesync.py — Automated Unit & Integration Tests for CommuteSync
Covers normal matching, boundary conditions (0 seats, exact 30-min buffer),
safety rules (Bike + helmet), waypoint ordering, and invalid input handling.
"""

import os
import unittest

from models import Driver, Rider, RideOffer
from matcher import (
    parse_time_to_minutes,
    evaluate_ride_compatibility,
    find_best_matches,
)
from storage import load_commuters, load_ride_offers


class TestCommuteSync(unittest.TestCase):
    def setUp(self):
        self.car_driver = Driver(
            user_id="D01",
            name="Medhansh Kabadwal",
            enrollment_no="S26CSEU3039",
            home_sector="Indirapuram",
            phone="9810112233",
            vehicle_type="Car",
            vehicle_model="Hyundai i20",
            total_seats=3,
            available_seats=2,
            base_fuel_cost_per_km=6.5,
            helmet_available=False,
        )
        self.bike_driver_no_helmet = Driver(
            user_id="D06",
            name="Karan Mehta",
            enrollment_no="S26CSEU3240",
            home_sector="Depot Metro",
            phone="9810667788",
            vehicle_type="Bike",
            vehicle_model="Honda Hornet 2.0",
            total_seats=1,
            available_seats=1,
            base_fuel_cost_per_km=2.8,
            helmet_available=False,
        )
        self.rider_vasundhara = Rider(
            user_id="R01",
            name="Ananya Gupta",
            enrollment_no="S26CSEU3012",
            home_sector="Vasundhara",
            phone="9871112201",
            preferred_direction="TO_CAMPUS",
            target_time="08:30",
            max_buffer_mins=30,
            needs_helmet=False,
        )
        self.ride_indirapuram = RideOffer(
            ride_id="RD01",
            driver_id="D01",
            direction="TO_CAMPUS",
            corridor_name="Vasundhara/Indirapuram",
            waypoints="Vasundhara -> Indirapuram -> Noida Sec-62 -> Bennett University",
            departure_time="08:00",
            distance_km=36.0,
            fare_per_seat=140.0,
            seats_left=2,
        )

    def test_normal_compatible_match_and_ranking(self):
        """Normal case: valid route, direction, seats, and time buffer produces high score."""
        ride_closer = RideOffer(
            ride_id="RD99",
            driver_id="D01",
            direction="TO_CAMPUS",
            corridor_name="Vasundhara/Indirapuram",
            waypoints="Vasundhara -> Bennett University",
            departure_time="08:25",
            distance_km=32.0,
            fare_per_seat=110.0,
            seats_left=2,
        )
        rides = {"RD01": self.ride_indirapuram, "RD99": ride_closer}
        drivers = {"D01": self.car_driver}
        ranked = find_best_matches(self.rider_vasundhara, rides, drivers)

        self.assertEqual(len(ranked), 2)
        self.assertEqual(ranked[0].ride_id, "RD99")
        self.assertGreater(ranked[0].compatibility_score, ranked[1].compatibility_score)
        self.assertGreater(ranked[0].money_saved, 0)
        self.assertGreater(ranked[0].co2_saved_kg, 0)

    def test_boundary_zero_seats_rejected(self):
        """Boundary case: ride with 0 seats_left must be rejected."""
        full_ride = RideOffer(
            ride_id="RD08",
            driver_id="D01",
            direction="TO_CAMPUS",
            corridor_name="Vasundhara/Indirapuram",
            waypoints="Vasundhara -> Bennett University",
            departure_time="08:30",
            distance_km=36.0,
            fare_per_seat=140.0,
            seats_left=0,
        )
        ok, reason, result = evaluate_ride_compatibility(
            self.rider_vasundhara, full_ride, self.car_driver
        )
        self.assertFalse(ok)
        self.assertIn("No seats left", reason)
        self.assertIsNone(result)

    def test_boundary_exact_30_min_buffer_accepted_and_31_rejected(self):
        """Boundary case: exact 30-min time difference passes; 31-min fails."""
        ok_30, _, res_30 = evaluate_ride_compatibility(
            self.rider_vasundhara, self.ride_indirapuram, self.car_driver
        )
        self.assertTrue(ok_30)
        self.assertIsNotNone(res_30)

        late_ride = RideOffer(
            ride_id="RD02",
            driver_id="D01",
            direction="TO_CAMPUS",
            corridor_name="Vasundhara/Indirapuram",
            waypoints="Vasundhara -> Bennett University",
            departure_time="07:59",  # 31 mins before 08:30
            distance_km=36.0,
            fare_per_seat=140.0,
            seats_left=1,
        )
        ok_31, reason_31, _ = evaluate_ride_compatibility(
            self.rider_vasundhara, late_ride, self.car_driver
        )
        self.assertFalse(ok_31)
        self.assertIn("exceeds buffer", reason_31)

    def test_safety_rule_bike_without_helmet_rejected(self):
        """Safety rule: Bike offer without spare helmet rejects rider who needs a helmet."""
        rider_helmet = Rider(
            user_id="R06",
            name="Sneha Kapoor",
            enrollment_no="S26CSEU3310",
            home_sector="Depot Metro",
            phone="9871112206",
            preferred_direction="TO_CAMPUS",
            target_time="10:00",
            max_buffer_mins=20,
            needs_helmet=True,
        )
        bike_ride = RideOffer(
            ride_id="RD06",
            driver_id="D06",
            direction="TO_CAMPUS",
            corridor_name="Pari Chowk Last-Mile",
            waypoints="Pari Chowk -> Depot Metro -> Bennett University",
            departure_time="09:55",
            distance_km=4.5,
            fare_per_seat=20.0,
            seats_left=1,
        )
        ok, reason, _ = evaluate_ride_compatibility(
            rider_helmet, bike_ride, self.bike_driver_no_helmet
        )
        self.assertFalse(ok)
        self.assertIn("helmet", reason.lower())

    def test_invalid_inputs_raise_exceptions(self):
        """Invalid inputs: malformed time, negative distance, bad phone, missing CSV."""
        with self.assertRaises(ValueError):
            parse_time_to_minutes("25:99")

        with self.assertRaises(ValueError):
            RideOffer(
                ride_id="RD_BAD",
                driver_id="D01",
                direction="TO_CAMPUS",
                corridor_name="Test",
                waypoints="Pari Chowk -> Bennett University",
                departure_time="09:00",
                distance_km=-5.0,
                fare_per_seat=20.0,
                seats_left=1,
            )

        with self.assertRaises(ValueError):
            Rider(
                user_id="R_BAD",
                name="Test User",
                enrollment_no="S26CSEU0000",
                home_sector="Pari Chowk",
                phone="12345",  # Invalid non-10-digit phone
                preferred_direction="TO_CAMPUS",
                target_time="09:00",
                max_buffer_mins=15,
            )

        with self.assertRaises(FileNotFoundError):
            load_commuters("data/non_existent_file.csv")

    def test_csv_dataset_integrity(self):
        """Verify pre-populated NCR CSV datasets load cleanly."""
        base_dir = os.path.dirname(os.path.abspath(__file__))
        commuters = load_commuters(os.path.join(base_dir, "data", "commuters.csv"))
        rides = load_ride_offers(os.path.join(base_dir, "data", "ride_offers.csv"))
        self.assertEqual(len(commuters), 12)
        self.assertGreaterEqual(len(rides), 8)


if __name__ == "__main__":
    unittest.main()
