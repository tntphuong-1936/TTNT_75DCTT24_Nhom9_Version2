"""Kiểm tra tính hợp lệ của lịch đã giải mã."""
from collections import defaultdict


def validate_schedule(placements, candidate_slots, fixed_study_minutes=None, max_daily_minutes=480):
    fixed_study_minutes = fixed_study_minutes or {}
    allowed = {(s["date"], s["start_minute"]) for s in candidate_slots}
    occupied = set()
    daily = defaultdict(int, {d: int(v) for d, v in fixed_study_minutes.items()})
    errors = []

    for item in placements:
        key = (item["date"], item["start_minute"])
        if key not in allowed:
            errors.append(f"Khung giờ không thuộc thời gian rảnh: {key}")
        if key in occupied:
            errors.append(f"Trùng lịch tại {key}")
        occupied.add(key)
        daily[item["day"]] += 30

    for day, minutes in daily.items():
        if minutes > max_daily_minutes:
            errors.append(f"Ngày {day}: vượt giới hạn 8 giờ")

    return {"valid": not errors, "errors": errors, "daily_minutes": dict(daily)}
