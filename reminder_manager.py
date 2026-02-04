import time
import platform
from plyer import notification
from gps import get_current_location
from distance import get_distance

# ---------------- Reminders ----------------
reminders = []

BUFFER = 30  # meters

# Conditional import for winsound (Windows only)
if platform.system() == "Windows":
    import winsound

def add_reminder(reminder):
    reminders.append(reminder)

def notify(reminder):
    # Popup notification (works locally, but not on Streamlit Cloud)
    try:
        notification.notify(
            title="📍 Location Reminder",
            message=f'{reminder["title"]}\n{reminder["place"]}',
            timeout=5
        )
    except Exception as e:
        print(f"Notification error: {e}")

    # Default audio alert (beep) - only on Windows
    if platform.system() == "Windows":
        winsound.Beep(1000, 500)   # 1000 Hz, 0.5 sec
    else:
        # Fallback for non-Windows (e.g., Streamlit Cloud)
        print("Beep! Reminder triggered:", reminder["title"])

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