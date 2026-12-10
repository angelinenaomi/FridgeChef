# FridgeChef

An AI-powered recipe and kitchen inventory application built with Python and Streamlit.

## Features

- Create an account and sign in with email and password.
- Keep a personal inventory across visits.
- Scan or upload a fridge photo and use AI to identify visible ingredients.
- Automatically clean up common ingredient spelling mistakes.
- Recommend a default Use by or Best before category from the food type.
- Save expiry dates and show reminders for items nearing or past their entered dates.
- Generate 3–5 personalized recipes.
- Generate an illustrative AI food photo for an individual recipe on demand.
- Keep a recipe generation history for later reference.
- Save shopping lists and download them.

## Required services

- **Streamlit Community Cloud** to host the app.
- **Supabase** for user authentication and persistent PostgreSQL data.
- **OpenAI API** for image recognition, recipe generation, and optional recipe photos.

## One-time Supabase setup

1. Create a project at https://supabase.com/dashboard.
2. Open **SQL Editor** in your Supabase project.
3. Open this repository's `supabase/schema.sql`, copy its full contents, paste them into a new SQL query, and run it. This creates the FridgeChef data table and row-level security policy.
4. In **Project Settings → API Keys**, copy the **Project URL** and the **Publishable key** (starts with `sb_publishable_`). A legacy `anon` key also works if that is what your project provides. Never use a `service_role` or `sb_secret_` key in this app.
5. In **Authentication → URL Configuration**, set the Site URL to your deployed Streamlit app URL (for example, `https://your-app-name.streamlit.app`) so email confirmation links return to your app.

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
2. Choose **Create account** and register with an email address and password.
3. If email confirmation is enabled, confirm the email and return to the app.
4. Choose **Log in**.
5. Your inventory, expiry dates, generated recipes, recipe history, and shopping list are saved to your account's database automatically.

Each account can access only its own row in the database. This is enforced by Supabase Row Level Security. The application uses a Publishable/anon key with user authentication; it does not use an elevated service-role key.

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

- Recipe photos are generated only when the user clicks the photo button. Image generation is billed separately according to OpenAI API usage.
- Recipe images are held in the current session; recipe text and recipe history are saved in Supabase.
- Nutrition values are AI estimates and are not validated against a nutrition database.
- Users must verify allergens, food safety, ingredient freshness, and recipe suitability.
- Expiry category is an AI recommendation based on food type. The exact wording on the product package always takes priority.
- The tracker cannot inspect freshness or storage conditions.
- Meituan integration is not implemented.
