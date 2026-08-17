import os
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader
from torchvision import datasets, transforms, models
import json
from tqdm import tqdm

# ─── Dataset Paths ─────────────────────────────────────────────
train_dir = r"C:\Users\jasho\Downloads\pythonProject (3)\pythonProject\PlantVillage\train"
val_dir   = r"C:\Users\jasho\Downloads\pythonProject (3)\pythonProject\PlantVillage\val"

SAVE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "saved_models")

BATCH_SIZE    = 32
NUM_EPOCHS    = 5
LEARNING_RATE = 1e-4
NUM_CLASSES   = 38
DEVICE        = torch.device("cuda" if torch.cuda.is_available() else "cpu")

# Windows: num_workers=0 required to avoid multiprocessing spawn crash
# pin_memory only useful with CUDA
USE_PIN_MEMORY = torch.cuda.is_available()
NUM_WORKERS    = 0

os.makedirs(SAVE_DIR, exist_ok=True)

# ─── Transforms ────────────────────────────────────────────────
train_transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.RandomHorizontalFlip(),
    transforms.RandomVerticalFlip(),
    transforms.RandomRotation(15),
    transforms.ColorJitter(brightness=0.2, contrast=0.2, saturation=0.2),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406],
                         std=[0.229, 0.224, 0.225])
])

val_transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406],
                         std=[0.229, 0.224, 0.225])
])


# ─── Dataset Loader ────────────────────────────────────────────
def get_dataloaders():
    train_dataset = datasets.ImageFolder(train_dir, transform=train_transform)
    val_dataset   = datasets.ImageFolder(val_dir,   transform=val_transform)

    class_names = train_dataset.classes
    print(f"Training images  : {len(train_dataset)}")
    print(f"Validation images: {len(val_dataset)}")
    print(f"Classes          : {len(class_names)}")

    # Save class names so ensemble.py can load them at runtime
    class_names_path = os.path.join(SAVE_DIR, "class_names.json")
    with open(class_names_path, "w") as f:
        json.dump(class_names, f, indent=2)
    print(f"Class names saved to: {class_names_path}")

    train_loader = DataLoader(
        train_dataset,
        batch_size=BATCH_SIZE,
        shuffle=True,
        num_workers=NUM_WORKERS,
        pin_memory=USE_PIN_MEMORY
    )
    val_loader = DataLoader(
        val_dataset,
        batch_size=BATCH_SIZE,
        shuffle=False,
        num_workers=NUM_WORKERS,
        pin_memory=USE_PIN_MEMORY
    )
    return train_loader, val_loader, class_names


# ─── Model Builders ────────────────────────────────────────────
def build_resnet50():
    model = models.resnet50(weights=models.ResNet50_Weights.DEFAULT)
    model.fc = nn.Linear(model.fc.in_features, NUM_CLASSES)
    return model


def build_densenet121():
    model = models.densenet121(weights=models.DenseNet121_Weights.DEFAULT)
    model.classifier = nn.Linear(model.classifier.in_features, NUM_CLASSES)
    return model


def build_efficientnet_b0():
    model = models.efficientnet_b0(weights=models.EfficientNet_B0_Weights.DEFAULT)
    model.classifier[1] = nn.Linear(model.classifier[1].in_features, NUM_CLASSES)
    return model


# ─── Training Loop ─────────────────────────────────────────────
def train_model(model, model_name, train_loader, val_loader):
    model = model.to(DEVICE)
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.AdamW(model.parameters(), lr=LEARNING_RATE, weight_decay=1e-4)
    scheduler = optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=NUM_EPOCHS)

    best_val_acc = 0.0
    history = {"train_loss": [], "val_loss": [], "train_acc": [], "val_acc": []}

    print("\n" + "="*50)
    print(f"Training {model_name} on {DEVICE}")
    print("="*50)

    for epoch in range(NUM_EPOCHS):

        # ── Train ──────────────────────────────────────────────
        model.train()
        train_loss, train_correct, train_total = 0.0, 0, 0

        for images, labels in tqdm(train_loader, desc=f"Epoch {epoch+1}/{NUM_EPOCHS} [Train]"):
            images, labels = images.to(DEVICE), labels.to(DEVICE)
            optimizer.zero_grad()
            outputs = model(images)
            loss = criterion(outputs, labels)
            loss.backward()
            optimizer.step()

            train_loss    += loss.item() * images.size(0)
            _, predicted   = outputs.max(1)
            train_correct += predicted.eq(labels).sum().item()
            train_total   += labels.size(0)

        # ── Validation ─────────────────────────────────────────
        model.eval()
        val_loss, val_correct, val_total = 0.0, 0, 0

        with torch.no_grad():
            for images, labels in tqdm(val_loader, desc=f"Epoch {epoch+1}/{NUM_EPOCHS} [Val]"):
                images, labels = images.to(DEVICE), labels.to(DEVICE)
                outputs = model(images)
                loss = criterion(outputs, labels)

                val_loss    += loss.item() * images.size(0)
                _, predicted = outputs.max(1)
                val_correct += predicted.eq(labels).sum().item()
                val_total   += labels.size(0)

        train_acc      = train_correct / train_total
        val_acc        = val_correct   / val_total
        avg_train_loss = train_loss    / train_total
        avg_val_loss   = val_loss      / val_total

        history["train_loss"].append(avg_train_loss)
        history["val_loss"].append(avg_val_loss)
        history["train_acc"].append(train_acc)
        history["val_acc"].append(val_acc)

        print(
            f"Epoch {epoch+1:2d} | "
            f"Train Loss: {avg_train_loss:.4f} | Train Acc: {train_acc:.4f} | "
            f"Val Loss: {avg_val_loss:.4f} | Val Acc: {val_acc:.4f}"
        )

        scheduler.step()

        if val_acc > best_val_acc:
            best_val_acc = val_acc
            save_path = os.path.join(SAVE_DIR, f"{model_name}.pth")
            torch.save(model.state_dict(), save_path)
            print(f"  Saved best model -> {save_path}  (val_acc={val_acc:.4f})")

    print(f"\n{model_name} training complete. Best Val Acc: {best_val_acc:.4f}")
    return history


# ─── Main ──────────────────────────────────────────────────────
# IMPORTANT: All code must be inside this guard on Windows.
# Without it, DataLoader worker processes recursively spawn and crash.
if __name__ == "__main__":

    if not os.path.exists(train_dir):
        print(f"ERROR: train_dir not found:\n  {train_dir}")
        exit(1)
    if not os.path.exists(val_dir):
        print(f"ERROR: val_dir not found:\n  {val_dir}")
        exit(1)

    train_loader, val_loader, class_names = get_dataloaders()

    models_to_train = [
        (build_resnet50(),        "resnet50"),
        (build_densenet121(),     "densenet121"),
        (build_efficientnet_b0(), "efficientnet_b0"),
    ]

    all_histories = {}
    for model, name in models_to_train:
        history = train_model(model, name, train_loader, val_loader)
        all_histories[name] = history

    with open(os.path.join(SAVE_DIR, "training_history.json"), "w") as f:
        json.dump(all_histories, f, indent=2)

    print("\nAll models trained and saved in:", SAVE_DIR)
