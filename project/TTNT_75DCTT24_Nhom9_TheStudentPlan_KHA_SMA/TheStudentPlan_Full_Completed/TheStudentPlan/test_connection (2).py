
import pyodbc

# Thong tin ket noi SQL Server
connection_string = (
    "DRIVER={ODBC Driver 17 for SQL Server};"
    "SERVER=LAPTOP-G25FMDK0;"
    "DATABASE=PastelPlanDB;"
    "Trusted_Connection=yes;"
)

try:
    # Ket noi SQL Server
    conn = pyodbc.connect(connection_string)

    print("KET NOI SQL SERVER THANH CONG!")

    # Kiem tra ten database
    cursor = conn.cursor()
    cursor.execute("SELECT DB_NAME()")

    database_name = cursor.fetchone()[0]

    print("Database dang ket noi:", database_name)

    # Kiem tra danh sach bang
    cursor.execute("""
        SELECT TABLE_NAME
        FROM INFORMATION_SCHEMA.TABLES
        WHERE TABLE_TYPE = 'BASE TABLE'
        ORDER BY TABLE_NAME
    """)

    print("\nDANH SACH CAC BANG:")

    for row in cursor.fetchall():
        print("-", row[0])

    conn.close()

except Exception as e:
    print("KET NOI THAT BAI!")
    print("Chi tiet loi:", e)
