# FridgeChef

An AI-powered recipe and kitchen inventory prototype built with Python and Streamlit.

## Features

- Take or upload a photo of your fridge.
- Use an OpenAI vision model to identify visible ingredients.
- Review and edit your ingredient inventory.
- Enter expiration dates manually.
- Generate 3–5 recipe ideas based on ingredients and preferences.
- View cooking steps, estimated nutrition, substitutions, and missing ingredients.
- Build and download a shopping list.

## Run locally

1. Install Python 3.10 or newer.
2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Set your OpenAI API key as an environment variable named `OPENAI_API_KEY`.
4. Start the application:

   ```bash
   streamlit run app.py
   ```

## Deploy with Streamlit Community Cloud

1. Open https://share.streamlit.io/ and sign in with GitHub.
2. Select this repository: `angelinenaomi/FridgeChef`.
3. Set the main file path to `app.py`.
4. In the app settings, add this secret:

   ```toml
   OPENAI_API_KEY = "your-api-key"
   ```

5. Deploy the app.

Never commit your API key into the repository.

## Prototype limitations

- AI nutrition values are estimates and are not validated against a nutrition database.
- Users must verify allergens, food safety, ingredient freshness, and recipe suitability.
- Expiration dates are entered by users; the app does not infer freshness from photos.
- Meituan integration is not implemented.
- Inventory data is stored in the current Streamlit session and is not a permanent database.
