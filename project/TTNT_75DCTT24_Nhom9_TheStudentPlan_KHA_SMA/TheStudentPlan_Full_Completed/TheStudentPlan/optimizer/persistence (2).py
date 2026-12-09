"""Lưu lịch sử tối ưu và lịch do người dùng lựa chọn vào SQL Server."""
from datetime import timedelta, time


def ensure_history_tables(connection):
    """
    Create/migrate optimizer history tables safely.

    Each schema change is executed in its own SQL batch. This is important:
    SQL Server may compile a whole multi-statement batch before executing an
    ALTER TABLE, causing "Invalid column name" for a column just added earlier
    in that same batch.
    """
    cursor = connection.cursor()

    cursor.execute("""
        IF OBJECT_ID(N'dbo.LICH_SU_TOI_UU', N'U') IS NULL
        BEGIN
            CREATE TABLE dbo.LICH_SU_TOI_UU (
                MaLichSu INT IDENTITY(1,1) NOT NULL PRIMARY KEY,
                TuanBatDau DATE NULL,
                ThuatToan NVARCHAR(20) NULL,
                Fitness FLOAT NULL,
                ThoiGianChay FLOAT NULL,
                KichThuocQuanThe INT NULL,
                SoVongLap INT NULL,
                SoLanChay INT NULL,
                SoDonViChuaXep INT NULL,
                LaKetQuaHopLe BIT NULL,
                NgayTao DATETIME2 NULL
            );
        END
    """)

    history_columns = [
        ("TuanBatDau", "DATE NULL"),
        ("ThuatToan", "NVARCHAR(20) NULL"),
        ("Fitness", "FLOAT NULL"),
        ("ThoiGianChay", "FLOAT NULL"),
        ("KichThuocQuanThe", "INT NULL"),
        ("SoVongLap", "INT NULL"),
        ("SoLanChay", "INT NULL"),
        ("SoDonViChuaXep", "INT NULL"),
        ("LaKetQuaHopLe", "BIT NULL"),
        ("NgayTao", "DATETIME2 NULL"),
    ]
    for column, sql_type in history_columns:
        cursor.execute(
            f"""
            IF COL_LENGTH(N'dbo.LICH_SU_TOI_UU', N'{column}') IS NULL
                EXEC(N'ALTER TABLE dbo.LICH_SU_TOI_UU ADD {column} {sql_type}');
            """
        )

    # Legacy table may not have the expected key column. Add it without
    # dropping or rebuilding the user's existing table.
    cursor.execute("""
        IF COL_LENGTH(N'dbo.LICH_SU_TOI_UU', N'MaLichSu') IS NULL
            EXEC(N'ALTER TABLE dbo.LICH_SU_TOI_UU ADD MaLichSu INT NULL');
    """)
    cursor.execute("""
        IF OBJECT_ID(N'dbo.Seq_LICH_SU_TOI_UU_MaLichSu', N'SO') IS NULL
        BEGIN
            DECLARE @startHistory BIGINT =
                ISNULL((SELECT MAX(CONVERT(BIGINT, MaLichSu)) + 1
                        FROM dbo.LICH_SU_TOI_UU), 1);
            IF @startHistory < 1 SET @startHistory = 1;
            DECLARE @sqlHistory NVARCHAR(400) =
                N'CREATE SEQUENCE dbo.Seq_LICH_SU_TOI_UU_MaLichSu AS INT START WITH '
                + CONVERT(NVARCHAR(30), @startHistory) + N' INCREMENT BY 1';
            EXEC(@sqlHistory);
        END
    """)
    cursor.execute("""
        UPDATE dbo.LICH_SU_TOI_UU
        SET MaLichSu = NEXT VALUE FOR dbo.Seq_LICH_SU_TOI_UU_MaLichSu
        WHERE MaLichSu IS NULL;
    """)
    cursor.execute("""
        IF COLUMNPROPERTY(OBJECT_ID(N'dbo.LICH_SU_TOI_UU'), N'MaLichSu', 'IsIdentity') = 0
           AND NOT EXISTS (
                SELECT 1 FROM sys.default_constraints
                WHERE parent_object_id = OBJECT_ID(N'dbo.LICH_SU_TOI_UU')
                  AND name = N'DF_LICH_SU_TOI_UU_MaLichSu'
           )
            ALTER TABLE dbo.LICH_SU_TOI_UU
            ADD CONSTRAINT DF_LICH_SU_TOI_UU_MaLichSu
            DEFAULT (NEXT VALUE FOR dbo.Seq_LICH_SU_TOI_UU_MaLichSu) FOR MaLichSu;
    """)

    cursor.execute("""
        IF OBJECT_ID(N'dbo.KET_QUA_HOI_TU', N'U') IS NULL
        BEGIN
            CREATE TABLE dbo.KET_QUA_HOI_TU (
                MaKetQua INT IDENTITY(1,1) NOT NULL PRIMARY KEY,
                MaLichSu INT NOT NULL,
                VongLap INT NOT NULL,
                Fitness FLOAT NOT NULL
            );
        END
    """)
    convergence_columns = [
        ("MaLichSu", "INT NULL"),
        ("VongLap", "INT NULL"),
        ("Fitness", "FLOAT NULL"),
    ]
    for column, sql_type in convergence_columns:
        cursor.execute(
            f"""
            IF COL_LENGTH(N'dbo.KET_QUA_HOI_TU', N'{column}') IS NULL
                EXEC(N'ALTER TABLE dbo.KET_QUA_HOI_TU ADD {column} {sql_type}');
            """
        )
    cursor.execute("""
        IF COL_LENGTH(N'dbo.KET_QUA_HOI_TU', N'MaKetQua') IS NULL
            EXEC(N'ALTER TABLE dbo.KET_QUA_HOI_TU ADD MaKetQua INT NULL');
    """)
    cursor.execute("""
        IF OBJECT_ID(N'dbo.Seq_KET_QUA_HOI_TU_MaKetQua', N'SO') IS NULL
        BEGIN
            DECLARE @startConvergence BIGINT =
                ISNULL((SELECT MAX(CONVERT(BIGINT, MaKetQua)) + 1
                        FROM dbo.KET_QUA_HOI_TU), 1);
            IF @startConvergence < 1 SET @startConvergence = 1;
            DECLARE @sqlConvergence NVARCHAR(400) =
                N'CREATE SEQUENCE dbo.Seq_KET_QUA_HOI_TU_MaKetQua AS INT START WITH '
                + CONVERT(NVARCHAR(30), @startConvergence) + N' INCREMENT BY 1';
            EXEC(@sqlConvergence);
        END
    """)
    cursor.execute("""
        UPDATE dbo.KET_QUA_HOI_TU
        SET MaKetQua = NEXT VALUE FOR dbo.Seq_KET_QUA_HOI_TU_MaKetQua
        WHERE MaKetQua IS NULL;
    """)
    cursor.execute("""
        IF COLUMNPROPERTY(OBJECT_ID(N'dbo.KET_QUA_HOI_TU'), N'MaKetQua', 'IsIdentity') = 0
           AND NOT EXISTS (
                SELECT 1 FROM sys.default_constraints
                WHERE parent_object_id = OBJECT_ID(N'dbo.KET_QUA_HOI_TU')
                  AND name = N'DF_KET_QUA_HOI_TU_MaKetQua'
           )
            ALTER TABLE dbo.KET_QUA_HOI_TU
            ADD CONSTRAINT DF_KET_QUA_HOI_TU_MaKetQua
            DEFAULT (NEXT VALUE FOR dbo.Seq_KET_QUA_HOI_TU_MaKetQua) FOR MaKetQua;
    """)

    connection.commit()


def save_run_history(connection, monday, results, population_size, iterations, run_count=1):
    ensure_history_tables(connection)
    cursor = connection.cursor()
    ids = {}
    for name, result in results.items():
        cursor.execute("""
            INSERT INTO dbo.LICH_SU_TOI_UU
            (TuanBatDau, ThuatToan, Fitness, ThoiGianChay, KichThuocQuanThe,
             SoVongLap, SoLanChay, SoDonViChuaXep, LaKetQuaHopLe)
            OUTPUT INSERTED.MaLichSu
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, monday, name, float(result["best_fitness"]),
             float(result.get("execution_seconds", 0)), int(population_size),
             int(iterations), int(run_count), len(result.get("unscheduled", [])),
             bool(result.get("feasible", False)))
        history_id = cursor.fetchone()[0]
        ids[name] = history_id
        for iteration, value in enumerate(result.get("history", []), start=1):
            cursor.execute("""
                INSERT INTO dbo.KET_QUA_HOI_TU (MaLichSu, VongLap, Fitness)
                VALUES (?, ?, ?)
            """, history_id, iteration, float(value))
    connection.commit()
    return ids


def save_selected_schedule(connection, monday, algorithm, result):
    if not result.get("feasible"):
        raise ValueError("Không thể lưu thời gian biểu không hợp lệ hoặc còn đơn vị chưa xếp.")

    cursor = connection.cursor()
    sunday = monday + timedelta(days=6)

    # Chỉ thay thế các lịch do bộ tối ưu tạo trong tuần; không đụng lịch thủ công.
    cursor.execute("""
        UPDATE dbo.THOI_GIAN_BIEU
        SET TrangThai = N'DA_HUY'
        WHERE NgayHoc >= ? AND NgayHoc <= ?
          AND NguonTao IN (N'KHA', N'SMA', N'OPTIMIZER')
          AND TrangThai <> N'DA_HUY'
    """, monday, sunday)

    placements = sorted(
        result["placements"],
        key=lambda x: (x["date"], x["start_minute"], x.get("task_id") or 0, x.get("subject_id") or 0)
    )

    # Gộp các đơn vị 30 phút liền nhau thuộc cùng nhiệm vụ/môn thành một phiên.
    grouped = []
    for item in placements:
        identity = (item["date"], item.get("task_id"), item.get("subject_id"), item.get("kind"))
        if grouped:
            last = grouped[-1]
            last_identity = (last["date"], last.get("task_id"), last.get("subject_id"), last.get("kind"))
            if identity == last_identity and item["start_minute"] == last["end_minute"]:
                last["end_minute"] += 30
                continue
        grouped.append({**item, "end_minute": item["end_minute"]})

    for item in grouped:
        start = time(item["start_minute"] // 60, item["start_minute"] % 60)
        end = time(item["end_minute"] // 60, item["end_minute"] % 60)
        event_type = item.get("task_type") or "TU_HOC"
        note = item.get("name") or "Tự học"
        cursor.execute("""
            INSERT INTO dbo.THOI_GIAN_BIEU
            (MaNhiemVu, MaMon, NgayHoc, GioBatDau, GioKetThuc,
             LoaiHoatDong, NguonTao, TrangThai, GhiChu)
            VALUES (?, ?, ?, ?, ?, ?, ?, N'DA_XEP', ?)
        """, item.get("task_id"), item.get("subject_id"), item["date"],
             start, end, event_type, algorithm, note)

    connection.commit()
    return len(grouped)
