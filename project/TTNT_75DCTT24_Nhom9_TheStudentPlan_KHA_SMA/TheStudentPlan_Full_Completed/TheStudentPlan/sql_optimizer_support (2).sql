/*
THE STUDENT PLAN - Migration cho lịch sử tối ưu KHA/SMA.
Chạy trong SSMS trên đúng database mà ứng dụng đang kết nối.
Script không DROP bảng và không xóa dữ liệu hiện có.
*/
USE PastelPlanDB;
GO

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
END;
GO

IF COL_LENGTH(N'dbo.LICH_SU_TOI_UU', N'MaLichSu') IS NULL
    EXEC(N'ALTER TABLE dbo.LICH_SU_TOI_UU ADD MaLichSu INT NULL');
GO
IF COL_LENGTH(N'dbo.LICH_SU_TOI_UU', N'TuanBatDau') IS NULL
    EXEC(N'ALTER TABLE dbo.LICH_SU_TOI_UU ADD TuanBatDau DATE NULL');
GO
IF COL_LENGTH(N'dbo.LICH_SU_TOI_UU', N'ThuatToan') IS NULL
    EXEC(N'ALTER TABLE dbo.LICH_SU_TOI_UU ADD ThuatToan NVARCHAR(20) NULL');
GO
IF COL_LENGTH(N'dbo.LICH_SU_TOI_UU', N'Fitness') IS NULL
    EXEC(N'ALTER TABLE dbo.LICH_SU_TOI_UU ADD Fitness FLOAT NULL');
GO
IF COL_LENGTH(N'dbo.LICH_SU_TOI_UU', N'ThoiGianChay') IS NULL
    EXEC(N'ALTER TABLE dbo.LICH_SU_TOI_UU ADD ThoiGianChay FLOAT NULL');
GO
IF COL_LENGTH(N'dbo.LICH_SU_TOI_UU', N'KichThuocQuanThe') IS NULL
    EXEC(N'ALTER TABLE dbo.LICH_SU_TOI_UU ADD KichThuocQuanThe INT NULL');
GO
IF COL_LENGTH(N'dbo.LICH_SU_TOI_UU', N'SoVongLap') IS NULL
    EXEC(N'ALTER TABLE dbo.LICH_SU_TOI_UU ADD SoVongLap INT NULL');
GO
IF COL_LENGTH(N'dbo.LICH_SU_TOI_UU', N'SoLanChay') IS NULL
    EXEC(N'ALTER TABLE dbo.LICH_SU_TOI_UU ADD SoLanChay INT NULL');
GO
IF COL_LENGTH(N'dbo.LICH_SU_TOI_UU', N'SoDonViChuaXep') IS NULL
    EXEC(N'ALTER TABLE dbo.LICH_SU_TOI_UU ADD SoDonViChuaXep INT NULL');
GO
IF COL_LENGTH(N'dbo.LICH_SU_TOI_UU', N'LaKetQuaHopLe') IS NULL
    EXEC(N'ALTER TABLE dbo.LICH_SU_TOI_UU ADD LaKetQuaHopLe BIT NULL');
GO
IF COL_LENGTH(N'dbo.LICH_SU_TOI_UU', N'NgayTao') IS NULL
    EXEC(N'ALTER TABLE dbo.LICH_SU_TOI_UU ADD NgayTao DATETIME2 NULL');
GO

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
END;
GO
UPDATE dbo.LICH_SU_TOI_UU
SET MaLichSu = NEXT VALUE FOR dbo.Seq_LICH_SU_TOI_UU_MaLichSu
WHERE MaLichSu IS NULL;
GO
IF COLUMNPROPERTY(OBJECT_ID(N'dbo.LICH_SU_TOI_UU'), N'MaLichSu', 'IsIdentity') = 0
   AND NOT EXISTS (
        SELECT 1 FROM sys.default_constraints
        WHERE parent_object_id = OBJECT_ID(N'dbo.LICH_SU_TOI_UU')
          AND name = N'DF_LICH_SU_TOI_UU_MaLichSu'
   )
    ALTER TABLE dbo.LICH_SU_TOI_UU
    ADD CONSTRAINT DF_LICH_SU_TOI_UU_MaLichSu
    DEFAULT (NEXT VALUE FOR dbo.Seq_LICH_SU_TOI_UU_MaLichSu) FOR MaLichSu;
GO

IF OBJECT_ID(N'dbo.KET_QUA_HOI_TU', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.KET_QUA_HOI_TU (
        MaKetQua INT IDENTITY(1,1) NOT NULL PRIMARY KEY,
        MaLichSu INT NOT NULL,
        VongLap INT NOT NULL,
        Fitness FLOAT NOT NULL
    );
END;
GO
IF COL_LENGTH(N'dbo.KET_QUA_HOI_TU', N'MaLichSu') IS NULL
    EXEC(N'ALTER TABLE dbo.KET_QUA_HOI_TU ADD MaLichSu INT NULL');
GO
IF COL_LENGTH(N'dbo.KET_QUA_HOI_TU', N'VongLap') IS NULL
    EXEC(N'ALTER TABLE dbo.KET_QUA_HOI_TU ADD VongLap INT NULL');
GO
IF COL_LENGTH(N'dbo.KET_QUA_HOI_TU', N'Fitness') IS NULL
    EXEC(N'ALTER TABLE dbo.KET_QUA_HOI_TU ADD Fitness FLOAT NULL');
GO
IF COL_LENGTH(N'dbo.KET_QUA_HOI_TU', N'MaKetQua') IS NULL
    EXEC(N'ALTER TABLE dbo.KET_QUA_HOI_TU ADD MaKetQua INT NULL');
GO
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
END;
GO
UPDATE dbo.KET_QUA_HOI_TU
SET MaKetQua = NEXT VALUE FOR dbo.Seq_KET_QUA_HOI_TU_MaKetQua
WHERE MaKetQua IS NULL;
GO
IF COLUMNPROPERTY(OBJECT_ID(N'dbo.KET_QUA_HOI_TU'), N'MaKetQua', 'IsIdentity') = 0
   AND NOT EXISTS (
        SELECT 1 FROM sys.default_constraints
        WHERE parent_object_id = OBJECT_ID(N'dbo.KET_QUA_HOI_TU')
          AND name = N'DF_KET_QUA_HOI_TU_MaKetQua'
   )
    ALTER TABLE dbo.KET_QUA_HOI_TU
    ADD CONSTRAINT DF_KET_QUA_HOI_TU_MaKetQua
    DEFAULT (NEXT VALUE FOR dbo.Seq_KET_QUA_HOI_TU_MaKetQua) FOR MaKetQua;
GO

PRINT N'Đã kiểm tra/cập nhật cấu trúc bảng lịch sử KHA/SMA.';
GO
