# Purpose of this file it to delete all records from every table in memory.db while preserving the database structure.
# DO NOT USE IT ON REGULAR BASIS UNLESS NEEDED

import sqlite3
import shutil
import os

DB_FILE = "memory.db"
BACKUP_FILE = "memory_backup.db"

# Step 1: Check database exists
if not os.path.exists(DB_FILE):
    print("Database file not found!")
    exit()

# Step 2: Create backup
shutil.copy2(DB_FILE, BACKUP_FILE)
print("Backup created successfully!")

# Step 3: Connect to database
conn = sqlite3.connect(DB_FILE)
cursor = conn.cursor()

try:
    # Step 4: Disable foreign key checks temporarily
    cursor.execute("PRAGMA foreign_keys = OFF")

    # Step 5: Get all table names
    cursor.execute("""
        SELECT name FROM sqlite_master
        WHERE type = 'table'
        AND name NOT LIKE 'sqlite_%'
    """)

    tables = cursor.fetchall()

    # Step 6: Delete records from every table
    for table in tables:
        table_name = table[0]

        cursor.execute(f'DELETE FROM "{table_name}"')

        print(f"Cleared table: {table_name}")

    # Step 7: Reset auto-increment counters
    cursor.execute("DELETE FROM sqlite_sequence")

    # Step 8: Commit changes
    conn.commit()

    print("\nAll records deleted successfully!")
    print("Database structure remains intact.")

except Exception as e:
    conn.rollback()
    print("Error:", e)

finally:
    conn.close()
