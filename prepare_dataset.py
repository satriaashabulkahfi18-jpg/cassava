#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
📊 Prepare Dataset untuk Training Model Cassava Disease Detection

Script ini akan menyiapkan dataset dari struktur yang ada menjadi format yang sesuai untuk training CNN.

Dataset asli:
- dataset/data/cassavaleafe/3/ (daun sehat)
- dataset/data/cassavaleafe/0/ (bacterial blight)
- dataset/data/cassavaleafe/1/ (brown spot)
- dataset/data/cassavaleafe/2/ (green mite)
- dataset/data/cassavaleafe/4/ (mosaic)
- dataset/data/no_cassava/ (bukan daun singkong)

Output:
- dataset/train/ (untuk training)
- dataset/val/ (untuk validation)
- dataset/test/ (untuk testing)
"""

import os
import shutil
import random
from pathlib import Path
import matplotlib.pyplot as plt

def create_directories():
    """Create train/val/test directories"""
    print("📁 Creating directories...")

    base_dirs = ['train', 'val', 'test']
    categories = ['daun_sehat', 'bacterial_blight', 'brown_spot', 'green_mite', 'mosaic', 'bukan_daun_singkong']

    for base_dir in base_dirs:
        for category in categories:
            os.makedirs(f'dataset/{base_dir}/{category}', exist_ok=True)

    print("✅ Directories created!")
    return categories

def analyze_current_dataset():
    """Analyze current dataset structure"""
    print("🔍 Analyzing current dataset...")

    # Analyze cassava leaves
    cassava_stats = {}
    cassava_base = 'dataset/data/cassavaleafe'

    for i in range(5):  # 0-4 folders
        folder_path = f'{cassava_base}/{i}'
        if os.path.exists(folder_path):
            count = len([f for f in os.listdir(folder_path) if f.lower().endswith(('.jpg', '.jpeg', '.png'))])
            cassava_stats[i] = count
            print(f"  Cassava {i}: {count} images")
        else:
            cassava_stats[i] = 0
            print(f"  Cassava {i}: folder not found")

    # Analyze non-cassava
    non_cassava_base = 'dataset/data/no_cassava'
    non_cassava_count = 0

    if os.path.exists(non_cassava_base):
        for root, dirs, files in os.walk(non_cassava_base):
            for file in files:
                if file.lower().endswith(('.jpg', '.jpeg', '.png')):
                    non_cassava_count += 1

    print(f"  Non-cassava: {non_cassava_count} images")
    print()

    return cassava_stats, non_cassava_count

def copy_cassava_images(categories, split_ratios=(0.7, 0.2, 0.1)):
    """Copy cassava images to train/val/test folders"""
    print("🌿 Copying cassava leaf images...")

    train_ratio, val_ratio, test_ratio = split_ratios
    cassava_base = 'dataset/data/cassavaleafe'

    # Map folder numbers to category names (corrected mapping)
    category_map = {
        0: 'bacterial_blight',
        1: 'brown_spot',
        2: 'green_mite',
        3: 'daun_sehat',
        4: 'mosaic'
    }

    total_copied = 0

    for folder_num, category in category_map.items():
        folder_path = f'{cassava_base}/{folder_num}'

        if not os.path.exists(folder_path):
            print(f"  ⚠️ Folder {folder_path} not found, skipping {category}")
            continue

        # Get all image files
        image_files = [f for f in os.listdir(folder_path) if f.lower().endswith(('.jpg', '.jpeg', '.png'))]

        if not image_files:
            print(f"  ⚠️ No images found in {folder_path}, skipping {category}")
            continue

        # Shuffle images
        random.shuffle(image_files)

        # Calculate split sizes
        n_total = len(image_files)
        n_train = int(n_total * train_ratio)
        n_val = int(n_total * val_ratio)
        n_test = n_total - n_train - n_val

        print(f"  {category}: {n_total} images → Train: {n_train}, Val: {n_val}, Test: {n_test}")

        # Copy to respective folders
        splits = {
            'train': image_files[:n_train],
            'val': image_files[n_train:n_train+n_val],
            'test': image_files[n_train+n_val:]
        }

        for split_name, files in splits.items():
            for file in files:
                src = os.path.join(folder_path, file)
                dst = f'dataset/{split_name}/{category}/{file}'
                shutil.copy2(src, dst)
                total_copied += 1

    print(f"✅ Copied {total_copied} cassava images!")
    return total_copied

def copy_non_cassava_images(target_count=1000, split_ratios=(0.7, 0.2, 0.1)):
    """Copy non-cassava images to train/val/test folders"""
    print("🌱 Copying non-cassava images...")

    train_ratio, val_ratio, test_ratio = split_ratios
    non_cassava_base = 'dataset/data/no_cassava'

    # Collect all non-cassava images
    all_images = []
    for root, dirs, files in os.walk(non_cassava_base):
        for file in files:
            if file.lower().endswith(('.jpg', '.jpeg', '.png')):
                all_images.append(os.path.join(root, file))

    # Limit to target count if too many
    if len(all_images) > target_count:
        random.shuffle(all_images)
        all_images = all_images[:target_count]

    print(f"  Found {len(all_images)} non-cassava images")

    # Shuffle and split
    random.shuffle(all_images)
    n_total = len(all_images)
    n_train = int(n_total * train_ratio)
    n_val = int(n_total * val_ratio)
    n_test = n_total - n_train - n_val

    print(f"  Non-cassava: {n_total} images → Train: {n_train}, Val: {n_val}, Test: {n_test}")

    # Copy to respective folders
    splits = {
        'train': all_images[:n_train],
        'val': all_images[n_train:n_train+n_val],
        'test': all_images[n_train+n_val:]
    }

    total_copied = 0
    for split_name, files in splits.items():
        for src in files:
            # Create unique filename to avoid conflicts
            filename = f"non_cassava_{total_copied}.jpg"
            dst = f'dataset/{split_name}/bukan_daun_singkong/{filename}'
            shutil.copy2(src, dst)
            total_copied += 1

    print(f"✅ Copied {total_copied} non-cassava images!")
    return total_copied

def generate_dataset_report():
    """Generate a report of the prepared dataset"""
    print("📊 Generating dataset report...")

    splits = ['train', 'val', 'test']
    categories = ['daun_sehat', 'bacterial_blight', 'brown_spot', 'green_mite', 'mosaic', 'bukan_daun_singkong']

    report = []
    report.append("📊 DATASET PREPARATION REPORT")
    report.append("=" * 50)

    total_images = 0

    for split in splits:
        report.append(f"\n{split.upper()} SET:")
        split_total = 0

        for category in categories:
            path = f'dataset/{split}/{category}'
            if os.path.exists(path):
                count = len([f for f in os.listdir(path) if f.lower().endswith(('.jpg', '.jpeg', '.png'))])
                report.append(f"  {category}: {count} images")
                split_total += count
            else:
                report.append(f"  {category}: 0 images")

        report.append(f"  TOTAL {split.upper()}: {split_total} images")
        total_images += split_total

    report.append(f"\nGRAND TOTAL: {total_images} images")
    report.append("=" * 50)

    # Save report
    with open('dataset_preparation_report.txt', 'w', encoding='utf-8') as f:
        f.write('\n'.join(report))

    # Print report
    print('\n'.join(report))

    return total_images

def create_visualization():
    """Create a visualization of dataset distribution"""
    print("📈 Creating dataset visualization...")

    splits = ['train', 'val', 'test']
    categories = ['daun_sehat', 'bacterial_blight', 'brown_spot', 'green_mite', 'mosaic', 'bukan_daun_singkong']

    # Collect data
    data = {}
    for split in splits:
        data[split] = []
        for category in categories:
            path = f'dataset/{split}/{category}'
            if os.path.exists(path):
                count = len([f for f in os.listdir(path) if f.lower().endswith(('.jpg', '.jpeg', '.png'))])
                data[split].append(count)
            else:
                data[split].append(0)

    # Create plot
    fig, ax = plt.subplots(figsize=(12, 6))

    x = range(len(categories))
    width = 0.25

    ax.bar([i - width for i in x], data['train'], width, label='Train', alpha=0.8)
    ax.bar(x, data['val'], width, label='Validation', alpha=0.8)
    ax.bar([i + width for i in x], data['test'], width, label='Test', alpha=0.8)

    ax.set_xlabel('Categories')
    ax.set_ylabel('Number of Images')
    ax.set_title('Dataset Distribution: Train/Validation/Test Split')
    ax.set_xticks(x)
    ax.set_xticklabels(categories, rotation=45, ha='right')
    ax.legend()
    ax.grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig('dataset_distribution.png', dpi=300, bbox_inches='tight')
    plt.show()

    print("✅ Visualization saved as 'dataset_distribution.png'")

def main():
    """Main function to prepare the dataset"""
    print("🚀 Starting Dataset Preparation for Cassava Disease Detection")
    print("=" * 70)

    # Set random seed for reproducibility
    random.seed(42)

    try:
        # Step 1: Create directories
        categories = create_directories()

        # Step 2: Analyze current dataset
        cassava_stats, non_cassava_count = analyze_current_dataset()

        # Step 3: Copy cassava images
        cassava_copied = copy_cassava_images(categories)

        # Step 4: Copy non-cassava images (limit to balance dataset)
        target_non_cassava = min(2000, non_cassava_count)  # Limit to prevent imbalance
        non_cassava_copied = copy_non_cassava_images(target_count=target_non_cassava)

        # Step 5: Generate report
        total_images = generate_dataset_report()

        # Step 6: Create visualization
        create_visualization()

        print("\n🎉 Dataset preparation completed successfully!")
        print(f"📊 Total images prepared: {total_images}")
        print("📁 Dataset structure:")
        print("  dataset/train/     (70% of data)")
        print("  dataset/val/       (20% of data)")
        print("  dataset/test/      (10% of data)")
        print("📄 Report saved: dataset_preparation_report.txt")
        print("📈 Visualization saved: dataset_distribution.png")

        print("\n💡 Next steps:")
        print("1. Run training: python cassava_disease_detection_step_by_step.py")
        print("2. Modify the training section to use: dataset/train")
        print("3. Test the model with: dataset/test")

    except Exception as e:
        print(f"❌ Error during dataset preparation: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()