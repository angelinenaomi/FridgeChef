import os
import json
import base64
import re
from io import BytesIO
from datetime import date

import streamlit as st
from PIL import Image, ImageOps
from openai import OpenAI

st.set_page_config(page_title="FridgeChef", page_icon="🥗", layout="wide")

# ---------- Visual design ----------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@600;700&display=swap');

:root {
  --cream: #F7F6EF;
  --paper: #FFFEFA;
  --sage: #E8EEE3;
  --sage-strong: #D7E3D1;
  --green: #315B3D;
  --green-dark: #203F2B;
  --green-soft: #6D896B;
  --ink: #26352A;
  --muted: #778277;
  --line: #E4E8DE;
}
html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
.stApp { background: var(--cream); color: var(--ink); }
[data-testid="stAppViewContainer"] > .main { background: var(--cream); }
.block-container { max-width: 1180px; padding-top: 2.1rem; padding-bottom: 3rem; }
[data-testid="stHeader"] { background: transparent; }
[data-testid="stSidebar"] {
  background: #EEF1E8;
  border-right: 1px solid #E1E6DC;
}
[data-testid="stSidebar"] > div { padding-top: 1.3rem; }
[data-testid="stSidebar"] [data-testid="stRadio"] label {
  padding: 9px 12px; border-radius: 11px; font-weight: 600; color: #526454;
}
[data-testid="stSidebar"] [data-testid="stRadio"] label:hover { background: #E1E9DD; }
[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] { gap: 7px; }
h1,h2,h3 { color: var(--ink); letter-spacing: -0.025em; }
h1 { font-family: 'Playfair Display', Georgia, serif !important; font-weight: 700 !important; }
h2,h3 { font-family: 'DM Sans', sans-serif !important; font-weight: 700 !important; }
p, li { color: #4C5A4E; }
hr { border-color: var(--line); }
.stButton > button, .stDownloadButton > button, .stFormSubmitButton > button {
  background: var(--green) !important; color: #fff !important;
  border: 1px solid var(--green) !important; border-radius: 12px !important;
  padding: .62rem 1rem !important; font-weight: 700 !important;
  min-height: 2.8rem; transition: all .15s ease;
}
.stButton > button:hover, .stDownloadButton > button:hover, .stFormSubmitButton > button:hover {
  background: var(--green-dark) !important; border-color: var(--green-dark) !important;
  color: #fff !important; transform: translateY(-1px);
}
/* Keep every label inside dark-green buttons readable across Streamlit themes. */
.stButton > button, .stButton > button *,
.stDownloadButton > button, .stDownloadButton > button *,
.stFormSubmitButton > button, .stFormSubmitButton > button * {
  color: #FFFFFF !important;
  -webkit-text-fill-color: #FFFFFF !important;
  opacity: 1 !important;
}
.stButton > button:disabled, .stDownloadButton > button:disabled,
.stFormSubmitButton > button:disabled {
  color: #F4F7F0 !important;
  -webkit-text-fill-color: #F4F7F0 !important;
}
.stTextInput input, .stTextArea textarea, .stSelectbox div[data-baseweb="select"],
.stNumberInput input { border-radius: 10px !important; }
[data-testid="stFileUploader"], [data-testid="stCameraInput"] {
  background: #FBFCF8; border: 1px dashed #BBCAB6; border-radius: 16px; padding: 10px;
}
[data-testid="stExpander"] {
  background: var(--paper); border: 1px solid var(--line); border-radius: 15px;
}
[data-testid="stMetric"] {
  background: var(--paper); border: 1px solid var(--line);
  padding: 14px 16px; border-radius: 15px;
}
[data-testid="stAlert"] { border-radius: 13px; }
div[data-testid="stVerticalBlockBorderWrapper"] {
  background: var(--paper); border: 1px solid var(--line); border-radius: 17px;
}
.brand-mark {
  display:flex; align-items:center; gap:10px; padding: 7px 3px 19px;
}
.brand-icon {
  width:42px; height:42px; display:flex; align-items:center; justify-content:center;
  border-radius:14px; background:#315B3D; color:white; font-size:22px;
}
.brand-name { font-size:20px; font-weight:800; color:#25432E; letter-spacing:-.5px; }
.brand-sub { font-size:11px; color:#7A8979; margin-top:1px; letter-spacing:.08em; text-transform:uppercase; }
.eyebrow {
  color:#70846D; font-size:11px; letter-spacing:.16em; font-weight:800;
  text-transform:uppercase; margin-bottom:8px;
}
.page-title { font-family:'Playfair Display',Georgia,serif; font-size:39px; line-height:1.12;
  color:#263B2C; margin:0 0 8px; font-weight:700; }
.page-subtitle { color:#758174; font-size:15px; line-height:1.55; margin:0; max-width:760px; }
.hero-panel {
  background:linear-gradient(118deg,#244B35 0%,#416D4A 62%,#77936C 100%);
  padding:32px 34px; border-radius:23px; color:#fff; margin:4px 0 22px;
  box-shadow:0 12px 28px rgba(40,75,48,.12);
}
.hero-kicker { color:#DDE9D7; font-size:11px; font-weight:800; letter-spacing:.16em; text-transform:uppercase; }
.hero-title { color:#fff; font-family:'Playfair Display',Georgia,serif; font-size:36px; font-weight:700; line-height:1.12; margin:9px 0; }
.hero-copy { color:#E7EFE3; font-size:14px; line-height:1.6; max-width:650px; }
.hero-chip { display:inline-block; margin-top:14px; padding:6px 11px; border:1px solid rgba(255,255,255,.3); border-radius:99px; color:#F4F7F0; font-size:11px; }
.section-kicker { color:#789078; font-size:11px; font-weight:800; letter-spacing:.14em; text-transform:uppercase; margin-bottom:5px; }
.section-heading { font-size:22px; font-weight:800; color:#2D4432; margin-bottom:4px; }
.section-copy { color:#7A8678; font-size:13px; margin-bottom:12px; }
.feature-tile {
  background:#FFFEFA; border:1px solid #E4E8DE; border-radius:16px;
  padding:17px 18px; min-height:118px;
}
.tile-icon { font-size:22px; margin-bottom:8px; }
.tile-title { font-size:14px; font-weight:800; color:#344A37; margin-bottom:4px; }
.tile-copy { font-size:12px; color:#7C877B; line-height:1.45; }
.muted-note { color:#788578; font-size:12px; line-height:1.5; }
.recipe-label {
  display:inline-block; padding:5px 9px; border-radius:99px;
  background:#EDF3E9; color:#466347; font-size:11px; font-weight:700; margin-right:5px;
}
</style>
""", unsafe_allow_html=True)


# ---------- AI helpers ----------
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
        return None, "Tambahkan OPENAI_API_KEY di Streamlit Secrets untuk mengaktifkan fitur AI."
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



def generate_dish_image(recipe):
    """Generate an illustrative food photo for one recipe using the OpenAI Images API."""
    client = get_client()
    if client is None:
        return None, "Tambahkan OPENAI_API_KEY di Streamlit Secrets untuk membuat gambar masakan."
    prompt = (
        "Create a realistic editorial food photograph of the finished dish: "
        + recipe["title"] + ". "
        + recipe["description"] + " Main ingredients: "
        + ", ".join(recipe["ingredients"][:10]) + ". "
        "Show one appetizing serving on a simple ceramic plate or bowl, natural window light, "
        "clean warm kitchen styling, sage-green and cream accents, close-up three-quarter angle. "
        "The result should look like a real home-cooked meal that a student could prepare. "
        "No people, no hands, no text, no labels, no watermark, no collage."
    )
    try:
        response = client.images.generate(
            model=os.getenv("OPENAI_IMAGE_MODEL", "gpt-image-2.6-flare"),
            prompt=prompt,
            size="1024x1024",
            quality="low",
            n=1,
        )
        image_bytes = base64.b64decode(response.data[0].b64_json)
        return image_bytes, None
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


def page_header(eyebrow, title, subtitle):
    st.markdown(
        f'<div class="eyebrow">{eyebrow}</div>'
        f'<div class="page-title">{title}</div>'
        f'<p class="page-subtitle">{subtitle}</p><div style="height:20px"></div>',
        unsafe_allow_html=True,
    )


# ---------- Session state ----------
for state_key, default in {
    "inventory": [],
    "recipes": [],
    "shopping_list": [],
    "expiry_dates": {},
    "recipe_images": {},
}.items():
    if state_key not in st.session_state:
        st.session_state[state_key] = default


# ---------- Sidebar ----------
with st.sidebar:
    st.markdown(
        '<div class="brand-mark"><div class="brand-icon">🥗</div>'
        '<div><div class="brand-name">FridgeChef</div>'
        '<div class="brand-sub">Your kitchen, smarter</div></div></div>',
        unsafe_allow_html=True,
    )
    page = st.radio(
        "MENU",
        ["Fridge Scanner", "My Inventory", "Recipe Generator", "Shopping List"],
        format_func=lambda x: {
            "Fridge Scanner": "📷  Fridge Scanner",
            "My Inventory": "🧺  My Inventory",
            "Recipe Generator": "🍳  Recipe Generator",
            "Shopping List": "🛒  Shopping List",
        }[x],
        label_visibility="visible",
    )
    st.divider()
    st.markdown(
        '<div class="muted-note">Make the most of what you already have. '
        'Scan, cook, and shop with less waste.</div>',
        unsafe_allow_html=True,
    )
    st.write("")
    st.caption("FRIDGECHEF · MVP")


# ---------- Pages ----------
if page == "Fridge Scanner":
    st.markdown(
        '<div class="hero-panel">'
        '<div class="hero-kicker">SMART KITCHEN COMPANION</div>'
        '<div class="hero-title">Good food starts<br>with what you have.</div>'
        '<div class="hero-copy">Take a quick look inside your fridge. FridgeChef helps you identify '
        'ingredients and turn them into meals worth looking forward to.</div>'
        '<div class="hero-chip">✦ Less food waste · More everyday inspiration</div>'
        '</div>',
        unsafe_allow_html=True,
    )
    page_header("STEP 01 · DISCOVER", "Scan your fridge", "Upload a photo or enter ingredients manually. You can review and edit everything before generating recipes.")

    left, right = st.columns([1.12, 0.88], gap="large")
    with left:
        with st.container(border=True):
            st.markdown('<div class="section-kicker">PHOTO SCANNER</div><div class="section-heading">Show us what’s inside</div><div class="section-copy">A clear, well-lit photo works best.</div>', unsafe_allow_html=True)
            uploaded = st.camera_input("Take a photo of your fridge")
            if uploaded is None:
                uploaded = st.file_uploader("Or choose a photo", type=["jpg", "jpeg", "png", "webp"])
            if uploaded:
                data_url, preview = to_data_url(uploaded)
                st.image(preview, use_container_width=True)
                if st.button("✨  Identify ingredients", use_container_width=True):
                    prompt = (
                        "Identify food ingredients clearly visible in this refrigerator image. "
                        "Do not guess hidden or covered items. Estimate rough quantities and set "
                        "confidence to High, Medium, or Low. Return only the requested structured data."
                    )
                    with st.spinner("Looking through your fridge..."):
                        result, error = ask_ai(prompt, data_url, ingredient_schema())
                    if error:
                        st.error(error)
                    else:
                        detected = [
                            f"{item['name']} — {item['quantity']} ({item['confidence']} confidence)"
                            for item in result["ingredients"]
                        ]
                        st.session_state.inventory = detected
                        st.success(f"{len(detected)} possible ingredients identified. Open My Inventory to review them.")
            else:
                st.markdown('<div class="muted-note">Your photo is only used to identify visible food items. Hidden ingredients may be missed.</div>', unsafe_allow_html=True)
    with right:
        with st.container(border=True):
            st.markdown('<div class="section-kicker">QUICK ADD</div><div class="section-heading">Prefer typing?</div><div class="section-copy">Add ingredients you already know you have.</div>', unsafe_allow_html=True)
            manual_text = st.text_area("Ingredients", placeholder="eggs, spinach, tomatoes, milk", height=132, label_visibility="collapsed")
            if st.button("＋  Add to my inventory", use_container_width=True):
                additions = [x.strip() for x in re.split(r"[,\n]", manual_text) if x.strip()]
                st.session_state.inventory = list(dict.fromkeys(st.session_state.inventory + additions))
                st.success("Added to your inventory.")
            st.divider()
            st.markdown('<div class="tile-icon">🌿</div><div class="tile-title">A little kitchen tip</div><div class="tile-copy">Keep items visible and take the photo from the front of the fridge for better recognition.</div>', unsafe_allow_html=True)

    st.markdown('<div style="height:8px"></div><div class="section-kicker">YOUR WORKFLOW</div>', unsafe_allow_html=True)
    c1, c2, c3 = st.columns(3)
    for col, icon, title, copy in [
        (c1, "📷", "Scan", "Identify ingredients from a photo."),
        (c2, "🍳", "Create", "Find recipes that fit your preferences."),
        (c3, "🛒", "Shop smarter", "Collect only the ingredients you are missing."),
    ]:
        with col:
            st.markdown(f'<div class="feature-tile"><div class="tile-icon">{icon}</div><div class="tile-title">{title}</div><div class="tile-copy">{copy}</div></div>', unsafe_allow_html=True)


elif page == "My Inventory":
    page_header("STEP 02 · ORGANIZE", "My inventory", "Keep track of what is already in your kitchen and note which ingredients should be used soon.")
    count = len(st.session_state.inventory)

    with st.container(border=True):
        st.markdown('<div class="section-kicker">KITCHEN INVENTORY</div><div class="section-heading">Your ingredients</div><div class="section-copy">Edit the list below. Keep one ingredient per line.</div>', unsafe_allow_html=True)
        inventory_text = st.text_area(
            "Ingredients (one per line)",
            value="\n".join(st.session_state.inventory),
            height=190,
            label_visibility="collapsed",
            placeholder="Eggs\nSpinach\nTomatoes\nMilk",
        )
        save_col, clear_col = st.columns([1, 1])
        with save_col:
            if st.button("Save changes", use_container_width=True):
                new_inventory = [item.strip() for item in inventory_text.splitlines() if item.strip()]
                st.session_state.inventory = new_inventory
                st.session_state.expiry_dates = {
                    item: entry for item, entry in st.session_state.expiry_dates.items()
                    if item in new_inventory
                }
                st.success("Inventory updated.")
        with clear_col:
            if st.button("Clear inventory", use_container_width=True):
                st.session_state.inventory = []
                st.session_state.expiry_dates = {}
                st.rerun()

    st.markdown('<div style="height:8px"></div>', unsafe_allow_html=True)
    with st.container(border=True):
        st.markdown('<div class="section-kicker">FRESHNESS TRACKER</div><div class="section-heading">Expiration overview</div><div class="section-copy">Add the date printed on each package. Use-by dates are food-safety dates; best-before dates are generally about quality.</div>', unsafe_allow_html=True)
        if not st.session_state.inventory:
            st.info("Your inventory is empty. Scan or add ingredients first.")
        else:
            today = date.today()
            for index, item in enumerate(st.session_state.inventory):
                stored = st.session_state.expiry_dates.get(item, {})
                if isinstance(stored, date):
                    stored = {"date": stored, "type": "Use by"}
                stored_date = stored.get("date") if isinstance(stored, dict) else None
                stored_type = stored.get("type", "Use by") if isinstance(stored, dict) else "Use by"

                item_col, date_col, type_col = st.columns([1.2, 1, 1])
                item_col.markdown(f"**{item}**")
                picked = date_col.date_input(
                    "Date on package",
                    value=stored_date,
                    key=f"expiry_date_{index}",
                    format="DD/MM/YYYY",
                    label_visibility="collapsed",
                )
                selected_type = type_col.selectbox(
                    "Date type",
                    ["Use by", "Best before"],
                    index=0 if stored_type == "Use by" else 1,
                    key=f"expiry_type_{index}",
                    label_visibility="collapsed",
                )
                if picked:
                    st.session_state.expiry_dates[item] = {"date": picked, "type": selected_type}
                else:
                    st.session_state.expiry_dates.pop(item, None)

            expiring_soon = []
            past_use_by = []
            past_best_before = []
            for item in st.session_state.inventory:
                entry = st.session_state.expiry_dates.get(item)
                if not isinstance(entry, dict) or not entry.get("date"):
                    continue
                days_left = (entry["date"] - today).days
                if days_left < 0:
                    if entry.get("type") == "Use by":
                        past_use_by.append((item, entry["date"]))
                    else:
                        past_best_before.append((item, entry["date"]))
                elif days_left <= 3:
                    expiring_soon.append((item, entry["date"], days_left, entry.get("type", "Use by")))

            st.divider()
            metric1, metric2, metric3 = st.columns(3)
            metric1.metric("Expiring within 3 days", len(expiring_soon))
            metric2.metric("Past use-by · discard", len(past_use_by))
            metric3.metric("Past best-before", len(past_best_before))

            if past_use_by:
                st.error(
                    "**Discard / do not eat:** these ingredients are past their use-by date. "
                    + ", ".join(f"{item} ({expiry.strftime('%d %b %Y')})" for item, expiry in past_use_by)
                )
            if expiring_soon:
                st.warning(
                    "**Use soon:** "
                    + ", ".join(
                        f"{item} (today)" if days == 0 else f"{item} ({days} day(s) left)"
                        for item, expiry, days, kind in expiring_soon
                    )
                )
            if past_best_before:
                st.info(
                    "**Best-before date passed:** "
                    + ", ".join(f"{item} ({expiry.strftime('%d %b %Y')})" for item, expiry in past_best_before)
                    + ". This date is about quality, not automatically a reason to throw food away; check the package guidance and signs of spoilage."
                )
            if not (expiring_soon or past_use_by or past_best_before):
                st.success("No entered dates are due soon or past their date.")
            st.markdown(
                '<div class="muted-note">The tracker only uses dates you enter. It cannot judge freshness, storage history, or whether food is safe. Follow the package instructions.</div>',
                unsafe_allow_html=True,
            )


elif page == "Recipe Generator":
    page_header("STEP 03 · GET INSPIRED", "What shall we cook?", "Tell us what you like. FridgeChef will build practical recipe ideas around your available ingredients.")
    if st.session_state.inventory:
        st.markdown(
            '<div class="feature-tile"><div class="section-kicker">READY TO USE</div>'
            f'<div class="tile-title">{len(st.session_state.inventory)} ingredients in your inventory</div>'
            f'<div class="tile-copy">{", ".join(st.session_state.inventory)}</div></div>',
            unsafe_allow_html=True,
        )
    else:
        st.warning("Add ingredients in Fridge Scanner or My Inventory first.")

    with st.container(border=True):
        st.markdown('<div class="section-kicker">YOUR COOKING PREFERENCES</div><div class="section-heading">Make it your own</div><div class="section-copy">These preferences help tailor the recipe suggestions.</div>', unsafe_allow_html=True)
        with st.form("recipe_preferences"):
            diet_col, cuisine_col, time_col = st.columns(3)
            diet = diet_col.selectbox(
                "Diet preference",
                ["No restriction", "High protein", "Vegetarian", "Vegan", "Low carbohydrate", "Balanced"],
            )
            allergies = diet_col.text_input("Allergies (list all that apply)", placeholder="e.g. peanuts, shellfish")
            cuisine = cuisine_col.selectbox(
                "Cuisine", ["Any", "Chinese", "Indonesian", "Western", "Japanese", "Korean", "Italian"]
            )
            equipment = cuisine_col.multiselect(
                "Available equipment",
                ["Stove", "Oven", "Microwave", "Air fryer", "Rice cooker"],
                default=["Stove"],
            )
            max_time = time_col.slider("Maximum cooking time", 10, 90, 30, format="%d min")
            servings = time_col.number_input("Servings", min_value=1, max_value=8, value=2)
            preferences = st.text_input("Other preferences", placeholder="e.g. budget-friendly, not spicy")
            submitted = st.form_submit_button("✨  Generate my recipes", use_container_width=True)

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
            with st.spinner("Creating recipe ideas for you..."):
                result, error = ask_ai(prompt, output_schema=recipe_schema())
            if error:
                st.error(error)
            else:
                st.session_state.recipes = result["recipes"]
                st.success("Your recipes are ready.")

    if st.session_state.recipes:
        st.markdown('<div style="height:12px"></div><div class="section-kicker">MADE FOR YOUR KITCHEN</div><div class="section-heading">Your recipe suggestions</div>', unsafe_allow_html=True)
        for index, recipe in enumerate(st.session_state.recipes):
            total_time = recipe["prep_minutes"] + recipe["cook_minutes"]
            image_key = recipe["title"]
            with st.expander(
                f"{index + 1}.  {recipe['title']}     ·     {total_time} min     ·     {recipe['difficulty']}",
                expanded=(index == 0),
            ):
                image_col, overview_col = st.columns([1, 1.15], gap="large")
                with image_col:
                    if image_key in st.session_state.recipe_images:
                        st.image(
                            st.session_state.recipe_images[image_key],
                            caption=f"Illustrative dish preview · {recipe['title']}",
                            use_container_width=True,
                        )
                    else:
                        st.markdown(
                            '<div class="feature-tile" style="min-height:220px;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center;">'
                            '<div style="font-size:54px;">🍽️</div>'
                            '<div class="tile-title">See how your dish could look</div>'
                            '<div class="tile-copy">Create an illustrative food photo for this recipe.</div></div>',
                            unsafe_allow_html=True,
                        )
                        st.caption("Each generated photo uses the OpenAI Images API and may add a small usage charge.")
                        if st.button("Generate dish photo", key=f"recipe_image_{index}", use_container_width=True):
                            with st.spinner("Creating a dish photo..."):
                                image_bytes, image_error = generate_dish_image(recipe)
                            if image_error:
                                st.error("Could not generate the image: " + image_error)
                            else:
                                st.session_state.recipe_images[image_key] = image_bytes
                                st.rerun()
                with overview_col:
                    st.write(recipe["description"])
                    tags_col1, tags_col2 = st.columns(2)
                    tags_col1.markdown(f'<span class="recipe-label">⏱ {total_time} min</span>', unsafe_allow_html=True)
                    tags_col2.markdown(f'<span class="recipe-label">♨ {recipe["difficulty"]}</span>', unsafe_allow_html=True)
                    st.markdown("**What you will make**")
                    st.write(recipe["title"])
                    st.markdown("**Preparation**")
                    st.write(f"{recipe['prep_minutes']} min prep · {recipe['cook_minutes']} min cooking")

                st.divider()
                ingredients_col, steps_col = st.columns([0.9, 1.1])
                with ingredients_col:
                    st.markdown("**What you need**")
                    for ingredient in recipe["ingredients"]:
                        st.write("• " + ingredient)
                    if recipe["missing_ingredients"]:
                        st.warning("Missing: " + ", ".join(recipe["missing_ingredients"]))
                    if recipe["substitutions"]:
                        st.markdown("**Easy swaps**")
                        for suggestion in recipe["substitutions"]:
                            st.write("• " + suggestion)
                with steps_col:
                    st.markdown("**Let's cook**")
                    for step_number, instruction in enumerate(recipe["instructions"], 1):
                        st.write(f"{step_number}. {instruction}")
                st.divider()
                n1, n2, n3, n4 = st.columns(4)
                n1.metric("Calories", f"{recipe['calories']} kcal")
                n2.metric("Protein", f"{recipe['protein_g']} g")
                n3.metric("Carbs", f"{recipe['carbs_g']} g")
                n4.metric("Fat", f"{recipe['fat_g']} g")
                if recipe["missing_ingredients"]:
                    if st.button("＋  Add missing items to shopping list", key=f"add_{index}"):
                        st.session_state.shopping_list = list(
                            dict.fromkeys(st.session_state.shopping_list + recipe["missing_ingredients"])
                        )
                        st.success("Missing ingredients added to your shopping list.")

elif page == "Shopping List":
    page_header("STEP 04 · SHOP WITH PURPOSE", "Your shopping list", "Only add what you need. Your list brings together missing ingredients from the recipes you want to make.")
    st.markdown(
        f'<div class="feature-tile"><div class="section-kicker">SHOPPING SUMMARY</div>'
        f'<div class="tile-title">{len(st.session_state.shopping_list)} items on your list</div>'
        '<div class="tile-copy">You can edit this list, add extra items, or download it before heading to the store.</div></div>',
        unsafe_allow_html=True,
    )
    st.write("")
    with st.container(border=True):
        st.markdown('<div class="section-heading">What do you need?</div>', unsafe_allow_html=True)
        new_item = st.text_input("Add an item", placeholder="e.g. parmesan cheese", label_visibility="collapsed")
        if st.button("＋  Add item"):
            if new_item.strip():
                st.session_state.shopping_list = list(dict.fromkeys(st.session_state.shopping_list + [new_item.strip()]))
                st.rerun()
        if st.session_state.shopping_list:
            edited_list = st.text_area(
                "Shopping list (one item per line)",
                value="\n".join(st.session_state.shopping_list),
                height=220,
            )
            save_col, download_col = st.columns(2)
            with save_col:
                if st.button("Save shopping list", use_container_width=True):
                    st.session_state.shopping_list = [item.strip() for item in edited_list.splitlines() if item.strip()]
                    st.success("Shopping list saved.")
            with download_col:
                st.download_button(
                    "Download list",
                    "\n".join([item.strip() for item in edited_list.splitlines() if item.strip()]),
                    file_name="fridgechef_shopping_list.txt",
                    use_container_width=True,
                )
        else:
            st.info("Your list is empty. Generate a recipe and add its missing ingredients here.")


st.divider()
st.markdown(
    '<div class="muted-note">FRIDGECHEF MVP · Nutrition values are AI estimates. Always verify allergens, '
    'ingredient freshness, food safety, and recipe suitability. Meituan integration and permanent '
    'database storage are not included yet.</div>',
    unsafe_allow_html=True,
)
