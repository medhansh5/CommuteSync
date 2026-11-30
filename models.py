"""
models.py — Object-Oriented Data Models for CommuteSync
Demonstrates Encapsulation, Inheritance, and Clean Data Modeling
for 2026CSAE100: Computational Thinking and Programming.
"""


class Commuter:
    """
    Base class representing any Bennett University day-scholar commuter.
    Demonstrates Encapsulation via protected attributes and getter/setter methods.
    """

    def __init__(self, user_id, name, enrollment_no, home_sector, phone):
        self._user_id = str(user_id).strip()
        self._name = ""
        self._enrollment_no = str(enrollment_no).strip()
        self._home_sector = ""
        self._phone = ""

        # Use setters for validation
        self.set_name(name)
        self.set_home_sector(home_sector)
        self.set_phone(phone)

    # --- Getter Methods ---
    def get_user_id(self):
        return self._user_id

    def get_name(self):
        return self._name

    def get_enrollment_no(self):
        return self._enrollment_no

    def get_home_sector(self):
        return self._home_sector

    def get_phone(self):
        return self._phone

    # --- Setter Methods with Validation ---
    def set_name(self, name):
        cleaned = str(name).strip()
        if not cleaned:
            raise ValueError("Commuter name cannot be empty.")
        self._name = cleaned

    def set_home_sector(self, home_sector):
        cleaned = str(home_sector).strip()
        if not cleaned:
            raise ValueError("Home sector / pickup stop cannot be empty.")
        self._home_sector = cleaned

    def set_phone(self, phone):
        cleaned = str(phone).strip()
        if not cleaned.isdigit() or len(cleaned) != 10:
            raise ValueError("Phone number must be a valid 10-digit numeric string.")
        self._phone = cleaned

    def get_role(self):
        return "Commuter"

    def __str__(self):
        return (
            f"[{self._user_id}] {self._name} ({self._enrollment_no}) | "
            f"Stop: {self._home_sector} | Phone: {self._phone}"
        )


class Driver(Commuter):
    """
    Subclass of Commuter representing a student offering seats in a vehicle
    or coordinating a last-mile Auto-Share split.
    Demonstrates Inheritance.
    """

    VALID_VEHICLES = ("Car", "Bike", "Auto-Share")

    def __init__(
        self,
        user_id,
        name,
        enrollment_no,
        home_sector,
        phone,
        vehicle_type,
        vehicle_model,
        total_seats,
        available_seats,
        base_fuel_cost_per_km,
        helmet_available=False,
    ):
        super().__init__(user_id, name, enrollment_no, home_sector, phone)

        if vehicle_type not in self.VALID_VEHICLES:
            raise ValueError(
                f"Invalid vehicle_type '{vehicle_type}'. Must be one of {self.VALID_VEHICLES}."
            )

        total_seats = int(total_seats)
        available_seats = int(available_seats)
        base_fuel_cost_per_km = float(base_fuel_cost_per_km)

        if total_seats <= 0:
            raise ValueError("total_seats must be greater than 0.")
        if available_seats < 0 or available_seats > total_seats:
            raise ValueError("available_seats must be between 0 and total_seats.")
        if base_fuel_cost_per_km < 0:
            raise ValueError("base_fuel_cost_per_km cannot be negative.")

        self.vehicle_type = vehicle_type
        self.vehicle_model = str(vehicle_model).strip()
        self.total_seats = total_seats
        self.available_seats = available_seats
        self.base_fuel_cost_per_km = base_fuel_cost_per_km
        self.helmet_available = bool(helmet_available)

    def get_role(self):
        return "Driver"

    def __str__(self):
        helmet_info = f", Helmet: {'Yes' if self.helmet_available else 'No'}" if self.vehicle_type == "Bike" else ""
        return (
            f"{super().__str__()} | Role: Driver ({self.vehicle_type} - {self.vehicle_model}, "
            f"Seats: {self.available_seats}/{self.total_seats}{helmet_info})"
        )


class Rider(Commuter):
    """
    Subclass of Commuter representing a day-scholar looking for a ride
    or last-mile shuttle split.
    Demonstrates Inheritance.
    """

    VALID_DIRECTIONS = ("TO_CAMPUS", "FROM_CAMPUS")

    def __init__(
        self,
        user_id,
        name,
        enrollment_no,
        home_sector,
        phone,
        preferred_direction,
        target_time,
        max_buffer_mins,
        needs_helmet=False,
    ):
        super().__init__(user_id, name, enrollment_no, home_sector, phone)

        if preferred_direction not in self.VALID_DIRECTIONS:
            raise ValueError(
                f"Invalid preferred_direction '{preferred_direction}'. Must be TO_CAMPUS or FROM_CAMPUS."
            )

        max_buffer_mins = int(max_buffer_mins)
        if max_buffer_mins < 0:
            raise ValueError("max_buffer_mins cannot be negative.")

        self.preferred_direction = preferred_direction
        self.target_time = str(target_time).strip()
        self.max_buffer_mins = max_buffer_mins
        self.needs_helmet = bool(needs_helmet)

    def get_role(self):
        return "Rider"

    def __str__(self):
        return (
            f"{super().__str__()} | Role: Rider ({self.preferred_direction} @ {self.target_time}, "
            f"Buffer: ±{self.max_buffer_mins}m, Needs Helmet: {'Yes' if self.needs_helmet else 'No'})"
        )


class RideOffer:
    """
    Represents an active commute ride or last-mile shuttle split offer.
    Stores waypoints as an immutable ordered tuple.
    """

    def __init__(
        self,
        ride_id,
        driver_id,
        direction,
        corridor_name,
        waypoints,
        departure_time,
        distance_km,
        fare_per_seat,
        seats_left,
    ):
        if direction not in ("TO_CAMPUS", "FROM_CAMPUS"):
            raise ValueError("direction must be TO_CAMPUS or FROM_CAMPUS.")

        distance_km = float(distance_km)
        fare_per_seat = float(fare_per_seat)
        seats_left = int(seats_left)

        if distance_km <= 0:
            raise ValueError("distance_km must be positive.")
        if fare_per_seat < 0:
            raise ValueError("fare_per_seat cannot be negative.")
        if seats_left < 0:
            raise ValueError("seats_left cannot be negative.")

        # Store waypoints as an ordered tuple for immutability
        if isinstance(waypoints, str):
            parsed_stops = tuple(stop.strip() for stop in waypoints.split("->") if stop.strip())
        else:
            parsed_stops = tuple(str(stop).strip() for stop in waypoints if str(stop).strip())

        if len(parsed_stops) < 2:
            raise ValueError("A ride must have at least 2 waypoints including Bennett University.")

        self.ride_id = str(ride_id).strip()
        self.driver_id = str(driver_id).strip()
        self.direction = direction
        self.corridor_name = str(corridor_name).strip()
        self.waypoints = parsed_stops
        self.departure_time = str(departure_time).strip()
        self.distance_km = distance_km
        self.fare_per_seat = fare_per_seat
        self.seats_left = seats_left

    def __str__(self):
        route_str = " -> ".join(self.waypoints)
        return (
            f"[{self.ride_id}] {self.corridor_name} ({self.direction}) @ {self.departure_time} | "
            f"Fare: ₹{self.fare_per_seat:.0f} | Seats Left: {self.seats_left} | "
            f"Route: {route_str}"
        )


class MatchResult:
    """
    Encapsulates the result of a successful compatibility match between a Rider and a RideOffer.
    """

    def __init__(
        self,
        match_id,
        rider_id,
        ride_id,
        compatibility_score,
        shared_waypoints,
        cost_per_head,
        solo_fare_estimate,
        money_saved,
        co2_saved_kg,
    ):
        self.match_id = str(match_id).strip()
        self.rider_id = str(rider_id).strip()
        self.ride_id = str(ride_id).strip()
        self.compatibility_score = round(float(compatibility_score), 2)
        self.shared_waypoints = set(shared_waypoints)
        self.cost_per_head = round(float(cost_per_head), 2)
        self.solo_fare_estimate = round(float(solo_fare_estimate), 2)
        self.money_saved = round(float(money_saved), 2)
        self.co2_saved_kg = round(float(co2_saved_kg), 3)

    def __str__(self):
        stops = ", ".join(sorted(self.shared_waypoints))
        return (
            f"Match {self.match_id} | Ride: {self.ride_id} | Score: {self.compatibility_score}/100 | "
            f"Shared Stop(s): {{{stops}}} | Fare: ₹{self.cost_per_head:.0f} "
            f"(Solo: ₹{self.solo_fare_estimate:.0f}, Saved: ₹{self.money_saved:.0f}) | "
            f"CO2 Saved: {self.co2_saved_kg:.2f} kg"
        )
