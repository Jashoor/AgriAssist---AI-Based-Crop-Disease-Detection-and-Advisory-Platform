import bcrypt
from fastapi import HTTPException
from datetime import datetime


async def register_user(db, name: str, email: str, phone: str, password: str):
    """Register a new user with hashed password."""

    # Check if email already exists
    existing_user = await db["users"].find_one({"email": email.lower().strip()})
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")

    # Validate phone number - strip non-digits before checking
    phone_digits = "".join(filter(str.isdigit, phone))
    if len(phone_digits) < 10:
        raise HTTPException(status_code=400, detail="Invalid phone number - must have at least 10 digits")

    # Validate password length
    if len(password) < 6:
        raise HTTPException(status_code=400, detail="Password must be at least 6 characters")

    # Hash password
    salt = bcrypt.gensalt()
    hashed_password = bcrypt.hashpw(password.encode("utf-8"), salt)

    # Create user document
    user_doc = {
        "name": name.strip(),
        "email": email.lower().strip(),
        "phone": phone_digits,
        "password": hashed_password.decode("utf-8"),
        "preferred_language": "english",
        "created_at": datetime.utcnow()
    }

    try:
        result = await db["users"].insert_one(user_doc)
    except Exception as e:
        if "duplicate key" in str(e).lower() or "E11000" in str(e):
            raise HTTPException(status_code=400, detail="Email already registered")
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")

    return {
        "message": "User registered successfully",
        "user_id": str(result.inserted_id),
        "name": name.strip(),
        "email": email.lower().strip()
    }
