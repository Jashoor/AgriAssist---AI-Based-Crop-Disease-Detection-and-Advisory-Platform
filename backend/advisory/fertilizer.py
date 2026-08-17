"""
Automatic Fertilizer Recommendation Knowledge Base
Maps plant diseases → nutrient deficiencies / causes → fertilizer recommendations
"""

# ── Knowledge Base ────────────────────────────────────────────────────────────
FERTILIZER_KB = {
    # ── Tomato ──────────────────────────────────────────────────────────────
    "Tomato___Early_blight": {
        "cause":          "Alternaria solani fungus, worsened by potassium & calcium deficiency",
        "deficiency":     "Potassium (K), Calcium (Ca)",
        "fertilizers":    ["Muriate of Potash (MOP)", "Calcium Nitrate"],
        "npk":            "Low N, High K — use 5-10-20 NPK",
        "application":    "Apply 2g/L calcium nitrate foliar spray weekly. Side-dress with potash.",
        "organic":        "Wood ash (potassium), crushed eggshells (calcium)",
        "avoid":          "Excess nitrogen fertilizer — promotes lush growth, increases susceptibility",
    },
    "Tomato___Late_blight": {
        "cause":          "Phytophthora infestans, aggravated by phosphorus deficiency",
        "deficiency":     "Phosphorus (P), Calcium (Ca)",
        "fertilizers":    ["Superphosphate", "Calcium Nitrate", "Potassium Phosphate"],
        "npk":            "Balanced — use 10-20-10 NPK",
        "application":    "Apply phosphorus at transplanting. Foliar spray potassium phosphate 3g/L.",
        "organic":        "Bone meal (phosphorus), compost",
        "avoid":          "Over-irrigation — increases spread of Phytophthora",
    },
    "Tomato___Leaf_Mold": {
        "cause":          "Passalora fulva fungus, humidity + poor calcium uptake",
        "deficiency":     "Calcium (Ca), Boron (B)",
        "fertilizers":    ["Calcium Nitrate", "Borax solution"],
        "npk":            "Low N, moderate K — use 8-12-16 NPK",
        "application":    "Foliar spray 0.2% borax solution. Apply calcium nitrate every 2 weeks.",
        "organic":        "Compost tea, agricultural lime",
        "avoid":          "High-humidity conditions — improve ventilation",
    },
    "Tomato___Septoria_leaf_spot": {
        "cause":          "Septoria lycopersici, worsened by low zinc levels",
        "deficiency":     "Zinc (Zn), Manganese (Mn)",
        "fertilizers":    ["Zinc Sulphate", "Manganese Sulphate"],
        "npk":            "Balanced NPK 14-14-14 with micronutrients",
        "application":    "Foliar spray zinc sulphate 0.5g/L. Apply manganese sulphate to soil.",
        "organic":        "Seaweed extract (micronutrients), vermicompost",
        "avoid":          "Overhead irrigation — spreads spores",
    },
    "Tomato___Target_Spot": {
        "cause":          "Corynespora cassiicola fungus, stress-related",
        "deficiency":     "Potassium (K), Magnesium (Mg)",
        "fertilizers":    ["Sulphate of Potash", "Magnesium Sulphate (Epsom Salt)"],
        "npk":            "Low N, High K — use 6-12-24 NPK",
        "application":    "Foliar spray Epsom salt 10g/L. Apply sulphate of potash to root zone.",
        "organic":        "Banana peel tea (potassium), dolomite lime (magnesium)",
        "avoid":          "Dense planting — reduce canopy humidity",
    },
    "Tomato___Bacterial_spot": {
        "cause":          "Xanthomonas spp. bacteria, worsened by copper deficiency",
        "deficiency":     "Copper (Cu), Calcium (Ca)",
        "fertilizers":    ["Copper Oxychloride", "Calcium Nitrate"],
        "npk":            "Moderate N, High K — use 10-10-20 NPK",
        "application":    "Spray copper oxychloride 2g/L every 7–10 days. Apply calcium foliar.",
        "organic":        "Neem cake, compost with copper-rich materials",
        "avoid":          "Overhead watering — promotes bacterial spread",
    },
    "Tomato___Spider_mites Two-spotted_spider_mite": {
        "cause":          "Tetranychus urticae mite, worsened by nitrogen & phosphorus excess",
        "deficiency":     "Silica (Si) — strengthens cell walls against mite feeding",
        "fertilizers":    ["Potassium Silicate", "Sulphate of Potash"],
        "npk":            "Reduce N application — use 5-10-15 NPK",
        "application":    "Spray potassium silicate 2g/L weekly. Reduce nitrogen fertilizer.",
        "organic":        "Diatomaceous earth, neem oil spray",
        "avoid":          "Excess nitrogen — makes leaves tender and attractive to mites",
    },
    "Tomato___Tomato_Yellow_Leaf_Curl_Virus": {
        "cause":          "TYLCV viral infection via whiteflies",
        "deficiency":     "No direct nutrient deficiency — viral disease",
        "fertilizers":    ["Potassium Nitrate", "Micronutrient Mix"],
        "npk":            "Balanced NPK 13-13-13 to boost plant immunity",
        "application":    "Apply foliar micronutrient spray to support stressed plants.",
        "organic":        "Vermicompost, seaweed extract to boost immunity",
        "avoid":          "Excess nitrogen — promotes whitefly-attractive soft growth",
    },
    "Tomato___Tomato_mosaic_virus": {
        "cause":          "ToMV viral infection — no cure, focus on immunity",
        "deficiency":     "General micronutrient support needed",
        "fertilizers":    ["Potassium Nitrate", "Calcium Nitrate", "Micronutrient Blend"],
        "npk":            "Balanced NPK 12-12-17 with trace elements",
        "application":    "Apply balanced fertilizer to maintain plant health and slow virus spread.",
        "organic":        "Compost, seaweed extract for immune support",
        "avoid":          "Removing infected plants — do not compost, destroy",
    },

    # ── Potato ──────────────────────────────────────────────────────────────
    "Potato___Early_blight": {
        "cause":          "Alternaria solani, worsened by nitrogen deficiency",
        "deficiency":     "Nitrogen (N), Potassium (K)",
        "fertilizers":    ["Urea (46% N)", "NPK 20-10-10"],
        "npk":            "High N at early stages — use 20-10-10",
        "application":    "Top-dress with urea 25kg/acre at 30–45 days. Apply potash at tuber initiation.",
        "organic":        "Well-rotted farmyard manure, poultry manure",
        "avoid":          "Late nitrogen application at tuber filling stage",
    },
    "Potato___Late_blight": {
        "cause":          "Phytophthora infestans — aggravated by phosphorus deficiency",
        "deficiency":     "Phosphorus (P), Potassium (K)",
        "fertilizers":    ["DAP (18-46-0)", "Muriate of Potash", "Calcium Chloride"],
        "npk":            "High P & K — use 10-26-26 NPK",
        "application":    "Apply DAP at planting. Foliar spray potassium phosphate 3g/L.",
        "organic":        "Bone meal, wood ash",
        "avoid":          "Over-irrigation — creates ideal Phytophthora conditions",
    },

    # ── Apple ────────────────────────────────────────────────────────────────
    "Apple___Apple_scab": {
        "cause":          "Venturia inaequalis fungus, worsened by potassium deficiency",
        "deficiency":     "Potassium (K), Calcium (Ca)",
        "fertilizers":    ["Sulphate of Potash", "Calcium Chloride"],
        "npk":            "Balanced — use 10-10-20 NPK for apple trees",
        "application":    "Post-harvest potash application. Spring foliar calcium spray.",
        "organic":        "Compost, wood ash around drip line",
        "avoid":          "High nitrogen in late season — delays hardening",
    },
    "Apple___Black_rot": {
        "cause":          "Botryosphaeria obtusa fungus",
        "deficiency":     "Calcium (Ca), Boron (B)",
        "fertilizers":    ["Calcium Nitrate", "Solubor (Boron)"],
        "npk":            "Balanced NPK 14-14-14 with Ca and B supplement",
        "application":    "Calcium foliar spray at petal fall and fruitlet stage.",
        "organic":        "Compost, kelp meal (boron)",
        "avoid":          "Pruning wounds without sealing — entry point for fungus",
    },
    "Apple___Cedar_apple_rust": {
        "cause":          "Gymnosporangium juniperi-virginianae rust fungus",
        "deficiency":     "Sulphur (S), Iron (Fe)",
        "fertilizers":    ["Ferrous Sulphate", "Sulphur Dust"],
        "npk":            "Low N, moderate K — 5-10-15 NPK",
        "application":    "Foliar spray ferrous sulphate 0.5g/L. Apply sulphur dust before wet periods.",
        "organic":        "Compost, iron-rich organic amendments",
        "avoid":          "Planting near cedar/juniper trees",
    },

    # ── Grape ────────────────────────────────────────────────────────────────
    "Grape___Black_rot": {
        "cause":          "Guignardia bidwellii fungus",
        "deficiency":     "Potassium (K), Calcium (Ca)",
        "fertilizers":    ["Potassium Sulphate", "Calcium Nitrate"],
        "npk":            "Low N, High K — use 5-5-20 NPK for grapes",
        "application":    "Potassium application at berry set. Calcium spray at bloom.",
        "organic":        "Compost, wood ash, gypsum",
        "avoid":          "Excess irrigation during fruit development",
    },
    "Grape___Esca_(Black_Measles)": {
        "cause":          "Wood-rotting fungi complex (Phaeomoniella, Phaeoacremonium)",
        "deficiency":     "Boron (B), Iron (Fe), Manganese (Mn)",
        "fertilizers":    ["Solubor", "Chelated Iron", "Manganese Sulphate"],
        "npk":            "Balanced with high micronutrient content",
        "application":    "Foliar micronutrient spray post-pruning. Avoid water stress.",
        "organic":        "Vermicompost, seaweed foliar spray",
        "avoid":          "Trunk wounds — primary infection entry points",
    },
    "Grape___Leaf_blight_(Isariopsis_Leaf_Spot)": {
        "cause":          "Isariopsis clavispora fungus",
        "deficiency":     "Zinc (Zn), Manganese (Mn)",
        "fertilizers":    ["Zinc Sulphate", "Manganese Sulphate"],
        "npk":            "Balanced NPK 12-12-17",
        "application":    "Zinc sulphate foliar spray 0.5g/L at first sign of disease.",
        "organic":        "Neem cake, compost",
        "avoid":          "Dense canopy — prune for air circulation",
    },

    # ── Corn ─────────────────────────────────────────────────────────────────
    "Corn_(maize)___Cercospora_leaf_spot Gray_leaf_spot": {
        "cause":          "Cercospora zeae-maydis fungus, worsened by nitrogen deficiency",
        "deficiency":     "Nitrogen (N), Silicon (Si)",
        "fertilizers":    ["Urea", "Potassium Silicate"],
        "npk":            "High N — use 30-10-10 NPK for corn",
        "application":    "Side-dress with urea 50kg/acre at knee-high stage.",
        "organic":        "Poultry manure, compost",
        "avoid":          "Conservation tillage with heavy residue — harbours spores",
    },
    "Corn_(maize)___Common_rust_": {
        "cause":          "Puccinia sorghi rust fungus",
        "deficiency":     "Sulphur (S), Potassium (K)",
        "fertilizers":    ["Ammonium Sulphate", "Muriate of Potash"],
        "npk":            "Moderate N, High K — use 15-10-20 NPK",
        "application":    "Apply sulphur-containing fertilizer at planting.",
        "organic":        "Sulphur dust, compost",
        "avoid":          "Susceptible hybrids — use rust-resistant varieties",
    },
    "Corn_(maize)___Northern_Leaf_Blight": {
        "cause":          "Exserohilum turcicum fungus",
        "deficiency":     "Nitrogen (N), Potassium (K)",
        "fertilizers":    ["Urea", "NPK 20-20-20"],
        "npk":            "Balanced NPK — ensure adequate N at all stages",
        "application":    "Apply split nitrogen doses. Avoid N deficiency at tasselling.",
        "organic":        "Green manure, farmyard manure",
        "avoid":          "Continuous corn — rotate with soybean or legumes",
    },

    # ── Pepper ───────────────────────────────────────────────────────────────
    "Pepper,_bell___Bacterial_spot": {
        "cause":          "Xanthomonas euvesicatoria bacteria",
        "deficiency":     "Copper (Cu), Calcium (Ca)",
        "fertilizers":    ["Copper Sulphate", "Calcium Nitrate"],
        "npk":            "Moderate N, High K — 10-10-20 NPK",
        "application":    "Copper sulphate spray 1g/L every 7 days. Calcium foliar weekly.",
        "organic":        "Neem-based products, compost tea",
        "avoid":          "Overhead irrigation — bacteria spread via water splash",
    },

    # ── Peach ────────────────────────────────────────────────────────────────
    "Peach___Bacterial_spot": {
        "cause":          "Xanthomonas arboricola pv. pruni",
        "deficiency":     "Zinc (Zn), Copper (Cu)",
        "fertilizers":    ["Zinc Sulphate", "Copper Oxychloride"],
        "npk":            "Moderate N — use 10-10-10 NPK for stone fruits",
        "application":    "Apply zinc sulphate 0.3g/L foliar spray at bud break.",
        "organic":        "Compost, kelp meal",
        "avoid":          "Late nitrogen — delays dormancy, increases infection",
    },

    # ── Strawberry ───────────────────────────────────────────────────────────
    "Strawberry___Leaf_scorch": {
        "cause":          "Diplocarpon earlianum fungus",
        "deficiency":     "Potassium (K), Calcium (Ca)",
        "fertilizers":    ["Sulphate of Potash", "Calcium Nitrate"],
        "npk":            "Low N, High K — use 5-10-20 NPK",
        "application":    "Potassium application at runner stage. Calcium spray at bloom.",
        "organic":        "Wood ash, gypsum, compost",
        "avoid":          "High nitrogen — makes plants susceptible to fungal disease",
    },

    # ── Cherry ───────────────────────────────────────────────────────────────
    "Cherry_(including_sour)___Powdery_mildew": {
        "cause":          "Podosphaera clandestina fungus",
        "deficiency":     "Sulphur (S), Potassium (K)",
        "fertilizers":    ["Potassium Bicarbonate", "Sulphur WDG"],
        "npk":            "Low N, moderate K — avoid excess nitrogen",
        "application":    "Potassium bicarbonate spray 5g/L. Apply wettable sulphur preventatively.",
        "organic":        "Baking soda spray (sodium bicarbonate), neem oil",
        "avoid":          "High nitrogen fertilizer — promotes succulent growth",
    },

    # ── Squash ───────────────────────────────────────────────────────────────
    "Squash___Powdery_mildew": {
        "cause":          "Podosphaera xanthii fungus",
        "deficiency":     "Potassium (K), Silica (Si)",
        "fertilizers":    ["Potassium Silicate", "Sulphate of Potash"],
        "npk":            "Low N, High K — use 5-15-30 NPK for cucurbits",
        "application":    "Foliar spray potassium silicate 2g/L from early growth stage.",
        "organic":        "Neem oil, milk spray (1:9 ratio), baking soda",
        "avoid":          "Shaded conditions and dense planting",
    },

    # ── Orange ───────────────────────────────────────────────────────────────
    "Orange___Haunglongbing_(Citrus_greening)": {
        "cause":          "Candidatus Liberibacter asiaticus bacteria (no cure)",
        "deficiency":     "Zinc (Zn), Iron (Fe), Manganese (Mn), Boron (B) — multi-deficiency",
        "fertilizers":    ["Chelated Zinc", "Chelated Iron", "Manganese Sulphate", "Borax"],
        "npk":            "Balanced NPK 13-6-14 with full micronutrient supplement",
        "application":    "Trunk injection of nutrients and micronutrients every 3 months.",
        "organic":        "Vermicompost, seaweed extract foliar spray",
        "avoid":          "Psyllid insects — primary vector, apply systemic insecticide",
    },

    # ── Default fallback for unknown diseases ────────────────────────────────
    "_default": {
        "cause":          "Pathogen or environmental stress",
        "deficiency":     "General micronutrient support recommended",
        "fertilizers":    ["Balanced NPK Fertilizer", "Micronutrient Mix"],
        "npk":            "Balanced NPK 14-14-14",
        "application":    "Apply balanced fertilizer according to soil test results.",
        "organic":        "Compost, vermicompost, neem cake",
        "avoid":          "Over-fertilization — can worsen stress",
    },
}


def get_fertilizer_recommendation(disease: str) -> dict:
    """
    Returns fertilizer recommendation for a disease.
    Keys: cause, deficiency, fertilizers, npk, application, organic, avoid
    """
    # Try exact match first
    if disease in FERTILIZER_KB:
        rec = FERTILIZER_KB[disease].copy()
        rec["matched"] = True
        return rec

    # Try partial match on disease name
    disease_lower = disease.lower()
    for key, rec in FERTILIZER_KB.items():
        if key == "_default":
            continue
        key_parts = key.lower().replace("___", " ").replace("_", " ")
        disease_parts = disease_lower.replace("___", " ").replace("_", " ").replace("-", " ")
        # Match if the disease keyword (blight, rust, spot etc.) appears in key
        if any(word in key_parts for word in disease_parts.split() if len(word) > 4):
            rec = rec.copy()
            rec["matched"] = True
            return rec

    # Keyword fallback
    kw_map = {
        "blight":   "Tomato___Late_blight",
        "rust":     "Apple___Cedar_apple_rust",
        "spot":     "Tomato___Septoria_leaf_spot",
        "mold":     "Tomato___Leaf_Mold",
        "mildew":   "Squash___Powdery_mildew",
        "mosaic":   "Tomato___Tomato_mosaic_virus",
        "curl":     "Tomato___Tomato_Yellow_Leaf_Curl_Virus",
        "bacterial":"Tomato___Bacterial_spot",
        "scab":     "Apple___Apple_scab",
        "rot":      "Grape___Black_rot",
        "scorch":   "Strawberry___Leaf_scorch",
    }
    for kw, kb_key in kw_map.items():
        if kw in disease_lower:
            rec = FERTILIZER_KB[kb_key].copy()
            rec["matched"] = False
            return rec

    rec = FERTILIZER_KB["_default"].copy()
    rec["matched"] = False
    return rec