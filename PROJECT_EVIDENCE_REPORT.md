# FridgeChef — Feature Check, Screenshots, and Test Evidence

**Repository:** https://github.com/angelinenaomi/FridgeChef  
**Application:** Streamlit + OpenAI API + Supabase  
**Evidence status:** Source-code review completed. Live end-to-end testing and genuine application screenshots still need to be collected from the deployed app.

---

## 1. Feature Check

This table describes what the current code actually does. “Implemented” means the behavior is present in the code; it does not mean that a live test has already passed.

| Requested feature | Current status | Evidence / explanation |
|---|---|---|
| Recipes containing unavailable ingredients are rejected and regenerated | **Not implemented** | The recipe prompt asks the model to use the available inventory and returns a `missing_ingredients` field. However, the app does not validate every recipe against the inventory, reject invalid recipes, or automatically regenerate them. |
| Recipes using ingredients expiring soon are shown first | **Not implemented** | Inventory expiry dates and expiry alerts exist. The recipe-generation prompt and recipe sorting logic do not currently use those dates. |
| Shopping list has a Meituan link or can be copied | **Partially implemented** | The shopping list can be edited and downloaded as a text file. There is no Meituan integration and no dedicated copy-to-clipboard control. |
| Nutrition values are labelled as estimates | **Implemented in the interface** | Recipe details use the label “Estimated nutrition per serving”. The app also explains that nutrition values are AI estimates and are not verified database values. |

### Important interpretation

The current application should not be described as automatically filtering every recipe for unavailable ingredients or prioritizing expiring ingredients. Those features need additional code and testing before they can be claimed as complete.

---

## 2. Screenshot Evidence

The following screenshots must be captured from the **real deployed application**. Do not use mockups or sample images as proof that the live app completed a workflow.

| Screenshot filename | What to capture | Where to capture it |
|---|---|---|
| `01_login_create_account.png` | Login and Create Account screen, with username and password fields | Sign out, then capture the login screen |
| `02_photo_upload.png` | Fridge Scanner with an uploaded fridge photo visible | Fridge Scanner |
| `03_ai_scan_result.png` | Ingredient-recognition result after pressing Identify Ingredients | Immediately after scanning |
| `04_confirmed_inventory.png` | Corrected ingredient list and automatically suggested date categories | My Inventory |
| `05_recipe_suggestions.png` | Generated recipe suggestions | Recipe Generator |
| `06_recipe_nutrition.png` | Recipe detail, cooking instructions, and “Estimated nutrition per serving” | Open one generated recipe |
| `07_shopping_list.png` | Shopping list containing the missing ingredients from a selected recipe | Shopping List |
| `08_history.png` | Saved recipe generation visible in My History (optional supporting evidence) | My History |

### Screenshot requirements

- Capture the actual browser page, including enough of the FridgeChef interface to identify the page.
- Use one consistent test account and one test inventory throughout the workflow.
- Do not expose passwords, API keys, email addresses, or other private account information.
- Keep the original screenshots so they can be used as evidence in the final submission.

---

## 3. End-to-End Test Scenario

**Scenario:** A user scans a fridge, reviews the detected ingredients, records expiry dates, generates recipes, reviews nutrition information, and creates a shopping list.

**Suggested test inventory:** eggs, chicken breast, spinach, milk, tomatoes, and rice.

| Step | Test action | Expected result | Evidence to capture |
|---|---|---|---|
| 1 | Create an account or log in with a test username | The user enters FridgeChef successfully | Screenshot 01 |
| 2 | Upload a clear fridge photo | The uploaded image appears in Fridge Scanner | Screenshot 02 |
| 3 | Press “Identify ingredients” | AI returns a structured list of detected ingredients | Screenshot 03 |
| 4 | Review and save the inventory; enter the dates shown on the packages | Ingredient names are cleaned up and suggested date categories appear | Screenshot 04 |
| 5 | Open Recipe Generator and submit preferences | The app generates 3–5 recipe suggestions | Screenshot 05 |
| 6 | Open a recipe and inspect its steps and nutrition | Instructions and nutrition estimates are displayed | Screenshot 06 |
| 7 | Add missing ingredients from a selected recipe to the shopping list | The list contains the items added from the recipe and can be downloaded | Screenshot 07 |

**Actual end-to-end execution result:** Not yet recorded. The scenario above is the test procedure, not a claim that the complete run has passed.

---

## 4. Test Cases and Results

The table distinguishes source-code inspection from live execution. A feature being present in code is not the same as a successful test on the deployed application.

| Test ID | Test case | Source-code review | Live test result |
|---|---|---|---|
| T01 | Application opens and displays the login screen | Login UI is present | Not yet tested |
| T02 | Create a new username/password account | Username-based signup flow is present | **Blocked in the previous attempt:** Supabase returned “email rate limit exceeded”. Retest after checking the Supabase email-confirmation setting |
| T03 | Log in with an existing username/password | Username-to-internal-auth-identifier flow is present | Not yet tested after the latest change |
| T04 | Upload a fridge photo | Camera input and image upload are present | Not yet tested |
| T05 | Identify ingredients in a photo | OpenAI vision request and structured ingredient output are present | Not yet tested with a real photo |
| T06 | Correct misspelled ingredient names | AI cleanup and a small offline typo fallback are present | Not yet tested with a live API response |
| T07 | Assign a suggested Use by / Best before category | AI category recommendation and confidence field are present | Not yet tested for different food categories |
| T08 | Save expiry dates and display expiry alerts | Date storage and expiry overview are present | Not yet tested with controlled dates |
| T09 | Generate 3–5 recipes | Recipe-generation request and display are present | Not yet tested with a real inventory |
| T10 | Reject and regenerate recipes containing unavailable ingredients | No post-generation validation/retry flow found | **Not implemented** |
| T11 | Prioritize recipes using ingredients expiring soon | Expiry dates are not used by recipe-generation or sorting logic | **Not implemented** |
| T12 | Display nutrition estimates | “Estimated nutrition per serving” label is present | Label confirmed in source; live display not yet captured |
| T13 | Add missing recipe ingredients to shopping list | Add-to-shopping-list button is present | Not yet tested |
| T14 | Copy or open the list in Meituan | Download is available; no copy control or Meituan integration found | **Partially implemented** |
| T15 | Save and reload data for the same user | Supabase load/upsert logic and SQL table are present | Not yet tested across separate sessions |
| T16 | View generated recipe history | My History page and recipe-history storage are present | Not yet tested after a fresh login |

---

## 5. Failure Cases to Record

The examples below are **planned failure tests**, not confirmed failures. Run them with real inputs and replace the “Result” column with what actually happens. Keep a screenshot of each failure.

### Failure case 1 — Incorrect ingredient recognition

- **Input:** A fridge photo with chicken partly covered by another container.
- **Expected result:** The model should identify chicken only if it is sufficiently visible; uncertain items should be reviewed by the user.
- **Failure to look for:** AI identifies the chicken as tofu or misses it entirely.
- **Result:** Pending real test.
- **Evidence:** `failure_01_wrong_ingredient_recognition.png`

### Failure case 2 — Recipe includes an unavailable ingredient

- **Input inventory:** Eggs, spinach, tomatoes, and rice. Do not include cheese or mushrooms.
- **Expected result:** Suggested recipes should use only confirmed available ingredients, except for explicitly identified missing ingredients.
- **Failure to look for:** A suggested recipe requires cheese or mushrooms even though they are not in the inventory, and the app does not reject or regenerate it.
- **Result:** Pending real test. The current source has no automatic rejection/regeneration logic, so this is a known feature gap.
- **Evidence:** `failure_02_unavailable_recipe_ingredient.png`

### Optional failure case 3 — Ambiguous expiry category

- **Input:** A food with a date label whose meaning depends on the package or local labelling rules.
- **Expected result:** The app should show that the automatically suggested category is uncertain and remind the user to follow the exact package label.
- **Failure to look for:** The AI assigns a confident category that conflicts with the package.
- **Result:** Pending real test.
- **Evidence:** `failure_03_expiry_category.png`

---

## 6. What Must Be Done Before Final Submission

1. Complete a live end-to-end test using a test account.
2. Capture screenshots 01–07 from the deployed app.
3. Run at least two failure tests and record their actual outcomes.
4. Do not label a test “Passed” until the result is observed.
5. Decide whether the two missing recipe features and the shopping-list copy/Meituan feature will be implemented before submission.

---

## 7. Reproducibility Notes

- **Main application:** `app.py`
- **Dependencies:** `requirements.txt`
- **Supabase database setup:** `supabase/schema.sql`
- **Persistent data:** Supabase user-data table with Row Level Security.
- **AI services:** OpenAI API for ingredient recognition, recipe generation, and optional recipe images.
- **Nutrition source:** The current prototype displays AI-generated estimates. It does not yet retrieve nutrition values from a verified nutrition database.

**Honesty note:** No genuine deployed-app screenshots, complete live test run, or observed AI failure outputs are included in this report yet. These must be collected from actual executions before being submitted as test evidence.
