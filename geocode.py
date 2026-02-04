from geopy.geocoders import Nominatim

def get_coordinates(place_name):
    try:
        geolocator = Nominatim(user_agent="location_reminder_app")
        location = geolocator.geocode(place_name)
        if location:
            return (location.latitude, location.longitude)
        return None
    except Exception as e:
        print("Geocode error:", e)
        return None