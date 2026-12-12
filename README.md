# FridgeChef

An AI-powered recipe and kitchen inventory application built with Python and Streamlit.

## Project evidence

See [PROJECT_EVIDENCE_REPORT.md](PROJECT_EVIDENCE_REPORT.md) for the current feature audit, screenshot checklist, end-to-end test procedure, test-case table, and planned failure scenarios.

## Features

- Create an account and sign in with a username and password.
- Keep a personal inventory between visits.
- Scan or upload a fridge photo and use AI to identify visible ingredients.
- Automatically correct common ingredient spelling mistakes.
- Recommend a default Use by or Best before category from the food type.
- Save expiry dates and show reminders for items nearing or past their entered dates.
- Generate 3–5 personalized recipes.
- Generate 3–5 recognizable, conventional menu-style recipes instead of arbitrary ingredient combinations.
- Validate recipe ingredients against the saved inventory; reject invalid suggestions and retry generation up to three times.
- Prioritize two recipes around ingredients with user-entered dates within the next three days and mark them **USE SOON**.
- Exclude all ingredients whose entered dates are in the past from new recipe suggestions, regardless of the suggested Use by or Best before category.
- Generate an illustrative AI food photo for an individual recipe on demand.
- Keep a recipe generation history for later reference.
- Save shopping lists and download them.

## Required services

- **Streamlit Community Cloud** to host the app.
- **Supabase** for authentication and persistent PostgreSQL data.
- **OpenAI API** for ingredient recognition, recipe generation, and optional recipe photos.

## Important: username-only sign-in

Supabase Password Auth natively accepts an email address or phone number as its login identifier. FridgeChef therefore maps each username to an internal, non-deliverable sign-in identifier ending in `@fridgechef.invalid`. Users only see and enter their username; they do not need to enter an email address.

Because this internal identifier cannot receive mail, **email confirmation must be disabled** for this demo. Password reset by email is not available. Users must keep their passwords safe. This is a prototype convenience, not a recommended production authentication design.

## One-time Supabase setup

1. Create a project at https://supabase.com/dashboard.
2. Open **SQL Editor** in your Supabase project.
3. Open this repository's `supabase/schema.sql`, copy its full contents, paste into a new SQL query, and run it. This creates the FridgeChef data table and a Row Level Security policy so each signed-in user can access only their own data.
4. In **Project Settings → API Keys**, copy the **Project URL** and the **Publishable key** (starts with `sb_publishable_`). A legacy `anon` key also works if that is what your project provides. Never use a `service_role` or `sb_secret_` key in this app.
5. In **Authentication → Sign In / Providers → Email**, keep the Email provider enabled but turn **OFF Confirm email**. This prevents verification messages from being sent and allows sign-up to return an active session.

## Streamlit Community Cloud secrets

Open the deployed app's **Manage app → Settings → Secrets** and keep your existing OpenAI key. Add:

```toml
OPENAI_API_KEY = "your-openai-api-key"
SUPABASE_URL = "https://your-project-ref.supabase.co"
SUPABASE_PUBLISHABLE_KEY = "sb_publishable_your-key"
```

If your Supabase project only has the legacy anon key, use:

```toml
SUPABASE_ANON_KEY = "your-supabase-anon-key"
```

Save the secrets and reboot the Streamlit app.

## First use

1. Open the deployed Streamlit app.
2. Select **Create account**.
3. Choose a unique username (3–20 characters; letters, numbers, periods, underscores, and hyphens) and a password of at least 8 characters.
4. Your account is created and you are signed in immediately; no email address or verification step is required.
5. On future visits, select **Log in** and enter the same username and password.

Your inventory, expiry dates, generated recipes, recipe history, and shopping list are saved to Supabase. Each account can access only its own row in the database, enforced by Supabase Row Level Security.

## Run locally

1. Install Python 3.10 or newer.
2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Add the environment variables above, or put them in a local `.streamlit/secrets.toml` file that is not committed to Git.
4. Start the application:

   ```bash
   streamlit run app.py
   ```

## Notes and limitations

- Username-only accounts cannot use email password recovery. A forgotten password currently means the account cannot be recovered.
- Recipe photos are generated only when the user clicks the photo button. Image generation is billed separately according to OpenAI API usage.
- Recipe images are held in the current session; recipe text and recipe history are saved in Supabase.
- Nutrition values are AI estimates and are not validated against a nutrition database.
- Users must verify allergens, food safety, ingredient freshness, and recipe suitability.
- Expiry category is an AI recommendation based on food type. The exact wording on the product package always takes priority.
- The tracker cannot inspect freshness or storage conditions.
- Meituan integration is not implemented.
