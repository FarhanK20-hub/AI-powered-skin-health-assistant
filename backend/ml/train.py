"""
DermSight Local Model Training Script v2
=========================================
Trains a MobileNetV2 model on DermaMNIST (a preprocessed HAM10000 dataset)
for 7-class skin lesion classification.

Key improvements over v1:
- Class-weighted loss to handle massive nevi imbalance (~67% of dataset)
- Label smoothing (0.1) to prevent overconfident predictions
- Higher resolution: DermaMNIST size=128, resize to 224 (matches inference)
- More epochs (8) with cosine annealing LR scheduler
- Partially unfrozen backbone (last 4 feature blocks) for better fine-tuning
- Stronger data augmentation (rotation, color jitter, affine)

Classes:
  0: Actinic keratoses (akiec)
  1: Basal cell carcinoma (bcc)
  2: Benign keratosis-like lesions (bkl)
  3: Dermatofibroma (df)
  4: Melanoma (mel)
  5: Melanocytic nevi (nv)         ← ~67% of dataset — weighted down
  6: Vascular lesions (vasc)
"""

import os
import sys
import time
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader
from torchvision import models, transforms
import numpy as np

import medmnist
from medmnist import DermaMNIST

# ── Configuration ────────────────────────────────────────────────────────────
NUM_CLASSES = 7
BATCH_SIZE = 16          # Smaller batch for CPU memory
NUM_EPOCHS = 8           # More epochs for better convergence
LEARNING_RATE = 0.0003   # Lower LR for fine-tuning
LABEL_SMOOTHING = 0.1    # Prevents overconfident predictions
IMG_SIZE = 224            # Matches inference transform exactly
DERMAMNIST_SIZE = 64      # Download 64x64 source images (fast download, ~120MB)
MODEL_SAVE_PATH = os.path.join(os.path.dirname(__file__), "models", "dermsight_model.pth")

CLASS_NAMES = [
    "Actinic keratoses",
    "Basal cell carcinoma",
    "Benign keratosis",
    "Dermatofibroma",
    "Melanoma",
    "Melanocytic nevi",
    "Vascular lesions",
]

RISK_MAP = {
    0: "Moderate",   # Actinic keratoses - precancerous
    1: "High",       # Basal cell carcinoma - cancer
    2: "Low",        # Benign keratosis - harmless
    3: "Low",        # Dermatofibroma - benign
    4: "High",       # Melanoma - most dangerous skin cancer
    5: "Low",        # Melanocytic nevi - common mole
    6: "Moderate",   # Vascular lesions
}

# ── Data Transforms ──────────────────────────────────────────────────────────
# Train: strong augmentation to improve generalization
data_transform_train = transforms.Compose([
    transforms.Resize((IMG_SIZE, IMG_SIZE)),
    transforms.RandomHorizontalFlip(),
    transforms.RandomVerticalFlip(),
    transforms.RandomRotation(20),
    transforms.RandomAffine(degrees=0, translate=(0.1, 0.1), scale=(0.9, 1.1)),
    transforms.ColorJitter(brightness=0.2, contrast=0.2, saturation=0.2, hue=0.05),
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
])

# Validation/Test: no augmentation
data_transform_val = transforms.Compose([
    transforms.Resize((IMG_SIZE, IMG_SIZE)),
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
])


def get_data_loaders():
    """Download DermaMNIST at size=128 and create data loaders."""
    print(f"Downloading DermaMNIST dataset (HAM10000) at {DERMAMNIST_SIZE}x{DERMAMNIST_SIZE}...")

    train_dataset = DermaMNIST(split='train', transform=data_transform_train, download=True, size=DERMAMNIST_SIZE)
    val_dataset   = DermaMNIST(split='val',   transform=data_transform_val,   download=True, size=DERMAMNIST_SIZE)
    test_dataset  = DermaMNIST(split='test',  transform=data_transform_val,   download=True, size=DERMAMNIST_SIZE)

    print(f"  Train: {len(train_dataset)} | Val: {len(val_dataset)} | Test: {len(test_dataset)}")

    train_loader = DataLoader(train_dataset, batch_size=BATCH_SIZE, shuffle=True,  num_workers=0)
    val_loader   = DataLoader(val_dataset,   batch_size=BATCH_SIZE, shuffle=False, num_workers=0)
    test_loader  = DataLoader(test_dataset,  batch_size=BATCH_SIZE, shuffle=False, num_workers=0)

    return train_loader, val_loader, test_loader, train_dataset


def compute_class_weights(train_dataset, device):
    """
    Compute inverse-frequency class weights from the training set.
    This is critical for DermaMNIST where Melanocytic nevi (~67%) dominates.
    Without this, the model learns to always predict nevi.
    """
    labels = train_dataset.labels.flatten()
    class_counts = np.bincount(labels, minlength=NUM_CLASSES).astype(float)
    total_samples = len(labels)

    # Inverse frequency: classes with fewer samples get higher weight
    weights = total_samples / (NUM_CLASSES * class_counts)

    print(f"\n  Class distribution:")
    for i in range(NUM_CLASSES):
        pct = class_counts[i] / total_samples * 100
        print(f"    {CLASS_NAMES[i]:30s} {int(class_counts[i]):5d} ({pct:5.1f}%)  weight={weights[i]:.2f}")

    return torch.FloatTensor(weights).to(device)


def build_model():
    """
    Build MobileNetV2 with partially unfrozen backbone.
    - Freeze early feature blocks (generic visual features)
    - Unfreeze last 4 feature blocks (more task-specific features)
    - New classifier head for 7 classes
    """
    model = models.mobilenet_v2(weights=models.MobileNet_V2_Weights.DEFAULT)

    # Freeze ALL features first
    for param in model.features.parameters():
        param.requires_grad = False

    # Unfreeze last 4 feature blocks for fine-tuning
    # MobileNetV2 has 19 feature blocks (0-18)
    num_features = len(model.features)
    unfreeze_from = max(0, num_features - 4)
    for i in range(unfreeze_from, num_features):
        for param in model.features[i].parameters():
            param.requires_grad = True

    print(f"  Backbone: MobileNetV2 — frozen blocks 0-{unfreeze_from-1}, unfrozen {unfreeze_from}-{num_features-1}")

    # Replace classifier head
    model.classifier = nn.Sequential(
        nn.Dropout(0.3),  # Slightly higher dropout than default
        nn.Linear(model.last_channel, NUM_CLASSES),
    )

    return model


def train():
    device = torch.device("cuda:0" if torch.cuda.is_available() else "cpu")
    print(f"\n{'='*60}")
    print(f"  DermSight Model Training v2")
    print(f"{'='*60}")
    print(f"  Device: {device}")
    print(f"  Model: MobileNetV2 (partially unfrozen backbone)")
    print(f"  Epochs: {NUM_EPOCHS} | Batch size: {BATCH_SIZE}")
    print(f"  Image size: {IMG_SIZE}x{IMG_SIZE} (source: {DERMAMNIST_SIZE}x{DERMAMNIST_SIZE})")
    print(f"  Label smoothing: {LABEL_SMOOTHING}")
    print(f"  Learning rate: {LEARNING_RATE}")

    train_loader, val_loader, test_loader, train_dataset = get_data_loaders()
    model = build_model().to(device)

    # Count trainable params
    trainable = sum(p.numel() for p in model.parameters() if p.requires_grad)
    total = sum(p.numel() for p in model.parameters())
    print(f"  Parameters: {trainable:,} trainable / {total:,} total")

    # Compute class weights from training data
    class_weights = compute_class_weights(train_dataset, device)

    # Loss with class weights AND label smoothing
    criterion = nn.CrossEntropyLoss(weight=class_weights, label_smoothing=LABEL_SMOOTHING)
    optimizer = optim.Adam(filter(lambda p: p.requires_grad, model.parameters()), lr=LEARNING_RATE)

    # Cosine annealing LR scheduler — gradually reduces LR for fine convergence
    scheduler = optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=NUM_EPOCHS, eta_min=1e-6)

    best_val_acc = 0.0
    print(f"\n{'─'*60}")
    print(f"  Starting training...")
    print(f"{'─'*60}\n")

    for epoch in range(NUM_EPOCHS):
        epoch_start = time.time()

        # ── Training ─────────────────────────────────────────────────────
        model.train()
        running_loss = 0.0
        correct = 0
        total_count = 0

        for batch_idx, (inputs, targets) in enumerate(train_loader):
            inputs = inputs.to(device)
            targets = targets.squeeze().long().to(device)

            optimizer.zero_grad()
            outputs = model(inputs)
            loss = criterion(outputs, targets)
            loss.backward()
            optimizer.step()

            running_loss += loss.item()
            _, predicted = outputs.max(1)
            total_count += targets.size(0)
            correct += predicted.eq(targets).sum().item()

            if (batch_idx + 1) % 100 == 0:
                print(f"    [Epoch {epoch+1}] Batch {batch_idx+1}/{len(train_loader)} "
                      f"Loss: {running_loss/(batch_idx+1):.4f} Acc: {100.*correct/total_count:.1f}%")

        train_acc = 100. * correct / total_count
        train_loss = running_loss / len(train_loader)

        # ── Validation ───────────────────────────────────────────────────
        model.eval()
        val_correct = 0
        val_total = 0
        val_class_correct = [0] * NUM_CLASSES
        val_class_total = [0] * NUM_CLASSES

        with torch.no_grad():
            for inputs, targets in val_loader:
                inputs = inputs.to(device)
                targets = targets.squeeze().long().to(device)
                outputs = model(inputs)
                _, predicted = outputs.max(1)
                val_total += targets.size(0)
                val_correct += predicted.eq(targets).sum().item()

                for i in range(targets.size(0)):
                    label = targets[i].item()
                    val_class_total[label] += 1
                    if predicted[i].item() == label:
                        val_class_correct[label] += 1

        val_acc = 100. * val_correct / val_total
        elapsed = time.time() - epoch_start

        # Check if model is just predicting one class
        predictions_per_class = sum(1 for i in range(NUM_CLASSES) if val_class_correct[i] > 0)

        print(f"  ✓ Epoch {epoch+1}/{NUM_EPOCHS} — "
              f"Train: {train_acc:.1f}% (loss: {train_loss:.3f}) | "
              f"Val: {val_acc:.1f}% | Active classes: {predictions_per_class}/7 | "
              f"Time: {elapsed:.0f}s | LR: {scheduler.get_last_lr()[0]:.6f}")

        # Print per-class accuracy every 2 epochs
        if (epoch + 1) % 2 == 0 or epoch == NUM_EPOCHS - 1:
            print(f"    Per-class val accuracy:")
            for i in range(NUM_CLASSES):
                if val_class_total[i] > 0:
                    acc = 100. * val_class_correct[i] / val_class_total[i]
                    bar = "█" * int(acc / 5) + "░" * (20 - int(acc / 5))
                    print(f"      {CLASS_NAMES[i]:30s} {bar} {acc:5.1f}% ({val_class_correct[i]}/{val_class_total[i]})")

        # Step the scheduler
        scheduler.step()

        # Save best model
        if val_acc > best_val_acc:
            best_val_acc = val_acc
            os.makedirs(os.path.dirname(MODEL_SAVE_PATH), exist_ok=True)
            torch.save({
                'model_state_dict': model.state_dict(),
                'class_names': CLASS_NAMES,
                'risk_map': RISK_MAP,
                'num_classes': NUM_CLASSES,
                'val_acc': val_acc,
                'model_type': 'mobilenet_v2',
                'img_size': IMG_SIZE,
            }, MODEL_SAVE_PATH)
            print(f"    → Saved best model (val_acc={val_acc:.1f}%)")

    # ── Final Test ───────────────────────────────────────────────────────
    print(f"\n{'─'*60}")
    print(f"  Final Test Evaluation")
    print(f"{'─'*60}")

    checkpoint = torch.load(MODEL_SAVE_PATH, map_location=device, weights_only=False)
    model.load_state_dict(checkpoint['model_state_dict'])
    model.eval()

    test_correct = 0
    test_total = 0
    class_correct = [0] * NUM_CLASSES
    class_total = [0] * NUM_CLASSES

    with torch.no_grad():
        for inputs, targets in test_loader:
            inputs = inputs.to(device)
            targets = targets.squeeze().long().to(device)
            outputs = model(inputs)
            _, predicted = outputs.max(1)
            test_total += targets.size(0)
            test_correct += predicted.eq(targets).sum().item()

            for i in range(targets.size(0)):
                label = targets[i].item()
                class_total[label] += 1
                if predicted[i].item() == label:
                    class_correct[label] += 1

    test_acc = 100. * test_correct / test_total
    print(f"\n  Overall Test Accuracy: {test_acc:.1f}%\n")

    print("  Per-Class Test Accuracy:")
    for i in range(NUM_CLASSES):
        if class_total[i] > 0:
            acc = 100. * class_correct[i] / class_total[i]
            bar = "█" * int(acc / 5) + "░" * (20 - int(acc / 5))
            print(f"    {CLASS_NAMES[i]:30s} {bar} {acc:5.1f}% ({class_correct[i]}/{class_total[i]})")

    print(f"\n  Model saved to: {MODEL_SAVE_PATH}")
    print("  Training complete!")


if __name__ == "__main__":
    train()
