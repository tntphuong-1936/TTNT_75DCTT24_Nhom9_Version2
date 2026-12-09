"""Đọc và chuẩn hóa dữ liệu SQL Server thành bài toán lập lịch tuần."""
from __future__ import annotations
from datetime import datetime, date, time, timedelta


def _dict_rows(cursor):
    names = [c[0] for c in cursor.description]
    return [dict(zip(names, row)) for row in cursor.fetchall()]


def _minutes(value):
    return value.hour * 60 + value.minute


def load_week_problem(connection, monday, max_daily_minutes=480):
    cur = connection.cursor()
    sunday = monday + timedelta(days=6)

    cur.execute("""
        SELECT MaMon, TenMon, SoGioTuHocTuan, MucDoUuTien
        FROM dbo.MON_HOC
        WHERE TrangThai = 1
    """)
    subjects = _dict_rows(cur)

    cur.execute("""
        SELECT MaNhiemVu, MaMon, TenNhiemVu, LoaiNhiemVu, ThoiLuongPhut,
               Deadline, MucDoUuTien, TrangThai
        FROM dbo.NHIEM_VU
        WHERE TrangThai NOT IN (N'HOAN_THANH', N'DA_HOAN_THANH', N'DA_HUY')
    """)
    tasks = _dict_rows(cur)

    cur.execute("""
        SELECT Thu, GioBatDau, GioKetThuc, LoaiHoatDong, TrangThai
        FROM dbo.LICH_CO_DINH
        WHERE TrangThai = 1
    """)
    fixed = _dict_rows(cur)

    cur.execute("""
        SELECT Thu, GioBatDau, GioKetThuc
        FROM dbo.THOI_GIAN_RANH
        WHERE TrangThai = 1
    """)
    free = _dict_rows(cur)

    # Lịch thủ công trong tuần là ràng buộc. Các lịch do lần tối ưu trước tạo
    # không khóa các slot để có thể chạy lại và so sánh.
    cur.execute("""
        SELECT NgayHoc, GioBatDau, GioKetThuc, LoaiHoatDong, NguonTao
        FROM dbo.THOI_GIAN_BIEU
        WHERE NgayHoc >= ? AND NgayHoc <= ?
          AND TrangThai <> N'DA_HUY'
          AND ISNULL(NguonTao, N'') NOT IN (N'KHA', N'SMA', N'OPTIMIZER')
    """, monday, sunday)
    existing = _dict_rows(cur)

    fixed_by_day = {d: [] for d in range(7)}
    fixed_study_minutes = {d: 0 for d in range(7)}
    for row in fixed:
        day = int(row["Thu"]) - 2
        if not 0 <= day <= 6:
            continue
        start, end = _minutes(row["GioBatDau"]), _minutes(row["GioKetThuc"])
        fixed_by_day[day].append((start, end))
        kind = str(row.get("LoaiHoatDong") or "").upper()
        if any(token in kind for token in ("HOC", "STUDY", "ON_TAP", "TU_HOC")):
            fixed_study_minutes[day] += end - start

    existing_by_day = {d: [] for d in range(7)}
    for row in existing:
        event_date = row["NgayHoc"]
        if isinstance(event_date, datetime):
            event_date = event_date.date()
        day = (event_date - monday).days
        if 0 <= day <= 6:
            start, end = _minutes(row["GioBatDau"]), _minutes(row["GioKetThuc"])
            existing_by_day[day].append((start, end))
            kind = str(row.get("LoaiHoatDong") or "").upper()
            if any(token in kind for token in ("HOC", "STUDY", "ON_TAP", "TU_HOC")):
                fixed_study_minutes[day] += end - start

    candidate_slots = []
    for day in range(7):
        weekday_sql = day + 2
        windows = [( _minutes(r["GioBatDau"]), _minutes(r["GioKetThuc"]) )
                   for r in free if int(r["Thu"]) == weekday_sql]
        for start, end in windows:
            slot = start
            while slot + 30 <= end:
                blocked = any(slot < b and slot + 30 > a for a, b in fixed_by_day[day])
                blocked = blocked or any(slot < b and slot + 30 > a for a, b in existing_by_day[day])
                if not blocked and 6 * 60 <= slot and slot + 30 <= 23 * 60:
                    candidate_slots.append({
                        "day": day, "date": monday + timedelta(days=day),
                        "start_minute": slot
                    })
                slot += 30

    # Tính phần giờ nhiệm vụ đã đảm nhận cho mục tiêu tự học môn.
    task_minutes_by_subject = {}
    units = []
    warnings = []
    subject_map = {int(s["MaMon"]): s for s in subjects}

    for task in tasks:
        duration = int(task["ThoiLuongPhut"])
        if duration <= 0 or duration % 30:
            warnings.append(f"Nhiệm vụ '{task['TenNhiemVu']}' có thời lượng phải là bội số 30 phút.")
            continue
        subject_id = int(task["MaMon"]) if task["MaMon"] is not None else None
        deadline = task.get("Deadline")
        deadline_date = deadline.date() if isinstance(deadline, datetime) else deadline
        if deadline_date is not None and deadline_date < monday:
            warnings.append(f"Nhiệm vụ '{task['TenNhiemVu']}' đã quá hạn trước tuần được chọn.")
            continue
        task_minutes_by_subject[subject_id] = task_minutes_by_subject.get(subject_id, 0) + duration
        latest_day = 6 if deadline_date is None or deadline_date > sunday else (deadline_date - monday).days
        for unit_no in range(duration // 30):
            units.append({
                "unit_id": f"T{task['MaNhiemVu']}_{unit_no}",
                "kind": "TASK", "task_id": int(task["MaNhiemVu"]), "task_type": str(task["LoaiNhiemVu"]),
                "subject_id": subject_id, "name": task["TenNhiemVu"],
                "priority": int(task["MucDoUuTien"]),
                "deadline_date": deadline_date, "deadline_sort": str(deadline_date or "9999-12-31"),
                "latest_day": latest_day, "earliest_day": 0, "unit_index": unit_no
            })

    for subject in subjects:
        subject_id = int(subject["MaMon"])
        target_minutes = int(round(float(subject["SoGioTuHocTuan"]) * 60))
        remaining = max(0, target_minutes - task_minutes_by_subject.get(subject_id, 0))
        if remaining % 30:
            warnings.append(f"Mục tiêu tự học môn '{subject['TenMon']}' không chia hết cho 30 phút; đã bỏ phần lẻ.")
            remaining = (remaining // 30) * 30
        for unit_no in range(remaining // 30):
            units.append({
                "unit_id": f"S{subject_id}_{unit_no}",
                "kind": "SELF_STUDY", "task_id": None,
                "subject_id": subject_id, "name": f"Tự học {subject['TenMon']}",
                "priority": int(subject["MucDoUuTien"]),
                "deadline_date": None, "deadline_sort": "9999-12-31",
                "latest_day": 6, "earliest_day": 0, "unit_index": unit_no
            })

    if not candidate_slots and units:
        warnings.append("Không có khung giờ rảnh hợp lệ trong tuần đã chọn.")

    # Loại bỏ cảnh báo trùng lặp (ví dụ dữ liệu có nhiều dòng nhiệm vụ cùng tên).
    warnings = list(dict.fromkeys(warnings))

    return {
        "monday": monday, "sunday": sunday, "units": units,
        "candidate_slots": candidate_slots,
        "fixed_study_minutes": fixed_study_minutes,
        "daily_study_minutes": {d: 0 for d in range(7)},
        "max_daily_minutes": max_daily_minutes,
        "warnings": warnings,
        "subject_map": subject_map,
        "task_count": len(tasks),
    }
