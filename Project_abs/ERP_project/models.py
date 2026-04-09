from db import get_connection

def create_table():
    conn = get_connection()
    cursor = conn.cursor()

    # STUDENTS TABLE
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS students (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id TEXT UNIQUE,
        name TEXT NOT NULL,
        roll_number TEXT,
        mobile TEXT,
        email TEXT,
        semester INTEGER,
        academic_year TEXT
    )
    """)

    # ATTENDANCE TABLE
    cursor.execute("""
CREATE TABLE IF NOT EXISTS attendance (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    semester INTEGER,
    date TEXT,
    present_count INTEGER
)
""")

    conn.commit()
    conn.close()