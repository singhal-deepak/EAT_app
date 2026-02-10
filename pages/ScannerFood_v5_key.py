import cv2
import base64
import json
import os
from openai import OpenAI

client = OpenAI(api_key="insert key here")

# ----------------------------
# Encode image to base64
# ----------------------------
def encode_image(frame):
    _, buffer = cv2.imencode(".jpg", frame)
    return base64.b64encode(buffer).decode("utf-8")

# ----------------------------
# Call ChatGPT Vision API
# ----------------------------
def analyze_food_with_gpt(image_base64):
    prompt = """
You are a food nutrition expert.
Look at the image and identify the main food item.
Estimate nutrition for one standard serving.

Return ONLY valid JSON in this format:
{
  "food": "",
  "confidence": 0.0,
  "nutrition": {
    "energy": 0,
    "energy_unit": "cal",
 
    "proteins": 0,
    "proteins_unit": "g",
    "fat": 0,
    "fat_unit": "g",
    "carbohydrates": 0,
    "carbohydrates_unit": "g",
    "fiber": 0,
    "fiber_unit": "g",
    "soluble_fiber": 0,
    "soluble_fiber_unit": "g",
    "sugars": 0,
    "sugars_unit": "g",
    "added_sugars": 0,
    "added_sugars_unit": "g",
    "starch": 0,
    "starch_unit": "g",
 
    "saturated_fat": 0,
    "saturated_fat_unit": "g",
    "trans_fat": 0,
    "trans_fat_unit": "g",
    "monounsaturated_fat": 0,
    "monounsaturated_fat_unit": "g",
    "polyunsaturated_fat": 0,
    "polyunsaturated_fat_unit": "g",
    "omega_3_fat": 0,
    "omega_3_fat_unit": "g",
    "omega_6_fat": 0,
    "omega_6_fat_unit": "g",
 
    "cholesterol": 0,
    "cholesterol_unit": "mg",
    "sodium": 0,
    "sodium_unit": "mg",
    "salt": 0,
    "salt_unit": "g", 
 
    "calcium": 0,
    "calcium_unit": "mg",
    "iron": 0,
    "iron_unit": "mg",
    "potassium": 0,
    "potassium_unit": "mg",
    "magnesium": 0,
    "magnesium_unit": "mg",
    "phosphorus": 0,
    "phosphorus_unit": "mg",
    "zinc": 0,
    "zinc_unit": "mg",
    "selenium": 0,
    "selenium_unit": "ug",
    "copper": 0,
    "copper_unit": "mg",
    "manganese": 0,
    "manganese_unit": "mg",
    "iodine": 0,
    "iodine_unit": "ug",
    "fluoride": 0,
    "fluoride_unit": "mg",
 
    "vitamin_a": 0,
    "vitamin_a_unit": "ug",  
    "vitamin_c": 0,
    "vitamin_c_unit": "mg",
    "vitamin_d": 0,
    "vitamin_d_unit": "ug",  
    "vitamin_e": 0,
    "vitamin_e_unit": "mg",
    "vitamin_k": 0,
    "vitamin_k_unit": "ug",
    "vitamin_b1": 0,
    "vitamin_b1_unit": "mg",
    "vitamin_b2": 0,
    "vitamin_b2_unit": "mg",
    "vitamin_b6": 0,
    "vitamin_b6_unit": "mg",
    "vitamin_b9": 0,
    "vitamin_b9_unit": "ug", 
    "vitamin_b12": 0,
    "vitamin_b12_unit": "ug",
    "vitamin_pp": 0,
    "vitamin_pp_unit": "mg",  
 
    "pantothenic_acid": 0,
    "pantothenic_acid_unit": "mg",
    "folates": 0,
    "folates_unit": "ug",
    "choline": 0,
    "choline_unit": "mg",
 
    "caffeine": 0,
    "caffeine_unit": "mg",
    "alcohol": 0,
    "alcohol_unit": "g",
    "glucose": 0,
    "glucose_unit": "g",
    "fructose": 0,
    "fructose_unit": "g",
    "lactose": 0,
    "lactose_unit": "g"
  }}
"""

    response = client.chat.completions.create(
        model="gpt-4.1-mini",
        response_format={"type": "json_object"},
        messages=[
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:image/jpeg;base64,{image_base64}"
                        }
                    }
                ]
            }
        ],
        temperature=0.2
    )

    return json.loads(response.choices[0].message.content)

# ----------------------------
# Camera loop
# ----------------------------
def start_camera():
    cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

    if not cap.isOpened():
        print("❌ Camera not available")
        return

    print("📸 Camera opened")
    print("Press 's' to scan food | 'q' to quit")

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        cv2.imshow("EAT Food Scanner", frame)

        key = cv2.waitKey(1) & 0xFF
        if key == ord("s"):
            print("🧠 Analyzing food with ChatGPT...")
            image_b64 = encode_image(frame)
            result = analyze_food_with_gpt(image_b64)

            print("\n🍽️ Scan Result")
            print(json.dumps(result, indent=2))

        elif key == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()

# ----------------------------
# Main
# ----------------------------
if __name__ == "__main__":
    start_camera()
