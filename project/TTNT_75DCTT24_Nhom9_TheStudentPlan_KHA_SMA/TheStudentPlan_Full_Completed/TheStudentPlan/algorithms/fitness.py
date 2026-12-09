"""Hàm chi phí dùng chung cho KHA và SMA; giá trị càng nhỏ càng tốt."""
from collections import defaultdict
import numpy as np


def fitness(placements, unscheduled, units, fixed_study_minutes=None):
    fixed_study_minutes = fixed_study_minutes or {}
    # Không xếp được là vi phạm lớn, bảo đảm lời giải đầy đủ được ưu tiên.
    unscheduled_penalty = 1000.0 * len(unscheduled)

    by_subject = defaultdict(int)
    by_day = defaultdict(int)
    priority_penalty = 0.0
    deadline_penalty = 0.0

    for p in placements:
        by_subject[p.get("subject_id")] += 30
        by_day[p["day"]] += 30
        priority = max(1, int(p.get("priority", 3)))
        # Phiên sớm hơn deadline được ưu tiên; vị trí càng gần cuối tuần càng tốn ít điểm phạt hơn
        # khi không có deadline cụ thể.
        deadline = p.get("deadline_date")
        if deadline is not None:
            days_left = (deadline - p["date"]).days
            deadline_penalty += max(0, 2 - days_left) * priority * 0.15
        priority_penalty += ((6 - priority) / 5.0) * (p['day'] / 6.0) * 0.35

    target_shortfall = 0.0
    for unit in units:
        if unit.get("kind") == "SELF_STUDY":
            # Các đơn vị tự học không xếp được đã bị tính trong unscheduled.
            continue

    # Cân bằng tổng thời gian học trong các ngày có hoạt động.
    totals = []
    for day in range(7):
        total = int(fixed_study_minutes.get(day, 0)) + by_day.get(day, 0)
        if total:
            totals.append(total / 60.0)
    balance_penalty = float(np.std(totals)) if len(totals) > 1 else 0.0

    # Phạt thiếu giờ mục tiêu được mã hóa trong units có kind=SELF_STUDY.
    self_units = [u for u in units if u.get("kind") == "SELF_STUDY"]
    scheduled_self = sum(1 for p in placements if p.get("kind") == "SELF_STUDY")
    target_shortfall = max(0, len(self_units) - scheduled_self) * 2.0

    components = {
        "unscheduled": unscheduled_penalty,
        "deadline": deadline_penalty,
        "priority": priority_penalty,
        "balance": balance_penalty * 0.15,
        "target": target_shortfall,
    }
    total = sum(components.values())
    return float(total), components
