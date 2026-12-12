# FridgeChef

FridgeChef is an AI-powered kitchen inventory and recipe assistant built with Python and Streamlit. It helps users track ingredients, manage date reminders, create recipes from available food, and prepare shopping lists.

## Current access limitation

**The currently deployed web app can only be accessed when connected to a VPN with its location set to the United States (US).** Connect to a US VPN server before opening or refreshing the hosted app. Access without a US VPN, or through a VPN server in another country, may not work.

This is a limitation of the current hosted deployment. It is not a requirement for running the project locally.

## Features

- Create an account and sign in using a username and password.
- Save a personal food inventory between visits.
- Scan a fridge using a camera or upload a photo; AI identifies visible ingredients.
- Add ingredients manually.
- Correct common ingredient spelling mistakes.
- Get an AI-suggested **Use by** or **Best before** category based on the food type.
- Enter dates for ingredients and see reminders for items nearing or past those dates.
- Generate recipe suggestions based on ingredients in the inventory.
- Prioritize recipes using ingredients whose entered dates are coming up soon, with **USE SOON** labels.
- Exclude ingredients with dates in the past from new recipe suggestions.
- Generate an optional AI food image for an individual recipe.
- View recipe generation history.
- Create, edit, save, and download a shopping list.

## How it works

FridgeChef uses three main services:

- **Streamlit Community Cloud** hosts the web application.
- **Supabase** handles user authentication and persistent storage.
- **OpenAI API** powers ingredient recognition, inventory cleanup, recipe generation, and optional recipe images.

## Account sign-in note

FridgeChef presents a username-and-password sign-in flow. Internally, each username is mapped to a non-deliverable identifier ending in `@fridgechef.invalid` because Supabase Password Auth requires an email address or phone number as its identifier.

For this demo:
- Keep the Supabase Email provider enabled.
- Turn **Confirm email** off so users can sign in immediately without email verification.
- Email-based password recovery is not available. Users should keep their passwords safe.

This is a prototype authentication approach, not a recommended design for a production service.

## Supabase setup

1. Create a project at [Supabase](https://supabase.com/dashboard).
2. Open the project's **SQL Editor**.
3. Open `supabase/schema.sql` from this repository, copy the full SQL script, paste it into a new query, and run it. This creates the FridgeChef data table and a Row Level Security policy.
4. In **Project Settings → API Keys**, copy the **Project URL** and the **Publishable key** (starts with `sb_publishable_`). A legacy `anon` key is also supported if that is what your project provides.
5. In **Authentication → Sign In / Providers → Email**, keep the Email provider enabled and turn **Confirm email** off.

**Never put a Supabase `service_role` or `sb_secret_` key in the app's secrets.**

## Streamlit secrets

In Streamlit Community Cloud, open **Manage app → Settings → Secrets** and add your credentials:

```toml
OPENAI_API_KEY = "your-openai-api-key"
SUPABASE_URL = "https://your-project-ref.supabase.co"
SUPABASE_PUBLISHABLE_KEY = "sb_publishable_your-key"
```

If your Supabase project only provides the legacy anon key, use this setting instead of `SUPABASE_PUBLISHABLE_KEY`:

```toml
SUPABASE_ANON_KEY = "your-supabase-anon-key"
```

Save the secrets and reboot the app. Do not commit API keys or `.streamlit/secrets.toml` to GitHub.

## First use

1. Open the deployed FridgeChef app. Remember that the hosted version currently requires a US VPN.
2. Select **Create account**.
3. Choose a unique username (3–20 characters; letters, numbers, periods, underscores, and hyphens) and a password of at least 8 characters.
4. Your account should be created and signed in without an email verification step.
5. On later visits, select **Log in** and use the same username and password.

Your inventory, entered dates, recipe text and history, and shopping list are stored in Supabase. Recipe images are kept in the current session and are not saved as permanent image files. Supabase Row Level Security is used to restrict each account to its own data.

## Run locally

1. Install Python 3.10 or newer.
2. Clone or download this repository.
3. Install the dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Set the environment variables shown in the **Streamlit secrets** section, or create a local `.streamlit/secrets.toml` file containing them. Keep this file out of Git.
5. Start the app:

   ```bash
   streamlit run app.py
   ```

## Notes and limitations

- Ingredient recognition depends on photo quality and may not identify every item correctly. Review the results before saving them.
- You must enter ingredient dates yourself. The AI suggests a **Use by** or **Best before** category; it does not determine the actual expiry date or inspect food freshness.
- Always follow the date wording on the product packaging and use your own judgment about food safety.
- Recipe suggestions are based on the inventory information provided. Check ingredients, allergens, and cooking instructions before preparing a dish.
- Nutrition information is AI-estimated and is not verified against a dedicated nutrition database.
- Optional recipe image generation uses the OpenAI API and may incur additional usage costs.
- Email-based password reset is not available in the current username-only sign-in setup.
- Meituan integration is not currently implemented.

## Project files

- `app.py` — Streamlit application.
- `requirements.txt` — Python dependencies.
- `supabase/schema.sql` — database table and Row Level Security setup.
- `README.md` — project setup and usage guide.
