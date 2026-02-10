import streamlit as st
import cv2
import base64
import numpy as np
from PIL import Image
import datetime
import math

from pages.ScannerFood_v5_key import analyze_food_with_gpt

# -------------------------------------------------
# PAGE CONFIG
# -------------------------------------------------
st.set_page_config(page_title="EAT App", layout="wide")

# -------------------------------------------------
# SESSION STATE
# -------------------------------------------------
if "history" not in st.session_state:
    st.session_state.history = []

if "latest_result" not in st.session_state:
    st.session_state.latest_result = None

if "daily_target" not in st.session_state:
    st.session_state.daily_target = 2000

# -------------------------------------------------
# CALORIE CALCULATION
# -------------------------------------------------
def calculate_daily_calories(weight, height, age, gender, goal, activity_level):
    if gender == "Male":
        bmr = 10 * weight + 6.25 * height - 5 * age + 5
    else:
        bmr = 10 * weight + 6.25 * height - 5 * age - 161

    multiplier = {
        "Sedentary (little or no exercise)": 1.2,
        "Lightly active (1–3 days/week)": 1.375,
        "Moderately active (3–5 days/week)": 1.55,
        "Very active (6–7 days/week)": 1.725,
        "Athlete (intense daily training)": 1.9
    }

    calories = bmr * multiplier[activity_level]

    if goal == "Lose weight":
        calories -= 400
    elif goal == "Gain muscle":
        calories += 300

    return int(calories)

# -------------------------------------------------
# STYLING
# -------------------------------------------------
st.markdown("""
<style>
.block-container { padding-right: 340px; }
header, footer { visibility: hidden; }

.stApp {
    background: radial-gradient(circle at 30% 20%, #1c1c1c 0%, #101010 50%, #000 100%);
    color: white;
}

.right-panel {
    position: fixed;
    right: 20px;
    top: 80px;
    width: 300px;
    background: #111;
    padding: 25px;
    border-radius: 18px;
    box-shadow: 0 0 30px rgba(0,255,150,0.25);
}

.progress-container {
    width: 100%;
    height: 12px;
    background: #222;
    border-radius: 20px;
    margin-bottom: 18px;
    overflow: hidden;
}

.progress-bar {
    height: 100%;
    background: linear-gradient(90deg, #ff9a00, #00ff99);
    transition: width 1s ease;
}

.ring-container {
    position: relative;
    width: 170px;
    height: 170px;
    margin: auto;
}

.ring-text {
    position: absolute;
    top: 50%;
    left: 50%;
    transform: translate(-50%, -50%);
    font-size: 20px;
    font-weight: bold;
    text-align:center;
}
</style>
""", unsafe_allow_html=True)

# -------------------------------------------------
# HEADER
# -------------------------------------------------
st.markdown("<h1 style='text-align:center;'>EAT.</h1>", unsafe_allow_html=True)

# -------------------------------------------------
# USER INPUTS
# -------------------------------------------------
col1, col2, col3 = st.columns(3)

with col1:
    weight = st.number_input("Weight (kg)", 30.0, 200.0, 70.0)

with col2:
    height = st.number_input("Height (cm)", 120.0, 220.0, 170.0)

with col3:
    age = st.number_input("Age", 10, 100, 25)

gender = st.selectbox("Gender", ["Male", "Female"])
goal = st.selectbox("Goal", ["Maintain weight", "Lose weight", "Gain muscle"])
activity_level = st.selectbox(
    "Activity level",
    [
        "Sedentary (little or no exercise)",
        "Lightly active (1–3 days/week)",
        "Moderately active (3–5 days/week)",
        "Very active (6–7 days/week)",
        "Athlete (intense daily training)"
    ]
)

st.session_state.daily_target = calculate_daily_calories(
    weight, height, age, gender, goal, activity_level
)

# -------------------------------------------------
# IMAGE SOURCE SELECTION
# -------------------------------------------------
st.markdown("## 📸 Scan Your Food")

source = st.radio(
    "Choose image source",
    ["📁 Upload image", "📸 Take a picture"],
    horizontal=True
)

image = None

# --- Upload ---
if source == "📁 Upload image":
    uploaded_file = st.file_uploader(
        "Upload a food image",
        type=["jpg", "jpeg", "png"]
    )
    if uploaded_file:
        image = Image.open(uploaded_file).convert("RGB")
        st.image(image, use_container_width=True)

# --- Camera ---
if source == "📸 Take a picture":
    camera_image = st.camera_input("Take a photo")
    if camera_image:
        image = Image.open(camera_image).convert("RGB")
        st.image(image, use_container_width=True)


# -------------------------------------------------
# ANALYZE BUTTON
# -------------------------------------------------
if image and st.button("🔍 Analyze Food"):
    with st.spinner("Analyzing with AI..."):
        image_np = np.array(image)
        _, buffer = cv2.imencode(".jpg", image_np)
        image_b64 = base64.b64encode(buffer).decode()

        result = analyze_food_with_gpt(image_b64)
        st.session_state.latest_result = result

        st.session_state.history.append({
            "date": datetime.date.today(),
            "calories": result["nutrition"]["energy"],
            "protein": result["nutrition"].get("proteins", 0),
            "carbs": result["nutrition"].get("carbohydrates", 0),
            "fat": result["nutrition"].get("fat", 0)
        })

        st.rerun()

# -------------------------------------------------
# RESULTS DISPLAY
# -------------------------------------------------
if st.session_state.latest_result:

    result = st.session_state.latest_result
    nutrition = result["nutrition"]

    daily_target = st.session_state.daily_target
    total_cals = sum(h["calories"] for h in st.session_state.history)

    remaining = daily_target - total_cals

    st.markdown("## 🥗 Personalized Recommendation")

    st.write(f"**Estimated daily calorie target:** {daily_target} cal")
    st.write(f"**Calories consumed today:** {total_cals} cal")

    if remaining > 0:
        st.success(f"You can still eat ~{remaining} cal today.")
    else:
        st.warning("You have exceeded your daily calorie target.")

    recommendations = []

    if nutrition.get("proteins", 0) < 25:
        recommendations.append("Add a high-protein food (eggs, chicken, tofu, Greek yogurt).")

    if nutrition.get("fiber", 0) < 8:
        recommendations.append("Include more fiber (vegetables, oats, lentils).")

    if nutrition.get("vitamin_c", 0) < 15:
        recommendations.append("Add vitamin-C foods (orange, lemon, bell pepper).")

    if nutrition.get("iron", 0) < 5:
        recommendations.append("Include iron-rich foods (spinach, beans, red meat).")

    if recommendations:
        st.markdown("### What you should eat next:")
        for r in recommendations:
            st.write("•", r)
    else:
        st.success("This meal is nutritionally well balanced!")

    st.markdown("---")

    st.subheader("🍽️ Food Identified")
    st.write(f"**{result['food']}**")
    st.write(f"Confidence: `{result['confidence']}`")

    st.subheader("📊 Nutrition Breakdown")
    st.dataframe(
        [{"Nutrient": k, "Value": str(v)} for k, v in nutrition.items()],
        use_container_width=True
    )

    with st.expander("Raw JSON"):
        st.json(result)

# -------------------------------------------------
# RIGHT PANEL (STATIC DASHBOARD)
# -------------------------------------------------
total_cals = sum(h["calories"] for h in st.session_state.history)
protein_total = sum(h["protein"] for h in st.session_state.history)
carbs_total = sum(h["carbs"] for h in st.session_state.history)
fat_total = sum(h["fat"] for h in st.session_state.history)

percent = int((total_cals / st.session_state.daily_target) * 100)
percent = min(percent, 100)

radius = 70
circumference = 2 * math.pi * radius
offset = circumference - (percent / 100) * circumference

st.markdown(f"""
<div class="right-panel">
<h3 style="text-align:center;">🔥 Daily Overview</h3>

<div class="ring-container">
<svg width="170" height="170">
  <circle cx="85" cy="85" r="{radius}" stroke="#222" stroke-width="14" fill="none"/>
  <circle cx="85" cy="85" r="{radius}"
      stroke="url(#grad)" stroke-width="14" fill="none"
      stroke-dasharray="{circumference}"
      stroke-dashoffset="{offset}"
      stroke-linecap="round"
      transform="rotate(-90 85 85)"/>
  <defs>
    <linearGradient id="grad">
      <stop offset="0%" stop-color="#ff9a00"/>
      <stop offset="100%" stop-color="#00ff99"/>
    </linearGradient>
  </defs>
</svg>

<div class="ring-text">
{total_cals} cal<br>
<span style="font-size:14px;">/ {st.session_state.daily_target}</span>
</div>
</div>

<p style="text-align:center;">{percent}% of daily target</p>

<hr>

<b>Protein: {protein_total} g</b>
<div class="progress-container">
    <div class="progress-bar" style="width:{min(protein_total,100)}%"></div>
</div>

<b>Carbs: {carbs_total} g</b>
<div class="progress-container">
    <div class="progress-bar" style="width:{min(carbs_total,100)}%"></div>
</div>

<b>Fat: {fat_total} g</b>
<div class="progress-container">
    <div class="progress-bar" style="width:{min(fat_total,100)}%"></div>
</div>

</div>
""", unsafe_allow_html=True)
