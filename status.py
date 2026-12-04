"""Automatic flight and passenger status updates."""
from datetime import datetime, timedelta

def update_statuses(cursor):
    """Apply the status timing rules described in the project report."""
    now = datetime.now()
    cursor.execute("SELECT flight_id, departure_time, arrival_time, status FROM flights")
    for fid, dep, arr, old_status in cursor.fetchall():
        if not dep or not arr:
            continue
        if now < dep - timedelta(minutes=30):
            new_status = "Scheduled"
        elif dep - timedelta(minutes=30) <= now <= dep:
            new_status = "Departing Soon"
        elif dep < now < arr:
            new_status = "In Air"
        else:
            new_status = "Arrived"
        if new_status != old_status:
            cursor.execute(
                "UPDATE flights SET status=%s, last_status_update=NOW() WHERE flight_id=%s",
                (new_status, fid),
            )

    cursor.execute("""
        SELECT p.passenger_id, f.departure_time, p.status
        FROM passengers p JOIN flights f ON p.flight_id=f.flight_id
    """)
    for pid, dep, old_status in cursor.fetchall():
        if not dep:
            continue
        seconds = (dep - now).total_seconds()
        if seconds > 7200:
            new_status = "Not Checked-in"
        elif seconds > 0:
            new_status = "Checked-in"
        else:
            new_status = "Boarded"
        if new_status != old_status:
            cursor.execute(
                "UPDATE passengers SET status=%s, last_status_update=NOW() WHERE passenger_id=%s",
                (new_status, pid),
            )
