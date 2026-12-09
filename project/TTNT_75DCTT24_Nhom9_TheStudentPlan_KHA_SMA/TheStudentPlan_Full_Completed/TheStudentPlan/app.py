
import streamlit as st
from database.connection import get_connection
from datetime import date, timedelta, time, datetime
import html
import pandas as pd

from optimizer.data_loader import load_week_problem
from optimizer.schedule_optimizer import run_both
from algorithms.kha import run_kha
from algorithms.sma import run_sma
from algorithms.repair import validate_schedule
from benchmarks.experiment import run_benchmark_experiments
from optimizer.persistence import save_run_history, save_selected_schedule
from optimizer.comparison import summarize_runs
from visualization.charts import show_convergence, show_comparison


# =====================================================
# 1. CAU HINH UNG DUNG
# =====================================================

st.set_page_config(
    page_title="THE STUDENT PLAN",
    page_icon="📅",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =====================================================
# 2. CSS - GIAO DIEN VA HIEU UNG
# =====================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Nunito:wght@400;500;600;700;800;900&display=swap');

:root {
    --blue: #D7EAF1;
    --blue-dark: #527C91;
    --blue-deep: #294D63;
    --cream: #F7F4ED;
    --pink: #F5DDE1;
    --sage: #DCEBE3;
    --text: #344B5A;
}

html, body, [class*="css"] {
    font-family: 'Nunito', sans-serif;
}

.stApp {
    background: var(--cream);
    color: var(--text);
}

header[data-testid="stHeader"] {
    background: rgba(247,244,237,.96);
}

.block-container {
    max-width: 1500px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

/* ================= ANIMATIONS ================= */

@keyframes fadeUp {
    from { opacity: 0; transform: translateY(20px); }
    to { opacity: 1; transform: translateY(0); }
}

@keyframes float {
    0%, 100% { transform: translateY(0) rotate(-2deg); }
    50% { transform: translateY(-10px) rotate(2deg); }
}

@keyframes clockSwing {
    0%, 100% { transform: rotate(-10deg); }
    50% { transform: rotate(10deg); }
}

@keyframes sparkle {
    0%, 100% { opacity: .35; transform: scale(.8) rotate(0); }
    50% { opacity: 1; transform: scale(1.2) rotate(20deg); }
}

@keyframes gradientFlow {
    0% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
}

/* ================= SIDEBAR ================= */

section[data-testid="stSidebar"] {
    background: linear-gradient(
        160deg,
        #DDF0F4 0%,
        #CBE4EA 52%,
        #E9EFEB 100%
    );
    border-right: 1px solid rgba(255,255,255,.8);
    box-shadow: 4px 0 20px rgba(82,124,145,.06);
}

section[data-testid="stSidebar"] > div {
    padding: 1.1rem .9rem;
}

/* Logo card */

.brand-wrapper {
    position: relative;
    text-align: center;
    padding: 20px 10px 22px;
    margin: 4px 0 23px;
    border-radius: 25px;
    background: linear-gradient(
        145deg,
        rgba(255,255,255,.85),
        rgba(255,255,255,.38)
    );
    border: 1px solid rgba(255,255,255,.9);
    box-shadow: 0 8px 22px rgba(82,124,145,.08);
    overflow: hidden;
}

.brand-wrapper:before {
    content: "✦";
    position: absolute;
    right: 18px;
    top: 10px;
    color: #E6B36C;
    font-size: 24px;
    animation: sparkle 2.5s infinite;
}

.brand-wrapper:after {
    content: "✧";
    position: absolute;
    left: 17px;
    bottom: 45px;
    color: #E59BA9;
    font-size: 20px;
    animation: sparkle 3s infinite;
}

.brand-illustration {
    width: 108px;
    height: 108px;
    margin: 0 auto 13px;
    border-radius: 30px;
    background: linear-gradient(145deg, #FFFFFF, #F8E8E9);
    display: flex;
    align-items: center;
    justify-content: center;
    position: relative;
    box-shadow: 0 8px 20px rgba(82,124,145,.12);
    animation: float 4s ease-in-out infinite;
}

.brand-calendar {
    font-size: 65px;
}

.brand-clock {
    position: absolute;
    right: -8px;
    bottom: -7px;
    font-size: 34px;
    animation: clockSwing 3s ease-in-out infinite;
    transform-origin: 50% 15%;
}

.brand-title {
    color: #294D63;
    font-size: 18px;
    font-weight: 900;
    letter-spacing: .3px;
}

.brand-caption {
    display: inline-block;
    margin-top: 9px;
    padding: 7px 14px;
    border-radius: 30px;
    background: #F7DFE2;
    color: #795B66;
    font-size: 11px;
    font-weight: 800;
}

/* Sidebar menu */

.sidebar-heading {
    color: #66899A;
    font-size: 11px;
    font-weight: 900;
    letter-spacing: 1.7px;
    margin: 20px 0 12px 8px;
}

section[data-testid="stSidebar"] [data-testid="stRadio"] > label {
    display: none;
}

section[data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"] {
    gap: 7px;
}

section[data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"] > label {
    background: rgba(255,255,255,.27);
    border: 1px solid transparent;
    border-radius: 15px;
    padding: 10px 11px;
    margin: 0;
    transition: all .25s ease;
}

section[data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"] > label:hover {
    background: rgba(255,255,255,.85);
    border-color: white;
    transform: translateX(4px);
    box-shadow: 0 4px 12px rgba(82,124,145,.08);
}

section[data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"] > label:has(input:checked) {
    background: linear-gradient(100deg, #FFFFFF, #FBEAEC);
    border-color: #F0D3D9;
    box-shadow: 0 5px 13px rgba(173,119,133,.10);
}

section[data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"] > label p {
    color: #45677A;
    font-size: 13px;
    font-weight: 800;
}

section[data-testid="stSidebar"] [data-testid="stRadio"] input {
    accent-color: #D98F9E;
}

.sidebar-footer {
    text-align: center;
    padding: 20px 7px 8px;
    margin-top: 27px;
    border-top: 1px solid rgba(82,124,145,.17);
    color: #66899A;
    font-size: 11px;
    font-weight: 700;
    line-height: 2;
}

.sidebar-decoration {
    text-align: center;
    font-size: 25px;
    letter-spacing: 6px;
    padding-top: 10px;
}

/* ================= MAIN CONTENT ================= */

.page-title {
    color: #294D63;
    font-size: 34px;
    font-weight: 900;
    margin-bottom: 3px;
    animation: fadeUp .7s ease both;
}

.page-subtitle {
    color: #82939B;
    font-size: 15px;
    margin-bottom: 22px;
    animation: fadeUp .9s ease both;
}

.section-heading {
    color: #385B70;
    font-size: 21px;
    font-weight: 900;
    margin: 27px 0 15px;
}

/* ================= WELCOME BANNER ================= */

.welcome-banner {
    position: relative;
    overflow: hidden;
    isolation: isolate;
    border-radius: 25px;
    padding: 32px;
    min-height: 220px;
    margin: 18px 0 27px;

    background: linear-gradient(
        120deg,
        #D6EAF5,
        #E7E9E1,
        #F6E4D8,
        #DCEBE4,
        #D6EAF5
    );

    background-size: 300% 300%;
    border: 1px solid rgba(255,255,255,.85);
    box-shadow: 0 7px 22px rgba(82,124,145,.09);

    animation:
        fadeUp .8s ease both,
        gradientFlow 15s ease infinite;

    transition: transform .3s ease, box-shadow .3s ease;
}

.welcome-banner:hover {
    transform: translateY(-4px);
    box-shadow: 0 13px 28px rgba(82,124,145,.14);
}

.welcome-banner:before {
    content: "";
    position: absolute;
    z-index: -1;
    width: 250px;
    height: 250px;
    border-radius: 50%;
    right: -65px;
    top: -120px;
    background: rgba(255,255,255,.25);
}

.banner-content {
    position: relative;
    z-index: 2;
    max-width: 76%;
}

.banner-title {
    color: #294D63;
    font-size: 28px;
    font-weight: 900;
    margin: 0 0 12px;
}

.banner-description {
    color: #526C7C;
    font-size: 15px;
    line-height: 1.8;
    margin-bottom: 9px;
}

.banner-slogan {
    color: #527C91;
    font-size: 14px;
    font-weight: 800;
}

.banner-art {
    position: absolute;
    right: 28px;
    top: 24px;
    width: 190px;
    height: 165px;
}

.calendar-art {
    position: absolute;
    right: 37px;
    top: 17px;
    font-size: 83px;
    filter: drop-shadow(0 7px 7px rgba(82,124,145,.15));
    animation: float 3.5s ease-in-out infinite;
}

.clock-art {
    position: absolute;
    left: 3px;
    bottom: 5px;
    font-size: 48px;
    animation: clockSwing 3s ease-in-out infinite;
    transform-origin: 50% 15%;
}

.book-art {
    position: absolute;
    right: 0;
    bottom: 0;
    font-size: 42px;
    animation: float 4s ease-in-out infinite reverse;
}

.sparkle-one, .sparkle-two {
    position: absolute;
    color: #E5A94D;
    animation: sparkle 2.4s ease-in-out infinite;
}

.sparkle-one {
    left: 10px;
    top: 0;
    font-size: 26px;
}

.sparkle-two {
    right: 4px;
    top: 3px;
    font-size: 21px;
    animation-delay: .7s;
}

/* ================= STATISTICS ================= */

.stat-card {
    background: #FFFFFF;
    border: 1px solid #E8DDD1;
    border-radius: 18px;
    padding: 19px;
    min-height: 118px;
    box-shadow: 0 4px 13px rgba(68,88,101,.045);
    transition: all .3s ease;
    animation: fadeUp .75s ease both;
}

.stat-card:hover {
    transform: translateY(-6px);
    box-shadow: 0 12px 25px rgba(68,88,101,.12);
    border-color: #BFD8E8;
}

.stat-label {
    color: #82939B;
    font-size: 13px;
    font-weight: 700;
}

.stat-icon {
    font-size: 22px;
    margin-right: 6px;
}

.stat-value {
    color: #385B70;
    font-size: 33px;
    font-weight: 900;
    margin-top: 7px;
}

/* ================= FEATURE CARDS ================= */

.feature-card {
    background: #FFFFFF;
    border: 1px solid #E8DDD1;
    border-radius: 19px;
    padding: 22px;
    min-height: 145px;
    margin-bottom: 15px;
    box-shadow: 0 4px 13px rgba(68,88,101,.04);
    transition: all .3s ease;
}

.feature-card:hover {
    transform: translateY(-6px);
    border-color: #BFD8E8;
    box-shadow: 0 12px 24px rgba(68,88,101,.11);
}

.feature-card h3 {
    color: #385B70;
    font-size: 17px;
    font-weight: 900;
    margin: 0 0 10px;
}

.feature-card p {
    color: #819099;
    font-size: 13px;
    line-height: 1.8;
    margin: 0;
}

.feature-icon {
    display: inline-flex;
    width: 40px;
    height: 40px;
    border-radius: 13px;
    align-items: center;
    justify-content: center;
    background: #E7F0F4;
    font-size: 22px;
    margin-right: 8px;
    transition: transform .3s ease;
}

.feature-card:hover .feature-icon {
    transform: rotate(-8deg) scale(1.08);
}

/* Footer */

.footer {
    text-align: center;
    color: #81949C;
    font-size: 12px;
    line-height: 2;
    padding: 25px 0 5px;
}

.stButton > button {
    border-radius: 12px;
    border: 1px solid #BFD8E8;
    background: #DCEBF2;
    color: #385B70;
    font-weight: 800;
    transition: all .25s ease;
}

.stButton > button:hover {
    background: #BFD8E8;
    color: #294D63;
    transform: translateY(-2px);
}

@media (max-width: 850px) {
    .banner-content { max-width: 100%; }
    .banner-art { opacity: .18; right: 4px; }
    .banner-title { font-size: 23px; }
    .welcome-banner { padding: 24px; }
}

@media (prefers-reduced-motion: reduce) {
    *, *::before, *::after {
        animation-duration: .01ms !important;
        animation-iteration-count: 1 !important;
        transition-duration: .01ms !important;
    }
}

/* ================= WEEKLY TIMETABLE ================= */

.week-day {
    background: rgba(255,255,255,.72);
    border: 1px solid #E5DDD2;
    border-radius: 16px;
    padding: 10px;
    min-height: 180px;
    margin-bottom: 10px;
    transition: all .25s ease;
}

.week-day:hover {
    background: #FFFFFF;
    border-color: #BFD8E8;
    transform: translateY(-3px);
    box-shadow: 0 7px 18px rgba(82,124,145,.08);
}

.week-day.today {
    border: 2px solid #A9C5B5;
    background: #F5FAF6;
}

.week-day-name {
    color: #527C91;
    font-size: 13px;
    font-weight: 900;
    text-align: center;
    padding: 8px 2px;
    border-bottom: 1px solid #E5DDD2;
    margin-bottom: 9px;
}

.week-day-date {
    color: #294D63;
    font-size: 17px;
    font-weight: 900;
    text-align: center;
    margin-bottom: 9px;
}

.schedule-event {
    background: #DCEBF2;
    border-left: 4px solid #7FAFC4;
    border-radius: 10px;
    padding: 9px 8px;
    margin-bottom: 8px;
    color: #385B70;
    font-size: 11px;
    line-height: 1.5;
    overflow-wrap: anywhere;
}

.schedule-event.fixed {
    background: #F8E9E8;
    border-left-color: #D99AA5;
}

.schedule-event.study {
    background: #E5F0E8;
    border-left-color: #91B9A0;
}

.schedule-event .event-time {
    font-size: 10px;
    font-weight: 900;
    color: #527C91;
}

.schedule-event .event-name {
    font-weight: 800;
    margin-top: 3px;
}

.schedule-empty {
    text-align: center;
    color: #A0ADB1;
    font-size: 11px;
    padding: 20px 2px;
}

/* ==========================================
   WEEKLY TIMETABLE - GRID VIEW
========================================== */

.timetable-toolbar {
    background: linear-gradient(120deg, #E6F1F4, #F8E9E5);
    border: 1px solid #E5DDD2;
    border-radius: 18px;
    padding: 17px 20px;
    margin: 15px 0 20px;
}

.timetable-grid-scroll {
    width: 100%;
    overflow-x: auto;
    border: 1px solid #E5DDD2;
    border-radius: 16px;
    background: #FFFFFF;
    box-shadow: 0 5px 18px rgba(82,124,145,.07);
}

.timetable-grid {
    display: grid;
    grid-template-columns: 72px repeat(7, minmax(125px, 1fr));
    position: relative;
    min-width: 1000px;
    background: #E8E3DA;
    gap: 1px;
}

.timetable-header {
    background: #DCEBF2;
    color: #385B70;
    height: 43px;
    display: flex;
    justify-content: center;
    align-items: center;
    flex-direction: column;
    font-size: 12px;
    font-weight: 900;
    position: sticky;
    top: 0;
    z-index: 5;
}

.timetable-header.today {
    background: #DCEBE3;
    color: #456B58;
}

.timetable-header .date {
    font-size: 10px;
    font-weight: 700;
    margin-top: 2px;
}

.time-cell {
    background: #F8F6F1;
    height: 35px;
    text-align: center;
    color: #84959C;
    font-size: 10px;
    padding-top: 3px;
    font-weight: 700;
}

.timetable-cell {
    background: #FFFFFF;
    height: 35px;
    transition: background .2s ease;
}

.timetable-cell:hover {
    background: #F2F8FA;
}

.timetable-event {
    z-index: 3;
    margin: 3px;
    border-radius: 9px;
    padding: 5px 6px;
    overflow: hidden;
    min-width: 0;
    color: #385B70;
    font-size: 10px;
    line-height: 1.35;
    border-left: 4px solid #7FAFC4;
    background: #DCEBF2;
    box-shadow: 0 2px 5px rgba(82,124,145,.08);
    animation: fadeUp .4s ease both;
}

.timetable-event.fixed {
    background: #F8E8E9;
    border-left-color: #D98F9E;
    color: #795B66;
}

.timetable-event.study {
    background: #E5F0E8;
    border-left-color: #91B9A0;
    color: #456B58;
}

.timetable-event.other {
    background: #E9E5F5;
    border-left-color: #A99ACB;
    color: #65577F;
}

.timetable-event .event-time {
    font-weight: 900;
    font-size: 10px;
    margin-bottom: 3px;
}

.timetable-event .event-title {
    font-weight: 900;
    overflow-wrap: anywhere;
}

.timetable-event .event-location {
    font-size: 9px;
    opacity: .85;
    margin-top: 3px;
}

.timetable-legend {
    display: flex;
    flex-wrap: wrap;
    gap: 12px;
    margin: 16px 0;
}

.legend-item {
    display: flex;
    align-items: center;
    gap: 6px;
    color: #607987;
    font-size: 12px;
    font-weight: 700;
}

.legend-dot {
    width: 12px;
    height: 12px;
    border-radius: 4px;
}

@media (max-width: 850px) {
    .timetable-grid-scroll {
        overflow-x: auto;
    }
}

</style>
""", unsafe_allow_html=True)


# =====================================================
# 3. LOGO THUONG HIEU
# =====================================================

LOGO = """
<div class="brand-wrapper">

    <div class="brand-illustration">
        <span class="brand-calendar">🗓️</span>
        <span class="brand-clock">⏰</span>
    </div>

    <div class="brand-title">
        THE STUDENT PLAN
    </div>

    <div class="brand-caption">
        Personal Timetable Planner
    </div>

</div>
"""


# =====================================================
# 4. KET NOI DATABASE
# =====================================================

def get_dashboard_data():

    conn = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT COUNT(*) FROM MON_HOC")
        subjects = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM NHIEM_VU")
        tasks = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM LICH_CO_DINH")
        fixed = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM THOI_GIAN_RANH")
        free = cursor.fetchone()[0]

        return {
            "subjects": subjects,
            "tasks": tasks,
            "fixed": fixed,
            "free": free,
            "connected": True,
            "error": None
        }

    except Exception as error:
        return {
            "subjects": 0,
            "tasks": 0,
            "fixed": 0,
            "free": 0,
            "connected": False,
            "error": str(error)
        }

    finally:
        if conn is not None:
            conn.close()


# =====================================================
# LAY DU LIEU THOI GIAN BIEU TU SQL SERVER
# =====================================================


def get_week_schedule(start_date):
    conn = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        end_date = start_date + timedelta(days=7)

        cursor.execute("""
            SELECT
                tgb.MaLichHoc,
                tgb.NgayHoc,
                tgb.GioBatDau,
                tgb.GioKetThuc,
                COALESCE(
                    nv.TenNhiemVu,
                    mh.TenMon,
                    tgb.GhiChu,
                    tgb.LoaiHoatDong
                ) AS TenHoatDong,
                tgb.LoaiHoatDong,
                tgb.NguonTao,
                tgb.TrangThai
            FROM dbo.THOI_GIAN_BIEU tgb
            LEFT JOIN dbo.NHIEM_VU nv
                ON tgb.MaNhiemVu = nv.MaNhiemVu
            LEFT JOIN dbo.MON_HOC mh
                ON tgb.MaMon = mh.MaMon
            WHERE tgb.NgayHoc >= ?
              AND tgb.NgayHoc < ?
              AND tgb.TrangThai <> N'DA_HUY'
            ORDER BY tgb.NgayHoc, tgb.GioBatDau
        """, start_date, end_date)

        return cursor.fetchall(), None

    except Exception as error:
        return [], str(error)

    finally:
        if conn is not None:
            conn.close()

# =====================================================
# LAY LICH CO DINH LAP LAI HANG TUAN
# =====================================================

def get_fixed_schedule(weekday):
    conn = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        # SQL Server: 2 = Thu Hai ... 8 = Chu Nhat
        thu = weekday + 2

        cursor.execute("""
            SELECT
                MaLichCoDinh,
                TenHoatDong,
                GioBatDau,
                GioKetThuc,
                LoaiHoatDong,
                DiaDiem
            FROM dbo.LICH_CO_DINH
            WHERE Thu = ?
              AND TrangThai = 1
            ORDER BY GioBatDau
        """, thu)

        return cursor.fetchall(), None

    except Exception as error:
        return [], str(error)

    finally:
        if conn is not None:
            conn.close()

# =====================================================
# CAC HAM HO TRO THOI GIAN BIEU DANG LUOI
# =====================================================

def convert_to_minutes(value):
    """Chuyen gio SQL Server thanh so phut trong ngay."""

    if value is None:
        return None

    if hasattr(value, "hour"):
        return value.hour * 60 + value.minute

    if hasattr(value, "total_seconds"):
        return int(value.total_seconds() // 60)

    value = str(value).strip()

    try:
        parts = value.split(":")
        return int(parts[0]) * 60 + int(parts[1])
    except (ValueError, IndexError):
        return None


def format_minutes(minutes):
    """Chuyen so phut thanh HH:MM."""
    return f"{minutes // 60:02d}:{minutes % 60:02d}"


def get_event_style(event_type, source):
    """Xac dinh mau hien thi hoat dong."""

    event_type = str(event_type or "").upper()
    source = str(source or "").upper()

    if source == "LICH_CO_DINH":
        return "fixed"

    if event_type in ("TU_HOC", "ON_TAP"):
        return "study"

    if event_type in ("HOC", "HOC_TREN_TRUONG"):
        return "fixed"

    return "other"


def build_weekly_grid(monday, schedule_rows, start_hour=6, end_hour=23):

    day_names = [
        "Thứ Hai", "Thứ Ba", "Thứ Tư",
        "Thứ Năm", "Thứ Sáu", "Thứ Bảy",
        "Chủ Nhật"
    ]

    slot_minutes = 30
    start_minutes = start_hour * 60
    end_minutes = end_hour * 60
    total_slots = (end_minutes - start_minutes) // slot_minutes

    # Gom cac hoat dong theo ngay
    events_by_day = {i: [] for i in range(7)}

    for row in schedule_rows:
        event_date = row["date"]
        day_index = (event_date - monday).days

        if not 0 <= day_index < 7:
            continue

        start = convert_to_minutes(row["start"])
        end = convert_to_minutes(row["end"])

        if start is None or end is None or end <= start:
            continue

        # Gioi han trong pham vi hien thi
        visible_start = max(start, start_minutes)
        visible_end = min(end, end_minutes)

        if visible_end <= visible_start:
            continue

        first_slot = (visible_start - start_minutes) // slot_minutes
        last_slot = (
            visible_end - start_minutes + slot_minutes - 1
        ) // slot_minutes

        first_slot = max(0, min(first_slot, total_slots - 1))
        last_slot = max(first_slot + 1, min(last_slot, total_slots))

        events_by_day[day_index].append({
            "name": str(row["name"] or "Hoạt động"),
            "start": start,
            "end": end,
            "first_slot": first_slot,
            "last_slot": last_slot,
            "style": get_event_style(
                row.get("type"),
                row.get("source")
            ),
            "location": str(row.get("location") or "")
        })

    # Bat dau tao HTML grid
    grid_parts = [
        '<div class="timetable-grid-scroll">',
        '<div class="timetable-grid">',
        '<div class="timetable-header">GIỜ</div>'
    ]

    today = date.today()

    # Tieu de 7 ngay
    for i in range(7):
        current_date = monday + timedelta(days=i)
        today_class = "today" if current_date == today else ""

        grid_parts.append(f"""
        <div class="timetable-header {today_class}">
            {day_names[i]}
            <span class="date">{current_date.strftime('%d/%m')}</span>
        </div>
        """)

    
    # Cac o thoi gian 30 phut
    for slot in range(total_slots):

        current_minute = start_minutes + slot * slot_minutes

        label = (
            format_minutes(current_minute)
            if slot % 2 == 0 else ""
        )

        grid_row = slot + 2

        # Cot gio: cot 1
        grid_parts.append(f"""
        <div class="time-cell"
             style="grid-column:1; grid-row:{grid_row};">
            {label}
        </div>
        """)

        # Bay cot ngay: cot 2 den cot 8
        for day_index in range(7):

            grid_column = day_index + 2

            grid_parts.append(f"""
            <div class="timetable-cell"
                 style="grid-column:{grid_column};
                        grid-row:{grid_row};">
            </div>
            """)

    # Cac khoi hoat dong dat len tren luoi
    for day_index in range(7):

        for event in events_by_day[day_index]:

            row_start = event["first_slot"] + 2
            row_span = event["last_slot"] - event["first_slot"]

            event_title = html.escape(event["name"])
            event_location = html.escape(event["location"])

            start_text = format_minutes(event["start"])
            end_text = format_minutes(event["end"])

            css_class = event["style"]

            grid_parts.append(f"""
            <div class="timetable-event {css_class}"
                 style="
                    grid-column: {day_index + 2};
                    grid-row: {row_start} / span {row_span};
                 ">

                <div class="event-time">
                    {start_text} - {end_text}
                </div>

                <div class="event-title">
                    {event_title}
                </div>

                {f'<div class="event-location">{event_location}</div>' if event_location else ''}

            </div>
            """)

    grid_parts.append("</div></div>")

    return "\n".join(grid_parts), events_by_day

# =====================================================
# KIEM TRA TRUNG LICH
# =====================================================

def check_schedule_conflict(
    selected_date,
    start_time,
    end_time
):
    conn = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        # 1. Kiem tra lich da luu trong THOI_GIAN_BIEU
        cursor.execute("""
            SELECT COUNT(*)
            FROM dbo.THOI_GIAN_BIEU
            WHERE NgayHoc = ?
              AND TrangThai <> N'DA_HUY'
              AND GioBatDau < ?
              AND GioKetThuc > ?
        """, selected_date, end_time, start_time)

        scheduled_count = cursor.fetchone()[0]

        if scheduled_count > 0:
            return True, "Thời gian này bị trùng với một lịch đã có."

        # 2. Kiem tra lich co dinh lap lai hang tuan
        # Python weekday: 0 = Thu Hai ... 6 = Chu Nhat
        thu = selected_date.weekday() + 2

        cursor.execute("""
            SELECT COUNT(*)
            FROM dbo.LICH_CO_DINH
            WHERE Thu = ?
              AND TrangThai = 1
              AND GioBatDau < ?
              AND GioKetThuc > ?
        """, thu, end_time, start_time)

        fixed_count = cursor.fetchone()[0]

        if fixed_count > 0:
            return True, "Thời gian này bị trùng với lịch cố định."

        return False, None

    except Exception as error:
        return True, "Không thể kiểm tra lịch: " + str(error)

    finally:
        if conn is not None:
            conn.close()


# =====================================================
# THEM LICH CA NHAN VAO SQL SERVER
# =====================================================

def insert_personal_schedule(
    activity_name,
    selected_date,
    start_time,
    end_time,
    activity_type
):
    conn = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO dbo.THOI_GIAN_BIEU
            (
                MaNhiemVu,
                MaMon,
                NgayHoc,
                GioBatDau,
                GioKetThuc,
                LoaiHoatDong,
                NguonTao,
                TrangThai,
                GhiChu
            )
            VALUES (
                NULL,
                NULL,
                ?,
                ?,
                ?,
                ?,
                N'THU_CONG',
                N'DA_XEP',
                ?
            )
        """,
        selected_date,
        start_time,
        end_time,
        activity_type,
        activity_name)

        conn.commit()
        return True, None

    except Exception as error:
        if conn is not None:
            conn.rollback()

        return False, str(error)

    finally:
        if conn is not None:
            conn.close()

# =====================================================
# LAY DANH SACH LICH CA NHAN
# =====================================================

def get_personal_schedules(start_date, end_date):
    conn = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                MaLichHoc,
                NgayHoc,
                GioBatDau,
                GioKetThuc,
                GhiChu,
                LoaiHoatDong
            FROM dbo.THOI_GIAN_BIEU
            WHERE NgayHoc >= ?
              AND NgayHoc <= ?
              AND NguonTao = N'THU_CONG'
              AND TrangThai <> N'DA_HUY'
            ORDER BY NgayHoc, GioBatDau
        """, start_date, end_date)

        return cursor.fetchall(), None

    except Exception as error:
        return [], str(error)

    finally:
        if conn is not None:
            conn.close()


# =====================================================
# KIEM TRA TRUNG LICH KHI CHINH SUA
# =====================================================

def check_conflict_when_edit(
    selected_date,
    start_time,
    end_time,
    current_id
):
    conn = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        # Kiem tra cac lich da xep, bo qua chinh lich dang sua
        cursor.execute("""
            SELECT COUNT(*)
            FROM dbo.THOI_GIAN_BIEU
            WHERE NgayHoc = ?
              AND MaLichHoc <> ?
              AND TrangThai <> N'DA_HUY'
              AND GioBatDau < ?
              AND GioKetThuc > ?
        """, selected_date, current_id, end_time, start_time)

        if cursor.fetchone()[0] > 0:
            return True, "Thời gian bị trùng với một lịch đã có."

        # Kiem tra lich co dinh lap lai hang tuan
        thu = selected_date.weekday() + 2

        cursor.execute("""
            SELECT COUNT(*)
            FROM dbo.LICH_CO_DINH
            WHERE Thu = ?
              AND TrangThai = 1
              AND GioBatDau < ?
              AND GioKetThuc > ?
        """, thu, end_time, start_time)

        if cursor.fetchone()[0] > 0:
            return True, "Thời gian bị trùng với lịch cố định."

        return False, None

    except Exception as error:
        return True, "Không thể kiểm tra lịch: " + str(error)

    finally:
        if conn is not None:
            conn.close()


# =====================================================
# CAP NHAT LICH CA NHAN
# =====================================================

def update_personal_schedule(
    schedule_id,
    activity_name,
    selected_date,
    start_time,
    end_time,
    activity_type
):
    conn = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            UPDATE dbo.THOI_GIAN_BIEU
            SET
                NgayHoc = ?,
                GioBatDau = ?,
                GioKetThuc = ?,
                LoaiHoatDong = ?,
                GhiChu = ?
            WHERE MaLichHoc = ?
              AND NguonTao = N'THU_CONG'
              AND TrangThai <> N'DA_HUY'
        """,
        selected_date,
        start_time,
        end_time,
        activity_type,
        activity_name,
        schedule_id)

        if cursor.rowcount == 0:
            conn.rollback()
            return False, "Không tìm thấy lịch cá nhân cần cập nhật."

        conn.commit()
        return True, None

    except Exception as error:
        if conn is not None:
            conn.rollback()

        return False, str(error)

    finally:
        if conn is not None:
            conn.close()


# =====================================================
# XOA MEM LICH CA NHAN
# =====================================================

def cancel_personal_schedule(schedule_id):
    conn = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            UPDATE dbo.THOI_GIAN_BIEU
            SET TrangThai = N'DA_HUY'
            WHERE MaLichHoc = ?
              AND NguonTao = N'THU_CONG'
              AND TrangThai <> N'DA_HUY'
        """, schedule_id)

        if cursor.rowcount == 0:
            conn.rollback()
            return False, "Không tìm thấy lịch cá nhân cần xóa."

        conn.commit()
        return True, None

    except Exception as error:
        if conn is not None:
            conn.rollback()

        return False, str(error)

    finally:
        if conn is not None:
            conn.close()

# =====================================================
# QUAN LY THOI GIAN RANH
# =====================================================

def get_free_times():
    conn = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                MaThoiGianRanh,
                Thu,
                GioBatDau,
                GioKetThuc,
                GhiChu
            FROM dbo.THOI_GIAN_RANH
            WHERE TrangThai = 1
            ORDER BY Thu, GioBatDau
        """)

        return cursor.fetchall(), None

    except Exception as error:
        return [], str(error)

    finally:
        if conn is not None:
            conn.close()


# -----------------------------------------------------
# KIEM TRA TRUNG KHOANG THOI GIAN RANH
# -----------------------------------------------------

def check_free_time_conflict(
    weekday,
    start_time,
    end_time,
    current_id=None
):
    conn = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        query = """
            SELECT COUNT(*)
            FROM dbo.THOI_GIAN_RANH
            WHERE Thu = ?
              AND TrangThai = 1
              AND GioBatDau < ?
              AND GioKetThuc > ?
        """

        params = [weekday, end_time, start_time]

        if current_id is not None:
            query += " AND MaThoiGianRanh <> ?"
            params.append(current_id)

        cursor.execute(query, *params)

        if cursor.fetchone()[0] > 0:
            return True, "Khoảng thời gian này bị trùng với thời gian rảnh đã có."

        return False, None

    except Exception as error:
        return True, "Không thể kiểm tra thời gian: " + str(error)

    finally:
        if conn is not None:
            conn.close()


# -----------------------------------------------------
# THEM THOI GIAN RANH
# -----------------------------------------------------

def insert_free_time(
    weekday,
    start_time,
    end_time,
    note
):
    conn = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO dbo.THOI_GIAN_RANH
            (
                Thu,
                GioBatDau,
                GioKetThuc,
                GhiChu,
                TrangThai
            )
            VALUES (?, ?, ?, ?, 1)
        """, weekday, start_time, end_time, note)

        conn.commit()
        return True, None

    except Exception as error:
        if conn is not None:
            conn.rollback()

        return False, str(error)

    finally:
        if conn is not None:
            conn.close()


# -----------------------------------------------------
# CAP NHAT THOI GIAN RANH
# -----------------------------------------------------

def update_free_time(
    record_id,
    weekday,
    start_time,
    end_time,
    note
):
    conn = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            UPDATE dbo.THOI_GIAN_RANH
            SET
                Thu = ?,
                GioBatDau = ?,
                GioKetThuc = ?,
                GhiChu = ?
            WHERE MaThoiGianRanh = ?
              AND TrangThai = 1
        """,
        weekday,
        start_time,
        end_time,
        note,
        record_id)

        if cursor.rowcount == 0:
            conn.rollback()
            return False, "Không tìm thấy khoảng thời gian cần sửa."

        conn.commit()
        return True, None

    except Exception as error:
        if conn is not None:
            conn.rollback()

        return False, str(error)

    finally:
        if conn is not None:
            conn.close()


# -----------------------------------------------------
# XOA MEM THOI GIAN RANH
# -----------------------------------------------------

def delete_free_time(record_id):
    conn = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            UPDATE dbo.THOI_GIAN_RANH
            SET TrangThai = 0
            WHERE MaThoiGianRanh = ?
              AND TrangThai = 1
        """, record_id)

        if cursor.rowcount == 0:
            conn.rollback()
            return False, "Không tìm thấy khoảng thời gian cần xóa."

        conn.commit()
        return True, None

    except Exception as error:
        if conn is not None:
            conn.rollback()

        return False, str(error)

    finally:
        if conn is not None:
            conn.close()

# =====================================================
# QUAN LY MON HOC
# =====================================================

def get_subjects(keyword=""):
    conn = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                MaMon,
                TenMon,
                MaMonHoc,
                SoGioTuHocTuan,
                MucDoUuTien,
                MauSac,
                MoTa,
                TrangThai,
                NgayTao
            FROM dbo.MON_HOC
            WHERE TrangThai = 1
              AND (
                    TenMon LIKE ?
                    OR MaMonHoc LIKE ?
                  )
            ORDER BY MaMon
        """, f"%{keyword}%", f"%{keyword}%")

        return cursor.fetchall(), None

    except Exception as error:
        return [], str(error)

    finally:
        if conn is not None:
            conn.close()


def insert_subject(
    ten_mon,
    ma_mon_hoc,
    so_gio,
    muc_do,
    mau_sac,
    mo_ta
):
    conn = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO dbo.MON_HOC
            (
                TenMon,
                MaMonHoc,
                SoGioTuHocTuan,
                MucDoUuTien,
                MauSac,
                MoTa,
                TrangThai,
                NgayTao
            )
            VALUES (?, ?, ?, ?, ?, ?, 1, SYSDATETIME())
        """,
        ten_mon,
        ma_mon_hoc,
        so_gio,
        muc_do,
        mau_sac,
        mo_ta
        )

        conn.commit()
        return True, None

    except Exception as error:
        if conn is not None:
            conn.rollback()

        return False, str(error)

    finally:
        if conn is not None:
            conn.close()


def update_subject(
    ma_mon,
    ten_mon,
    ma_mon_hoc,
    so_gio,
    muc_do,
    mau_sac,
    mo_ta
):
    conn = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            UPDATE dbo.MON_HOC
            SET
                TenMon = ?,
                MaMonHoc = ?,
                SoGioTuHocTuan = ?,
                MucDoUuTien = ?,
                MauSac = ?,
                MoTa = ?
            WHERE MaMon = ?
              AND TrangThai = 1
        """,
        ten_mon,
        ma_mon_hoc,
        so_gio,
        muc_do,
        mau_sac,
        mo_ta,
        ma_mon
        )

        if cursor.rowcount == 0:
            conn.rollback()
            return False, "Không tìm thấy môn học cần cập nhật."

        conn.commit()
        return True, None

    except Exception as error:
        if conn is not None:
            conn.rollback()

        return False, str(error)

    finally:
        if conn is not None:
            conn.close()


def delete_subject(ma_mon):
    conn = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            UPDATE dbo.MON_HOC
            SET TrangThai = 0
            WHERE MaMon = ?
              AND TrangThai = 1
        """, ma_mon)

        if cursor.rowcount == 0:
            conn.rollback()
            return False, "Không tìm thấy môn học cần xóa."

        conn.commit()
        return True, None

    except Exception as error:
        if conn is not None:
            conn.rollback()

        return False, str(error)

    finally:
        if conn is not None:
            conn.close()



def get_active_subject_options():
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT MaMon, TenMon
            FROM dbo.MON_HOC
            WHERE TrangThai=1
            ORDER BY TenMon
        """)
        return cursor.fetchall(), None
    except Exception as error:
        return [], str(error)
    finally:
        if conn is not None:
            conn.close()


# =====================================================
# QUAN LY NHIEM VU - CAC HAM SQL
# =====================================================

def get_tasks(keyword=""):
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT nv.MaNhiemVu, nv.MaMon, mh.TenMon, nv.TenNhiemVu,
                   nv.LoaiNhiemVu, nv.ThoiLuongPhut, nv.Deadline,
                   nv.MucDoUuTien, nv.TrangThai, nv.GhiChu, nv.NgayTao
            FROM dbo.NHIEM_VU nv
            LEFT JOIN dbo.MON_HOC mh ON nv.MaMon = mh.MaMon
            WHERE nv.TrangThai <> N'DA_HUY'
              AND (nv.TenNhiemVu LIKE ? OR ISNULL(mh.TenMon, N'') LIKE ?)
            ORDER BY CASE WHEN nv.Deadline IS NULL THEN 1 ELSE 0 END, nv.Deadline
        """, f"%{keyword}%", f"%{keyword}%")
        return cursor.fetchall(), None
    except Exception as error:
        return [], str(error)
    finally:
        if conn is not None:
            conn.close()


def insert_task(ma_mon, ten, loai, duration, deadline, priority, status, note):
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO dbo.NHIEM_VU
            (MaMon, TenNhiemVu, LoaiNhiemVu, ThoiLuongPhut, Deadline,
             MucDoUuTien, TrangThai, GhiChu, NgayTao)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, SYSDATETIME())
        """, ma_mon, ten, loai, duration, deadline, priority, status, note)
        conn.commit()
        return True, None
    except Exception as error:
        if conn is not None:
            conn.rollback()
        return False, str(error)
    finally:
        if conn is not None:
            conn.close()


def update_task(task_id, ma_mon, ten, loai, duration, deadline, priority, status, note):
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE dbo.NHIEM_VU
            SET MaMon=?, TenNhiemVu=?, LoaiNhiemVu=?, ThoiLuongPhut=?,
                Deadline=?, MucDoUuTien=?, TrangThai=?, GhiChu=?
            WHERE MaNhiemVu=? AND TrangThai <> N'DA_HUY'
        """, ma_mon, ten, loai, duration, deadline, priority, status, note, task_id)
        if cursor.rowcount == 0:
            conn.rollback()
            return False, "Không tìm thấy nhiệm vụ."
        conn.commit()
        return True, None
    except Exception as error:
        if conn is not None:
            conn.rollback()
        return False, str(error)
    finally:
        if conn is not None:
            conn.close()


def delete_task(task_id):
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE dbo.NHIEM_VU SET TrangThai=N'DA_HUY'
            WHERE MaNhiemVu=? AND TrangThai <> N'DA_HUY'
        """, task_id)
        if cursor.rowcount == 0:
            conn.rollback()
            return False, "Không tìm thấy nhiệm vụ."
        conn.commit()
        return True, None
    except Exception as error:
        if conn is not None:
            conn.rollback()
        return False, str(error)
    finally:
        if conn is not None:
            conn.close()


def update_task_status(task_id, status):
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE dbo.NHIEM_VU SET TrangThai=?
            WHERE MaNhiemVu=? AND TrangThai <> N'DA_HUY'
        """, status, task_id)
        conn.commit()
        return True, None
    except Exception as error:
        if conn is not None:
            conn.rollback()
        return False, str(error)
    finally:
        if conn is not None:
            conn.close()


# =====================================================
# QUAN LY LICH CO DINH - CAC HAM SQL
# =====================================================

def get_fixed_events():
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT MaLichCoDinh, TenHoatDong, Thu, GioBatDau,
                   GioKetThuc, LoaiHoatDong, DiaDiem
            FROM dbo.LICH_CO_DINH
            WHERE TrangThai=1
            ORDER BY Thu, GioBatDau
        """)
        return cursor.fetchall(), None
    except Exception as error:
        return [], str(error)
    finally:
        if conn is not None:
            conn.close()


def insert_fixed_event(name, weekday, start, end, kind, location):
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT COUNT(*) FROM dbo.LICH_CO_DINH
            WHERE Thu=? AND TrangThai=1 AND GioBatDau < ? AND GioKetThuc > ?
        """, weekday, end, start)
        if cursor.fetchone()[0]:
            return False, "Khoảng thời gian bị trùng với lịch cố định khác."
        cursor.execute("""
            INSERT INTO dbo.LICH_CO_DINH
            (TenHoatDong, Thu, GioBatDau, GioKetThuc, LoaiHoatDong, DiaDiem, TrangThai)
            VALUES (?, ?, ?, ?, ?, ?, 1)
        """, name, weekday, start, end, kind, location)
        conn.commit()
        return True, None
    except Exception as error:
        if conn is not None:
            conn.rollback()
        return False, str(error)
    finally:
        if conn is not None:
            conn.close()


def update_fixed_event(event_id, name, weekday, start, end, kind, location):
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT COUNT(*) FROM dbo.LICH_CO_DINH
            WHERE Thu=? AND TrangThai=1 AND MaLichCoDinh<>?
              AND GioBatDau < ? AND GioKetThuc > ?
        """, weekday, event_id, end, start)
        if cursor.fetchone()[0]:
            return False, "Khoảng thời gian bị trùng với lịch cố định khác."
        cursor.execute("""
            UPDATE dbo.LICH_CO_DINH
            SET TenHoatDong=?, Thu=?, GioBatDau=?, GioKetThuc=?,
                LoaiHoatDong=?, DiaDiem=?
            WHERE MaLichCoDinh=? AND TrangThai=1
        """, name, weekday, start, end, kind, location, event_id)
        conn.commit()
        return True, None
    except Exception as error:
        if conn is not None:
            conn.rollback()
        return False, str(error)
    finally:
        if conn is not None:
            conn.close()


def delete_fixed_event(event_id):
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE dbo.LICH_CO_DINH SET TrangThai=0
            WHERE MaLichCoDinh=? AND TrangThai=1
        """, event_id)
        conn.commit()
        return True, None
    except Exception as error:
        if conn is not None:
            conn.rollback()
        return False, str(error)
    finally:
        if conn is not None:
            conn.close()



# =====================================================
# 5. CAC HAM GIAO DIEN DUNG CHUNG
# =====================================================

def show_page_title(title, subtitle):
    st.markdown(
        f'<div class="page-title">{title}</div>',
        unsafe_allow_html=True
    )
    st.markdown(
        f'<div class="page-subtitle">{subtitle}</div>',
        unsafe_allow_html=True
    )


def show_section_title(title):
    st.markdown(
        f'<div class="section-heading">{title}</div>',
        unsafe_allow_html=True
    )


def show_stat_card(icon, label, value):
    st.html(f"""
    <div class="stat-card">
        <div class="stat-label">
            <span class="stat-icon">{icon}</span>{label}
        </div>
        <div class="stat-value">{value}</div>
    </div>
    """)


def show_feature_card(icon, title, description):
    st.html(f"""
    <div class="feature-card">
        <h3>
            <span class="feature-icon">{icon}</span>
            {title}
        </h3>
        <p>{description}</p>
    </div>
    """)


def show_footer():
    st.html("""
    <div class="footer">
        THE STUDENT PLAN © 2026<br>
        Personal Timetable Planner<br>
        Study smarter, live better ♡
    </div>
    """)


# =====================================================
# 6. SIDEBAR - THANH DIEU HUONG
# =====================================================

with st.sidebar:

    st.html(LOGO)

    st.markdown("""
    <div class="sidebar-heading">
        MENU CHÍNH
    </div>
    """, unsafe_allow_html=True)

    menu = {
        "🏠  Tổng quan": "dashboard",
        "📅  Thời gian biểu": "timetable",
        "📚  Quản lý môn học": "subjects",
        "📝  Quản lý nhiệm vụ": "tasks",
        "🗓️  Lịch cố định": "fixed",
        "🌿  Thời gian rảnh": "free",
        "🧠  Tối ưu lịch KHA - SMA": "optimizer"
    }

    selected_page = st.radio(
        "Chọn chức năng",
        list(menu.keys()),
        label_visibility="collapsed"
    )

    page = menu[selected_page]

    st.html("""
    <div class="sidebar-footer">
        THE STUDENT PLAN © 2026
        <br>
        Made for your better study journey
        <br>
        <span style="color:#E58FA0;font-size:17px;">♡</span>
    </div>

    <div class="sidebar-decoration">
        🌷 ✦ 📖
    </div>
    """)


# =====================================================
# 7. TRANG TONG QUAN
# =====================================================

if page == "dashboard":

    show_page_title(
        "Xin chào! 🌸",
        "Chào mừng bạn đến với không gian lập kế hoạch học tập cá nhân."
    )

    # Banner dong
    st.html("""
    <div class="welcome-banner">

        <div class="banner-content">

            <h2 class="banner-title">
                <span style="color:#E5A94D;">✦</span>
                THE STUDENT PLAN
                <span style="color:#E5A94D;">✦</span>
            </h2>

            <p class="banner-description">
                Hệ thống lập và tối ưu thời gian biểu cá nhân cho sinh viên
                bằng thuật toán Krill Herd Algorithm (KHA)
                và Slime Mould Algorithm (SMA).
            </p>

            <p class="banner-slogan">
                Học tập khoa học – Quản lý thời gian – Cân bằng cuộc sống.
            </p>

        </div>

        <div class="banner-art">
            <span class="sparkle-one">✦</span>
            <span class="sparkle-two">✧</span>
            <span class="calendar-art">🗓️</span>
            <span class="clock-art">⏰</span>
            <span class="book-art">📚</span>
        </div>

    </div>
    """)

    # Thong ke
    show_section_title("📊 Tổng quan dữ liệu")

    data = get_dashboard_data()

    if data["connected"]:

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            show_stat_card(
                "📚", "Tổng số môn học", data["subjects"]
            )

        with col2:
            show_stat_card(
                "📝", "Tổng số nhiệm vụ", data["tasks"]
            )

        with col3:
            show_stat_card(
                "🗓️", "Lịch cố định", data["fixed"]
            )

        with col4:
            show_stat_card(
                "⏳", "Khoảng thời gian rảnh", data["free"]
            )

    else:
        st.error(
            "Không thể kết nối SQL Server. Chi tiết: "
            + str(data["error"])
        )

    # Cac chuc nang
    show_section_title("🌷 Các chức năng chính")

    col1, col2 = st.columns(2)

    with col1:
        show_feature_card(
            "📅",
            "Thời gian biểu cá nhân",
            "Theo dõi và quản lý lịch học trong 7 ngày, "
            "từ thứ Hai đến Chủ nhật. "
            "Sắp xếp thời gian học tập và nghỉ ngơi khoa học."
        )

        show_feature_card(
            "📝",
            "Quản lý nhiệm vụ",
            "Theo dõi bài tập, ôn thi, dự án và thời hạn "
            "hoàn thành nhiệm vụ."
        )

    with col2:
        show_feature_card(
            "📚",
            "Quản lý môn học",
            "Lưu thông tin môn học, mức độ ưu tiên "
            "và số giờ tự học mỗi tuần."
        )

        show_feature_card(
            "🧠",
            "Tối ưu thời gian biểu",
            "Ứng dụng KHA và SMA để tìm kiếm thời gian biểu "
            "phù hợp với thời gian rảnh và mức độ ưu tiên."
        )

    show_footer()


# =====================================================
# 8. CAC TRANG CHUC NANG
# =====================================================



elif page == "timetable":

    show_page_title(
        "📅 Thời gian biểu cá nhân",
        "Không gian quản lý lịch học tập và sinh hoạt trong tuần."
    )

    # -------------------------------------------------
    # CHON TUAN
    # -------------------------------------------------

    st.markdown("""
    <div class="timetable-toolbar">
        <div style="font-size:18px;font-weight:900;color:#385B70;">
            🗓️ Lịch trình học tập của bạn
        </div>
        <div style="font-size:12px;color:#82939B;margin-top:5px;">
            Theo dõi 7 ngày – Chia nhỏ 30 phút – Quản lý khoa học
        </div>
    </div>
    """, unsafe_allow_html=True)

    selected_date = st.date_input(
        "Chọn một ngày trong tuần",
        value=date.today(),
        format="DD/MM/YYYY",
        key="timetable_selected_date"
    )

    monday = selected_date - timedelta(
        days=selected_date.weekday()
    )

    sunday = monday + timedelta(days=6)

    # -------------------------------------------------
    # FORM THEM LICH CA NHAN
    # -------------------------------------------------

    with st.expander("➕ Thêm hoạt động vào thời gian biểu", expanded=False):

        st.markdown("### 🌷 Tạo lịch cá nhân")

        with st.form("form_add_personal_schedule"):

            activity_name = st.text_input(
                "Tên hoạt động",
                placeholder="Ví dụ: Tự học Java, làm bài tập CSDL..."
            )

            activity_types = {
                "📘 Học tập": "HOC",
                "📖 Tự học": "TU_HOC",
                "📝 Ôn tập": "ON_TAP",
                "☕ Nghỉ ngơi": "NGHI",
                "💼 Làm thêm": "LAM_THEM",
                "🌷 Cá nhân": "CA_NHAN",
                "✨ Khác": "KHAC"
            }

            selected_type_label = st.selectbox(
                "Loại hoạt động",
                list(activity_types.keys())
            )

            activity_date = st.date_input(
                "Ngày thực hiện",
                value=selected_date,
                min_value=monday,
                max_value=sunday,
                format="DD/MM/YYYY"
            )

            col_start, col_end = st.columns(2)

            with col_start:
                start_time = st.time_input(
                    "Giờ bắt đầu",
                    value=time(8, 0),
                    step=1800
                )

            with col_end:
                end_time = st.time_input(
                    "Giờ kết thúc",
                    value=time(9, 0),
                    step=1800
                )

            submitted = st.form_submit_button(
                "💾 Lưu hoạt động",
                use_container_width=True
            )

            if submitted:

                if not activity_name.strip():
                    st.error("Vui lòng nhập tên hoạt động.")

                elif start_time >= end_time:
                    st.error(
                        "Giờ kết thúc phải sau giờ bắt đầu."
                    )

                elif (
                    start_time.minute not in (0, 30)
                    or end_time.minute not in (0, 30)
                ):
                    st.error(
                        "Vui lòng chọn thời gian theo khoảng 30 phút."
                    )

                else:

                    # Kiem tra trung lich
                    conflict, conflict_message = check_schedule_conflict(
                        activity_date,
                        start_time,
                        end_time
                    )

                    if conflict:
                        st.error(conflict_message)

                    else:

                        success, error = insert_personal_schedule(
                            activity_name.strip(),
                            activity_date,
                            start_time,
                            end_time,
                            activity_types[selected_type_label]
                        )

                        if success:
                            st.success(
                                "Đã thêm hoạt động vào thời gian biểu!"
                            )
                            st.rerun()

                        else:
                            st.error(
                                "Không thể lưu lịch: " + error
                            )

    col1, col2 = st.columns([3, 1])

    with col1:
        st.markdown(
            f"**Tuần:** {monday.strftime('%d/%m/%Y')} "
            f"– {sunday.strftime('%d/%m/%Y')}"
        )

    with col2:
        if st.button("🔄 Tải lại lịch", use_container_width=True):
            st.rerun()

    st.divider()

    # -------------------------------------------------
    # CHINH SUA VA XOA LICH CA NHAN
    # -------------------------------------------------

    with st.expander("✏️ Chỉnh sửa / Xóa lịch cá nhân", expanded=False):

        personal_rows, personal_error = get_personal_schedules(
            monday,
            sunday
        )

        if personal_error:
            st.error("Không tải được danh sách lịch: " + personal_error)

        elif not personal_rows:
            st.info(
                "Tuần này chưa có lịch cá nhân nào được tạo."
            )

        else:
            # Ma loai hoat dong va ten hien thi
            activity_types = {
                "📘 Học tập": "HOC",
                "📖 Tự học": "TU_HOC",
                "📝 Ôn tập": "ON_TAP",
                "☕ Nghỉ ngơi": "NGHI",
                "💼 Làm thêm": "LAM_THEM",
                "🌷 Cá nhân": "CA_NHAN",
                "✨ Khác": "KHAC"
            }

            type_labels = {
                value: label
                for label, value in activity_types.items()
            }

            # Tao danh sach ID de chon
            rows_by_id = {
                row.MaLichHoc: row
                for row in personal_rows
            }

            schedule_ids = list(rows_by_id.keys())

            selected_id = st.selectbox(
                "Chọn lịch muốn chỉnh sửa",
                options=schedule_ids,
                format_func=lambda item: (
                    f"{rows_by_id[item].GhiChu or 'Hoạt động'}"
                    f" | {rows_by_id[item].NgayHoc.strftime('%d/%m/%Y')}"
                    f" | {rows_by_id[item].GioBatDau.strftime('%H:%M')}"
                    f" - {rows_by_id[item].GioKetThuc.strftime('%H:%M')}"
                ),
                key="edit_schedule_id"
            )

            selected_row = rows_by_id[selected_id]

            st.markdown("#### ✏️ Cập nhật thông tin")

            with st.form("form_update_personal_schedule"):

                edit_name = st.text_input(
                    "Tên hoạt động",
                    value=selected_row.GhiChu or ""
                )

                current_type = selected_row.LoaiHoatDong

                type_options = list(activity_types.keys())

                current_type_label = type_labels.get(
                    current_type,
                    "✨ Khác"
                )

                edit_type_label = st.selectbox(
                    "Loại hoạt động",
                    options=type_options,
                    index=type_options.index(current_type_label)
                )

                edit_date = st.date_input(
                    "Ngày thực hiện",
                    value=selected_row.NgayHoc,
                    min_value=monday,
                    max_value=sunday,
                    format="DD/MM/YYYY"
                )

                edit_col1, edit_col2 = st.columns(2)

                with edit_col1:
                    edit_start = st.time_input(
                        "Giờ bắt đầu",
                        value=selected_row.GioBatDau,
                        step=1800
                    )

                with edit_col2:
                    edit_end = st.time_input(
                        "Giờ kết thúc",
                        value=selected_row.GioKetThuc,
                        step=1800
                    )

                update_submitted = st.form_submit_button(
                    "💾 Lưu thay đổi",
                    use_container_width=True
                )

                if update_submitted:

                    if not edit_name.strip():
                        st.error("Vui lòng nhập tên hoạt động.")

                    elif edit_start >= edit_end:
                        st.error(
                            "Giờ kết thúc phải sau giờ bắt đầu."
                        )

                    elif (
                        edit_start.minute not in (0, 30)
                        or edit_end.minute not in (0, 30)
                    ):
                        st.error(
                            "Thời gian phải theo khoảng 30 phút."
                        )

                    else:
                        conflict, conflict_message = (
                            check_conflict_when_edit(
                                edit_date,
                                edit_start,
                                edit_end,
                                selected_id
                            )
                        )

                        if conflict:
                            st.error(conflict_message)

                        else:
                            success, error = update_personal_schedule(
                                selected_id,
                                edit_name.strip(),
                                edit_date,
                                edit_start,
                                edit_end,
                                activity_types[edit_type_label]
                            )

                            if success:
                                st.success("Đã cập nhật lịch thành công!")
                                st.rerun()
                            else:
                                st.error(
                                    "Không thể cập nhật: " + error
                                )

            # Xoa mem lich
            st.divider()
            st.markdown("#### 🗑️ Xóa lịch cá nhân")

            confirm_delete = st.checkbox(
                "Tôi xác nhận muốn xóa lịch đã chọn.",
                key="confirm_delete_personal_schedule"
            )

            if st.button(
                "🗑️ Xóa lịch đã chọn",
                disabled=not confirm_delete,
                use_container_width=True
            ):
                success, error = cancel_personal_schedule(
                    selected_id
                )

                if success:
                    st.success("Đã xóa lịch cá nhân.")
                    st.rerun()
                else:
                    st.error("Không thể xóa lịch: " + error)

    # -------------------------------------------------
    # LAY DU LIEU LICH DA XEP
    # -------------------------------------------------

    schedule_rows, schedule_error = get_week_schedule(monday)

    if schedule_error:
        st.error(
            "Không thể tải thời gian biểu từ SQL Server: "
            + schedule_error
        )

    else:

        all_events = []

        # Lich da xep trong THOI_GIAN_BIEU
        for row in schedule_rows:

            event_date = row.NgayHoc

            if hasattr(event_date, "date"):
                event_date = event_date.date()

            all_events.append({
                "date": event_date,
                "name": row.TenHoatDong,
                "start": row.GioBatDau,
                "end": row.GioKetThuc,
                "type": row.LoaiHoatDong,
                "source": row.NguonTao,
                "location": ""
            })

        # -------------------------------------------------
        # LAY LICH CO DINH 7 NGAY
        # -------------------------------------------------

        fixed_error = None

        for day_index in range(7):

            current_date = monday + timedelta(days=day_index)

            fixed_events, error = get_fixed_schedule(day_index)

            if error:
                fixed_error = error
                break

            for event in fixed_events:

                # Tranh hien thi trung neu view da co lich co dinh
                is_duplicate = any(
                    item["date"] == current_date
                    and str(item["name"]) == str(event.TenHoatDong)
                    and item["start"] == event.GioBatDau
                    and item["end"] == event.GioKetThuc
                    for item in all_events
                )

                if not is_duplicate:
                    all_events.append({
                        "date": current_date,
                        "name": event.TenHoatDong,
                        "start": event.GioBatDau,
                        "end": event.GioKetThuc,
                        "type": event.LoaiHoatDong,
                        "source": "LICH_CO_DINH",
                        "location": event.DiaDiem
                    })

        if fixed_error:
            st.error(
                "Không thể tải lịch cố định: " + fixed_error
            )

        else:

            # -------------------------------------------------
            # TAO LUOI THOI GIAN 30 PHUT
            # -------------------------------------------------

            grid_html, events_by_day = build_weekly_grid(
                monday,
                all_events,
                start_hour=6,
                end_hour=23
            )

            st.html(grid_html)

            # -------------------------------------------------
            # CHU THICH
            # -------------------------------------------------

            
            st.html("""
            <div class="timetable-legend">

                <div class="legend-item">
                    <span class="legend-dot"
                          style="background:#F8E8E9;"></span>
                    Lịch cố định
                </div>

                <div class="legend-item">
                    <span class="legend-dot"
                          style="background:#E5F0E8;"></span>
                    Tự học / Ôn tập
                </div>

                <div class="legend-item">
                    <span class="legend-dot"
                          style="background:#E9E5F5;"></span>
                    Hoạt động khác
                </div>

            </div>
            """)


            # -------------------------------------------------
            # TONG KET TUAN
            # -------------------------------------------------

            total_events = sum(
                len(events_by_day[i]) for i in range(7)
            )

            study_minutes = sum(
                max(0, event["end"] - event["start"])
                for i in range(7)
                for event in events_by_day[i]
                if event["style"] == "study"
            )

            st.divider()
            st.markdown("### 📊 Tổng quan tuần")

            c1, c2, c3 = st.columns(3)

            with c1:
                st.metric(
                    "Tổng hoạt động",
                    total_events
                )

            with c2:
                st.metric(
                    "Thời gian tự học",
                    f"{study_minutes // 60} giờ "
                    f"{study_minutes % 60} phút"
                )

            with c3:
                days_with_events = sum(
                    1 for i in range(7)
                    if events_by_day[i]
                )

                st.metric(
                    "Ngày có hoạt động",
                    f"{days_with_events}/7"
                )

    show_footer()



elif page == "subjects":

    show_page_title(
        "📚 Quản lý môn học",
        "Quản lý thông tin môn học, thời lượng tự học và mức độ ưu tiên."
    )

    # ==========================================
    # THANH TIM KIEM
    # ==========================================

    st.markdown("### 🔎 Tìm kiếm môn học")

    keyword = st.text_input(
        "Nhập tên môn học hoặc mã môn học",
        placeholder="Ví dụ: Java, CSDL, AI...",
        key="subject_search"
    )

    subjects, error = get_subjects(keyword)

    if error:
        st.error("Không thể tải danh sách môn học: " + error)

    else:

        # ==========================================
        # THONG KE
        # ==========================================

        st.markdown("### 📊 Tổng quan môn học")

        total_subjects = len(subjects)

        total_hours = sum(
            float(row.SoGioTuHocTuan or 0)
            for row in subjects
        )

        col1, col2 = st.columns(2)

        col1.metric(
            "📚 Số môn học đang hoạt động",
            total_subjects
        )

        col2.metric(
            "⏰ Tổng giờ tự học mỗi tuần",
            f"{total_hours:g} giờ"
        )

        st.divider()

        # ==========================================
        # THEM MON HOC
        # ==========================================

        with st.expander("➕ Thêm môn học mới", expanded=True):

            with st.form("form_add_subject"):

                ten_mon = st.text_input(
                    "Tên môn học *",
                    placeholder="Ví dụ: Lập trình Java"
                )

                ma_mon_hoc = st.text_input(
                    "Mã môn học",
                    placeholder="Ví dụ: JAVA01"
                )

                col1, col2 = st.columns(2)

                with col1:
                    so_gio = st.number_input(
                        "Số giờ tự học mỗi tuần *",
                        min_value=0.5,
                        max_value=40.0,
                        value=3.0,
                        step=0.5
                    )

                with col2:
                    muc_do = st.select_slider(
                        "Mức độ ưu tiên",
                        options=[1, 2, 3, 4, 5],
                        value=3
                    )

                mau_sac = st.color_picker(
                    "Màu sắc môn học",
                    value="#BFD8E8"
                )

                mo_ta = st.text_area(
                    "Mô tả",
                    placeholder="Nhập nội dung hoặc mục tiêu học tập..."
                )

                add_submitted = st.form_submit_button(
                    "💾 Lưu môn học",
                    use_container_width=True
                )

                if add_submitted:

                    if not ten_mon.strip():
                        st.error("Vui lòng nhập tên môn học.")

                    elif len(ten_mon.strip()) > 150:
                        st.error("Tên môn học không được vượt quá 150 ký tự.")

                    elif len(ma_mon_hoc.strip()) > 30:
                        st.error("Mã môn học không được vượt quá 30 ký tự.")

                    elif len(mo_ta) > 500:
                        st.error("Mô tả không được vượt quá 500 ký tự.")

                    else:
                        success, error = insert_subject(
                            ten_mon.strip(),
                            ma_mon_hoc.strip() or None,
                            so_gio,
                            muc_do,
                            mau_sac,
                            mo_ta.strip() or None
                        )

                        if success:
                            st.success("Đã thêm môn học thành công!")
                            st.rerun()

                        else:
                            st.error("Không thể thêm môn học: " + error)

        st.divider()

        # ==========================================
        # DANH SACH MON HOC
        # ==========================================

        st.markdown("### 📋 Danh sách môn học")

        if not subjects:
            st.info("Không tìm thấy môn học phù hợp.")

        else:

            for row in subjects:

                with st.container(border=True):

                    col1, col2, col3 = st.columns([3, 2, 1])

                    with col1:
                        st.markdown(
                            f"**📘 {row.TenMon}**"
                        )

                        st.caption(
                            f"Mã môn: {row.MaMonHoc or 'Chưa có'}"
                        )

                    with col2:
                        st.markdown(
                            f"⏰ {float(row.SoGioTuHocTuan):g} giờ/tuần"
                        )

                        st.caption(
                            f"⭐ Mức ưu tiên: {row.MucDoUuTien}/5"
                        )

                    with col3:
                        st.markdown(
                            f"<div style='background:{row.MauSac};"
                            "height:32px;border-radius:8px;"
                            "border:1px solid #ddd;'></div>",
                            unsafe_allow_html=True
                        )

                    if row.MoTa:
                        st.caption("📝 " + row.MoTa)

        st.divider()

        # ==========================================
        # CHINH SUA VA XOA MON HOC
        # ==========================================

        with st.expander("✏️ Chỉnh sửa / Xóa môn học"):

            if subjects:

                subject_dict = {
                    row.MaMon: row
                    for row in subjects
                }

                selected_subject_id = st.selectbox(
                    "Chọn môn học cần thao tác",
                    list(subject_dict.keys()),
                    format_func=lambda item: (
                        f"{subject_dict[item].TenMon} "
                        f"(Mã: {item})"
                    )
                )

                selected_subject = subject_dict[selected_subject_id]

                st.markdown("#### ✏️ Cập nhật thông tin")

                with st.form("form_update_subject"):

                    edit_name = st.text_input(
                        "Tên môn học",
                        value=selected_subject.TenMon
                    )

                    edit_code = st.text_input(
                        "Mã môn học",
                        value=selected_subject.MaMonHoc or ""
                    )

                    col1, col2 = st.columns(2)

                    with col1:
                        edit_hours = st.number_input(
                            "Số giờ tự học mỗi tuần",
                            min_value=0.5,
                            max_value=40.0,
                            value=float(selected_subject.SoGioTuHocTuan),
                            step=0.5
                        )

                    with col2:
                        edit_priority = st.select_slider(
                            "Mức độ ưu tiên",
                            options=[1, 2, 3, 4, 5],
                            value=int(selected_subject.MucDoUuTien)
                        )

                    edit_color = st.color_picker(
                        "Màu sắc",
                        value=selected_subject.MauSac or "#BFD8E8"
                    )

                    edit_description = st.text_area(
                        "Mô tả",
                        value=selected_subject.MoTa or ""
                    )

                    update_submitted = st.form_submit_button(
                        "💾 Lưu thay đổi",
                        use_container_width=True
                    )

                    if update_submitted:

                        if not edit_name.strip():
                            st.error("Tên môn học không được để trống.")

                        elif len(edit_name.strip()) > 150:
                            st.error("Tên môn học không được vượt quá 150 ký tự.")

                        elif len(edit_code.strip()) > 30:
                            st.error("Mã môn học không được vượt quá 30 ký tự.")

                        elif len(edit_description) > 500:
                            st.error("Mô tả không được vượt quá 500 ký tự.")

                        else:
                            success, error = update_subject(
                                selected_subject_id,
                                edit_name.strip(),
                                edit_code.strip() or None,
                                edit_hours,
                                edit_priority,
                                edit_color,
                                edit_description.strip() or None
                            )

                            if success:
                                st.success("Đã cập nhật môn học!")
                                st.rerun()

                            else:
                                st.error("Không thể cập nhật: " + error)

                st.divider()

                st.markdown("#### 🗑️ Xóa môn học")

                confirm_delete = st.checkbox(
                    f"Tôi xác nhận muốn ngừng hoạt động môn "
                    f"{selected_subject.TenMon}.",
                    key="confirm_delete_subject"
                )

                if st.button(
                    "🗑️ Xóa môn học",
                    disabled=not confirm_delete,
                    use_container_width=True
                ):

                    success, error = delete_subject(
                        selected_subject_id
                    )

                    if success:
                        st.success("Đã ngừng hoạt động môn học!")
                        st.rerun()

                    else:
                        st.error("Không thể xóa: " + error)

            else:
                st.info("Chưa có môn học để chỉnh sửa hoặc xóa.")

    show_footer()




elif page == "tasks":

    show_page_title(
        "📝 Quản lý nhiệm vụ",
        "Quản lý bài tập, ôn thi, dự án và thời hạn hoàn thành."
    )

    subjects, subject_error = get_active_subject_options()
    if subject_error:
        st.error("Không tải được danh sách môn học: " + subject_error)
    else:
        subject_map = {int(row.MaMon): row.TenMon for row in subjects}
        subject_ids = [None] + list(subject_map.keys())
        subject_labels = {None: "Không gắn môn học"}

        def subject_label(value):
            return subject_labels.get(value, subject_map.get(value, "Môn học không tồn tại"))

        keyword = st.text_input(
            "🔎 Tìm kiếm nhiệm vụ",
            placeholder="Nhập tên nhiệm vụ hoặc môn học...",
            key="task_search"
        )
        tasks, task_error = get_tasks(keyword)

        if task_error:
            st.error("Không tải được nhiệm vụ: " + task_error)
        else:
            total = len(tasks)
            completed = sum(1 for r in tasks if str(r.TrangThai).upper() in ("HOAN_THANH", "DA_HOAN_THANH"))
            doing = sum(1 for r in tasks if str(r.TrangThai).upper() == "DANG_LAM")
            c1, c2, c3 = st.columns(3)
            c1.metric("Tổng nhiệm vụ", total)
            c2.metric("Đang thực hiện", doing)
            c3.metric("Đã hoàn thành", completed)

            with st.expander("➕ Thêm nhiệm vụ mới", expanded=True):
                with st.form("form_add_task"):
                    task_name = st.text_input("Tên nhiệm vụ *", placeholder="Ví dụ: Ôn tập chương 1")
                    task_subject = st.selectbox("Môn học", subject_ids, format_func=subject_label)
                    task_type = st.selectbox(
                        "Loại nhiệm vụ",
                        ["TU_HOC", "ON_TAP", "BAI_TAP", "KIEM_TRA", "DU_AN"],
                        format_func=lambda x: {
                            "TU_HOC": "Tự học", "ON_TAP": "Ôn tập",
                            "BAI_TAP": "Bài tập", "KIEM_TRA": "Kiểm tra",
                            "DU_AN": "Dự án"
                        }.get(x, x)
                    )
                    c1, c2 = st.columns(2)
                    with c1:
                        task_duration = st.number_input(
                            "Thời lượng (phút) *", min_value=30, max_value=3000,
                            value=120, step=30
                        )
                    with c2:
                        task_priority = st.select_slider("Mức độ ưu tiên", options=[1,2,3,4,5], value=3)
                    deadline_enabled = st.checkbox("Có deadline")
                    deadline_value = st.date_input("Hạn hoàn thành", value=date.today() + timedelta(days=7),
                                                   disabled=not deadline_enabled)
                    task_status = st.selectbox("Trạng thái", ["CHUA_LAM", "DANG_LAM", "HOAN_THANH"],
                                                format_func=lambda x: {"CHUA_LAM":"Chưa làm","DANG_LAM":"Đang làm","HOAN_THANH":"Hoàn thành"}[x])
                    task_note = st.text_area("Ghi chú", max_chars=500)
                    submitted = st.form_submit_button("💾 Lưu nhiệm vụ", use_container_width=True)
                    if submitted:
                        if not task_name.strip():
                            st.error("Vui lòng nhập tên nhiệm vụ.")
                        elif task_duration % 30 != 0:
                            st.error("Thời lượng phải là bội số của 30 phút.")
                        else:
                            deadline_dt = datetime.combine(deadline_value, time(23, 59, 59)) if deadline_enabled else None
                            ok, err = insert_task(task_subject, task_name.strip(), task_type,
                                                  int(task_duration), deadline_dt, int(task_priority),
                                                  task_status, task_note.strip() or None)
                            if ok:
                                st.success("Đã thêm nhiệm vụ.")
                                st.rerun()
                            else:
                                st.error("Không thể thêm nhiệm vụ: " + err)

            st.markdown("### 📋 Danh sách nhiệm vụ")
            if not tasks:
                st.info("Chưa có nhiệm vụ phù hợp.")
            else:
                for row in tasks:
                    with st.container(border=True):
                        a, b, c = st.columns([3, 2, 1])
                        a.markdown(f"**📝 {row.TenNhiemVu}**")
                        a.caption(f"Môn: {row.TenMon or 'Chưa gắn môn'} · {row.LoaiNhiemVu}")
                        b.write(f"⏱️ {row.ThoiLuongPhut} phút")
                        b.caption(f"⭐ Ưu tiên {row.MucDoUuTien}/5")
                        c.write({"CHUA_LAM":"Chưa làm","DANG_LAM":"Đang làm","HOAN_THANH":"Hoàn thành","DA_HOAN_THANH":"Hoàn thành"}.get(str(row.TrangThai), row.TrangThai))
                        if row.Deadline:
                            st.caption("📅 Deadline: " + row.Deadline.strftime("%d/%m/%Y"))
                        if row.GhiChu:
                            st.caption("🗒️ " + row.GhiChu)

            with st.expander("✏️ Chỉnh sửa / cập nhật trạng thái / xóa"):
                if tasks:
                    task_by_id = {int(r.MaNhiemVu): r for r in tasks}
                    selected_task_id = st.selectbox(
                        "Chọn nhiệm vụ", list(task_by_id.keys()),
                        format_func=lambda x: f"{task_by_id[x].TenNhiemVu} (#{x})"
                    )
                    selected_task = task_by_id[selected_task_id]
                    current_subject = int(selected_task.MaMon) if selected_task.MaMon is not None else None
                    with st.form("form_edit_task"):
                        edit_name = st.text_input("Tên nhiệm vụ", value=selected_task.TenNhiemVu)
                        edit_subject = st.selectbox("Môn học", subject_ids, index=subject_ids.index(current_subject),
                                                     format_func=subject_label)
                        task_types = ["TU_HOC", "ON_TAP", "BAI_TAP", "KIEM_TRA", "DU_AN"]
                        current_type = selected_task.LoaiNhiemVu if selected_task.LoaiNhiemVu in task_types else "TU_HOC"
                        edit_type = st.selectbox("Loại nhiệm vụ", task_types, index=task_types.index(current_type))
                        c1, c2 = st.columns(2)
                        with c1:
                            edit_duration = st.number_input("Thời lượng (phút)", min_value=30, max_value=3000,
                                                            value=max(30, int(selected_task.ThoiLuongPhut)), step=30)
                        with c2:
                            edit_priority = st.select_slider("Mức độ ưu tiên", options=[1,2,3,4,5],
                                                             value=int(selected_task.MucDoUuTien))
                        old_deadline = selected_task.Deadline.date() if selected_task.Deadline else date.today() + timedelta(days=7)
                        edit_deadline_enabled = st.checkbox("Có deadline", value=selected_task.Deadline is not None)
                        edit_deadline = st.date_input("Hạn hoàn thành", value=old_deadline,
                                                      disabled=not edit_deadline_enabled)
                        statuses = ["CHUA_LAM", "DANG_LAM", "HOAN_THANH"]
                        current_status = selected_task.TrangThai if selected_task.TrangThai in statuses else "CHUA_LAM"
                        edit_status = st.selectbox("Trạng thái", statuses, index=statuses.index(current_status))
                        edit_note = st.text_area("Ghi chú", value=selected_task.GhiChu or "", max_chars=500)
                        update_submitted = st.form_submit_button("💾 Lưu thay đổi", use_container_width=True)
                        if update_submitted:
                            if not edit_name.strip():
                                st.error("Tên nhiệm vụ không được để trống.")
                            elif edit_duration % 30:
                                st.error("Thời lượng phải là bội số của 30 phút.")
                            else:
                                deadline_dt = datetime.combine(edit_deadline, time(23,59,59)) if edit_deadline_enabled else None
                                ok, err = update_task(selected_task_id, edit_subject, edit_name.strip(),
                                                      edit_type, int(edit_duration), deadline_dt,
                                                      int(edit_priority), edit_status, edit_note.strip() or None)
                                if ok:
                                    st.success("Đã cập nhật nhiệm vụ.")
                                    st.rerun()
                                else:
                                    st.error(err)

                    confirm_task_delete = st.checkbox(
                        f"Xác nhận ngừng hoạt động nhiệm vụ: {selected_task.TenNhiemVu}",
                        key=f"confirm_delete_task_{selected_task_id}"
                    )
                    if st.button("🗑️ Xóa nhiệm vụ", disabled=not confirm_task_delete):
                        ok, err = delete_task(selected_task_id)
                        if ok:
                            st.success("Đã ngừng hoạt động nhiệm vụ.")
                            st.rerun()
                        else:
                            st.error(err)
                else:
                    st.info("Không có nhiệm vụ để chỉnh sửa.")


elif page == "fixed":

    show_page_title(
        "🗓️ Lịch cố định",
        "Quản lý các hoạt động lặp lại hàng tuần như lịch học trên trường."
    )

    day_map = {"Thứ Hai":2, "Thứ Ba":3, "Thứ Tư":4, "Thứ Năm":5,
               "Thứ Sáu":6, "Thứ Bảy":7, "Chủ Nhật":8}
    day_names = {v:k for k,v in day_map.items()}
    fixed_rows, fixed_error = get_fixed_events()

    if fixed_error:
        st.error("Không tải được lịch cố định: " + fixed_error)
    else:
        st.metric("Số hoạt động cố định", len(fixed_rows))
        with st.expander("➕ Thêm lịch cố định", expanded=True):
            with st.form("form_add_fixed"):
                name = st.text_input("Tên hoạt động *", placeholder="Ví dụ: Học Cơ sở dữ liệu")
                day_label = st.selectbox("Thứ", list(day_map.keys()))
                c1, c2 = st.columns(2)
                with c1:
                    start = st.time_input("Bắt đầu", value=time(7,30), step=1800)
                with c2:
                    end = st.time_input("Kết thúc", value=time(9,30), step=1800)
                kind = st.selectbox("Loại hoạt động", ["HOC_TREN_TRUONG", "HOC", "SINH_HOAT", "KHAC"])
                location = st.text_input("Địa điểm")
                submitted = st.form_submit_button("💾 Lưu lịch cố định", use_container_width=True)
                if submitted:
                    if not name.strip():
                        st.error("Vui lòng nhập tên hoạt động.")
                    elif start >= end:
                        st.error("Giờ kết thúc phải sau giờ bắt đầu.")
                    elif start.minute not in (0,30) or end.minute not in (0,30):
                        st.error("Giờ phải theo mốc 30 phút.")
                    else:
                        ok, err = insert_fixed_event(name.strip(), day_map[day_label], start, end,
                                                     kind, location.strip() or None)
                        if ok:
                            st.success("Đã thêm lịch cố định.")
                            st.rerun()
                        else:
                            st.error(err)

        st.markdown("### 📋 Danh sách lịch cố định")
        if not fixed_rows:
            st.info("Chưa có lịch cố định.")
        else:
            for row in fixed_rows:
                with st.container(border=True):
                    a,b,c = st.columns([2,2,1])
                    a.markdown(f"**📌 {row.TenHoatDong}**")
                    a.caption(f"{day_names.get(row.Thu, row.Thu)} · {row.LoaiHoatDong}")
                    b.write(f"{row.GioBatDau.strftime('%H:%M')} – {row.GioKetThuc.strftime('%H:%M')}")
                    c.caption(row.DiaDiem or "Chưa có địa điểm")

        with st.expander("✏️ Chỉnh sửa / xóa lịch cố định"):
            if fixed_rows:
                fixed_by_id = {int(r.MaLichCoDinh):r for r in fixed_rows}
                fixed_id = st.selectbox("Chọn hoạt động", list(fixed_by_id),
                                        format_func=lambda x: f"{fixed_by_id[x].TenHoatDong} – {day_names.get(fixed_by_id[x].Thu)}")
                chosen = fixed_by_id[fixed_id]
                with st.form("form_edit_fixed"):
                    e_name = st.text_input("Tên hoạt động", value=chosen.TenHoatDong)
                    e_day = st.selectbox("Thứ", list(day_map.keys()), index=list(day_map.values()).index(chosen.Thu))
                    c1,c2 = st.columns(2)
                    with c1:
                        e_start = st.time_input("Bắt đầu", value=chosen.GioBatDau, step=1800)
                    with c2:
                        e_end = st.time_input("Kết thúc", value=chosen.GioKetThuc, step=1800)
                    kinds = ["HOC_TREN_TRUONG", "HOC", "SINH_HOAT", "KHAC"]
                    current_kind = chosen.LoaiHoatDong if chosen.LoaiHoatDong in kinds else "KHAC"
                    e_kind = st.selectbox("Loại hoạt động", kinds, index=kinds.index(current_kind))
                    e_location = st.text_input("Địa điểm", value=chosen.DiaDiem or "")
                    submitted = st.form_submit_button("💾 Cập nhật")
                    if submitted:
                        if not e_name.strip() or e_start >= e_end:
                            st.error("Kiểm tra tên và thời gian hoạt động.")
                        else:
                            ok, err = update_fixed_event(fixed_id, e_name.strip(), day_map[e_day],
                                                         e_start, e_end, e_kind, e_location.strip() or None)
                            if ok:
                                st.success("Đã cập nhật lịch.")
                                st.rerun()
                            else:
                                st.error(err)
                if st.button("🗑️ Ngừng hoạt động lịch này", key=f"delete_fixed_{fixed_id}"):
                    ok, err = delete_fixed_event(fixed_id)
                    if ok:
                        st.success("Đã ngừng hoạt động lịch.")
                        st.rerun()
                    else:
                        st.error(err)


# =====================================================
# TRANG QUAN LY THOI GIAN RANH
# =====================================================

elif page == "free":

    show_page_title(
        "🌿 Quản lý thời gian rảnh",
        "Thiết lập những khoảng thời gian bạn có thể học tập và sinh hoạt."
    )

    weekday_options = {
        "Thứ Hai": 2,
        "Thứ Ba": 3,
        "Thứ Tư": 4,
        "Thứ Năm": 5,
        "Thứ Sáu": 6,
        "Thứ Bảy": 7,
        "Chủ Nhật": 8
    }

    weekday_names = {
        value: key
        for key, value in weekday_options.items()
    }

    free_rows, free_error = get_free_times()

    if free_error:
        st.error("Không tải được dữ liệu: " + free_error)

    else:
        st.markdown("### 📊 Tổng quan thời gian rảnh")

        total_minutes = sum(
            (
                row.GioKetThuc.hour * 60
                + row.GioKetThuc.minute
                - row.GioBatDau.hour * 60
                - row.GioBatDau.minute
            )
            for row in free_rows
        )

        col1, col2 = st.columns(2)

        col1.metric("Số khoảng thời gian", len(free_rows))
        col2.metric(
            "Tổng thời gian mỗi tuần",
            f"{total_minutes // 60} giờ {total_minutes % 60} phút"
        )

        st.divider()

        # THEM THOI GIAN RANH
        with st.expander("➕ Thêm khoảng thời gian rảnh", expanded=True):

            with st.form("form_add_free_time"):

                add_day = st.selectbox(
                    "Chọn thứ",
                    list(weekday_options.keys())
                )

                col1, col2 = st.columns(2)

                with col1:
                    add_start = st.time_input(
                        "Giờ bắt đầu",
                        value=time(14, 0),
                        step=1800
                    )

                with col2:
                    add_end = st.time_input(
                        "Giờ kết thúc",
                        value=time(18, 0),
                        step=1800
                    )

                add_note = st.text_input(
                    "Ghi chú",
                    placeholder="Ví dụ: Tự học, ôn tập..."
                )

                submitted = st.form_submit_button(
                    "💾 Lưu thời gian rảnh",
                    use_container_width=True
                )

                if submitted:

                    weekday = weekday_options[add_day]

                    if add_start >= add_end:
                        st.error("Giờ kết thúc phải sau giờ bắt đầu.")

                    elif (
                        add_start.minute not in (0, 30)
                        or add_end.minute not in (0, 30)
                    ):
                        st.error("Thời gian phải theo khoảng 30 phút.")

                    else:
                        conflict, message = check_free_time_conflict(
                            weekday, add_start, add_end
                        )

                        if conflict:
                            st.error(message)

                        else:
                            success, error = insert_free_time(
                                weekday,
                                add_start,
                                add_end,
                                add_note.strip()
                            )

                            if success:
                                st.success("Đã thêm thời gian rảnh!")
                                st.rerun()
                            else:
                                st.error("Không thể lưu: " + error)

        st.divider()

        # DANH SACH THOI GIAN RANH
        st.markdown("### 📋 Danh sách thời gian rảnh")

        if not free_rows:
            st.info("Bạn chưa đăng ký khoảng thời gian rảnh nào.")

        else:
            for row in free_rows:

                with st.container(border=True):

                    col1, col2, col3 = st.columns([2, 2, 1])

                    col1.markdown(
                        f"**🌿 {weekday_names[row.Thu]}**"
                    )

                    col2.markdown(
                        f"{row.GioBatDau.strftime('%H:%M')} – "
                        f"{row.GioKetThuc.strftime('%H:%M')}"
                    )

                    col3.caption("Đang sử dụng")

                    if row.GhiChu:
                        st.caption("📝 " + row.GhiChu)

        st.divider()

        # CHINH SUA VA XOA
        with st.expander("✏️ Chỉnh sửa / Xóa thời gian rảnh"):

            if free_rows:

                rows_by_id = {
                    row.MaThoiGianRanh: row
                    for row in free_rows
                }

                selected_id = st.selectbox(
                    "Chọn khoảng thời gian",
                    list(rows_by_id.keys()),
                    format_func=lambda item: (
                        f"{weekday_names[rows_by_id[item].Thu]} | "
                        f"{rows_by_id[item].GioBatDau.strftime('%H:%M')} - "
                        f"{rows_by_id[item].GioKetThuc.strftime('%H:%M')}"
                    )
                )

                selected = rows_by_id[selected_id]

                with st.form("form_update_free_time"):

                    edit_day = st.selectbox(
                        "Thứ",
                        list(weekday_options.keys()),
                        index=list(weekday_options.values()).index(
                            selected.Thu
                        )
                    )

                    col1, col2 = st.columns(2)

                    with col1:
                        edit_start = st.time_input(
                            "Giờ bắt đầu",
                            value=selected.GioBatDau,
                            step=1800
                        )

                    with col2:
                        edit_end = st.time_input(
                            "Giờ kết thúc",
                            value=selected.GioKetThuc,
                            step=1800
                        )

                    edit_note = st.text_input(
                        "Ghi chú",
                        value=selected.GhiChu or ""
                    )

                    update_submitted = st.form_submit_button(
                        "💾 Lưu thay đổi",
                        use_container_width=True
                    )

                    if update_submitted:

                        new_day = weekday_options[edit_day]

                        if edit_start >= edit_end:
                            st.error("Giờ kết thúc phải sau giờ bắt đầu.")

                        elif (
                            edit_start.minute not in (0, 30)
                            or edit_end.minute not in (0, 30)
                        ):
                            st.error("Thời gian phải theo khoảng 30 phút.")

                        else:
                            conflict, message = check_free_time_conflict(
                                new_day,
                                edit_start,
                                edit_end,
                                selected_id
                            )

                            if conflict:
                                st.error(message)

                            else:
                                success, error = update_free_time(
                                    selected_id,
                                    new_day,
                                    edit_start,
                                    edit_end,
                                    edit_note.strip()
                                )

                                if success:
                                    st.success("Đã cập nhật thời gian rảnh!")
                                    st.rerun()
                                else:
                                    st.error(error)

                st.divider()

                confirm_delete = st.checkbox(
                    "Tôi xác nhận muốn xóa khoảng thời gian này."
                )

                if st.button(
                    "🗑️ Xóa thời gian rảnh",
                    disabled=not confirm_delete
                ):

                    success, error = delete_free_time(selected_id)

                    if success:
                        st.success("Đã xóa thời gian rảnh!")
                        st.rerun()
                    else:
                        st.error(error)

            else:
                st.info("Chưa có dữ liệu để chỉnh sửa hoặc xóa.")

    show_footer()




elif page == "optimizer":

    show_page_title(
        "🧠 Lập lịch học tự động bằng KHA và SMA",
        "Tạo thời gian biểu cá nhân từ mục tiêu học tập, nhiệm vụ, lịch cố định và thời gian rảnh."
    )

    st.html("""
    <div class="welcome-banner">
      <div class="banner-content">
        <h2 class="banner-title">THE STUDENT PLAN · SMART SCHEDULER</h2>
        <p class="banner-description">
          Hai thuật toán KHA và SMA cùng giải một bài toán lập lịch tuần,
          sử dụng chung dữ liệu đầu vào, bộ giải mã và hàm đánh giá Fitness.
        </p>
        <p class="banner-slogan">Học tập có kế hoạch · Tối ưu thời gian · Cân bằng cuộc sống ♡</p>
      </div>
      <div class="banner-art"><span class="calendar-art">📅</span><span class="clock-art">⏰</span><span class="book-art">📚</span></div>
    </div>
    """)

    settings_col, result_col = st.columns([0.88, 1.72], gap="large")

    with settings_col:
        st.markdown("### ⚙️ Thiết lập bài toán")

        with st.container(border=True):
            selected_day = st.date_input(
                "Tuần cần lập lịch",
                value=st.session_state.get("optimizer_date", date.today()),
                key="optimizer_date"
            )
            monday = selected_day - timedelta(days=selected_day.weekday())
            sunday = monday + timedelta(days=6)
            st.caption(f"📆 {monday.strftime('%d/%m/%Y')} – {sunday.strftime('%d/%m/%Y')}")

            population_size = st.number_input(
                "Kích thước quần thể (N)",
                min_value=5, max_value=100, value=30, step=5,
                help="Số cá thể trong quần thể của mỗi thuật toán."
            )
            iterations = st.number_input(
                "Số vòng lặp tối đa (Tₘₐₓ)",
                min_value=10, max_value=500, value=100, step=10,
                help="Số lần cập nhật tối đa của thuật toán."
            )

            st.markdown("---")
            st.markdown("**Ràng buộc lập lịch của hệ thống**")
            st.markdown("""
            - ⏱️ Mỗi phiên học: **30 phút**
            - 📚 Giới hạn học: **tối đa 8 giờ/ngày**
            - 🗓️ Phạm vi: **Thứ Hai – Chủ Nhật**
            - 🌿 Khung giờ: **06:00 – 23:00**
            """)

            st.markdown("**Chọn cách chạy thuật toán**")
            button_kha, button_sma, button_both = st.columns(3)
            run_kha_clicked = button_kha.button(
                "🦐 Chạy KHA", use_container_width=True, type="secondary"
            )
            run_sma_clicked = button_sma.button(
                "🍃 Chạy SMA", use_container_width=True, type="secondary"
            )
            run_both_clicked = button_both.button(
                "🚀 Chạy cả hai", use_container_width=True, type="primary"
            )

        st.caption(
            "Bạn có thể chạy từng thuật toán để xem riêng kết quả, hoặc chạy cả hai "
            "trên cùng dữ liệu đầu vào để so sánh."
        )

    st.markdown("")
    action = (
        "KHA" if run_kha_clicked else
        "SMA" if run_sma_clicked else
        "BOTH" if run_both_clicked else None
    )

    if action:
        conn = None
        try:
            with st.spinner(
                "Đang chạy " + ("KHA và SMA..." if action == "BOTH" else action + "...")
            ):
                conn = get_connection()
                problem = load_week_problem(conn, monday)

                if problem["warnings"]:
                    for warning in dict.fromkeys(problem["warnings"]):
                        st.warning(warning)

                if not problem["units"]:
                    st.warning("Không có nhiệm vụ hoặc mục tiêu tự học cần bố trí trong tuần này.")
                    st.session_state.pop("optimizer_results", None)
                elif not problem["candidate_slots"]:
                    st.error(
                        "Không có khung giờ rảnh hợp lệ. Hãy kiểm tra trang "
                        "Thời gian rảnh và Lịch cố định."
                    )
                    st.session_state.pop("optimizer_results", None)
                else:
                    if action == "BOTH":
                        new_results = run_both(
                            problem, int(population_size), int(iterations), seed=42
                        )
                    else:
                        runner = run_kha if action == "KHA" else run_sma
                        import time as _time
                        started = _time.perf_counter()
                        single = runner(
                            problem, int(population_size), int(iterations), seed=42
                        )
                        single["execution_seconds"] = _time.perf_counter() - started
                        single["validation"] = validate_schedule(
                            single["placements"], problem["candidate_slots"],
                            problem["fixed_study_minutes"], problem["max_daily_minutes"]
                        )
                        single["feasible"] = (
                            single["validation"]["valid"] and not single["unscheduled"]
                        )
                        new_results = {action: single}

                    old_results = st.session_state.get("optimizer_results", {})
                    old_monday = st.session_state.get("optimizer_monday")
                    if old_monday != monday:
                        old_results = {}
                    old_results.update(new_results)

                    st.session_state["optimizer_results"] = old_results
                    st.session_state["optimizer_problem"] = problem
                    st.session_state["optimizer_monday"] = monday
                    st.session_state["optimizer_settings"] = {
                        "population_size": int(population_size),
                        "iterations": int(iterations)
                    }

                    try:
                        save_run_history(
                            conn, monday, new_results,
                            int(population_size), int(iterations), 1
                        )
                        st.success(
                            "Đã chạy xong " +
                            ("cả KHA và SMA." if action == "BOTH" else action + ".") +
                            " Lịch sử hội tụ đã được lưu."
                        )
                    except Exception as history_error:
                        st.warning(
                            "Thuật toán đã chạy xong nhưng chưa lưu được lịch sử: "
                            + str(history_error)
                        )
        except Exception as error:
            st.error("Không thể tối ưu: " + str(error))
        finally:
            if conn is not None:
                conn.close()

    results = st.session_state.get("optimizer_results", {})
    problem = st.session_state.get("optimizer_problem")

    with result_col:
        st.markdown("### 🏆 Kết quả tối ưu")

        if results:
            names = [name for name in ("KHA", "SMA") if name in results]
            metric_cols = st.columns(len(names))
            for metric_col, name in zip(metric_cols, names):
                result = results[name]
                with metric_col:
                    with st.container(border=True):
                        st.markdown(f"#### {'🦐' if name == 'KHA' else '🍃'} {name}")
                        st.metric("Fitness tốt nhất", f"{result['best_fitness']:.6f}")
                        st.metric("Thời gian chạy", f"{result['execution_seconds']:.3f} giây")
                        st.metric("Đơn vị 30 phút chưa xếp", len(result["unscheduled"]))
                        st.markdown(
                            f"**Tính hợp lệ:** "
                            f"{'✅ Hợp lệ' if result.get('feasible') else '⚠️ Chưa hợp lệ'}"
                        )

            if problem:
                total_units = len(problem["units"])
                slot_count = len(problem["candidate_slots"])
                summary_cols = st.columns(3)
                summary_cols[0].metric("Đơn vị cần xếp", total_units)
                summary_cols[1].metric("Khung 30 phút khả dụng", slot_count)
                summary_cols[2].metric("Giới hạn/ngày", "8 giờ")
        else:
            with st.container(border=True):
                st.info(
                    "Chưa có kết quả. Chọn một trong ba nút **Chạy KHA**, "
                    "**Chạy SMA** hoặc **Chạy cả hai**."
                )
                st.markdown("""
                **Quy trình xử lý**
                1. Đọc mục tiêu tự học, nhiệm vụ, lịch cố định và thời gian rảnh.
                2. Tạo các khung 30 phút khả dụng.
                3. Chạy riêng KHA, riêng SMA hoặc chạy đồng thời cả hai.
                4. Đánh giá Fitness, tính hợp lệ và số đơn vị chưa xếp.
                5. Xem trước và chọn kết quả hợp lệ để lưu thành lịch chính.
                """)

    if results:
        st.markdown("---")
        tab_labels = ["🗓️ Thời gian biểu"]
        if "KHA" in results and "SMA" in results:
            tab_labels += ["📈 Đường cong hội tụ", "📊 So sánh KHA – SMA"]
        else:
            tab_labels += ["📈 Đường cong hội tụ"]
        tab_labels += ["🧪 Thực nghiệm lịch học 30 lần"]
        result_tabs = st.tabs(tab_labels)
        tab_schedule = result_tabs[0]
        tab_convergence = result_tabs[1]
        tab_compare = result_tabs[2] if len(result_tabs) == 4 else None
        tab_experiment = result_tabs[-1]

        with tab_schedule:
            st.markdown("### Xem trước thời gian biểu do thuật toán tạo")
            available_names = [name for name in ("KHA", "SMA") if name in results]
            schedule_tabs = st.tabs(available_names)
            day_names = [
                "Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm",
                "Thứ Sáu", "Thứ Bảy", "Chủ Nhật"
            ]

            for tab, name in zip(schedule_tabs, available_names):
                with tab:
                    rows = results[name]["placements"]
                    if not rows:
                        st.info("Thuật toán chưa xếp được phiên học nào.")
                    else:
                        display_rows = []
                        for row in sorted(
                            rows,
                            key=lambda item: (
                                item["date"], item["start_minute"], item["name"]
                            )
                        ):
                            start_min = row["start_minute"]
                            end_min = start_min + 30
                            display_rows.append({
                                "Thứ": day_names[row["day"]],
                                "Ngày": row["date"].strftime("%d/%m/%Y"),
                                "Hoạt động": row["name"],
                                "Phân loại": (
                                    "Nhiệm vụ" if row["kind"] == "TASK"
                                    else "Tự học bổ sung"
                                ),
                                "Bắt đầu": f"{start_min//60:02d}:{start_min%60:02d}",
                                "Kết thúc": f"{end_min//60:02d}:{end_min%60:02d}",
                                "Thời lượng": "30 phút"
                            })
                        st.dataframe(
                            display_rows, use_container_width=True, hide_index=True
                        )

                    if results[name]["unscheduled"]:
                        st.warning(
                            f"Còn {len(results[name]['unscheduled'])} đơn vị 30 phút "
                            "chưa được bố trí."
                        )
                        st.write([
                            unit["name"]
                            for unit in results[name]["unscheduled"][:10]
                        ])

            st.markdown("### 💾 Lưu kết quả vào thời gian biểu chính")
            st.caption(
                "Chỉ lưu được kết quả hợp lệ và không còn đơn vị học chưa xếp. "
                "Lịch thủ công không bị ghi đè."
            )
            saveable_names = [
                name for name in available_names if results[name].get("feasible", False)
            ]
            if saveable_names:
                selected_algorithm = st.radio(
                    "Chọn thuật toán muốn lưu",
                    saveable_names,
                    horizontal=True,
                    key="selected_optimizer_algorithm"
                )
                selected_result = results[selected_algorithm]
                if st.button(
                    f"💾 Lưu lịch {selected_algorithm} vào thời gian biểu",
                    use_container_width=True
                ):
                    conn = None
                    try:
                        conn = get_connection()
                        count = save_selected_schedule(
                            conn, st.session_state["optimizer_monday"],
                            selected_algorithm, selected_result
                        )
                        st.success(
                            f"Đã lưu {count} phiên học từ {selected_algorithm} "
                            "vào thời gian biểu chính."
                        )
                        st.info("Mở trang **Thời gian biểu** để xem lịch vừa lưu.")
                    except Exception as error:
                        st.error("Không thể lưu thời gian biểu: " + str(error))
                    finally:
                        if conn is not None:
                            conn.close()
            else:
                st.info("Chưa có kết quả hợp lệ để lưu. Hãy chạy thuật toán hoặc điều chỉnh dữ liệu đầu vào.")

        with tab_convergence:
            st.markdown("### Diễn biến Fitness qua các vòng lặp")
            if "KHA" in results and "SMA" in results:
                show_convergence(results["KHA"], results["SMA"])
                st.caption(
                    "Fitness càng thấp càng tốt. Cả hai đường biểu diễn đều là giá trị "
                    "tốt nhất tích lũy qua từng vòng lặp."
                )
            else:
                name = available_names[0]
                history_frame = pd.DataFrame({
                    "Vòng lặp": range(1, len(results[name].get("history", [])) + 1),
                    f"{name} – Best Fitness": results[name].get("history", [])
                }).set_index("Vòng lặp")
                st.line_chart(history_frame)
                st.caption("Đây là đường hội tụ của thuật toán đã chạy riêng.")

        if tab_compare is not None:
            with tab_compare:
                st.markdown("### Bảng so sánh kết quả")
                comparison_rows = []
                for name in ("KHA", "SMA"):
                    result = results[name]
                    comparison_rows.append({
                        "Thuật toán": name,
                        "Best Fitness": result["best_fitness"],
                        "Thời gian (giây)": result["execution_seconds"],
                        "Đơn vị chưa xếp": len(result["unscheduled"]),
                        "Lịch hợp lệ": "Có" if result.get("feasible") else "Không"
                    })
                st.dataframe(
                    comparison_rows, use_container_width=True, hide_index=True
                )
                st.caption(
                    "Hai thuật toán được chạy trên cùng dữ liệu và tham số. "
                    "Khi chọn **Chạy cả hai**, KHA và SMA được thực thi song song."
                )

        with tab_experiment:
            st.markdown("### Thực nghiệm so sánh lịch học 30 lần")
            st.caption(
                "Mỗi lần chạy gồm một cặp KHA/SMA với cùng seed để so sánh công bằng."
            )
            if st.button(
                "▶️ Chạy thực nghiệm 30 lần",
                use_container_width=True,
                key="run_optimizer_experiment"
            ):
                experiment_problem = st.session_state.get("optimizer_problem")
                settings = st.session_state.get("optimizer_settings", {})
                if experiment_problem is None:
                    st.warning("Không tìm thấy dữ liệu bài toán. Hãy chạy tối ưu trước.")
                else:
                    records = []
                    progress = st.progress(0)
                    status = st.empty()
                    for run_no in range(30):
                        paired = run_both(
                            experiment_problem,
                            int(settings.get("population_size", population_size)),
                            int(settings.get("iterations", iterations)),
                            seed=1000 + run_no
                        )
                        records.append(paired)
                        progress.progress((run_no + 1) / 30)
                        status.write(f"Đã hoàn thành {run_no + 1}/30 lần chạy...")
                    summary = summarize_runs(records)
                    st.session_state["optimizer_experiment_summary"] = summary
                    status.success("Đã hoàn thành 30 lần chạy độc lập.")

            experiment_summary = st.session_state.get("optimizer_experiment_summary")
            if experiment_summary:
                st.markdown("#### Kết quả thống kê 30 lần chạy")
                show_comparison(experiment_summary)
                st.caption(
                    "Các chỉ số gồm Best, Mean, Worst Fitness, độ lệch chuẩn, "
                    "thời gian trung bình và tỷ lệ tạo lịch hợp lệ."
                )

    # Benchmark liên tục cho báo cáo KHA: độc lập với KHA lập lịch và SMA.
    st.markdown("---")
    with st.expander("🔬 Thực nghiệm KHA trên 4 hàm Benchmark (báo cáo nghiên cứu)", expanded=False):
        st.markdown(
            "Module này chạy KHA liên tục theo mô hình Krill Herd kinh điển trên "
            "Sphere, Rosenbrock, Rastrigin và Ackley. Kết quả không lấy từ bài toán "
            "xếp lịch THE STUDENT PLAN."
        )
        benchmark_cols = st.columns(4)
        bench_dimension = benchmark_cols[0].number_input(
            "Số chiều D", min_value=2, max_value=100, value=30, step=1,
            key="bench_dimension"
        )
        bench_population = benchmark_cols[1].number_input(
            "Quần thể N", min_value=10, max_value=100, value=30, step=5,
            key="bench_population"
        )
        bench_iterations = benchmark_cols[2].number_input(
            "Vòng lặp", min_value=50, max_value=2000, value=500, step=50,
            key="bench_iterations"
        )
        bench_runs = benchmark_cols[3].number_input(
            "Số lần chạy", min_value=2, max_value=100, value=30, step=1,
            key="bench_runs"
        )
        st.caption(
            "Thiết lập mặc định: D=30, N=50, 500 vòng lặp, 30 lần chạy độc lập "
            "cho mỗi hàm (tổng cộng 120 lượt chạy)."
        )
        if st.button(
            "🚀 Chạy thực nghiệm KHA Benchmark",
            type="primary",
            use_container_width=True,
            key="run_kha_benchmark"
        ):
            progress = st.progress(0)
            status = st.empty()

            def _bench_progress(value, function_name, run_no, run_total):
                progress.progress(min(float(value), 1.0))
                status.write(
                    f"Đang chạy {function_name}: lần {run_no}/{run_total} "
                    f"— tổng tiến độ {value * 100:.1f}%"
                )

            try:
                frame, convergence, raw_runs = run_benchmark_experiments(
                    dimension=int(bench_dimension),
                    population_size=int(bench_population),
                    iterations=int(bench_iterations),
                    runs=int(bench_runs),
                    seed=2026,
                    progress_callback=_bench_progress
                )
                st.session_state["kha_benchmark_frame"] = frame
                st.session_state["kha_benchmark_convergence"] = convergence
                st.session_state["kha_benchmark_raw_runs"] = raw_runs
                status.success("Đã hoàn thành thực nghiệm KHA trên cả bốn hàm.")
            except Exception as benchmark_error:
                st.error("Thực nghiệm Benchmark thất bại: " + str(benchmark_error))

        benchmark_frame = st.session_state.get("kha_benchmark_frame")
        if benchmark_frame is not None:
            st.markdown("### Bảng tổng hợp kết quả thực nghiệm")
            st.dataframe(benchmark_frame, use_container_width=True, hide_index=True)
            csv_data = benchmark_frame.to_csv(index=False).encode("utf-8-sig")
            st.download_button(
                "⬇️ Tải bảng kết quả CSV",
                data=csv_data,
                file_name="kha_benchmark_results.csv",
                mime="text/csv",
                use_container_width=True
            )
            benchmark_convergence = st.session_state.get("kha_benchmark_convergence", {})
            function_to_plot = st.selectbox(
                "Chọn hàm xem đồ thị hội tụ",
                list(benchmark_convergence.keys()),
                key="benchmark_plot_function"
            )
            curve = benchmark_convergence[function_to_plot]
            curve_frame = pd.DataFrame({
                "Vòng lặp": range(1, len(curve) + 1),
                "Fitness tốt nhất (trung vị 30 lần chạy)": curve
            }).set_index("Vòng lặp")
            st.line_chart(curve_frame)
            st.caption(
                "Đường hội tụ hiển thị trung vị Fitness tốt nhất tích lũy tại mỗi vòng "
                "lặp qua các lần chạy độc lập; bảng thống kê dùng Best, Mean, Std và thời gian."
            )

    show_footer()
