# app.py
# Tide & Tackle: pick a spot, a day, and a fish, and get tides, conditions, and what to use
import datetime as dt

import plotly.graph_objects as go
import streamlit as st

from conditions import (build_tide_curve, fishing_score, get_marine, get_tide_extremes,
                        get_weather, moon_phase, wind_direction)
from fishing_data import MONTH_NAMES, REGULATION_LINKS, SPECIES, SPOTS

st.set_page_config(page_title="Tide & Tackle", page_icon="🎣", layout="wide")

st.title("🎣 Tide & Tackle")
st.write("Plan a saltwater fishing trip on Long Island or in Connecticut. Pick a spot, a day, and the fish "
         "you're after in the sidebar. The app pulls the tides and weather, scores the conditions, and "
         "tells you what to throw.")

# ---------- sidebar inputs ----------
st.sidebar.header("Plan Your Trip")
spot_name = st.sidebar.selectbox("Fishing spot", list(SPOTS))
today = dt.date.today()
day = st.sidebar.date_input("Day", value=today, min_value=today, max_value=today + dt.timedelta(days=6),
                            help="Forecasts go out 7 days")
in_season_only = st.sidebar.checkbox("Only show fish that are around this month", value=True)

species_options = [name for name, info in SPECIES.items() if day.month in info["months"] or not in_season_only]
if not species_options:
    st.sidebar.info("Not much is around this month, so showing every species.")
    species_options = list(SPECIES)
target = st.sidebar.selectbox("Target species", species_options)

spot = SPOTS[spot_name]
fish = SPECIES[target]
st.caption(f"📍 **{spot_name}:** {spot['about']}")

# ---------- pull the data ----------
try:
    tides = get_tide_extremes(spot["station"], day)
    tide_curve = build_tide_curve(tides, day)
    todays_tides = tides[tides["time"].dt.date == day]
except Exception:
    tides = None
    st.warning("Couldn't load tide data from NOAA right now. Try again in a minute.")

try:
    hourly, sunrise, sunset = get_weather(spot["lat"], spot["lon"], day)
    daylight = hourly[(hourly["time"] >= sunrise) & (hourly["time"] <= sunset)]
except Exception:
    hourly = None
    st.warning("Couldn't load the weather forecast right now. Try again in a minute.")

try:
    water_temp, waves = get_marine(spot["lat"], spot["lon"], day)
except Exception:
    water_temp, waves = None, None

moon_name, moon_light = moon_phase(day)

tab_conditions, tab_tackle, tab_season = st.tabs(["🌊 Conditions", "🪝 Tackle Guide", "📅 Season Calendar"])

# ---------- conditions tab ----------
with tab_conditions:
    if hourly is not None:
        tide_changes = list(todays_tides["time"]) if tides is not None else None
        score, verdict, reasons = fishing_score(
            daylight_wind=daylight["wind_speed_10m"].mean(),
            max_gust=daylight["wind_gusts_10m"].max(),
            rain_chance=daylight["precipitation_probability"].max(),
            moon_name=moon_name,
            tide_changes=tide_changes,
            sunrise=sunrise,
            sunset=sunset,
        )

        st.subheader(f"Should I go? {verdict} ({score}/100)")
        for reason in reasons:
            st.write(reason)

        noon_wind = hourly.iloc[12]
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Air temp", f"{hourly['temperature_2m'].min():.0f}–{hourly['temperature_2m'].max():.0f}°F")
        c2.metric("Wind (midday)", f"{noon_wind['wind_speed_10m']:.0f} mph {wind_direction(noon_wind['wind_direction_10m'])}")
        c3.metric("Rain chance", f"{daylight['precipitation_probability'].max():.0f}%")
        c4.metric(f"Moon ({moon_light:.0%} lit)", moon_name)

        c5, c6, c7, c8 = st.columns(4)
        c5.metric("Sunrise", sunrise.strftime("%I:%M %p").lstrip("0"))
        c6.metric("Sunset", sunset.strftime("%I:%M %p").lstrip("0"))
        c7.metric("Water temp", f"{water_temp:.0f}°F" if water_temp else "N/A")
        c8.metric("Waves", f"{waves:.1f} ft" if waves else "N/A")

    if tides is not None:
        st.subheader("Tide Chart")
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=tide_curve["time"], y=tide_curve["height"], mode="lines",
                                 name="Tide", line=dict(width=3), fill="tozeroy"))
        fig.add_trace(go.Scatter(x=todays_tides["time"], y=todays_tides["height"], mode="markers+text",
                                 name="High / Low", marker=dict(size=10),
                                 text=[f"{t} {h:.1f} ft<br>{tm.strftime('%I:%M %p').lstrip('0')}"
                                       for t, h, tm in zip(todays_tides["type"], todays_tides["height"], todays_tides["time"])],
                                 textposition="top center"))
        fig.update_layout(height=380, showlegend=False, yaxis_title="Height (ft above MLLW)",
                          margin=dict(l=10, r=10, t=30, b=10))
        st.plotly_chart(fig)

        table = todays_tides.copy()
        table["Time"] = table["time"].dt.strftime("%I:%M %p").str.lstrip("0")
        table["Height (ft)"] = table["height"].round(1)
        st.dataframe(table[["type", "Time", "Height (ft)"]].rename(columns={"type": "Tide"}), hide_index=True)

# ---------- tackle tab ----------
with tab_tackle:
    st.subheader(f"How to catch {target}")
    if day.month in fish["peak"]:
        st.success(f"🔥 {MONTH_NAMES[day.month - 1]} is peak season for {target}.")
    elif day.month in fish["months"]:
        st.info(f"{target} are around in {MONTH_NAMES[day.month - 1]}, but it's not peak season.")
    else:
        st.warning(f"{target} usually aren't around in {MONTH_NAMES[day.month - 1]}. Tough odds.")

    left, right = st.columns(2)
    with left:
        st.markdown("**🎣 Lures**")
        for lure in fish["lures"]:
            st.write(f"- {lure}")
        st.markdown("**🦀 Bait**")
        for bait in fish["bait"]:
            st.write(f"- {bait}")
    with right:
        st.markdown(f"**🪝 Rig:** {fish['rig']}")
        st.markdown(f"**🧠 Technique:** {fish['technique']}")
        st.markdown(f"**🌊 Best tide:** {fish['best_tide']}")

    st.caption(f"Size limits, bag limits, and seasons change every year. "
               f"[Check the official {spot['state']} regulations]({REGULATION_LINKS[spot['state']]}) before keeping anything.")

# ---------- season tab ----------
with tab_season:
    st.subheader("What's around each month")
    st.caption("🔥 = peak, ✅ = around, blank = usually gone. This is when fish are in the area, not the legal season.")
    calendar = []
    for name, info in SPECIES.items():
        row = {"Species": name}
        for i, month in enumerate(MONTH_NAMES, start=1):
            row[month] = "🔥" if i in info["peak"] else ("✅" if i in info["months"] else "")
        calendar.append(row)
    st.dataframe(calendar, hide_index=True)

st.divider()
st.caption("Tides: NOAA Tides & Currents. Weather and marine data: Open-Meteo. The fishing score is a rough guide, "
           "not a guarantee, and always check the marine forecast before heading out on the water.")
