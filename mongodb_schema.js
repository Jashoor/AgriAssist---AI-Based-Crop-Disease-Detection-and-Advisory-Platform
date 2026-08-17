// ═══════════════════════════════════════════════════════════════
// MongoDB Schema — crop_disease_db
// ═══════════════════════════════════════════════════════════════

// ── Collection: users ──────────────────────────────────────────
db.createCollection("users", {
  validator: {
    $jsonSchema: {
      bsonType: "object",
      required: ["name", "email", "phone", "password"],
      properties: {
        _id: { bsonType: "objectId" },
        name: {
          bsonType: "string",
          description: "Full name of the farmer/user"
        },
        email: {
          bsonType: "string",
          pattern: "^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\\.[a-zA-Z]{2,}$",
          description: "Unique email address"
        },
        phone: {
          bsonType: "string",
          minLength: 10,
          description: "Phone number (10+ digits)"
        },
        password: {
          bsonType: "string",
          description: "Bcrypt hashed password"
        },
        preferred_language: {
          bsonType: "string",
          enum: ["english", "tamil", "malayalam"],
          description: "User's preferred advisory language"
        },
        created_at: {
          bsonType: "date",
          description: "Account creation timestamp"
        }
      }
    }
  }
});

// Unique index on email
db.users.createIndex({ email: 1 }, { unique: true });


// ── Collection: predictions ─────────────────────────────────────
db.createCollection("predictions", {
  validator: {
    $jsonSchema: {
      bsonType: "object",
      required: ["user_id", "disease", "confidence", "timestamp"],
      properties: {
        _id: { bsonType: "objectId" },
        user_id: {
          bsonType: "objectId",
          description: "Reference to users._id"
        },
        image_path: {
          bsonType: "string",
          description: "Path/reference to stored image"
        },
        disease: {
          bsonType: "string",
          description: "Detected disease name (PlantVillage class)"
        },
        confidence: {
          bsonType: "double",
          minimum: 0.0,
          maximum: 1.0,
          description: "Ensemble model confidence score"
        },
        language: {
          bsonType: "string",
          enum: ["english", "tamil", "malayalam"],
          description: "Language used for advisory"
        },
        advisory: {
          bsonType: "string",
          description: "Generated advisory text"
        },
        timestamp: {
          bsonType: "date",
          description: "Prediction timestamp"
        }
      }
    }
  }
});

// Indexes for predictions
db.predictions.createIndex({ user_id: 1 });
db.predictions.createIndex({ timestamp: -1 });
db.predictions.createIndex({ user_id: 1, timestamp: -1 });


// ── Example documents ───────────────────────────────────────────

// User example:
{
  "_id": ObjectId("6650f1a2b3c4d5e6f7a8b9c0"),
  "name": "Jashoor",
  "email": "user@email.com",
  "phone": "9876543210",
  "password": "$2b$12$hashedpasswordhere",
  "preferred_language": "tamil",
  "created_at": ISODate("2024-06-01T10:00:00Z")
}

// Prediction example:
{
  "_id": ObjectId("6650f1a2b3c4d5e6f7a8b9c1"),
  "user_id": ObjectId("6650f1a2b3c4d5e6f7a8b9c0"),
  "image_path": "uploads/6650f1a2b3c4d5e6f7a8b9c0_1717232400.0.jpg",
  "disease": "Tomato - Early blight",
  "confidence": 0.9312,
  "language": "tamil",
  "advisory": "**கண்டறியப்பட்ட நோய்: Tomato - Early blight**\n\n...",
  "timestamp": ISODate("2024-06-01T10:05:00Z")
}
