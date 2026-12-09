
import pyodbc

SERVER = "LAPTOP-G25FMDK0"
DATABASE = "PastelPlanDB"

def get_connection():
    connection_string = (
        "DRIVER={ODBC Driver 17 for SQL Server};"
        f"SERVER={SERVER};"
        f"DATABASE={DATABASE};"
        "Trusted_Connection=yes;"
    )

    return pyodbc.connect(connection_string)
