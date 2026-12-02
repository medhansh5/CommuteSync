"""
analytics.py — Commute Analytics, Cost/CO2 Summary & Matplotlib Chart Generator
Implements EL Activity 7 (Data Interpretation Challenge) for CommuteSync.
"""

import os
import matplotlib
matplotlib.use("Agg")  # Non-interactive backend so charts save cleanly in CLI/CI
import matplotlib.pyplot as plt

from storage import load_commuters, load_ride_offers, load_match_history


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
OUTPUT_DIR = os.path.join(BASE_DIR, "outputs")

TIME_SLOTS = ["08:00", "09:00", "10:00", "16:30", "17:30"]


def _bucket_time_slot(time_str):
    """Maps a ride departure time (HH:MM) to the nearest campus peak time slot."""
    hh, mm = map(int, time_str.split(":"))
    mins = hh * 60 + mm
    slot_mins = {
        "08:00": 8 * 60,
        "09:00": 9 * 60,
        "10:00": 10 * 60,
        "16:30": 16 * 60 + 30,
        "17:30": 17 * 60 + 30,
    }
    return min(slot_mins, key=lambda s: abs(slot_mins[s] - mins))


def compute_corridor_stats(rides, match_history):
    """
    Aggregates per-corridor statistics from ride offers and completed matches.
    Returns a dictionary keyed by corridor_name.
    """
    stats = {}

    for ride in rides.values():
        corridor = ride.corridor_name
        if corridor not in stats:
            stats[corridor] = {
                "ride_count": 0,
                "match_count": 0,
                "solo_fares": [],
                "shared_fares": [],
                "total_money_saved": 0.0,
                "total_co2_saved": 0.0,
                "times": [],
            }
        stats[corridor]["ride_count"] += 1
        stats[corridor]["times"].append(ride.departure_time)

    for match in match_history:
        ride = rides.get(match.ride_id)
        if not ride:
            continue
        corridor = ride.corridor_name
        entry = stats[corridor]
        entry["match_count"] += 1
        entry["solo_fares"].append(match.solo_fare_estimate)
        entry["shared_fares"].append(match.cost_per_head)
        entry["total_money_saved"] += match.money_saved
        entry["total_co2_saved"] += match.co2_saved_kg

    summary = {}
    for corridor, data in stats.items():
        avg_solo = (
            sum(data["solo_fares"]) / len(data["solo_fares"])
            if data["solo_fares"]
            else 0.0
        )
        avg_shared = (
            sum(data["shared_fares"]) / len(data["shared_fares"])
            if data["shared_fares"]
            else 0.0
        )
        peak_window = (
            max(set(data["times"]), key=data["times"].count)
            if data["times"]
            else "N/A"
        )
        summary[corridor] = {
            "ride_count": data["ride_count"],
            "match_count": data["match_count"],
            "avg_solo_fare": round(avg_solo, 2),
            "avg_shared_fare": round(avg_shared, 2),
            "total_money_saved": round(data["total_money_saved"], 2),
            "total_co2_saved": round(data["total_co2_saved"], 2),
            "peak_window": peak_window,
        }

    return summary


def generate_cost_comparison_chart(corridor_summary, output_path):
    """Generates a grouped bar chart comparing Solo Fare vs. CommuteSync Shared Fare."""
    corridors = list(corridor_summary.keys())
    solo_fares = [corridor_summary[c]["avg_solo_fare"] for c in corridors]
    shared_fares = [corridor_summary[c]["avg_shared_fare"] for c in corridors]

    x = list(range(len(corridors)))
    width = 0.35

    fig, ax = plt.subplots(figsize=(10, 5.5))
    bars1 = ax.bar([i - width / 2 for i in x], solo_fares, width, label="Solo Auto/Cab Fare (₹)", color="#e07a5f")
    bars2 = ax.bar([i + width / 2 for i in x], shared_fares, width, label="CommuteSync Shared Fare (₹)", color="#3d5a80")

    ax.set_title("CommuteSync: Solo vs. Shared Fare by NCR Corridor", fontsize=13, fontweight="bold", pad=12)
    ax.set_ylabel("Average Fare per Trip (INR ₹)", fontsize=11)
    ax.set_xticks(x)
    ax.set_xticklabels(corridors, rotation=12, ha="right", fontsize=9.5)
    ax.legend()
    ax.grid(axis="y", linestyle="--", alpha=0.4)

    for bar in bars1 + bars2:
        height = bar.get_height()
        ax.annotate(
            f"₹{height:.0f}",
            xy=(bar.get_x() + bar.get_width() / 2, height),
            xytext=(0, 3),
            textcoords="offset points",
            ha="center",
            va="bottom",
            fontsize=8.5,
        )

    plt.tight_layout()
    plt.savefig(output_path, dpi=150)
    plt.close(fig)


def generate_peak_distribution_chart(rides, match_history, drivers, output_path):
    """Generates a bar+line chart showing ride demand & seat utilization across campus time slots."""
    slot_offered_seats = {slot: 0 for slot in TIME_SLOTS}
    slot_booked_matches = {slot: 0 for slot in TIME_SLOTS}

    for ride in rides.values():
        slot = _bucket_time_slot(ride.departure_time)
        driver = drivers.get(ride.driver_id)
        cap = driver.available_seats + sum(1 for m in match_history if m.ride_id == ride.ride_id) if driver else ride.seats_left
        slot_offered_seats[slot] += max(cap, ride.seats_left)

    for match in match_history:
        ride = rides.get(match.ride_id)
        if ride:
            slot = _bucket_time_slot(ride.departure_time)
            slot_booked_matches[slot] += 1

    offered_vals = [slot_offered_seats[s] for s in TIME_SLOTS]
    booked_vals = [slot_booked_matches[s] for s in TIME_SLOTS]

    fig, ax = plt.subplots(figsize=(9, 5))
    ax.bar(TIME_SLOTS, offered_vals, width=0.5, label="Total Seats Offered", color="#81b29a", alpha=0.85)
    ax.plot(TIME_SLOTS, booked_vals, marker="o", linewidth=2.5, markersize=8, color="#1d3557", label="Completed Matches (Demand)")

    ax.set_title("Peak Campus Commute Demand & Seat Utilization", fontsize=13, fontweight="bold", pad=12)
    ax.set_xlabel("Campus Peak Time Slot (24-Hour)", fontsize=11)
    ax.set_ylabel("Number of Seats / Matches", fontsize=11)
    ax.legend()
    ax.grid(axis="y", linestyle="--", alpha=0.4)

    for idx, val in enumerate(booked_vals):
        ax.annotate(str(val), (TIME_SLOTS[idx], val), textcoords="offset points", xytext=(0, 8), ha="center", fontweight="bold")

    plt.tight_layout()
    plt.savefig(output_path, dpi=150)
    plt.close(fig)


def export_summary_report(corridor_summary, match_history, output_path):
    """Writes a formatted plain-text summary report to outputs/commute_summary_report.txt."""
    total_saved = sum(m.money_saved for m in match_history)
    total_co2 = sum(m.co2_saved_kg for m in match_history)
    avg_score = (
        sum(m.compatibility_score for m in match_history) / len(match_history)
        if match_history
        else 0.0
    )

    lines = [
        "======================================================================",
        "       COMMUTESYNC - CAMPUS COMMUTE & SUSTAINABILITY SUMMARY REPORT   ",
        "       Bennett University, Greater Noida | 2026CSAE100                ",
        "       Batch: B107 | Section: S54 | Academic Year: 2026-27            ",
        "       Team: Medhansh Kabadwal (S26CSEU3039), Mohit Kumar (S26CSEU3145),",
        "             Shaurya Gautam (S26CSEU3625), Nandini Raj (S26CSEU3072),   ",
        "             Aarush K Vats (S26CSEU3086)                                ",
        "======================================================================",
        f"Total Completed Matches : {len(match_history)}",
        f"Average Match Score     : {avg_score:.2f} / 100",
        f"Total Commuter Savings  : INR {total_saved:.2f}",
        f"Total CO2 Reduced       : {total_co2:.2f} kg",
        "----------------------------------------------------------------------",
        "PER-CORRIDOR BREAKDOWN:",
        "",
    ]

    for corridor, s in corridor_summary.items():
        lines.extend([
            f"Corridor: {corridor}",
            f"  - Active Rides       : {s['ride_count']}",
            f"  - Completed Matches  : {s['match_count']}",
            f"  - Avg Solo Fare      : INR {s['avg_solo_fare']:.2f}",
            f"  - Avg Shared Fare    : INR {s['avg_shared_fare']:.2f}",
            f"  - Total Money Saved  : INR {s['total_money_saved']:.2f}",
            f"  - Total CO2 Reduced  : {s['total_co2_saved']:.2f} kg",
            f"  - Peak Time Window   : {s['peak_window']}",
            "",
        ])

    lines.append("======================================================================")
    with open(output_path, mode="w", encoding="utf-8") as file:
        file.write("\n".join(lines))


def run_analytics(data_dir=DATA_DIR, output_dir=OUTPUT_DIR):
    """Loads datasets, computes stats, generates both PNG charts and text report."""
    os.makedirs(output_dir, exist_ok=True)

    commuters = load_commuters(os.path.join(data_dir, "commuters.csv"))
    rides = load_ride_offers(os.path.join(data_dir, "ride_offers.csv"))
    match_history = load_match_history(os.path.join(data_dir, "match_history.csv"))

    drivers = {uid: c for uid, c in commuters.items() if c.get_role() == "Driver"}
    corridor_summary = compute_corridor_stats(rides, match_history)

    cost_chart = os.path.join(output_dir, "cost_comparison_by_corridor.png")
    peak_chart = os.path.join(output_dir, "peak_commute_distribution.png")
    report_txt = os.path.join(output_dir, "commute_summary_report.txt")

    generate_cost_comparison_chart(corridor_summary, cost_chart)
    generate_peak_distribution_chart(rides, match_history, drivers, peak_chart)
    export_summary_report(corridor_summary, match_history, report_txt)

    return corridor_summary, cost_chart, peak_chart, report_txt


if __name__ == "__main__":
    summary, c_path, p_path, r_path = run_analytics()
    print("Analytics complete!")
    print(" - Cost comparison chart : outputs/cost_comparison_by_corridor.png")
    print(" - Peak commute chart    : outputs/peak_commute_distribution.png")
    print(" - Summary text report   : outputs/commute_summary_report.txt")
