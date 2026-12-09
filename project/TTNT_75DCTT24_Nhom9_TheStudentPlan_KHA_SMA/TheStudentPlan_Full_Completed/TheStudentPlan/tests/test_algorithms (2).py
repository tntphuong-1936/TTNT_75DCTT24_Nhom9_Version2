from datetime import date, timedelta
from optimizer.schedule_optimizer import run_both


def test_both_algorithms_produce_valid_simple_schedule():
    monday = date(2026, 11, 16)
    problem = {
        "units": [
            {
                "unit_id": "T1_0", "kind": "TASK", "task_id": 1,
                "subject_id": 1, "name": "Ôn Java", "priority": 5,
                "deadline_date": monday + timedelta(days=3),
                "deadline_sort": "2026-11-19", "latest_day": 3,
                "earliest_day": 0, "unit_index": 0
            },
            {
                "unit_id": "S2_0", "kind": "SELF_STUDY", "task_id": None,
                "subject_id": 2, "name": "Tự học CSDL", "priority": 4,
                "deadline_date": None, "deadline_sort": "9999-12-31",
                "latest_day": 6, "earliest_day": 0, "unit_index": 0
            }
        ],
        "candidate_slots": [
            {"day": d, "date": monday + timedelta(days=d), "start_minute": m}
            for d in range(7) for m in range(6 * 60, 22 * 60, 30)
        ],
        "daily_study_minutes": {d: 0 for d in range(7)},
        "fixed_study_minutes": {d: 0 for d in range(7)},
        "max_daily_minutes": 480
    }
    results = run_both(problem, population_size=8, iterations=10, seed=123)
    assert set(results) == {"KHA", "SMA"}
    for result in results.values():
        assert result["feasible"]
        assert len(result["placements"]) == 2
        assert not result["unscheduled"]
