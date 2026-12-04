"""Application pages and API routes."""
import os
import mysql.connector
from flask import Blueprint, current_app, jsonify, render_template, request, session
from auth import admin_required
from database import get_db, rows_as_dict
from status import update_statuses

bp = Blueprint("main", __name__)
ADMIN_USERNAME = os.getenv("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "admin123")

@bp.get("/")
def home():
    return render_template("index.html")

@bp.get("/api/flights")
def flights():
    conn = get_db()
    try:
        cur = conn.cursor()
        update_statuses(cur)
        conn.commit()
        search = request.args.get("q", "").strip()
        sql = """SELECT flight_id, flight_number, airline, source, destination,
                 departure_time, arrival_time, status, last_status_update
                 FROM flights"""
        params = []
        if search:
            like = f"%{search}%"
            sql += """ WHERE flight_number LIKE %s OR airline LIKE %s
                       OR source LIKE %s OR destination LIKE %s OR status LIKE %s"""
            params = [like] * 5
        sql += " ORDER BY departure_time"
        cur.execute(sql, params)
        data = rows_as_dict(cur)
        for item in data:
            for key in ("departure_time", "arrival_time", "last_status_update"):
                item[key] = item[key].strftime("%Y-%m-%d %H:%M:%S") if item[key] else None
        return jsonify(data)
    finally:
        conn.close()

@bp.post("/api/login")
def login():
    data = request.get_json() or {}
    if data.get("username") == ADMIN_USERNAME and data.get("password") == ADMIN_PASSWORD:
        session["admin"] = True
        return jsonify({"message": "Login successful."})
    return jsonify({"error": "Invalid username or password."}), 401

@bp.post("/api/logout")
def logout():
    session.clear()
    return jsonify({"message": "Logged out."})

@bp.get("/api/session")
def session_status():
    return jsonify({"admin": bool(session.get("admin"))})

@bp.route("/api/flights", methods=["POST"])
@admin_required
def add_flight():
    d = request.get_json() or {}
    required = ["flight_number", "airline", "source", "destination", "departure_time", "arrival_time"]
    if any(not str(d.get(k, "")).strip() for k in required):
        return jsonify({"error": "Please complete all flight fields."}), 400
    conn = get_db()
    try:
        cur = conn.cursor()
        cur.execute("""INSERT INTO flights
            (flight_number, airline, source, destination, departure_time, arrival_time)
            VALUES (%s,%s,%s,%s,%s,%s)""",
            tuple(d[k] for k in required))
        conn.commit()
        return jsonify({"message": "Flight added successfully.", "id": cur.lastrowid}), 201
    except mysql.connector.IntegrityError:
        return jsonify({"error": "That flight number already exists."}), 409
    finally:
        conn.close()

@bp.put("/api/flights/<int:fid>")
@admin_required
def edit_flight(fid):
    d = request.get_json() or {}
    fields = ["flight_number", "airline", "source", "destination", "departure_time", "arrival_time"]
    updates = [(k, d[k]) for k in fields if k in d]
    if not updates:
        return jsonify({"error": "No changes were provided."}), 400
    conn = get_db()
    try:
        cur = conn.cursor()
        cur.execute("UPDATE flights SET " + ", ".join(f"{k}=%s" for k, _ in updates) +
                    ", last_status_update=NOW() WHERE flight_id=%s",
                    [v for _, v in updates] + [fid])
        conn.commit()
        if cur.rowcount == 0:
            return jsonify({"error": "Flight not found."}), 404
        return jsonify({"message": "Flight updated successfully."})
    finally:
        conn.close()

@bp.delete("/api/flights/<int:fid>")
@admin_required
def remove_flight(fid):
    conn = get_db()
    try:
        cur = conn.cursor()
        cur.execute("DELETE FROM flights WHERE flight_id=%s", (fid,))
        conn.commit()
        if cur.rowcount == 0:
            return jsonify({"error": "Flight not found."}), 404
        return jsonify({"message": "Flight deleted. Related passenger records are also removed."})
    finally:
        conn.close()

@bp.get("/api/passengers")
@admin_required
def passengers():
    conn = get_db()
    try:
        cur = conn.cursor(dictionary=True)
        update_statuses(cur)
        conn.commit()
        cur.execute("""SELECT p.passenger_id, p.name, p.flight_id, f.flight_number,
            p.email, p.phone, p.seat_number, p.status, p.last_status_update
            FROM passengers p JOIN flights f ON p.flight_id=f.flight_id
            ORDER BY p.passenger_id""")
        data = cur.fetchall()
        for item in data:
            item["last_status_update"] = item["last_status_update"].strftime("%Y-%m-%d %H:%M:%S") if item["last_status_update"] else None
        return jsonify(data)
    finally:
        conn.close()

@bp.post("/api/passengers")
@admin_required
def add_passenger():
    d = request.get_json() or {}
    if not d.get("flight_id") or not str(d.get("name", "")).strip():
        return jsonify({"error": "Flight ID and passenger name are required."}), 400
    conn = get_db()
    try:
        cur = conn.cursor()
        cur.execute("""INSERT INTO passengers (flight_id,name,email,phone,seat_number)
                       VALUES (%s,%s,%s,%s,%s)""",
                    (d["flight_id"], d["name"], d.get("email"), d.get("phone"), d.get("seat_number")))
        conn.commit()
        return jsonify({"message": "Passenger added successfully.", "id": cur.lastrowid}), 201
    except mysql.connector.IntegrityError:
        return jsonify({"error": "The selected flight does not exist."}), 400
    finally:
        conn.close()

@bp.put("/api/passengers/<int:pid>")
@admin_required
def edit_passenger(pid):
    d = request.get_json() or {}
    fields = ["name", "email", "phone", "seat_number", "flight_id"]
    updates = [(k, d[k]) for k in fields if k in d]
    if not updates:
        return jsonify({"error": "No changes were provided."}), 400
    conn = get_db()
    try:
        cur = conn.cursor()
        cur.execute("UPDATE passengers SET " + ", ".join(f"{k}=%s" for k, _ in updates) +
                    ", last_status_update=NOW() WHERE passenger_id=%s",
                    [v for _, v in updates] + [pid])
        conn.commit()
        if cur.rowcount == 0:
            return jsonify({"error": "Passenger not found or no values changed."}), 404
        return jsonify({"message": "Passenger updated successfully."})
    finally:
        conn.close()

@bp.delete("/api/passengers/<int:pid>")
@admin_required
def remove_passenger(pid):
    conn = get_db()
    try:
        cur = conn.cursor()
        cur.execute("DELETE FROM passengers WHERE passenger_id=%s", (pid,))
        conn.commit()
        if cur.rowcount == 0:
            return jsonify({"error": "Passenger not found."}), 404
        return jsonify({"message": "Passenger deleted successfully."})
    finally:
        conn.close()

