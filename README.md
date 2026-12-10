# FridgeChef

An AI-powered recipe and kitchen inventory prototype built with Python and Streamlit.

## Features

- Take or upload a photo of your fridge.
- Use an OpenAI vision model to identify visible ingredients.
- Review and edit your ingredient inventory.
- Correct common ingredient spelling mistakes automatically and standardize names.
- Recommend a default Use by or Best before category from the food type; users enter only one date per ingredient.
- Enter expiration dates manually.
- Generate 3–5 recipe ideas based on ingredients and preferences.
- View cooking steps, estimated nutrition, substitutions, and missing ingredients.
- Generate an illustrative AI food photo for an individual recipe on demand.
- Track upcoming dates, past use-by dates, and past best-before dates separately.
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

Recipe photo generation uses the OpenAI Images API with the `gpt-image-2.6-flare` model at low quality. Photos are generated only when the user presses the photo button, and image generation is billed separately according to API usage. You can override the model with the `OPENAI_IMAGE_MODEL` environment variable or Streamlit Secret.

## Prototype limitations

- AI nutrition values are estimates and are not validated against a nutrition database.
- Users must verify allergens, food safety, ingredient freshness, and recipe suitability.
- The expiry dashboard relies on dates entered by the user and an AI-recommended date category based on food type. The exact package label always takes priority; date-label rules differ by market and manufacturer.
- Expiration dates are entered by users; the app does not infer freshness from photos.
- Meituan integration is not implemented.
- Inventory data is stored in the current Streamlit session and is not a permanent database.
