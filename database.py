# ============================================================
# VEHICLE PRICE PREDICTION SYSTEM
# DATABASE FUNCTIONS
# ============================================================

import sqlite3
from datetime import datetime


DATABASE_NAME = "vehicle.db"


# ============================================================
# DATABASE CONNECTION
# ============================================================

def get_time():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def connect():

    conn = sqlite3.connect(
        DATABASE_NAME,
        timeout=10
    )

    conn.row_factory = sqlite3.Row

    return conn


# ============================================================
# CREATE TABLES
# ============================================================

def create_tables():

    conn = connect()

    try:

        cur = conn.cursor()

        # USERS TABLE
        cur.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                Username TEXT UNIQUE NOT NULL,
                Password TEXT NOT NULL,
                Role TEXT NOT NULL DEFAULT 'User',
                Created_At TEXT NOT NULL
            )
        """)


        # PREDICTIONS TABLE
        cur.execute("""
            CREATE TABLE IF NOT EXISTS predictions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                Username TEXT NOT NULL,
                Brand TEXT NOT NULL,
                Model TEXT NOT NULL,
                Year INTEGER NOT NULL,
                Predicted_Price REAL NOT NULL,
                Prediction_Date TEXT NOT NULL
            )
        """)


        # LOGIN ACTIVITY TABLE
        cur.execute("""
            CREATE TABLE IF NOT EXISTS login_activity (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                Username TEXT UNIQUE NOT NULL,
                Login_Time TEXT,
                Last_Active TEXT,
                Status TEXT DEFAULT 'Offline'
            )
        """)


        # SYSTEM STATUS TABLE
        cur.execute("""
            CREATE TABLE IF NOT EXISTS system_status (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                Component TEXT UNIQUE NOT NULL,
                Status TEXT NOT NULL,
                Updated_At TEXT NOT NULL
            )
        """)


        conn.commit()

    finally:
        conn.close()


# Create tables automatically
create_tables()


# ============================================================
# USER FUNCTIONS
# ============================================================

def add_user(username, password, role="User"):

    username = str(username).strip()

    if not username:
        return False

    conn = connect()

    try:

        conn.execute("""
            INSERT INTO users
            (Username, Password, Role, Created_At)
            VALUES (?, ?, ?, ?)
        """, (
            username,
            password,
            role,
            get_time()
        ))

        conn.commit()

        return True

    except sqlite3.IntegrityError:
        return False

    finally:
        conn.close()


def get_user(username, password):

    conn = connect()

    try:

        row = conn.execute("""
            SELECT *
            FROM users
            WHERE LOWER(Username) = LOWER(?)
            AND Password = ?
        """, (
            str(username).strip(),
            password
        )).fetchone()

        return dict(row) if row else None

    finally:
        conn.close()


def get_all_users():

    conn = connect()

    try:

        rows = conn.execute("""
            SELECT
                id,
                Username,
                Role,
                Created_At
            FROM users
            ORDER BY id DESC
        """).fetchall()

        return [
            dict(row)
            for row in rows
        ]

    finally:
        conn.close()


def delete_user(username):

    username = str(username).strip()

    # Safety: Default admin cannot be deleted
    if username.lower() == "admin":
        return False

    conn = connect()

    try:

        # Delete user's predictions
        conn.execute("""
            DELETE FROM predictions
            WHERE LOWER(Username) = LOWER(?)
        """, (
            username,
        ))


        # Delete user's login activity
        conn.execute("""
            DELETE FROM login_activity
            WHERE LOWER(Username) = LOWER(?)
        """, (
            username,
        ))


        # Delete user
        cur = conn.execute("""
            DELETE FROM users
            WHERE LOWER(Username) = LOWER(?)
        """, (
            username,
        ))

        conn.commit()

        return cur.rowcount > 0

    finally:
        conn.close()


# ============================================================
# LOGIN ACTIVITY FUNCTIONS
# ============================================================

def record_login(username):

    conn = connect()

    try:

        now = get_time()

        conn.execute("""
            INSERT INTO login_activity
            (
                Username,
                Login_Time,
                Last_Active,
                Status
            )
            VALUES (?, ?, ?, 'Active')

            ON CONFLICT(Username)
            DO UPDATE SET
                Login_Time = excluded.Login_Time,
                Last_Active = excluded.Last_Active,
                Status = 'Active'
        """, (
            username,
            now,
            now
        ))

        conn.commit()

        return True

    finally:
        conn.close()


def update_last_active(username):

    conn = connect()

    try:

        cur = conn.execute("""
            UPDATE login_activity
            SET
                Last_Active = ?,
                Status = 'Active'
            WHERE LOWER(Username) = LOWER(?)
        """, (
            get_time(),
            username
        ))

        conn.commit()

        return cur.rowcount > 0

    finally:
        conn.close()


def record_logout(username):

    conn = connect()

    try:

        cur = conn.execute("""
            UPDATE login_activity
            SET
                Last_Active = ?,
                Status = 'Offline'
            WHERE LOWER(Username) = LOWER(?)
        """, (
            get_time(),
            username
        ))

        conn.commit()

        return cur.rowcount > 0

    finally:
        conn.close()


def get_login_activity():

    conn = connect()

    try:

        rows = conn.execute("""
            SELECT
                Username,
                Login_Time,
                Last_Active,
                Status
            FROM login_activity
            ORDER BY
                CASE
                    WHEN Status = 'Active' THEN 0
                    ELSE 1
                END,
                Last_Active DESC
        """).fetchall()

        return [
            dict(row)
            for row in rows
        ]

    finally:
        conn.close()


# ============================================================
# PREDICTION FUNCTIONS
# ============================================================

def insert_prediction(
    username,
    brand,
    model,
    year,
    price
):

    conn = connect()

    try:

        conn.execute("""
            INSERT INTO predictions
            (
                Username,
                Brand,
                Model,
                Year,
                Predicted_Price,
                Prediction_Date
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            str(username).strip(),
            str(brand).strip(),
            str(model).strip(),
            int(year),
            float(price),
            get_time()
        ))

        conn.commit()

        return True

    finally:
        conn.close()


def get_user_predictions(username):

    conn = connect()

    try:

        rows = conn.execute("""
            SELECT *
            FROM predictions
            WHERE LOWER(Username) = LOWER(?)
            ORDER BY id DESC
        """, (
            str(username).strip(),
        )).fetchall()

        return [
            dict(row)
            for row in rows
        ]

    finally:
        conn.close()


def search_predictions(username=""):

    conn = connect()

    try:

        username = str(username).strip()

        if username:

            rows = conn.execute("""
                SELECT *
                FROM predictions
                WHERE LOWER(Username)
                LIKE LOWER(?)
                ORDER BY id DESC
            """, (
                f"%{username}%",
            )).fetchall()

        else:

            rows = conn.execute("""
                SELECT *
                FROM predictions
                ORDER BY id DESC
            """).fetchall()


        return [
            dict(row)
            for row in rows
        ]

    finally:
        conn.close()


def update_prediction(record_id, price):

    conn = connect()

    try:

        cur = conn.execute("""
            UPDATE predictions
            SET Predicted_Price = ?
            WHERE id = ?
        """, (
            float(price),
            int(record_id)
        ))

        conn.commit()

        return cur.rowcount > 0

    finally:
        conn.close()


def delete_prediction(record_id):

    conn = connect()

    try:

        cur = conn.execute("""
            DELETE FROM predictions
            WHERE id = ?
        """, (
            int(record_id),
        ))

        conn.commit()

        return cur.rowcount > 0

    finally:
        conn.close()


# ============================================================
# PREDICTION STATISTICS
# ============================================================

def get_prediction_statistics():

    conn = connect()

    try:

        row = conn.execute("""
            SELECT

                COUNT(*) AS total_predictions,

                COALESCE(
                    AVG(Predicted_Price),
                    0
                ) AS average_price,

                COALESCE(
                    MAX(Predicted_Price),
                    0
                ) AS highest_price,

                COALESCE(
                    MIN(Predicted_Price),
                    0
                ) AS lowest_price

            FROM predictions
        """).fetchone()

        return dict(row)

    finally:
        conn.close()


def get_predictions_by_brand():

    conn = connect()

    try:

        rows = conn.execute("""
            SELECT
                Brand,
                COUNT(*) AS prediction_count
            FROM predictions
            GROUP BY Brand
            ORDER BY prediction_count DESC
        """).fetchall()

        return [
            dict(row)
            for row in rows
        ]

    finally:
        conn.close()


def get_predictions_over_time():

    conn = connect()

    try:

        rows = conn.execute("""
            SELECT
                DATE(Prediction_Date)
                AS Prediction_Date,

                COUNT(*)
                AS prediction_count

            FROM predictions

            GROUP BY DATE(Prediction_Date)

            ORDER BY Prediction_Date
        """).fetchall()

        return [
            dict(row)
            for row in rows
        ]

    finally:
        conn.close()


def get_price_distribution():

    conn = connect()

    try:

        rows = conn.execute("""
            SELECT Predicted_Price
            FROM predictions
            ORDER BY Predicted_Price
        """).fetchall()

        return [
            float(row["Predicted_Price"])
            for row in rows
        ]

    finally:
        conn.close()


# ============================================================
# SYSTEM STATUS
# ============================================================

def update_system_status(component, status):

    conn = connect()

    try:

        conn.execute("""
            INSERT INTO system_status
            (
                Component,
                Status,
                Updated_At
            )
            VALUES (?, ?, ?)

            ON CONFLICT(Component)
            DO UPDATE SET
                Status = excluded.Status,
                Updated_At = excluded.Updated_At
        """, (
            component,
            status,
            get_time()
        ))

        conn.commit()

        return True

    finally:
        conn.close()


def get_system_status():

    conn = connect()

    try:

        rows = conn.execute("""
            SELECT
                Component,
                Status,
                Updated_At
            FROM system_status
            ORDER BY Component
        """).fetchall()

        return [
            dict(row)
            for row in rows
        ]

    finally:
        conn.close()