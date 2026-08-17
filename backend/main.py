import os
# Fix Windows OpenMP duplicate DLL conflict (must be set before torch loads)
os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")

from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI, HTTPException, Depends, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn

from database import get_database
from auth.register import register_user
from auth.login import login_user, get_current_user
from ensemble import predict_disease
from explainability.gradcam import generate_gradcam
from explainability.lime_exp import generate_lime_image
from explainability.severity import detect_severity
from advisory.fertilizer import get_fertilizer_recommendation
from advisory.llm_advisory import generate_advisory
from bson import ObjectId
from datetime import datetime
import base64
import io

app = FastAPI(title="Crop Disease Detection API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000", "http://127.0.0.1:3000",
        "http://localhost:3001", "http://127.0.0.1:3001",
        "http://localhost:3002", "http://127.0.0.1:3002",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    return {"message": "Crop Disease Detection API is running"}


@app.post("/api/register")
async def register(
    name: str = Form(...),
    email: str = Form(...),
    phone: str = Form(...),
    password: str = Form(...)
):
    import logging
    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger(__name__)
    logger.info(f"Register attempt: name={name}, email={email}, phone={phone}")
    try:
        db = get_database()
        result = await register_user(db, name, email, phone, password)
        logger.info(f"Register success: {email}")
        return result
    except HTTPException as e:
        logger.error(f"Register HTTP error {e.status_code}: {e.detail}")
        raise
    except Exception as e:
        logger.error(f"Register unexpected error: {type(e).__name__}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/login")
async def login(
    email: str = Form(...),
    password: str = Form(...)
):
    db = get_database()
    result = await login_user(db, email, password)
    return result


@app.get("/api/profile")
async def get_profile(current_user: dict = Depends(get_current_user)):
    return {
        "name": current_user["name"],
        "email": current_user["email"],
        "phone": current_user["phone"],
        "preferred_language": current_user.get("preferred_language", "english")
    }


@app.post("/api/predict")
async def predict(
    image: UploadFile = File(...),
    language: str = Form(default="english"),
    current_user: dict = Depends(get_current_user)
):
    try:
        # Read image bytes
        image_bytes = await image.read()

        # Run ensemble prediction
        disease, confidence, processed_image = predict_disease(image_bytes)

        # Generate GradCAM — returns (overlay_b64, heatmap_b64)
        gradcam_overlay_b64, gradcam_heatmap_b64 = generate_gradcam(image_bytes, disease)

        # Generate LIME image (superpixel visualization) + text
        lime_image_b64, lime_explanation = generate_lime_image(image_bytes, disease)

        # Detect disease severity from GradCAM activation
        severity = detect_severity(image_bytes, disease)

        # Get fertilizer recommendation
        fertilizer = get_fertilizer_recommendation(disease)

        # Generate LLM advisory
        advisory = await generate_advisory(disease, language)

        # Save image to disk (optional - save base64 or path)
        image_b64 = base64.b64encode(image_bytes).decode("utf-8")
        image_path = f"uploads/{current_user['_id']}_{datetime.utcnow().timestamp()}.jpg"

        # Store prediction in MongoDB (including images as base64)
        db = get_database()
        prediction_doc = {
            "user_id": ObjectId(str(current_user["_id"])),
            "image_path": image_path,
            "disease": disease,
            "confidence": float(confidence),
            "language": language,
            "advisory": advisory,
            "lime_explanation": lime_explanation,
            "lime_image": lime_image_b64,
            "original_image": image_b64,
            "gradcam_overlay": gradcam_overlay_b64,
            "gradcam_heatmap": gradcam_heatmap_b64,
            "severity": severity,
            "fertilizer": fertilizer,
            "timestamp": datetime.utcnow()
        }
        await db["predictions"].insert_one(prediction_doc)

        return JSONResponse({
            "disease": disease,
            "confidence": round(float(confidence), 4),
            "gradcam_overlay": gradcam_overlay_b64,
            "gradcam_heatmap": gradcam_heatmap_b64,
            "lime_image": lime_image_b64,
            "lime_explanation": lime_explanation,
            "advisory": advisory,
            "original_image": image_b64,
            "severity": severity,
            "fertilizer": fertilizer,
        })

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/history")
async def get_history(current_user: dict = Depends(get_current_user)):
    db = get_database()
    cursor = db["predictions"].find(
        {"user_id": ObjectId(str(current_user["_id"]))}
    ).sort("timestamp", -1)   # no limit — returns ALL records
    history = []
    async for doc in cursor:
        history.append({
            "id": str(doc["_id"]),
            "disease": doc["disease"],
            "confidence": doc["confidence"],
            "language": doc["language"],
            "advisory": doc["advisory"],
            "lime_explanation": doc.get("lime_explanation", ""),
            "lime_image": doc.get("lime_image", ""),
            "original_image": doc.get("original_image", ""),
            "gradcam_overlay": doc.get("gradcam_overlay", doc.get("gradcam_image", "")),
            "gradcam_heatmap": doc.get("gradcam_heatmap", ""),
            "severity": doc.get("severity", {}),
            "fertilizer": doc.get("fertilizer", {}),
            "timestamp": doc["timestamp"].isoformat()
        })
    return {"history": history}


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)