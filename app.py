import os
import json
import base64
import re
from io import BytesIO

import streamlit as st
from PIL import Image, ImageOps
from openai import OpenAI

st.set_page_config(page_title="FridgeChef", page_icon="🥗", layout="wide")

st.markdown("""
<style>
.stApp { background: #F7F7EF; }
section[data-testid="stSidebar"] { background: #E9F0E3; }
.hero {
  background: linear-gradient(120deg, #244B35, #668B58);
  padding: 30px; border-radius: 20px; color: white; margin-bottom: 20px;
}
.hero h1 { font-size: 42px; margin: 0; }
.hero p { font-size: 16px; opacity: .95; margin-bottom: 0; }
div.stButton > button, div.stDownloadButton > button {
  background: #315B3D; color: white; border: 0; border-radius: 10px;
}
.note { color: #667568; font-size: 13px; }
</style>
""", unsafe_allow_html=True)


def get_api_key():
    key = os.getenv("OPENAI_API_KEY")
    try:
        key = key or st.secrets.get("OPENAI_API_KEY")
    except Exception:
        pass
    return key


def get_client():
    key = get_api_key()
    return OpenAI(api_key=key) if key else None


def to_data_url(uploaded_image):
    image = ImageOps.exif_transpose(Image.open(uploaded_image)).convert("RGB")
    image.thumbnail((1400, 1400))
    buffer = BytesIO()
    image.save(buffer, format="JPEG", quality=85)
    encoded = base64.b64encode(buffer.getvalue()).decode("utf-8")
    return "data:image/jpeg;base64," + encoded, image


def ask_ai(prompt, image_data_url=None, output_schema=None):
    client = get_client()
    if client is None:
        return None, "Add your OPENAI_API_KEY in Streamlit Secrets to enable AI features."
    content = [{"type": "input_text", "text": prompt}]
    if image_data_url:
        content.append({"type": "input_image", "image_url": image_data_url})
    request = {
        "model": os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
        "input": [{"role": "user", "content": content}],
    }
    if output_schema:
        request["text"] = {
            "format": {
                "type": "json_schema",
                "name": output_schema["name"],
                "schema": output_schema["schema"],
                "strict": True,
            }
        }
    try:
        response = client.responses.create(**request)
        output = response.output_text
        return (json.loads(output) if output_schema else output), None
    except Exception as exc:
        return None, str(exc)


def ingredient_schema():
    return {
        "name": "fridge_ingredients",
        "schema": {
            "type": "object",
            "properties": {
                "ingredients": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "name": {"type": "string"},
                            "quantity": {"type": "string"},
                            "confidence": {"type": "string"},
                        },
                        "required": ["name", "quantity", "confidence"],
                        "additionalProperties": False,
                    },
                }
            },
            "required": ["ingredients"],
            "additionalProperties": False,
        },
    }


def recipe_schema():
    recipe = {
        "type": "object",
        "properties": {
            "title": {"type": "string"},
            "description": {"type": "string"},
            "prep_minutes": {"type": "integer"},
            "cook_minutes": {"type": "integer"},
            "difficulty": {"type": "string"},
            "ingredients": {"type": "array", "items": {"type": "string"}},
            "instructions": {"type": "array", "items": {"type": "string"}},
            "calories": {"type": "integer"},
            "protein_g": {"type": "number"},
            "carbs_g": {"type": "number"},
            "fat_g": {"type": "number"},
            "substitutions": {"type": "array", "items": {"type": "string"}},
            "missing_ingredients": {"type": "array", "items": {"type": "string"}},
        },
        "required": [
            "title", "description", "prep_minutes", "cook_minutes", "difficulty",
            "ingredients", "instructions", "calories", "protein_g", "carbs_g",
            "fat_g", "substitutions", "missing_ingredients",
        ],
        "additionalProperties": False,
    }
    return {
        "name": "fridgechef_recipes",
        "schema": {
            "type": "object",
            "properties": {"recipes": {"type": "array", "items": recipe}},
            "required": ["recipes"],
            "additionalProperties": False,
        },
    }


for state_key, default in {
    "inventory": [],
    "recipes": [],
    "shopping_list": [],
}.items():
    if state_key not in st.session_state:
        st.session_state[state_key] = default

with st.sidebar:
    st.markdown("## 🥗 FridgeChef")
    page = st.radio(
        "Navigate",
        ["Fridge Scanner", "My Inventory", "Recipe Generator", "Shopping List"],
    )
    st.divider()
    st.caption("Your kitchen, smarter.")
    st.caption("Review AI suggestions before cooking.")

if page == "Fridge Scanner":
    st.markdown(
        '<div class="hero"><h1>What\'s in your fridge?</h1>'
        '<p>Scan your ingredients, confirm your inventory, and discover what you can cook.</p></div>',
        unsafe_allow_html=True,
    )
    scanner_col, manual_col = st.columns(2)
    with scanner_col:
        uploaded = st.camera_input("Take a photo of your fridge")
        if uploaded is None:
            uploaded = st.file_uploader(
                "Or upload a fridge photo",
                type=["jpg", "jpeg", "png", "webp"],
            )
        if uploaded:
            data_url, preview = to_data_url(uploaded)
            st.image(preview, caption="Your fridge photo", use_container_width=True)
            if st.button("✨ Detect ingredients", use_container_width=True):
                prompt = (
                    "Identify food ingredients clearly visible in this refrigerator image. "
                    "Do not guess hidden or covered items. Estimate a rough quantity and set "
                    "confidence to High, Medium, or Low. Return only the requested structured data."
                )
                with st.spinner("AI is checking your fridge..."):
                    result, error = ask_ai(prompt, data_url, ingredient_schema())
                if error:
                    st.error(error)
                else:
                    detected = [
                        f"{item['name']} — {item['quantity']} ({item['confidence']} confidence)"
                        for item in result["ingredients"]
                    ]
                    st.session_state.inventory = detected
                    st.success(
                        f"Found {len(detected)} possible ingredients. Review them in My Inventory."
                    )
    with manual_col:
        st.subheader("Prefer manual entry?")
        manual_text = st.text_area(
            "Enter ingredients separated by commas",
            placeholder="eggs, spinach, tomatoes, milk",
        )
        if st.button("Add ingredients", use_container_width=True):
            additions = [x.strip() for x in re.split(r"[,\n]", manual_text) if x.strip()]
            st.session_state.inventory = list(
                dict.fromkeys(st.session_state.inventory + additions)
            )
            st.success("Ingredients added to your inventory.")
        st.info(
            "Photo recognition can miss hidden ingredients. Please review and correct the list."
        )

elif page == "My Inventory":
    st.title("🧺 My Inventory")
    st.write("Review and edit the ingredients detected by AI or entered manually.")
    inventory_text = st.text_area(
        "Ingredients (one per line)",
        value="\n".join(st.session_state.inventory),
        height=220,
    )
    save_col, clear_col = st.columns(2)
    with save_col:
        if st.button("Save inventory", use_container_width=True):
            st.session_state.inventory = [
                item.strip() for item in inventory_text.splitlines() if item.strip()
            ]
            st.success("Inventory saved.")
    with clear_col:
        if st.button("Clear inventory", use_container_width=True):
            st.session_state.inventory = []
            st.rerun()
    st.subheader("Expiration tracking")
    st.caption(
        "Add or confirm expiration dates yourself. A photo cannot reliably determine freshness or expiry."
    )
    for index, item in enumerate(st.session_state.inventory):
        item_col, date_col = st.columns([2, 1])
        item_col.write("• " + item)
        date_col.date_input(
            "Use by",
            key=f"expiry_{index}",
            label_visibility="collapsed",
        )

elif page == "Recipe Generator":
    st.title("🍳 Personalized Recipe Generator")
    if st.session_state.inventory:
        st.write("**Available ingredients:** " + ", ".join(st.session_state.inventory))
    else:
        st.info("Add ingredients in Fridge Scanner or My Inventory first.")

    with st.form("recipe_preferences"):
        diet_col, cuisine_col, time_col = st.columns(3)
        diet = diet_col.selectbox(
            "Diet preference",
            ["No restriction", "High protein", "Vegetarian", "Vegan", "Low carbohydrate", "Balanced"],
        )
        allergies = diet_col.text_input("Allergies (list all that apply)")
        cuisine = cuisine_col.selectbox(
            "Cuisine", ["Any", "Chinese", "Indonesian", "Western", "Japanese", "Korean", "Italian"]
        )
        equipment = cuisine_col.multiselect(
            "Available equipment",
            ["Stove", "Oven", "Microwave", "Air fryer", "Rice cooker"],
            default=["Stove"],
        )
        max_time = time_col.slider("Maximum cooking time (minutes)", 10, 90, 30)
        servings = time_col.number_input("Servings", min_value=1, max_value=8, value=2)
        preferences = st.text_input(
            "Other preferences", placeholder="eg. budget-friendly, not spicy"
        )
        submitted = st.form_submit_button("Generate 3–5 recipes", use_container_width=True)

    if submitted:
        if not st.session_state.inventory:
            st.warning("Please add ingredients first.")
        else:
            prompt = f"""
Create 3 to 5 practical recipes using these available ingredients:
{st.session_state.inventory}
Diet preference: {diet}
Allergies to avoid: {allergies or "None specified"}
Available equipment: {equipment}
Cuisine preference: {cuisine}
Maximum cooking time: {max_time} minutes
Servings: {servings}
Other preferences: {preferences}
For every recipe provide a title, short description, preparation and cooking time,
difficulty, ingredient quantities, numbered cooking instructions, estimated calories,
protein, carbohydrates and fat per serving, possible substitutions, and missing
ingredients. Do not claim that a recipe is guaranteed allergen-free. Treat nutrition
values as estimates, not verified database values. Do not assume ingredient freshness.
"""
            with st.spinner("Creating recipes for you..."):
                result, error = ask_ai(prompt, output_schema=recipe_schema())
            if error:
                st.error(error)
            else:
                st.session_state.recipes = result["recipes"]
                st.success("Recipes generated.")

    for index, recipe in enumerate(st.session_state.recipes):
        total_time = recipe["prep_minutes"] + recipe["cook_minutes"]
        with st.expander(
            f"{index + 1}. {recipe['title']} · {total_time} min · {recipe['difficulty']}",
            expanded=(index == 0),
        ):
            st.write(recipe["description"])
            st.markdown("**Ingredients**")
            for ingredient in recipe["ingredients"]:
                st.write("• " + ingredient)
            st.markdown("**Instructions**")
            for step_number, instruction in enumerate(recipe["instructions"], 1):
                st.write(f"{step_number}. {instruction}")
            st.markdown(
                f"**Estimated nutrition per serving:** {recipe['calories']} kcal · "
                f"Protein {recipe['protein_g']}g · Carbs {recipe['carbs_g']}g · "
                f"Fat {recipe['fat_g']}g"
            )
            if recipe["substitutions"]:
                st.markdown("**Possible substitutions**")
                for suggestion in recipe["substitutions"]:
                    st.write("• " + suggestion)
            if recipe["missing_ingredients"]:
                st.warning("Missing ingredients: " + ", ".join(recipe["missing_ingredients"]))
                if st.button("Add missing ingredients to shopping list", key=f"add_{index}"):
                    st.session_state.shopping_list = list(
                        dict.fromkeys(
                            st.session_state.shopping_list + recipe["missing_ingredients"]
                        )
                    )
                    st.success("Added to shopping list.")

elif page == "Shopping List":
    st.title("🛒 Smart Shopping List")
    st.write("Collect missing ingredients from the recipes you want to cook.")
    new_item = st.text_input("Add an item manually")
    if st.button("Add item") and new_item.strip():
        st.session_state.shopping_list.append(new_item.strip())
    if st.session_state.shopping_list:
        edited_list = st.text_area(
            "Shopping list (one item per line)",
            value="\n".join(st.session_state.shopping_list),
            height=220,
        )
        if st.button("Save shopping list"):
            st.session_state.shopping_list = [
                item.strip() for item in edited_list.splitlines() if item.strip()
            ]
            st.success("Shopping list saved.")
        st.download_button(
            "Download shopping list",
            "\n".join(st.session_state.shopping_list),
            file_name="fridgechef_shopping_list.txt",
        )
    else:
        st.info("Your shopping list is empty. Add missing ingredients from a generated recipe.")

st.divider()
st.caption(
    "FridgeChef prototype · Nutrition values are AI estimates. Always verify allergens, "
    "ingredient freshness, food safety, and recipe suitability. Meituan integration and "
    "permanent database storage are not included in this prototype."
)
