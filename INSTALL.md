# Installation Guide (Windows)

## Step 1 — Install base backend dependencies

```cmd
cd backend
pip install -r requirements.txt
```

## Step 2 — Install PyTorch (Windows, CPU version)

Run this command separately — do NOT add it to requirements.txt:

```cmd
pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
```

> If you have an NVIDIA GPU (optional, for faster inference):
> ```cmd
> pip install torch torchvision --index-url https://download.pytorch.org/whl/cu121
> ```

## Step 3 — Copy the .env file

The `.env` file is already included. No changes needed for local development.

## Step 4 — Start MongoDB

Make sure MongoDB is running locally on port 27017.
Download from: https://www.mongodb.com/try/download/community

## Step 5 — Start the backend

```cmd
cd backend
uvicorn main:app --reload --port 8000
```

You should see:
```
INFO: Application startup complete.
INFO: Uvicorn running on http://127.0.0.1:8000
```

## Step 6 — Start the frontend

```cmd
cd frontend
npm install
npm start
```

Opens at: http://localhost:3002

---

## Troubleshooting

### "ModuleNotFoundError: No module named 'torchvision'"
Run Step 2 again. Torch and torchvision must be installed with the special URL.

### "OMP: Error #15" (OpenMP conflict)
Already fixed in code. If it still appears, run:
```cmd
set KMP_DUPLICATE_LIB_OK=TRUE
uvicorn main:app --reload
```

### "Registration failed" / "Could not proxy"
Backend is not running. Complete Steps 3–5 first, confirm you see "Application startup complete".

### App works but predictions seem random
This is expected — the models use random weights until you train them on the PlantVillage dataset (see README.md training section).
