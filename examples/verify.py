"""Recompute the two README examples offline with Python 3.9+."""
import csv
from datetime import datetime, timedelta
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parent


def read_table(path):
    with (ROOT / path).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def bike_windows():
    """Match the same weekday in each two-week block, at the same clock time."""
    def load(path, time_column, metric):
        points = {}
        for row in read_table(path):
            t = datetime.fromisoformat(row[time_column])
            if t in points:
                raise ValueError(f"Duplicate timestamp in {path}: {t}")
            points[t] = (int(row[f"east_{metric}"]), int(row[f"west_{metric}"]))
        return points

    stock = load("bikeshare/inventory.csv", "observed_at", "available")
    trips = load("bikeshare/departures.csv", "window_start", "checkouts")
    if stock.keys() != trips.keys():
        raise ValueError("Inventory and rental times do not match")
    days = sorted({t.date() for t in stock})
    empty = {}
    for t in sorted(stock):
        if stock[t][0] == 0:
            empty.setdefault(t.date(), t)
    matches = []
    for day, t in empty.items():
        week = (day - days[0]).days // 7
        other = t + timedelta(days=7 if week % 2 == 0 else -7)
        if other.date() in empty or other.date() not in days:
            raise ValueError(f"No stocked comparison for {t}")
        matches.append(other)

    def west(times, offset):
        return mean(trips[t + timedelta(minutes=offset)][1] for t in times)

    windows = [(i, west(empty.values(), i), west(matches, i)) for i in range(-15, 25, 5)]
    totals = [sum(r[side] for r in trips.values()) / len(days) for side in (0, 1)]
    return totals, len(empty), len(matches), windows


def profiles():
    """Assign each detector reading to the nearest half-pixel in sample coordinates."""
    groups = {}
    frames = {0: 0, 1: 0}
    for row in read_table("microscopy/profiles.csv"):
        keep = int(row["included"])
        frames[keep] += 1
        for col in range(-2, 4):
            x = col + float(row["dx_px"])
            label = f"x_minus_{-col}" if col < 0 else f"x{col}"
            center = round(2*x) / 2
            groups.setdefault((keep, center), []).append((x, float(row[label])))
    levels = {k: mean(y for _, y in points) for k, points in groups.items()}
    left, middle, right = levels[1, 0], levels[0, 0.5], levels[1, 1]
    return groups, frames, (left, middle, right), 100 * (1 - middle / mean([left, right]))


if __name__ == "__main__":
    totals, n, m, windows = bike_windows()
    print(f"Morning checkouts: east {totals[0]:.2f}, west {totals[1]:.2f}")
    print(f"West checkouts per 5 min | east empty (n={n}) | matched (n={m})")
    for offset, a, b in windows:
        print(f"{offset:+3} to {offset+5:+3} min           {a:5.1f}                {b:5.1f}")
    _, frames, values, dip = profiles()
    print(f"Profiles: {frames[1]} included, {frames[0]} excluded")
    print("Mean intensity at x = 0, 0.5, 1 px:", *(round(v, 2) for v in values))
    print(f"Midpoint below mean of neighbors: {dip:.1f}%")
