import os
import httpx

# ── Gemini API Configuration ──────────────────────────────────────────────────
# Get free key at: https://aistudio.google.com/app/apikey
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "YOUR_GEMINI_API_KEY")
GEMINI_BASE    = "https://generativelanguage.googleapis.com/v1beta/models"

# Current free-tier models (March 2025) — tried in order
GEMINI_MODELS = [
    "gemini-2.5-flash-lite-preview-06-17",
    "gemini-2.5-flash",
    "gemini-2.5-flash-lite",
    "gemini-1.5-flash",
]

ADVISORY_PROMPT = """You are an expert agricultural advisor helping farmers.
A farmer's plant has been diagnosed with: {disease}.

CRITICAL INSTRUCTION: You MUST write your ENTIRE response in {language} language only.
Do NOT mix languages. Every single word, including headings, must be in {language}.

Write the advisory using this structure:

**Cause of Disease:**
[Explain what causes this disease in {language}]

**Treatment Methods:**
[List specific treatment steps in {language}]

**Prevention Tips:**
[List preventive measures in {language}]

**Emergency Action:**
[What the farmer should do right now in {language}]

Keep advice practical and simple for a farmer. Write ONLY in {language}."""


async def generate_advisory(disease: str, language: str = "English") -> str:
    """Generate advisory using Google Gemini free-tier API in any language."""
    lang = language.strip() if language.strip() else "English"

    if GEMINI_API_KEY == "YOUR_GEMINI_API_KEY":
        return _fallback_advisory(disease, lang)

    prompt  = ADVISORY_PROMPT.format(disease=disease, language=lang)
    payload = {"contents": [{"parts": [{"text": prompt}]}]}

    async with httpx.AsyncClient(timeout=30.0) as client:
        for model in GEMINI_MODELS:
            url = f"{GEMINI_BASE}/{model}:generateContent?key={GEMINI_API_KEY}"
            try:
                response = await client.post(
                    url,
                    headers={"Content-Type": "application/json"},
                    json=payload
                )

                if response.status_code == 200:
                    data = response.json()
                    text = data["candidates"][0]["content"]["parts"][0]["text"]
                    print(f"[Gemini] Success with model: {model}")
                    return text

                if response.status_code in (404, 403):
                    print(f"[Gemini] {model} unavailable ({response.status_code}), trying next...")
                    continue

                # Other error — log and stop trying
                print(f"[Gemini] {model} error {response.status_code}: {response.text}")
                break

            except Exception as e:
                print(f"[Gemini] {model} exception: {e}, trying next...")
                continue

    print("[Gemini] All models failed. Using static fallback.")
    return _fallback_advisory(disease, lang)


def _fallback_advisory(disease: str, language: str) -> str:
    note = (
        f"[Advisory in {language} requires a valid GEMINI_API_KEY in backend/.env]\n"
        f"[Get free key: https://aistudio.google.com/app/apikey]\n\n"
    )

    if "healthy" in disease.lower():
        return note + (
            f"**{disease}**\n\n"
            "**Status:** Your plant appears healthy! Continue regular care.\n\n"
            "**Prevention Tips:**\n"
            "• Maintain proper watering schedule\n"
            "• Apply balanced fertilizer regularly\n"
            "• Monitor for early signs of pests or disease\n\n"
            "**Emergency Action:** No immediate action required."
        )

    d = disease.lower()

    if "blight" in d:
        cause   = "Fungal pathogens (Alternaria or Phytophthora) thriving in warm, humid conditions."
        treat   = "• Apply Mancozeb or copper-based fungicide immediately\n• Remove and destroy infected plant parts\n• Improve field drainage\n• Repeat spray every 7-10 days"
        prevent = "• Use disease-resistant varieties\n• Avoid overhead irrigation\n• Rotate crops annually\n• Maintain proper plant spacing"
        action  = "Remove all infected leaves today. Bag and dispose away from the field. Do not compost."
    elif "rust" in d:
        cause   = "Rust fungi (Puccinia species) spreading via wind-blown spores in humid, warm weather."
        treat   = "• Apply sulfur-based or triazole fungicide\n• Remove heavily infected leaves\n• Spray in early morning\n• Repeat every 10-14 days"
        prevent = "• Plant resistant varieties\n• Ensure good air circulation\n• Apply preventive fungicide before rainy season"
        action  = "Isolate infected plants. Apply fungicide within 24 hours."
    elif "spot" in d:
        cause   = "Bacterial or fungal pathogens spreading through water splash or contaminated tools."
        treat   = "• Apply copper hydroxide or Mancozeb\n• Remove infected leaves with gloves\n• Disinfect tools with bleach\n• Water only at soil level"
        prevent = "• Use certified disease-free seeds\n• Practice crop rotation\n• Keep foliage dry"
        action  = "Stop overhead watering. Remove and bag infected leaves immediately."
    elif "mold" in d or "mildew" in d:
        cause   = "Fungal growth caused by high humidity, poor ventilation, and dense plant canopy."
        treat   = "• Apply neem oil or potassium bicarbonate spray\n• Improve ventilation around plants\n• Remove all affected tissue\n• Repeat every 7 days"
        prevent = "• Space plants for adequate airflow\n• Avoid wetting foliage\n• Prune regularly to open canopy"
        action  = "Increase air circulation immediately. Remove all infected tissue today."
    elif "mosaic" in d or "virus" in d or "curl" in d:
        cause   = "Plant virus transmitted by aphids or whiteflies through contaminated tools."
        treat   = "• Remove and destroy severely infected plants\n• Control insects with insecticide\n• Disinfect tools with 10% bleach solution"
        prevent = "• Use virus-free certified seeds\n• Control aphid/whitefly populations\n• Use reflective mulch to deter insects"
        action  = "Remove heavily infected plants from the field immediately to stop virus spread."
    else:
        cause   = "Pathogenic organisms (fungi, bacteria, or viruses) triggered by environmental stress."
        treat   = "• Remove and destroy infected plant parts\n• Apply appropriate broad-spectrum fungicide\n• Improve growing conditions"
        prevent = "• Use disease-resistant seed varieties\n• Practice crop rotation\n• Monitor plants weekly"
        action  = "Isolate infected plants. Consult your local agricultural extension officer today."

    return note + (
        f"**Detected Disease: {disease}**\n\n"
        f"**Cause of Disease:**\n{cause}\n\n"
        f"**Treatment Methods:**\n{treat}\n\n"
        f"**Prevention Tips:**\n{prevent}\n\n"
        f"**Emergency Action:**\n{action}"
    )