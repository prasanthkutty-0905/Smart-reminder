import time
from plyer import notification
import winsound   # Windows beep sound
from gps import get_current_location
from distance import get_distance

# ---------------- Reminders ----------------
reminders = []

BUFFER = 30  # meters

def add_reminder(reminder):
    reminders.append(reminder)

def notify(reminder):
    # Popup notification
    notification.notify(
        title="📍 Location Reminder",
        message=f'{reminder["title"]}\n{reminder["place"]}',
        timeout=5
    )
    # Default audio alert (beep)
    winsound.Beep(1000, 500)   # 1000 Hz, 0.5 sec

def start_tracking():
    while True:
        location = get_current_location()
        if location:
            clat, clon = location
            for r in reminders:
                dist = get_distance(clat, clon, r["lat"], r["lon"])

                if dist <= r["radius"]:
                    if not r["inside"] and r["type"] == "ENTER":
                        notify(r)
                    r["inside"] = True
                elif dist > r["radius"] + BUFFER:
                    if r["inside"] and r["type"] == "EXIT":
                        notify(r)
                    r["inside"] = False
        time.sleep(5)