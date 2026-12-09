"""Mã hóa lời giải thời gian biểu bằng random-key liên tục."""
from __future__ import annotations
import numpy as np


def decode_random_keys(position, units, candidate_slots, daily_study_minutes, fixed_study_minutes,
                       max_daily_minutes=480):
    """
    Mỗi gene biểu diễn vị trí ưu tiên của một đơn vị học trong danh sách slot hợp lệ.
    Bộ giải mã xếp đơn vị theo thứ tự ưu tiên nghiệp vụ; gene quyết định slot bắt đầu tìm kiếm.
    """
    if not units:
        return [], []

    slots_by_day = {}
    for slot in candidate_slots:
        slots_by_day.setdefault(slot["day"], []).append(slot)

    # Ưu tiên nhiệm vụ gần deadline, sau đó ưu tiên cao và thời lượng/đơn vị.
    order = sorted(
        range(len(units)),
        key=lambda i: (
            units[i].get("deadline_sort", "9999-12-31"),
            -units[i].get("priority", 3),
            units[i].get("unit_index", 0),
        )
    )

    occupied = set()
    day_minutes = {d: int(fixed_study_minutes.get(d, 0)) for d in range(7)}
    day_minutes.update({d: day_minutes.get(d, 0) + int(daily_study_minutes.get(d, 0)) for d in range(7)})
    placements = []
    unscheduled = []

    for unit_index in order:
        unit = units[unit_index]
        gene = float(position[unit_index]) if unit_index < len(position) else 0.5
        eligible = []
        for slot in candidate_slots:
            if slot["day"] > unit.get("latest_day", 6):
                continue
            if slot["day"] < unit.get("earliest_day", 0):
                continue
            if unit.get("deadline_date") is not None and slot["date"] > unit["deadline_date"]:
                continue
            eligible.append(slot)

        if not eligible:
            unscheduled.append(unit)
            continue

        # Random-key được ánh xạ thành một điểm ưu tiên trong danh sách slot.
        start_index = min(int(gene * len(eligible)), len(eligible) - 1)
        ranked = eligible[start_index:] + eligible[:start_index]
        chosen = None

        for slot in ranked:
            key = (slot["date"], slot["start_minute"])
            if key in occupied:
                continue
            if day_minutes[slot["day"]] + 30 > max_daily_minutes:
                continue
            chosen = slot
            break

        if chosen is None:
            unscheduled.append(unit)
            continue

        occupied.add((chosen["date"], chosen["start_minute"]))
        day_minutes[chosen["day"]] += 30
        placements.append({
            **unit,
            "date": chosen["date"],
            "day": chosen["day"],
            "start_minute": chosen["start_minute"],
            "end_minute": chosen["start_minute"] + 30,
        })

    placements.sort(key=lambda x: (x["date"], x["start_minute"]))
    return placements, unscheduled
