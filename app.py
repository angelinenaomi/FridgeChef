import os
import json
import base64
import re
from io import BytesIO
from datetime import date, datetime, timezone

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
        return None, "Add OPENAI_API_KEY to Streamlit Secrets to enable AI features."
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
        return None, "Add OPENAI_API_KEY to Streamlit Secrets to generate recipe photos."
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



def inventory_cleanup_schema():
    return {
        "name": "cleaned_inventory",
        "schema": {
            "type": "object",
            "properties": {
                "items": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "original_name": {"type": "string"},
                            "corrected_name": {"type": "string"},
                            "date_type": {"type": "string", "enum": ["Use by", "Best before"]},
                            "confidence": {"type": "string", "enum": ["High", "Medium", "Low"]},
                        },
                        "required": ["original_name", "corrected_name", "date_type", "confidence"],
                        "additionalProperties": False,
                    },
                }
            },
            "required": ["items"],
            "additionalProperties": False,
        },
    }


def fallback_date_type(item_name):
    """Conservative offline recommendation when AI text correction is unavailable."""
    name = item_name.lower()
    perishable_terms = [
        "chicken", "beef", "pork", "lamb", "turkey", "meat", "fish", "salmon",
        "tuna", "shrimp", "prawn", "seafood", "crab", "raw", "minced meat",
        "milk", "yogurt", "yoghurt", "cream", "fresh cheese", "tofu", "tempeh",
        "cooked rice", "leftover", "ready meal", "salad", "deli",
        "ayam", "sapi", "babi", "ikan", "udang", "daging", "susu", "tahu",
    ]
    return "Use by" if any(term in name for term in perishable_terms) else "Best before"


def normalize_inventory_items(raw_items):
    """Correct obvious ingredient typos and assign a suggested date-label category."""
    inputs = [str(item).strip() for item in raw_items if str(item).strip()]
    if not inputs:
        return [], {}, {}, None

    prompt = f"""
Clean this kitchen inventory list. Return exactly one result for each input item, in the
same order. Correct obvious spelling mistakes in food names (for example, 'tomatos' to
'tomatoes', 'chiken' to 'chicken', 'spinich' to 'spinach'). Use a familiar, concise food
name. Do not invent extra ingredients or change the food into a different ingredient.
Preserve meaningful varieties and descriptors.

For each corrected food, recommend one default date-label category:
- Use by: typically highly perishable chilled foods that can become unsafe relatively quickly,
  such as fresh raw meat, poultry, fish, seafood, and chilled ready-to-eat meals.
- Best before: typically dry or shelf-stable foods, canned/jarred goods, grains, pasta,
  flour, snacks, spices, oils, and other products where the date mainly describes quality.
For fresh produce, bakery, dairy, frozen foods, or ambiguous items, use the most typical
category for that food type and set confidence to Medium or Low when uncertain.

This is only an inventory reminder recommendation. It is NOT a legal determination and
must never override the exact date wording printed on the product package. Use the package
label if it explicitly says something different.

Input items:
{json.dumps(inputs, ensure_ascii=False)}
"""
    result, error = ask_ai(prompt, output_schema=inventory_cleanup_schema())

    # Offline fallback: preserve original entries and mark date category as a low-confidence hint.
    if error or not result:
        corrections = {
            "tomatos": "Tomatoes",
            "chiken": "Chicken",
            "spinich": "Spinach",
            "brocolli": "Broccoli",
            "strawbery": "Strawberry",
            "potatos": "Potatoes",
            "lettus": "Lettuce",
            "cucmber": "Cucumber",
            "bananna": "Banana",
            "mushrom": "Mushroom",
        }
        cleaned, metadata, rename_map = [], {}, {}
        for original in inputs:
            corrected = corrections.get(original.lower(), original.strip())
            rename_map[original] = corrected
            if corrected.casefold() not in {x.casefold() for x in cleaned}:
                cleaned.append(corrected)
            metadata[corrected] = {
                "date_type": fallback_date_type(corrected),
                "confidence": "Low",
                "original_name": original,
            }
        return cleaned, metadata, rename_map, error

    cleaned, metadata, rename_map = [], {}, {}
    for row in result.get("items", []):
        original = row.get("original_name", "").strip()
        if not original:
            continue
        corrected = row.get("corrected_name", "").strip() or original
        date_type = row.get("date_type", fallback_date_type(corrected))
        confidence = row.get("confidence", "Low")
        rename_map[original] = corrected
        if corrected.casefold() not in {x.casefold() for x in cleaned}:
            cleaned.append(corrected)
        metadata[corrected] = {
            "date_type": date_type,
            "confidence": confidence,
            "original_name": original,
        }

    # Protect against a partial model response: keep any input that was not returned.
    for original in inputs:
        if original not in rename_map:
            rename_map[original] = original
            if original.casefold() not in {x.casefold() for x in cleaned}:
                cleaned.append(original)
            metadata.setdefault(original, {
                "date_type": fallback_date_type(original),
                "confidence": "Low",
                "original_name": original,
            })
    return cleaned, metadata, rename_map, None



# ---------- Supabase authentication and persistence ----------
def supabase_config():
    try:
        url = os.getenv("SUPABASE_URL") or st.secrets.get("SUPABASE_URL")
        key = (
            os.getenv("SUPABASE_PUBLISHABLE_KEY")
            or os.getenv("SUPABASE_ANON_KEY")
            or st.secrets.get("SUPABASE_PUBLISHABLE_KEY")
            or st.secrets.get("SUPABASE_ANON_KEY")
        )
    except Exception:
        url, key = os.getenv("SUPABASE_URL"), os.getenv("SUPABASE_PUBLISHABLE_KEY") or os.getenv("SUPABASE_ANON_KEY")
    return url, key


def create_supabase_client():
    url, key = supabase_config()
    if not url or not key:
        return None
    from supabase import create_client
    return create_client(url, key)


def serialize_expiry_dates(values):
    result = {}
    for item, entry in values.items():
        if isinstance(entry, date):
            result[item] = {"date": entry.isoformat(), "type": "Use by"}
        elif isinstance(entry, dict):
            raw_date = entry.get("date")
            result[item] = {
                "date": raw_date.isoformat() if isinstance(raw_date, date) else raw_date,
                "type": entry.get("type", "Use by"),
            }
    return result


def deserialize_expiry_dates(values):
    result = {}
    for item, entry in (values or {}).items():
        if isinstance(entry, dict):
            raw_date = entry.get("date")
            try:
                restored_date = date.fromisoformat(raw_date) if isinstance(raw_date, str) and raw_date else raw_date
            except ValueError:
                restored_date = None
            result[item] = {"date": restored_date, "type": entry.get("type", "Use by")}
    return result


def load_user_data(client, user_id):
    response = (
        client.table("fridgechef_user_data")
        .select("*")
        .eq("user_id", user_id)
        .limit(1)
        .execute()
    )
    rows = response.data or []
    if not rows:
        st.session_state.inventory = []
        st.session_state.ingredient_meta = {}
        st.session_state.expiry_dates = {}
        st.session_state.recipes = []
        st.session_state.recipe_history = []
        st.session_state.shopping_list = []
        st.session_state.recipe_images = {}
        return

    row = rows[0]
    st.session_state.inventory = row.get("inventory") or []
    st.session_state.ingredient_meta = row.get("ingredient_meta") or {}
    st.session_state.expiry_dates = deserialize_expiry_dates(row.get("expiry_dates") or {})
    st.session_state.recipes = row.get("recipes") or []
    st.session_state.recipe_history = row.get("recipe_history") or []
    st.session_state.shopping_list = row.get("shopping_list") or []
    st.session_state.recipe_images = {}


def save_user_data(client, user_id):
    payload = {
        "user_id": user_id,
        "inventory": st.session_state.get("inventory", []),
        "ingredient_meta": st.session_state.get("ingredient_meta", {}),
        "expiry_dates": serialize_expiry_dates(st.session_state.get("expiry_dates", {})),
        "recipes": st.session_state.get("recipes", []),
        "recipe_history": st.session_state.get("recipe_history", [])[-100:],
        "shopping_list": st.session_state.get("shopping_list", []),
        "updated_at": datetime.now(timezone.utc).isoformat(),
    }
    client.table("fridgechef_user_data").upsert(payload, on_conflict="user_id").execute()


def username_to_auth_email(username):
    # Supabase password auth uses an email identifier internally.
    # The app exposes only usernames and uses a non-deliverable reserved domain.
    return f"{username.lower()}@fridgechef.invalid"


def activate_authenticated_user(client, auth_response, username):
    user = getattr(auth_response, "user", None)
    if user is None:
        raise RuntimeError("Supabase did not return a user profile after sign-in.")
    st.session_state["supabase_client"] = client
    st.session_state["auth_user_id"] = str(user.id)
    st.session_state["auth_username"] = username
    load_user_data(client, str(user.id))
    st.session_state["data_loaded"] = True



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
            "use_soon": {"type": "boolean"},
            "use_soon_ingredients": {"type": "array", "items": {"type": "string"}},
        },
        "required": [
            "title", "description", "prep_minutes", "cook_minutes", "difficulty",
            "ingredients", "instructions", "calories", "protein_g", "carbs_g",
            "fat_g", "substitutions", "missing_ingredients", "use_soon",
            "use_soon_ingredients",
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


def get_expired_items():
    """Return ingredients whose user-entered date is before today, regardless of date label type."""
    today = date.today()
    expired = []
    for item in st.session_state.inventory:
        entry = st.session_state.expiry_dates.get(item, {})
        raw_date = entry.get("date") if isinstance(entry, dict) else entry
        if isinstance(raw_date, str):
            try:
                raw_date = date.fromisoformat(raw_date)
            except ValueError:
                raw_date = None
        if isinstance(raw_date, date) and raw_date < today:
            expired.append({
                "name": item,
                "date": raw_date,
                "type": entry.get("type", "Unknown") if isinstance(entry, dict) else "Unknown",
            })
    return expired


def recipe_uses_any_named_item(recipe, item_names):
    for item in item_names:
        item_tokens = normalize_recipe_ingredient(item)
        if not item_tokens:
            continue
        for line in recipe.get("ingredients", []):
            line_tokens = normalize_recipe_ingredient(line)
            if item_tokens.issubset(line_tokens) or line_tokens.issubset(item_tokens):
                return True
    return False


def get_expiring_soon_items(days=3):
    """Return inventory items with a user-entered date from today through the next N days."""
    today = date.today()
    soon = []
    for item in st.session_state.inventory:
        entry = st.session_state.expiry_dates.get(item, {})
        raw_date = entry.get("date") if isinstance(entry, dict) else entry
        if isinstance(raw_date, str):
            try:
                raw_date = date.fromisoformat(raw_date)
            except ValueError:
                raw_date = None
        if isinstance(raw_date, date):
            remaining = (raw_date - today).days
            if 0 <= remaining <= days:
                soon.append({"name": item, "date": raw_date, "days_left": remaining})
    return soon


def normalize_recipe_ingredient(value):
    """Remove quantities and preparation words so an ingredient can be matched to inventory."""
    text = str(value).lower().split(",")[0]
    # Fridge scanner labels may append quantities after an em dash.
    text = re.split(r"[—–|]", text)[0]
    text = re.sub(r"\([^)]*\)", " ", text)
    text = re.sub(
        r"^\s*(?:\d+\s*/\s*\d+|\d+(?:\.\d+)?)\s*"
        r"(?:g|kg|mg|ml|l|oz|lb|lbs|cup|cups|tbsp|tsp|tablespoon|tablespoons|"
        r"teaspoon|teaspoons|piece|pieces|slice|slices|clove|cloves|large|small|"
        r"medium|handful|bunch|pinch|can|cans|pack|packs)?\s*",
        "",
        text,
    )
    remove_words = {
        "fresh", "frozen", "dried", "chopped", "diced", "sliced", "minced",
        "crushed", "grated", "shredded", "peeled", "cooked", "uncooked", "extra", "virgin",
        "boneless", "skinless", "beaten", "optional", "finely", "roughly",
        "breast", "thigh", "drumstick", "fillet", "steak", "ground", "leaf",
        "to", "taste", "for", "garnish", "as", "needed", "divided",
    }
    aliases = {
        "tomatoes": "tomato", "potatoes": "potato", "onions": "onion",
        "eggs": "egg", "mushrooms": "mushroom", "carrots": "carrot",
        "chilies": "chili", "chillies": "chili", "scallions": "onion",
        "scallion": "onion", "spring": "green", "zucchini": "courgette", "aubergine": "eggplant",
        "capsicum": "bellpepper", "coriander": "cilantro",
    }
    tokens = []
    for token in re.findall(r"[a-z]+", text):
        token = aliases.get(token, token)
        if token.endswith("ies") and len(token) > 4:
            token = token[:-3] + "y"
        elif token.endswith("s") and not token.endswith("ss") and len(token) > 3:
            token = token[:-1]
        # Filter preparation descriptors after singularizing plurals (e.g. breasts -> breast).
        if token in remove_words:
            continue
        tokens.append(token)
    return set(tokens)


PANTRY_STAPLE_TOKENS = {
    "salt", "pepper", "black", "white", "water", "cooking", "oil",
    "olive", "vegetable", "neutral",
}


def recipe_missing_from_inventory(recipe, available_items):
    """Reject recipes with ingredients that are neither in inventory nor basic pantry staples."""
    inventory_token_sets = [
        (item, normalize_recipe_ingredient(item))
        for item in available_items
        if normalize_recipe_ingredient(item)
    ]
    missing = []
    for ingredient in recipe.get("ingredients", []):
        tokens = normalize_recipe_ingredient(ingredient)
        if not tokens:
            continue
        is_staple = tokens.issubset(PANTRY_STAPLE_TOKENS)
        is_available = any(tokens.issubset(item_tokens) for _, item_tokens in inventory_token_sets)
        # A complete inventory item may contain a more specific cut/variety than the recipe line.
        if not (is_staple or is_available):
            missing.append(ingredient)
    for declared_missing in recipe.get("missing_ingredients", []):
        if declared_missing and declared_missing not in missing:
            missing.append(declared_missing)
    return missing


def recipe_uses_expiring_item(recipe, expiring_items):
    expiring_names = [entry["name"] for entry in expiring_items]
    declared = recipe.get("use_soon_ingredients", [])
    matches = []
    for item in expiring_names:
        item_tokens = normalize_recipe_ingredient(item)
        for line in recipe.get("ingredients", []):
            line_tokens = normalize_recipe_ingredient(line)
            if item_tokens and (item_tokens.issubset(line_tokens) or line_tokens.issubset(item_tokens)):
                matches.append(item)
                break
    declared_match = any(
        any(
            normalize_recipe_ingredient(name).issubset(normalize_recipe_ingredient(item))
            or normalize_recipe_ingredient(item).issubset(normalize_recipe_ingredient(name))
            for item in expiring_names
        )
        for name in declared
    ) if declared else False
    return list(dict.fromkeys(matches)), declared_match


def validate_recipe_batch(recipes, inventory, expiring_items, expected_use_soon=0):
    valid = []
    rejected_reasons = []
    use_soon_count = 0
    for recipe in recipes:
        missing = recipe_missing_from_inventory(recipe, inventory)
        matched_expiring, declared_expiring_match = recipe_uses_expiring_item(recipe, expiring_items)
        flagged_use_soon = bool(recipe.get("use_soon", False))
        problems = []
        if missing:
            problems.append("contains ingredients not in inventory: " + ", ".join(missing))
        if flagged_use_soon:
            if expected_use_soon == 0:
                problems.append("is marked USE SOON but no inventory ingredients are expiring within 3 days")
            elif use_soon_count >= expected_use_soon:
                problems.append(f"exceeds the requested limit of {expected_use_soon} USE SOON recipes")
            elif not matched_expiring:
                problems.append("is marked USE SOON but does not actually use an ingredient expiring within 3 days")
            else:
                recipe["use_soon_ingredients"] = matched_expiring
        elif len(valid) < expected_use_soon and len(expiring_items) > 0 and len(valid) == 0:
            # Do not silently turn an ordinary recipe into a priority recipe.
            pass
        if problems:
            rejected_reasons.append(f"{recipe.get('title', 'Untitled recipe')}: " + "; ".join(problems))
            continue
        if flagged_use_soon:
            use_soon_count += 1
        valid.append(recipe)

    if expected_use_soon and use_soon_count < expected_use_soon:
        rejected_reasons.append(
            f"Only {use_soon_count} valid USE SOON recipes were returned; {expected_use_soon} were requested."
        )
    return valid, rejected_reasons, use_soon_count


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
    "ingredient_meta": {},
    "recipe_history": [],
}.items():
    if state_key not in st.session_state:
        st.session_state[state_key] = default


# ---------- Username and password sign-in ----------
if not st.session_state.get("auth_user_id"):
    st.markdown(
        '<div class="hero-panel"><div class="hero-kicker">WELCOME TO FRIDGECHEF</div>'
        '<div class="hero-title">Your kitchen,<br>saved in one place.</div>'
        '<div class="hero-copy">Create a username and password to keep your ingredients, expiry dates, recipes, and shopping lists for your next visit.</div></div>',
        unsafe_allow_html=True,
    )
    supabase_url, supabase_key = supabase_config()
    if not supabase_url or not supabase_key:
        st.error("The database is not connected. Add your Supabase URL and Publishable Key in Streamlit App Settings → Secrets.")
        st.code(
            'SUPABASE_URL = "https://your-project.supabase.co"\n'
            'SUPABASE_PUBLISHABLE_KEY = "sb_publishable_your-key"',
            language="toml",
        )
        st.stop()

    try:
        auth_client = create_supabase_client()
    except Exception as exc:
        st.error("Could not connect to Supabase: " + str(exc))
        st.stop()

    auth_mode = st.radio("Account", ["Log in", "Create account"], horizontal=True)
    if auth_mode == "Create account":
        st.caption("No email address is required. Choose a unique username and keep your password somewhere safe.")
    with st.form("fridgechef_auth_form"):
        username_input = st.text_input("Username", placeholder="e.g. naomi_chef")
        password_input = st.text_input("Password", type="password", placeholder="At least 8 characters")
        confirm_password = ""
        if auth_mode == "Create account":
            confirm_password = st.text_input("Confirm password", type="password")
        submitted_auth = st.form_submit_button(
            "Log in" if auth_mode == "Log in" else "Create my account",
            use_container_width=True,
        )

    if submitted_auth:
        username = username_input.strip().lower()
        valid_username = bool(re.fullmatch(r"[a-z0-9][a-z0-9_.-]{2,19}", username))
        if not username or not password_input:
            st.warning("Enter your username and password.")
        elif not valid_username:
            st.warning("Username must be 3–20 characters and use only letters, numbers, periods, underscores, or hyphens. It must start with a letter or number.")
        elif auth_mode == "Create account" and password_input != confirm_password:
            st.warning("The passwords do not match.")
        elif auth_mode == "Create account" and len(password_input) < 8:
            st.warning("Use a password with at least 8 characters.")
        else:
            internal_login_id = username_to_auth_email(username)
            try:
                if auth_mode == "Create account":
                    auth_response = auth_client.auth.sign_up(
                        {
                            "email": internal_login_id,
                            "password": password_input,
                            "options": {"data": {"username": username}},
                        }
                    )
                    if getattr(auth_response, "session", None):
                        activate_authenticated_user(auth_client, auth_response, username)
                        st.success("Your account has been created.")
                        st.rerun()
                    else:
                        st.error(
                            "Sign-up did not return a login session. In your Supabase Dashboard, "
                            "open Authentication → Sign In / Providers → Email and turn OFF "
                            "Confirm email. Username accounts do not have an inbox for verification."
                        )
                else:
                    auth_response = auth_client.auth.sign_in_with_password(
                        {"email": internal_login_id, "password": password_input}
                    )
                    activate_authenticated_user(auth_client, auth_response, username)
                    st.rerun()
            except Exception as exc:
                st.error("Sign-in or account creation failed: " + str(exc))

    st.warning(
        "Important: Username-only accounts do not have an email address for password recovery. "
        "If you forget your password, the account cannot currently be recovered. Keep your password safe."
    )
    st.stop()


# Restore the current user's database connection after sign-in.
if "supabase_client" not in st.session_state or st.session_state.supabase_client is None:
    try:
        st.session_state.supabase_client = create_supabase_client()
    except Exception:
        st.session_state.supabase_client = None

if st.session_state.supabase_client is None:
    st.error("Database connection is not available. Check SUPABASE_URL and SUPABASE_PUBLISHABLE_KEY in Streamlit Secrets.")
    st.stop()

if not st.session_state.get("data_loaded"):
    try:
        load_user_data(st.session_state.supabase_client, st.session_state.auth_user_id)
        st.session_state.data_loaded = True
    except Exception as exc:
        st.error("You are signed in, but the database table or permissions are not ready.")
        st.caption("Run supabase/schema.sql in the Supabase SQL Editor, then refresh the app.")
        st.code(str(exc))
        st.stop()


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
        ["Fridge Scanner", "My Inventory", "Recipe Generator", "Shopping List", "My History"],
        format_func=lambda x: {
            "Fridge Scanner": "📷  Fridge Scanner",
            "My Inventory": "🧺  My Inventory",
            "Recipe Generator": "🍳  Recipe Generator",
            "Shopping List": "🛒  Shopping List",
            "My History": "🕘  My History",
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
    st.divider()
    st.caption("SIGNED IN AS")
    st.caption(st.session_state.get("auth_username", ""))
    if st.button("Log out", use_container_width=True):
        try:
            st.session_state.supabase_client.auth.sign_out()
        except Exception:
            pass
        for key in [
            "supabase_client", "auth_user_id", "auth_username", "auth_email", "data_loaded",
            "inventory", "ingredient_meta", "expiry_dates", "recipes",
            "recipe_history", "shopping_list", "recipe_images",
        ]:
            st.session_state.pop(key, None)
        st.rerun()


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
                        detected_raw = [
                            f"{item['name']} — {item['quantity']}"
                            for item in result["ingredients"]
                        ]
                        cleaned, metadata, rename_map, cleanup_error = normalize_inventory_items(detected_raw)
                        st.session_state.inventory = cleaned
                        st.session_state.ingredient_meta = metadata
                        st.session_state.expiry_dates = {
                            item: entry for item, entry in st.session_state.expiry_dates.items()
                            if item in cleaned
                        }
                        corrections = [
                            f"{original} → {corrected}"
                            for original, corrected in rename_map.items()
                            if original.casefold() != corrected.casefold()
                        ]
                        if corrections:
                            st.info("Spelling corrected: " + "; ".join(corrections))
                        if cleanup_error:
                            st.warning("AI spelling cleanup was unavailable. Detected items were kept; please review their names.")
                        st.success(f"{len(cleaned)} ingredients identified, cleaned, and categorized. Review them in My Inventory.")
            else:
                st.markdown('<div class="muted-note">Your photo is only used to identify visible food items. Hidden ingredients may be missed.</div>', unsafe_allow_html=True)
    with right:
        with st.container(border=True):
            st.markdown('<div class="section-kicker">QUICK ADD</div><div class="section-heading">Prefer typing?</div><div class="section-copy">Add ingredients you already know you have.</div>', unsafe_allow_html=True)
            manual_text = st.text_area("Ingredients", placeholder="eggs, spinich, tomatos, milk", height=132, label_visibility="collapsed")
            st.caption("FridgeChef will fix common typos and automatically suggest a date type for each food.")
            if st.button("＋  Add to my inventory", use_container_width=True):
                additions = [x.strip() for x in re.split(r"[,\n]", manual_text) if x.strip()]
                cleaned, metadata, rename_map, cleanup_error = normalize_inventory_items(additions)
                old_dates = st.session_state.expiry_dates.copy()
                for original, corrected in rename_map.items():
                    if original in old_dates and corrected not in old_dates:
                        old_dates[corrected] = old_dates[original]
                existing = st.session_state.inventory[:]
                st.session_state.inventory = list(dict.fromkeys(existing + cleaned))
                st.session_state.ingredient_meta.update(metadata)
                st.session_state.expiry_dates = old_dates
                corrections = [
                    f"{original} → {corrected}"
                    for original, corrected in rename_map.items()
                    if original.casefold() != corrected.casefold()
                ]
                if corrections:
                    st.info("Spelling corrected: " + "; ".join(corrections))
                if cleanup_error:
                    st.warning("AI spelling cleanup was unavailable. Items were added; please review spelling.")
                else:
                    st.success("Ingredients added and categorized automatically.")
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
        st.markdown('<div class="section-kicker">KITCHEN INVENTORY</div><div class="section-heading">Your ingredients</div><div class="section-copy">Edit the list below. FridgeChef corrects common spelling mistakes and classifies the date type automatically.</div>', unsafe_allow_html=True)
        inventory_text = st.text_area(
            "Ingredients (one per line)",
            value="\n".join(st.session_state.inventory),
            height=190,
            label_visibility="collapsed",
            placeholder="Eggs\nSpinich\nTomatos\nMilk",
        )
        save_col, clear_col = st.columns([1, 1])
        with save_col:
            if st.button("Save & clean up inventory", use_container_width=True):
                raw_items = [item.strip() for item in inventory_text.splitlines() if item.strip()]
                old_dates = st.session_state.expiry_dates.copy()
                cleaned, metadata, rename_map, cleanup_error = normalize_inventory_items(raw_items)
                remapped_dates = {}
                for original, corrected in rename_map.items():
                    entry = old_dates.get(original, old_dates.get(corrected))
                    if entry:
                        remapped_dates[corrected] = entry
                st.session_state.inventory = cleaned
                st.session_state.ingredient_meta = metadata
                st.session_state.expiry_dates = remapped_dates
                corrections = [
                    f"{original} → {corrected}"
                    for original, corrected in rename_map.items()
                    if original.casefold() != corrected.casefold()
                ]
                if corrections:
                    st.info("Spelling corrected: " + "; ".join(corrections))
                if cleanup_error:
                    st.warning("AI cleanup was unavailable. Common typos were corrected where possible; please review the list.")
                else:
                    st.success("Inventory cleaned and date types assigned automatically.")
        with clear_col:
            if st.button("Clear inventory", use_container_width=True):
                st.session_state.inventory = []
                st.session_state.ingredient_meta = {}
                st.session_state.expiry_dates = {}
                st.rerun()

    st.markdown('<div style="height:8px"></div>', unsafe_allow_html=True)
    with st.container(border=True):
        st.markdown('<div class="section-kicker">FRESHNESS TRACKER</div><div class="section-heading">Expiration overview</div><div class="section-copy">Enter one date from the package. FridgeChef automatically recommends Use by or Best before based on the food type—no category selection needed.</div>', unsafe_allow_html=True)
        if not st.session_state.inventory:
            st.info("Your inventory is empty. Scan or add ingredients first.")
        else:
            today = date.today()
            for index, item in enumerate(st.session_state.inventory):
                stored = st.session_state.expiry_dates.get(item, {})
                if isinstance(stored, date):
                    stored = {"date": stored, "type": "Use by"}
                stored_date = stored.get("date") if isinstance(stored, dict) else None
                auto_meta = st.session_state.ingredient_meta.get(item, {})
                auto_type = auto_meta.get(
                    "date_type",
                    stored.get("type", fallback_date_type(item)) if isinstance(stored, dict) else fallback_date_type(item),
                )
                confidence = auto_meta.get("confidence", "Low")

                item_col, date_col = st.columns([1.2, 1])
                item_col.markdown(f"**{item}**")
                item_col.caption(f"Auto category: {auto_type} · {confidence.lower()} confidence")
                picked = date_col.date_input(
                    "Expiry date",
                    value=stored_date,
                    key=f"expiry_date_{item}",
                    format="DD/MM/YYYY",
                    label_visibility="collapsed",
                )
                if picked:
                    st.session_state.expiry_dates[item] = {"date": picked, "type": auto_type}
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
            metric2.metric("Past use-by date", len(past_use_by))
            metric3.metric("Past best-before", len(past_best_before))

            if past_use_by:
                st.error(
                    "**Past recommended Use-by date:** "
                    + ", ".join(f"{item} ({expiry.strftime('%d %b %Y')})" for item, expiry in past_use_by)
                    + ". Check the package's exact wording and local food-safety guidance before deciding; FridgeChef's category is an AI recommendation, not a safety inspection."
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
                '<div class="muted-note">FridgeChef cleans up common typos and recommends a date category from the food name. The exact label on the package always takes priority; the app cannot inspect freshness or storage conditions.</div>',
                unsafe_allow_html=True,
            )


elif page == "Recipe Generator":
    page_header("STEP 03 · GET INSPIRED", "What shall we cook?", "Real dishes, familiar menus, and smart suggestions for ingredients you should use soon.")
    expiring_items = get_expiring_soon_items(days=3)
    expired_items = get_expired_items()
    expired_names = [item["name"] for item in expired_items]
    available_inventory = [item for item in st.session_state.inventory if item not in expired_names]

    if st.session_state.inventory:
        st.markdown(
            '<div class="feature-tile"><div class="section-kicker">READY TO USE</div>'
            f'<div class="tile-title">{len(available_inventory)} available ingredients · {len(expired_items)} expired and excluded</div>'
            f'<div class="tile-copy">{", ".join(available_inventory) if available_inventory else "No ingredients currently available for recipes."}</div></div>',
            unsafe_allow_html=True,
        )
    else:
        st.warning("Add ingredients in Fridge Scanner or My Inventory first.")

    if expired_items:
        expired_labels = ", ".join(
            f"{item['name']} (date passed: {item['date'].strftime('%d %b %Y')})"
            for item in expired_items
        )
        st.error("⛔ **Excluded from recipe generation because the entered date has passed:** " + expired_labels)
        st.caption("FridgeChef will not include these ingredients in new recipe suggestions, regardless of whether the date category is Use by or Best before.")

    if expiring_items:
        names = ", ".join(
            f"{item['name']} ({'today' if item['days_left'] == 0 else str(item['days_left']) + ' day(s) left'})"
            for item in expiring_items
        )
        st.warning("🔥 **Ingredients to use soon:** " + names)
        st.caption("Two recipe suggestions will be prioritized around these ingredients and marked USE SOON.")
    else:
        st.info("No ingredients are marked as expiring within the next 3 days. You will receive regular recipe suggestions.")

    with st.container(border=True):
        st.markdown('<div class="section-kicker">YOUR COOKING PREFERENCES</div><div class="section-heading">Make it your own</div><div class="section-copy">FridgeChef focuses on recognizable dishes you would actually find on a restaurant menu or in a home cookbook.</div>', unsafe_allow_html=True)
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
        elif not available_inventory:
            st.warning("All ingredients with entered dates are expired. Update or remove their dates, or add new ingredients, before generating recipes.")
        else:
            inventory_snapshot = list(available_inventory)
            expiring_names = [item["name"] for item in expiring_items if item["name"] in inventory_snapshot]
            target_count = 5
            expected_use_soon = 2 if expiring_names else 0
            validation_feedback = []
            final_recipes = []
            last_error = None

            base_prompt = f"""
You are a professional recipe editor for a practical home-cooking app.
Return exactly {target_count} recipes if possible. Every suggestion must be a REAL,
recognizable, conventional dish that people commonly cook or order and that has a
clear established name. Prefer familiar menu dishes such as chicken teriyaki rice bowl,
egg fried rice, tomato and egg stir-fry, spinach omelette, chicken soup, classic tomato
pasta, beef and broccoli, or other genuinely established dishes that fit the inventory.
These are examples of dish styles, not recipes that must be used.

Do NOT invent novelty mashups, random ingredient combinations, or menu names created
just by joining two unrelated ingredients. Do not combine beef and egg, for example,
unless the requested cuisine has a recognizable traditional dish that uses both.
Do not force every available ingredient into every recipe. Select a coherent subset
that naturally belongs in the dish. Keep the dish's normal culinary identity and method.

STRICT INVENTORY AND EXPIRY RULE:
Available ingredients (not expired): {inventory_snapshot}
The following ingredients have passed their entered date and are strictly forbidden:
{expired_names}
Never use, list, suggest, substitute, or include any expired ingredient in a recipe.
This applies to both Use by and Best before dates in this app. If an ingredient is expired,
it is unavailable even if it might otherwise be safe or usable.

You may use only those available ingredients plus basic staples: water, salt, pepper,
and cooking oil. Do not add soy sauce, garlic, onion, butter, cheese, herbs, sauces,
rice, flour, or any other ingredient unless it is explicitly in the inventory.
Every ingredient listed in a recipe must be available or one of those basic staples.
Set missing_ingredients to an empty array for every recipe. If you cannot create a
coherent dish from the inventory, do not invent one just to fill the list.

User preferences:
Diet: {diet}
Allergies to avoid: {allergies or "None specified"}
Equipment: {equipment}
Cuisine: {cuisine}
Maximum cooking time: {max_time} minutes
Servings: {servings}
Other preferences: {preferences}

EXPIRY PRIORITY:
Ingredients with user-entered dates within the next 3 days: {expiring_names}
Create exactly {expected_use_soon} priority recipe(s) first (if any). Mark these with
use_soon=true and list the specific expiring inventory ingredients they use in
use_soon_ingredients. The recipe must genuinely use at least one of those expiring
ingredients as a meaningful ingredient, not just a garnish. Give these recipes normal,
recognizable dish names and place them first in the output.
All remaining recipes must have use_soon=false and use_soon_ingredients=[].
If no ingredients are expiring soon, all recipes must have use_soon=false.

For every recipe provide:
- title and a short natural description
- prep_minutes, cook_minutes, difficulty
- ingredient quantities and numbered cooking instructions
- estimated calories, protein_g, carbs_g, and fat_g per serving
- practical substitutions, but do not list substitutions as ingredients in the actual dish
- missing_ingredients (must be [])
- use_soon boolean and use_soon_ingredients array

Nutrition must be labelled as estimates. Do not claim guaranteed allergen safety.
"""

            for attempt in range(3):
                retry_prompt = base_prompt
                if validation_feedback:
                    retry_prompt += (
                        "\n\nREGENERATION REQUIRED. The previous batch was rejected by the app validator. "
                        "Fix these specific issues and return a fresh complete set of recipes:\n- "
                        + "\n- ".join(validation_feedback)
                    )
                with st.spinner(
                    "Creating familiar menu-style dishes and checking the ingredients... "
                    f"(attempt {attempt + 1}/3)"
                ):
                    result, error = ask_ai(retry_prompt, output_schema=recipe_schema())

                if error:
                    last_error = error
                    break

                candidates = result.get("recipes", [])
                valid, rejected, use_soon_count = validate_recipe_batch(
                    candidates,
                    inventory_snapshot,
                    expiring_items,
                    expected_use_soon=expected_use_soon,
                )
                if len(valid) >= 3 and use_soon_count >= expected_use_soon:
                    final_recipes = valid[:target_count]
                    # Keep USE SOON recipes at the top, then show regular recipes.
                    final_recipes.sort(key=lambda item: not bool(item.get("use_soon", False)))
                    break

                validation_feedback = rejected or [
                    f"Only {len(valid)} usable recipes were returned. Return at least 3, with {expected_use_soon} USE SOON recipes."
                ]
                final_recipes = valid

            if last_error:
                st.error("Recipe generation failed: " + last_error)
            elif len(final_recipes) < 3 or sum(bool(r.get("use_soon")) for r in final_recipes) < expected_use_soon:
                st.session_state.recipes = final_recipes
                st.warning(
                    "FridgeChef rejected recipes that used unavailable ingredients or did not meet the expiry priority. "
                    "The AI could not produce enough valid conventional dishes after 3 attempts. "
                    "Try adding more ingredients or changing your preferences. "
                    + ("Rejected examples: " + "; ".join(validation_feedback[:3]) if validation_feedback else "")
                )
            else:
                st.session_state.recipes = final_recipes
                st.session_state.recipe_history.append({
                    "created_at": datetime.now(timezone.utc).isoformat(),
                    "recipes": final_recipes,
                    "preferences": {
                        "diet": diet,
                        "allergies": allergies,
                        "cuisine": cuisine,
                        "equipment": equipment,
                        "max_time": max_time,
                        "servings": servings,
                        "other_preferences": preferences,
                        "expiring_ingredients": expiring_names,
                        "excluded_expired_ingredients": expired_names,
                    },
                })
                st.session_state.recipe_history = st.session_state.recipe_history[-100:]
                st.success("Your recipes are ready. Unavailable ingredients were filtered out and USE SOON recipes are prioritized.")

    visible_recipes = [
        recipe for recipe in st.session_state.recipes
        if not recipe_uses_any_named_item(recipe, expired_names)
    ]
    hidden_expired_recipe_count = len(st.session_state.recipes) - len(visible_recipes)
    if hidden_expired_recipe_count:
        st.warning(f"{hidden_expired_recipe_count} previously generated recipe(s) were hidden because they include ingredients whose entered dates have now passed.")

    if visible_recipes:
        st.markdown('<div style="height:12px"></div><div class="section-kicker">MADE FOR YOUR KITCHEN</div><div class="section-heading">Your recipe suggestions</div>', unsafe_allow_html=True)
        for index, recipe in enumerate(visible_recipes):
            total_time = recipe["prep_minutes"] + recipe["cook_minutes"]
            image_key = recipe["title"]
            is_use_soon = bool(recipe.get("use_soon", False))
            with st.expander(
                f"{'🔥 USE SOON · ' if is_use_soon else ''}{index + 1}. {recipe['title']} · {total_time} min · {recipe['difficulty']}",
                expanded=(index == 0),
            ):
                if is_use_soon:
                    st.error(
                        "🔥 **USE SOON** — This recipe prioritizes: "
                        + ", ".join(recipe.get("use_soon_ingredients", []))
                    )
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
                st.caption("Nutrition values are estimates, not laboratory measurements.")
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


elif page == "My History":
    page_header("YOUR PERSONAL COOKBOOK", "My history", "Your saved recipe generations, available whenever you come back and log in.")
    history = list(reversed(st.session_state.recipe_history))
    if not history:
        st.info("No recipe history yet. Generate your first recipes and they will be saved here automatically.")
    else:
        st.markdown(f'<div class="feature-tile"><div class="section-kicker">SAVED GENERATIONS</div><div class="tile-title">{len(history)} recipe sessions saved</div><div class="tile-copy">Your history is linked to your account and stays in the database between visits.</div></div>', unsafe_allow_html=True)
        for session_index, entry in enumerate(history):
            created_at = entry.get("created_at", "Saved session")
            try:
                display_date = datetime.fromisoformat(created_at.replace("Z", "+00:00")).astimezone().strftime("%d %b %Y · %H:%M")
            except Exception:
                display_date = created_at
            saved_recipes = entry.get("recipes", [])
            with st.expander(f"{display_date} · {len(saved_recipes)} recipes", expanded=(session_index == 0)):
                prefs = entry.get("preferences", {})
                if prefs:
                    st.caption(
                        f"Diet: {prefs.get('diet', 'Not specified')} · "
                        f"Cuisine: {prefs.get('cuisine', 'Any')} · "
                        f"Servings: {prefs.get('servings', '-')}"
                    )
                for recipe_index, recipe in enumerate(saved_recipes, 1):
                    with st.expander(f"{recipe_index}. {recipe.get('title', 'Saved recipe')}"):
                        st.write(recipe.get("description", ""))
                        st.markdown("**Ingredients**")
                        for ingredient in recipe.get("ingredients", []):
                            st.write("• " + ingredient)
                        st.markdown("**Instructions**")
                        for step_number, instruction in enumerate(recipe.get("instructions", []), 1):
                            st.write(f"{step_number}. {instruction}")
                        st.caption(
                            f"Estimated nutrition per serving: {recipe.get('calories', '-')} kcal · "
                            f"Protein {recipe.get('protein_g', '-')} g · "
                            f"Carbs {recipe.get('carbs_g', '-')} g · Fat {recipe.get('fat_g', '-')} g"
                        )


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


# Save the signed-in user's state to Supabase after each Streamlit interaction.
try:
    save_user_data(
        st.session_state.supabase_client,
        st.session_state.auth_user_id,
    )
except Exception as persistence_error:
    st.error(
        "Your changes could not be saved to the database. "
        "Refresh after the connection is restored. Details: " + str(persistence_error)
    )

st.markdown(
    '<div class="muted-note">FRIDGECHEF MVP · Nutrition values are AI estimates. Always verify allergens, '
    'ingredient freshness, food safety, and recipe suitability. Meituan integration and permanent '
    'database storage are not included yet.</div>',
    unsafe_allow_html=True,
)
