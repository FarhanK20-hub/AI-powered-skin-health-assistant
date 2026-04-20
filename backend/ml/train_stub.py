import torch
import torch.nn as nn
import torch.optim as optim
from torchvision import datasets, models, transforms
from torch.utils.data import DataLoader
import os

# 1. Dataset Configuration (e.g. HAM10000)
DATA_DIR = "path/to/your/dataset" # You need to download the dataset first
BATCH_SIZE = 32
NUM_CLASSES = 7  # Typical number of classes in HAM10000

# 2. Data Transformations
data_transforms = {
    'train': transforms.Compose([
        transforms.RandomResizedCrop(224),
        transforms.RandomHorizontalFlip(),
        transforms.ToTensor(),
        transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
    ]),
    'val': transforms.Compose([
        transforms.Resize(256),
        transforms.CenterCrop(224),
        transforms.ToTensor(),
        transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
    ]),
}

def train_model():
    print("Initializing model...")
    # 3. Load Pre-trained Model
    model = models.efficientnet_b0(pretrained=True)
    
    # Replace the classification head
    num_ftrs = model.classifier[1].in_features
    model.classifier[1] = nn.Linear(num_ftrs, NUM_CLASSES)

    device = torch.device("cuda:0" if torch.cuda.is_available() else "cpu")
    model = model.to(device)

    # 4. Define Loss and Optimizer
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.parameters(), lr=0.001)

    print(f"Ready to train on {device}.")
    print("To start training, you must provide a valid dataset path in DATA_DIR.")
    
    # Save the model skeleton
    os.makedirs("models", exist_ok=True)
    torch.save(model.state_dict(), "models/dermsight_skeleton.pth")
    print("Saved model skeleton to models/dermsight_skeleton.pth")

if __name__ == "__main__":
    train_model()
