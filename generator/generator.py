#!/usr/bin/env python3
import os
import time
import random
import psycopg2
from psycopg2.extras import execute_values

PGHOST = os.getenv("PGHOST", "db")
PGPORT = int(os.getenv("PGPORT", 5432))
PGUSER = os.getenv("PGUSER", "fitness_user")
PGPASSWORD = os.getenv("PGPASSWORD", "fitness_pass")
PGDATABASE = os.getenv("PGDATABASE", "fitness")

def wait_for_db(retries=60, delay=2):
    for i in range(retries):
        try:
            conn = psycopg2.connect(host=PGHOST, port=PGPORT, user=PGUSER, password=PGPASSWORD, dbname=PGDATABASE)
            conn.close()
            print("Postgres is ready")
            return True
        except Exception as e:
            print(f"Waiting for Postgres ({i+1}/{retries}): {e}")
            time.sleep(delay)
    raise SystemExit("Postgres not available, exiting.")

def get_existing_ids(conn, table):
    with conn.cursor() as cur:
        cur.execute(f"SELECT id FROM {table};")
        rows = cur.fetchall()
    return [r[0] for r in rows]

def generate_row(user_id, activity_id):
    # realistic generation depending on activity
    if activity_id == 1:  # Walking
        steps = random.randint(20, 200)    # per event
        heart_rate = random.randint(60, 100)
        calories = random.randint(1, 10)
    elif activity_id == 2:  # Running
        steps = random.randint(100, 1000)
        heart_rate = random.randint(120, 180)
        calories = random.randint(10, 50)
    else:  # Cycling
        steps = 0
        heart_rate = random.randint(80, 150)
        calories = random.randint(5, 40)
    return (user_id, activity_id, steps, heart_rate, calories)

def main():
    wait_for_db()
    conn = psycopg2.connect(host=PGHOST, port=PGPORT, user=PGUSER, password=PGPASSWORD, dbname=PGDATABASE)
    conn.autocommit = True

    # cache existing user ids and activity ids
    users = get_existing_ids(conn, "users")
    activities = get_existing_ids(conn, "activity_types")
    if not users or not activities:
        print("No users or activity_types in DB. Exiting.")
        return

    print("Starting data generation loop. Press Ctrl+C to stop.")
    try:
        while True:
            # choose random user and activity
            user_id = random.choice(users)
            activity_id = random.choice(activities)
            row = generate_row(user_id, activity_id)
            with conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO fitness_data (user_id, activity_type, steps, heart_rate, calories) VALUES (%s,%s,%s,%s,%s)",
                    row
                )
            # sleep 1 second
            time.sleep(1)
    except KeyboardInterrupt:
        print("Generator stopped by user.")
    finally:
        conn.close()

if __name__ == "__main__":
    main()
