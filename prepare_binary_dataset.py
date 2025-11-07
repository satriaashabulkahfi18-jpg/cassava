import os
import shutil
import random
from PIL import Image
import numpy as np

def prepare_binary_dataset():
    """Prepare dataset for binary classification (cassava vs non-cassava)"""

    # Source directories
    source_cassava = "dataset/data"  # Existing cassava disease dataset
    source_non_cassava = "dataset/non_cassava_images"  # Directory for non-cassava images

    # Target directories
    target_base = "dataset/binary_classification"
    train_cassava = os.path.join(target_base, "train", "cassava")
    train_non_cassava = os.path.join(target_base, "train", "non_cassava")
    val_cassava = os.path.join(target_base, "val", "cassava")
    val_non_cassava = os.path.join(target_base, "val", "non_cassava")

    # Create directories
    for dir_path in [train_cassava, train_non_cassava, val_cassava, val_non_cassava]:
        os.makedirs(dir_path, exist_ok=True)

    print("📁 Preparing binary classification dataset...")

    # Collect cassava images (from existing disease dataset)
    cassava_images = []
    if os.path.exists(source_cassava):
        for root, dirs, files in os.walk(source_cassava):
            for file in files:
                if file.lower().endswith(('.jpg', '.jpeg', '.png')):
                    cassava_images.append(os.path.join(root, file))

    print(f"Found {len(cassava_images)} cassava images")

    # Collect non-cassava images
    non_cassava_images = []
    if os.path.exists(source_non_cassava):
        for root, dirs, files in os.walk(source_non_cassava):
            for file in files:
                if file.lower().endswith(('.jpg', '.jpeg', '.png')):
                    non_cassava_images.append(os.path.join(root, file))

    print(f"Found {len(non_cassava_images)} non-cassava images")

    # Shuffle datasets
    random.seed(42)
    random.shuffle(cassava_images)
    random.shuffle(non_cassava_images)

    # Split ratios
    train_ratio = 0.8

    # Split cassava images
    train_cassava_count = int(len(cassava_images) * train_ratio)
    train_cassava_images = cassava_images[:train_cassava_count]
    val_cassava_images = cassava_images[train_cassava_count:]

    # Split non-cassava images
    train_non_cassava_count = int(len(non_cassava_images) * train_ratio)
    train_non_cassava_images = non_cassava_images[:train_non_cassava_count]
    val_non_cassava_images = non_cassava_images[train_non_cassava_count:]

    print(f"Training set: {len(train_cassava_images)} cassava, {len(train_non_cassava_images)} non-cassava")
    print(f"Validation set: {len(val_cassava_images)} cassava, {len(val_non_cassava_images)} non-cassava")

    # Copy images to target directories
    def copy_images(image_list, target_dir, label):
        copied = 0
        for img_path in image_list:
            try:
                # Validate image
                with Image.open(img_path) as img:
                    img.verify()

                # Copy image
                filename = f"{label}_{os.path.basename(img_path)}"
                target_path = os.path.join(target_dir, filename)
                shutil.copy2(img_path, target_path)
                copied += 1

            except Exception as e:
                print(f"Warning: Could not copy {img_path}: {e}")

        return copied

    # Copy training images
    print("Copying training images...")
    train_cassava_copied = copy_images(train_cassava_images, train_cassava, "cassava")
    train_non_cassava_copied = copy_images(train_non_cassava_images, train_non_cassava, "non_cassava")

    # Copy validation images
    print("Copying validation images...")
    val_cassava_copied = copy_images(val_cassava_images, val_cassava, "cassava")
    val_non_cassava_copied = copy_images(val_non_cassava_images, val_non_cassava, "non_cassava")

    print("
✅ Dataset preparation completed!")
    print(f"Training: {train_cassava_copied} cassava, {train_non_cassava_copied} non-cassava")
    print(f"Validation: {val_cassava_copied} cassava, {val_non_cassava_copied} non-cassava")
    print(f"Total: {train_cassava_copied + val_cassava_copied} cassava, {train_non_cassava_copied + val_non_cassava_copied} non-cassava")

    # Create dataset info file
    info = {
        "dataset_info": {
            "type": "binary_classification",
            "classes": ["cassava", "non_cassava"],
            "training_samples": {
                "cassava": train_cassava_copied,
                "non_cassava": train_non_cassava_copied
            },
            "validation_samples": {
                "cassava": val_cassava_copied,
                "non_cassava": val_non_cassava_copied
            },
            "total_samples": {
                "cassava": train_cassava_copied + val_cassava_copied,
                "non_cassava": train_non_cassava_copied + val_non_cassava_copied
            }
        }
    }

    import json
    with open(os.path.join(target_base, "dataset_info.json"), "w") as f:
        json.dump(info, f, indent=2)

    print(f"Dataset info saved to: {os.path.join(target_base, 'dataset_info.json')}")

if __name__ == "__main__":
    prepare_binary_dataset()