# import streamlit as st
# import os
# import socket
# import threading
# import qrcode
# from io import BytesIO
# from streamlit_autorefresh import st_autorefresh

# from geocode import get_coordinates
# from gps import get_current_location
# from map_preview import generate_map
# from reminder_manager import add_reminder, reminders, start_tracking

# # ---------------- Streamlit App Setup ----------------
# st.set_page_config(page_title="📍 Location-Based Reminder", layout="wide")

# st.title("📍 Location-Based Reminder")

# # Auto-refresh every 10 seconds
# st_autorefresh(interval=10000, key="maprefresh")

# # ---------------- Sidebar GPS Info ----------------
# st.sidebar.subheader("📡 Current GPS Location")
# try:
#     loc = get_current_location()
#     st.sidebar.write(f"Lat: {loc[0]}, Lon: {loc[1]}")
# except Exception as e:
#     st.sidebar.error(f"GPS Error: {e}")

# # ---------------- Layout ----------------
# col1, col2 = st.columns([1, 2])

# with col1:
#     st.subheader("➕ Create Reminder")
#     with st.form("reminder_form"):
#         title = st.text_input("Reminder Title")
#         place = st.text_input("Place / Area Name")
#         radius = st.number_input("Radius (meters)", min_value=10.0, step=10.0)
#         trigger_type = st.radio("Trigger Type", ["ENTER", "EXIT"])
#         submitted = st.form_submit_button("Add Reminder")

#         if submitted:
#             if not title or not radius:
#                 st.warning("Fill all fields")
#             else:
#                 coords = get_coordinates(place)
#                 if not coords:
#                     st.error("Place not found")
#                 else:
#                     reminder = {
#                         "title": title,
#                         "place": place,
#                         "lat": coords[0],
#                         "lon": coords[1],
#                         "radius": radius,
#                         "type": trigger_type,
#                         "inside": False
#                     }
#                     add_reminder(reminder)
#                     st.success(f"Added: {title} - {place} ({trigger_type})")
#                     st.write("Reminder added:", reminder)

#                     # Update map
#                     current_loc = get_current_location()
#                     generate_map(reminders, current_loc)

# with col2:
#     st.subheader("🗺 Map Preview")
#     if os.path.exists("map.html"):
#         with open("map.html", "r", encoding="utf-8") as f:
#             st.components.v1.html(f.read(), height=500)
#     else:
#         st.info("Map not generated yet.")

# # ---------------- Active Reminders ----------------
# st.subheader("📌 Active Reminders")
# if reminders:
#     for r in reminders:
#         st.write(f'• {r["title"]} - {r["place"]} ({r["type"]})')
# else:
#     st.info("No active reminders yet.")

# # Clear reminders option
# if st.button("❌ Clear All Reminders"):
#     reminders.clear()
#     st.success("All reminders cleared")

# # ---------------- Mobile Access ----------------
# st.sidebar.subheader("📱 Mobile Access")
# hostname = socket.gethostname()
# local_ip = socket.gethostbyname(hostname)
# url = f"http://{local_ip}:8501"

# # Generate QR code
# qr = qrcode.make(url)
# buf = BytesIO()
# qr.save(buf, format="PNG")
# st.sidebar.image(buf.getvalue(), caption="Scan to open on mobile")

# st.sidebar.info(f"Or open manually:\n\n{url}\n\n(PC and mobile must be on same Wi-Fi)")

# # ---------------- Start Tracking Thread ----------------
# threading.Thread(target=start_tracking, daemon=True).start()

import streamlit as st
import threading
import qrcode
from io import BytesIO
from streamlit_autorefresh import st_autorefresh
import folium
from streamlit_folium import st_folium

# Local modules
from geocode import get_coordinates
from gps import get_current_location
from reminder_manager import add_reminder, reminders, start_tracking

# ---------------- Streamlit App Setup ----------------
st.set_page_config(page_title="📍 Location-Based Reminder", layout="wide")
st.title("📍 Location-Based Reminder")

# Auto-refresh every 10 seconds
st_autorefresh(interval=10000, key="maprefresh")

# ---------------- Sidebar GPS Info ----------------
st.sidebar.subheader("📡 Current GPS Location")
try:
    loc = get_current_location()
    st.sidebar.write(f"Lat: {loc[0]}, Lon: {loc[1]}")
except Exception as e:
    st.sidebar.error(f"GPS Error: {e}")
    loc = [11.341, 77.7172]  # fallback center

# ---------------- Layout ----------------
col1, col2 = st.columns([1, 2])

with col1:
    st.subheader("➕ Create Reminder")
    with st.form("reminder_form"):
        title = st.text_input("Reminder Title")
        place = st.text_input("Place / Area Name")
        radius = st.number_input("Radius (meters)", min_value=10.0, step=10.0)
        trigger_type = st.radio("Trigger Type", ["ENTER", "EXIT"])
        submitted = st.form_submit_button("Add Reminder")

        if submitted:
            if not title or not radius:
                st.warning("Fill all fields")
            else:
                coords = get_coordinates(place)
                if not coords:
                    st.error("Place not found")
                else:
                    reminder = {
                        "title": title,
                        "place": place,
                        "lat": coords[0],
                        "lon": coords[1],
                        "radius": radius,
                        "type": trigger_type,
                        "inside": False
                    }
                    add_reminder(reminder)
                    st.success(f"Added: {title} - {place} ({trigger_type})")
                    st.write("Reminder added:", reminder)

with col2:
    st.subheader("🗺 Map Preview")

    # Generate map dynamically with folium
    m = folium.Map(location=loc, zoom_start=15)

    # Add reminders as circles + markers
    for r in reminders:
        folium.Circle(
            location=[r["lat"], r["lon"]],
            radius=r["radius"],
            popup=f'{r["title"]} ({r["type"]})',
            color="red",
            fill=True,
            fill_opacity=0.3
        ).add_to(m)

        folium.Marker(
            location=[r["lat"], r["lon"]],
            popup=f'{r["title"]} - {r["place"]}',
            icon=folium.Icon(color="red", icon="bell", prefix="glyphicon")
        ).add_to(m)

    st_folium(m, width=700, height=500)

# ---------------- Active Reminders ----------------
st.subheader("📌 Active Reminders")
if reminders:
    for r in reminders:
        st.write(f'• {r["title"]} - {r["place"]} ({r["type"]})')
else:
    st.info("No active reminders yet.")

# Clear reminders option
if st.button("❌ Clear All Reminders"):
    reminders.clear()
    st.success("All reminders cleared")

# ---------------- Mobile Access ----------------
st.sidebar.subheader("📱 Mobile Access")
cloud_url = "https://your-app-name.streamlit.app"  # replace with actual Streamlit Cloud URL

# Generate QR code
qr = qrcode.make(cloud_url)
buf = BytesIO()
qr.save(buf, format="PNG")
st.sidebar.image(buf.getvalue(), caption="Scan to open on mobile")

st.sidebar.info(f"Or open manually:\n\n{cloud_url}")

# ---------------- Start Tracking Thread ----------------
threading.Thread(target=start_tracking, daemon=True).start()