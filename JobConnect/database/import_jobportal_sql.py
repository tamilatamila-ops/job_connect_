import os
import subprocess

# Path to generated SQL file
SQL_FILE = os.path.abspath("jobportal_consistent.sql")

# MySQL credentials (edit as needed)
MYSQL_USER = "root"
MYSQL_PASSWORD = "8778"  # Set your password if needed
MYSQL_HOST = "localhost"
MYSQL_DB = "jobportal"

# Command to import SQL file
command = [
    "mysql",
    f"-u{MYSQL_USER}",
]
if MYSQL_PASSWORD:
    command.append(f"-p{MYSQL_PASSWORD}")
command += [
    f"-h{MYSQL_HOST}",
    MYSQL_DB
]

print(f"Importing {SQL_FILE} into MySQL database '{MYSQL_DB}'...")

with open(SQL_FILE, "r", encoding="utf-8") as sqlfile:
    result = subprocess.run(command, stdin=sqlfile)
    if result.returncode == 0:
        print("Database import successful!")
    else:
        print("Database import failed. Check your MySQL credentials and server status.")
