import folium
import os

def generate_map(reminders, current_loc):
    if not current_loc:
        return

    # Start map centered on current_loc (initial fallback)
    lat, lon = current_loc
    m = folium.Map(location=[lat, lon], zoom_start=15, control_scale=True)

    # Reminder zones
    for r in reminders:
        folium.Circle(
            radius=r["radius"],
            location=[r["lat"], r["lon"]],
            popup=f'📍 {r["title"]} ({r["type"]})',
            color="red",
            fill=True,
            fill_opacity=0.3
        ).add_to(m)

        folium.Marker(
            [r["lat"], r["lon"]],
            icon=folium.Icon(color="red", icon="bell"),
            popup=f'{r["title"]} - {r["place"]}'
        ).add_to(m)

    folium.LayerControl().add_to(m)

    # Inject browser geolocation JavaScript with high accuracy + continuous tracking
    m.get_root().html.add_child(folium.Element("""
    <script>
    if (navigator.geolocation) {
        navigator.geolocation.watchPosition(function(pos) {
            var lat = pos.coords.latitude;
            var lon = pos.coords.longitude;
            var acc = pos.coords.accuracy; // accuracy in meters

            // Remove old markers if needed
            if (window.liveMarker) {
                window.map.removeLayer(window.liveMarker);
                window.map.removeLayer(window.accCircle);
            }

            // Add live location marker with accuracy circle
            window.liveMarker = L.marker([lat, lon]).addTo(window.map)
                .bindPopup("📍 Your Live Location<br>Accuracy: " + acc.toFixed(1) + " m").openPopup();

            window.accCircle = L.circle([lat, lon], {
                radius: acc,
                color: 'blue',
                fillColor: '#30f',
                fillOpacity: 0.2
            }).addTo(window.map);

            // Always re-center map on live location
            window.map.setView([lat, lon], 16);
        }, function(err) {
            console.log("Geolocation error:", err);
        }, { enableHighAccuracy: true, maximumAge: 0 });
    } else {
        alert("Geolocation not supported by this browser.");
    }
    </script>
    """))

    # Save map.html
    map_file = os.path.abspath("map.html")
    m.save(map_file)
    print("Map saved at:", map_file)