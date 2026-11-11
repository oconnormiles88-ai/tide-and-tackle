# conditions.py
# grabs tides and weather from free APIs, figures out the moon phase,
# and turns it all into a simple fishing score
import datetime as dt
import math

import pandas as pd
import requests
import streamlit as st

NOAA_URL = "https://api.tidesandcurrents.noaa.gov/api/prod/datagetter"
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"
MARINE_URL = "https://marine-api.open-meteo.com/v1/marine"


@st.cache_data(ttl=3600)
def get_tide_extremes(station, day):
    # high and low tides from NOAA. grab a day on each side so the curve covers all of today
    params = {
        "product": "predictions",
        "application": "TideAndTackle",
        "begin_date": (day - dt.timedelta(days=1)).strftime("%Y%m%d"),
        "end_date": (day + dt.timedelta(days=1)).strftime("%Y%m%d"),
        "datum": "MLLW",
        "station": station,
        "time_zone": "lst_ldt",
        "units": "english",
        "interval": "hilo",
        "format": "json",
    }
    data = requests.get(NOAA_URL, params=params, timeout=15).json()
    if "predictions" not in data:
        raise ValueError(f"No tide predictions for station {station}")
    tides = pd.DataFrame(data["predictions"])
    tides["time"] = pd.to_datetime(tides["t"])
    tides["height"] = tides["v"].astype(float)
    tides["type"] = tides["type"].map({"H": "High", "L": "Low"})
    return tides[["time", "height", "type"]]


def build_tide_curve(extremes, day):
    # NOAA only gives the highs and lows, so this connects them with a smooth wave (cosine curve)
    points = []
    rows = extremes.to_dict("records")
    for start, end in zip(rows, rows[1:]):
        steps = int((end["time"] - start["time"]).total_seconds() // 600)  # one point every 10 min
        for i in range(steps):
            frac = i / steps
            height = start["height"] + (end["height"] - start["height"]) * (1 - math.cos(math.pi * frac)) / 2
            points.append({"time": start["time"] + dt.timedelta(minutes=10 * i), "height": height})

    curve = pd.DataFrame(points)
    return curve[curve["time"].dt.date == day]


@st.cache_data(ttl=1800)
def get_weather(lat, lon, day):
    # hourly wind, temp, and rain chance for the day, plus sunrise and sunset
    params = {
        "latitude": lat,
        "longitude": lon,
        "hourly": "temperature_2m,wind_speed_10m,wind_gusts_10m,wind_direction_10m,precipitation_probability",
        "daily": "sunrise,sunset",
        "temperature_unit": "fahrenheit",
        "wind_speed_unit": "mph",
        "timezone": "America/New_York",
        "start_date": day.isoformat(),
        "end_date": day.isoformat(),
    }
    data = requests.get(WEATHER_URL, params=params, timeout=15).json()
    hourly = pd.DataFrame(data["hourly"])
    hourly["time"] = pd.to_datetime(hourly["time"])
    sunrise = pd.to_datetime(data["daily"]["sunrise"][0])
    sunset = pd.to_datetime(data["daily"]["sunset"][0])
    return hourly, sunrise, sunset


@st.cache_data(ttl=1800)
def get_marine(lat, lon, day):
    # water temp and wave height. some spots inside the Sound don't have data, so this can come back empty
    params = {
        "latitude": lat,
        "longitude": lon,
        "hourly": "wave_height,sea_surface_temperature",
        "timezone": "America/New_York",
        "start_date": day.isoformat(),
        "end_date": day.isoformat(),
    }
    data = requests.get(MARINE_URL, params=params, timeout=15).json()
    hourly = pd.DataFrame(data["hourly"]).dropna()
    if hourly.empty:
        return None, None
    water_temp_f = hourly["sea_surface_temperature"].mean() * 9 / 5 + 32
    waves_ft = hourly["wave_height"].mean() * 3.281
    return water_temp_f, waves_ft


def moon_phase(day):
    # moon age = days since a known new moon, wrapped around the ~29.5 day cycle
    cycle = 29.530588853
    known_new_moon = dt.datetime(2000, 1, 6, 18, 14)
    age = ((dt.datetime(day.year, day.month, day.day, 12) - known_new_moon).total_seconds() / 86400) % cycle
    illumination = (1 - math.cos(2 * math.pi * age / cycle)) / 2

    names = ["🌑 New Moon", "🌒 Waxing Crescent", "🌓 First Quarter", "🌔 Waxing Gibbous",
             "🌕 Full Moon", "🌖 Waning Gibbous", "🌗 Last Quarter", "🌘 Waning Crescent"]
    name = names[int((age / cycle) * 8 + 0.5) % 8]
    return name, illumination


def wind_direction(degrees):
    # turns 230 degrees into "SW"
    dirs = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]
    return dirs[int((degrees % 360) / 45 + 0.5) % 8]


def fishing_score(daylight_wind, max_gust, rain_chance, moon_name, tide_changes, sunrise, sunset):
    # starts at 50 and moves up or down based on conditions. returns the score plus the reasons why
    score = 50
    reasons = []

    if daylight_wind < 10:
        score += 20
        reasons.append(f"✅ Light wind ({daylight_wind:.0f} mph average)")
    elif daylight_wind < 15:
        score += 10
        reasons.append(f"👍 Manageable wind ({daylight_wind:.0f} mph average)")
    elif daylight_wind < 20:
        score -= 10
        reasons.append(f"⚠️ Breezy ({daylight_wind:.0f} mph average), so casting and boat control get harder")
    else:
        score -= 25
        reasons.append(f"❌ Windy ({daylight_wind:.0f} mph average). Probably not safe in a small boat")

    if max_gust >= 30:
        score -= 10
        reasons.append(f"❌ Gusts up to {max_gust:.0f} mph")

    if rain_chance >= 70:
        score -= 10
        reasons.append(f"🌧️ High chance of rain ({rain_chance:.0f}%)")

    if "New" in moon_name or "Full" in moon_name:
        score += 10
        reasons.append("✅ New or full moon means bigger tides and stronger current, which gets fish feeding")

    if tide_changes is not None:
        # a tide change near sunrise or sunset is prime time
        near_low_light = [t for t in tide_changes
                          if abs((t - sunrise).total_seconds()) <= 5400 or abs((t - sunset).total_seconds()) <= 5400]
        if near_low_light:
            score += 15
            reasons.append(f"✅ Tide changes around dawn or dusk ({near_low_light[0].strftime('%I:%M %p').lstrip('0')})")

    score = max(0, min(100, score))
    if score >= 70:
        verdict = "🟢 GO"
    elif score >= 45:
        verdict = "🟡 MAYBE"
    else:
        verdict = "🔴 SKIP"
    return score, verdict, reasons
