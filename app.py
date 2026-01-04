import streamlit as st
import requests
from PIL import Image
from datetime import datetime

# ================= CONFIG =================
API_KEY = "923067189028cf0ed82ae79ce5b5d172"   # <-- put your real key here

st.set_page_config(page_title="LIFINITY", layout="centered")

# ================= SESSION STATE =================
if "weather_data" not in st.session_state:
    st.session_state.weather_data = None

if "show_weather" not in st.session_state:
    st.session_state.show_weather = False

if "show_alerts" not in st.session_state:
    st.session_state.show_alerts = False

if "show_water" not in st.session_state:
    st.session_state.show_water = False

# ================= FUNCTIONS =================
def get_weather(city):
    url = "https://api.openweathermap.org/data/2.5/weather"
    params = {"q": city, "appid": API_KEY, "units": "metric"}
    return requests.get(url, params=params).json()

def food_spoilage(temp, humidity):
    risks = {}
    risks["Milk"] = "High" if temp > 30 or humidity > 80 else "Moderate" if temp > 20 else "Low"
    risks["Cooked Food"] = "High" if temp > 35 else "Moderate" if temp > 25 else "Low"
    risks["Vegetables"] = "High" if humidity > 85 else "Moderate" if humidity > 70 else "Low"
    risks["Stored Water"] = "High" if temp > 40 else "Low"
    return risks

def food_message(level):
    if level == "High":
        return "Consume within 2–4 hours"
    elif level == "Moderate":
        return "Consume within 6–8 hours"
    else:
        return "Safe for now"

def water_detection(temp, humidity, condition):
    if humidity < 30 and temp > 35:
        return "High", "Water shortage likely soon. Arrange tanker immediately."
    elif humidity < 45:
        return "Moderate", "Water levels reducing. Use water carefully."
    else:
        return "Low", "Water supply stable for now."

# ================= UI =================
try:
    logo = Image.open("logo.png")
    st.image(logo, width=200)
except:
    pass

st.title("LIFINITY")
st.subheader("The Saviours")
st.markdown("---")

city = st.text_input("Enter city (e.g., Bengaluru,IN)")

# ================= BUTTONS =================
col1, col2, col3 = st.columns(3)

with col1:
    if st.button("Check Weather"):
        if city:
            data = get_weather(city)
            if str(data.get("cod")) == "200":
                st.session_state.weather_data = data
                st.session_state.show_weather = True
            else:
                st.error("City not found or API issue")

with col2:
    if st.button("Smart Alerts"):
        if st.session_state.weather_data:
            st.session_state.show_alerts = True
        else:
            st.warning("Check weather first")

with col3:
    if st.button("Water Detection"):
        if st.session_state.weather_data:
            st.session_state.show_water = True
        else:
            st.warning("Check weather first")

# ================= WEATHER DISPLAY =================
if st.session_state.show_weather and st.session_state.weather_data:
    data = st.session_state.weather_data
    temp = data["main"]["temp"]
    humidity = data["main"]["humidity"]
    condition = data["weather"][0]["description"]

    st.markdown("## Weather Details")
    st.write("City:", data["name"])
    st.write("Country:", data["sys"]["country"])
    st.write("Temperature:", temp, "°C")
    st.write("Humidity:", humidity, "%")
    st.write("Condition:", condition)

# ================= SMART ALERTS =================
if st.session_state.show_alerts:
    st.markdown("## Smart Spoilage Alerts")
    risks = food_spoilage(temp, humidity)

    for item, level in risks.items():
        st.write(f"{item}: {level} risk → {food_message(level)}")
        if level == "High":
            st.error(f"URGENT: {item} at HIGH RISK")

# ================= WATER DETECTION =================
if st.session_state.show_water:
    st.markdown("## Water Detection System")
    risk, msg = water_detection(temp, humidity, condition)

    if risk == "High":
        st.error(msg)
    elif risk == "Moderate":
        st.warning(msg)
    else:
        st.success(msg)

# ================= FOOTER =================
st.markdown("---")
st.caption("SDG-13 Climate Action | AI-Powered Early Warning System")
