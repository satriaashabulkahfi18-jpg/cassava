# Script untuk test dan analisis model vggnew_model.h5
import os
import tensorflow as tf
from PIL import Image
import numpy as np
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
import json
from pathlib import Path

# Path
MODEL_PATH = r"c:\Users\Acer\cassava\model\vggnew_model.h5"
TEST_DIR = r"c:\Users\Acer\cassava\dataset\images\test"

# Categories
CATEGORIES = ["daun_sehat", "bacterial_blight", "brown_spot", "green_mite", "mosaic"]
CATEGORY_MAPPING = {
    "healthy": "daun_sehat",
    "bacterial_blight": "bacterial_blight",
    "brown_spot": "brown_spot",
    "green_mite": "green_mite",
    "mosaic": "mosaic"
}

print("=" * 80)
print("MODEL ANALYSIS - vggnew_model.h5")
print("=" * 80)

# 1. Load and inspect model
print("\n[1] LOADING MODEL...")
try:
    model = tf.keras.models.load_model(MODEL_PATH)
    print(f"✓ Model loaded successfully")
    print(f"  Input shape: {model.input_shape}")
    print(f"  Output shape: {model.output_shape}")
    print(f"  Total layers: {len(model.layers)}")
except Exception as e:
    print(f"✗ Error loading model: {e}")
    exit()

# 2. Print model summary
print("\n[2] MODEL ARCHITECTURE:")
print("─" * 80)
model.summary()

# 3. Test with sample images
print("\n[3] TESTING WITH TEST DATASET...")
print("─" * 80)

all_predictions = []
all_labels = []
test_results = []

# Count images per category
category_counts = {}
for folder in os.listdir(TEST_DIR):
    folder_path = os.path.join(TEST_DIR, folder)
    if os.path.isdir(folder_path):
        files = [f for f in os.listdir(folder_path) if f.endswith(('.jpg', '.jpeg', '.png'))]
        category_counts[folder] = len(files)
        print(f"\n📁 {folder}: {len(files)} images")

# Process each category
for folder in os.listdir(TEST_DIR):
    folder_path = os.path.join(TEST_DIR, folder)
    if not os.path.isdir(folder_path):
        continue
    
    true_label_idx = CATEGORIES.index(CATEGORY_MAPPING.get(folder, folder))
    
    images = [f for f in os.listdir(folder_path) if f.endswith(('.jpg', '.jpeg', '.png'))]
    
    category_correct = 0
    category_total = 0
    
    for idx, img_file in enumerate(images[:5]):  # Test first 5 dari setiap kategori
        try:
            img_path = os.path.join(folder_path, img_file)
            image = Image.open(img_path).convert('RGB')
            image = image.resize((224, 224))
            image_array = np.array(image) / 255.0
            image_array = np.expand_dims(image_array, axis=0)
            
            # Predict
            prediction = model.predict(image_array, verbose=0)
            predicted_idx = np.argmax(prediction[0])
            confidence = float(prediction[0][predicted_idx])
            
            all_predictions.append(predicted_idx)
            all_labels.append(true_label_idx)
            
            is_correct = predicted_idx == true_label_idx
            if is_correct:
                category_correct += 1
            category_total += 1
            
            status = "✓" if is_correct else "✗"
            predicted_label = CATEGORIES[predicted_idx]
            true_label = CATEGORIES[true_label_idx]
            
            if idx < 3:  # Print first 3 only
                print(f"  {status} {img_file}")
                print(f"      True: {true_label} | Pred: {predicted_label} ({confidence:.2%})")
            
            test_results.append({
                "file": img_file,
                "folder": folder,
                "true_label": true_label,
                "predicted_label": predicted_label,
                "confidence": confidence,
                "correct": is_correct,
                "all_confidences": {CATEGORIES[i]: float(prediction[0][i]) for i in range(len(CATEGORIES))}
            })
        
        except Exception as e:
            print(f"  Error processing {img_file}: {e}")

# 4. Summary Statistics
print("\n[4] SUMMARY STATISTICS:")
print("─" * 80)

accuracy = accuracy_score(all_labels, all_predictions)
print(f"Overall Accuracy: {accuracy:.2%}")
print(f"Total test images: {len(all_labels)}")

print("\n📊 Classification Report:")
print(classification_report(all_labels, all_predictions, target_names=CATEGORIES))

print("\n🔢 Confusion Matrix:")
cm = confusion_matrix(all_labels, all_predictions)
print(cm)

# 5. Category-wise accuracy
print("\n[5] CATEGORY-WISE ACCURACY:")
print("─" * 80)
for i, cat in enumerate(CATEGORIES):
    mask = np.array(all_labels) == i
    if np.sum(mask) > 0:
        cat_acc = np.mean(np.array(all_predictions)[mask] == i)
        cat_count = np.sum(mask)
        print(f"{cat:20s}: {cat_acc:6.2%} ({cat_count} images)")

# 6. Confidence analysis
print("\n[6] CONFIDENCE ANALYSIS:")
print("─" * 80)
confidences = [r["confidence"] for r in test_results]
correct_confidences = [r["confidence"] for r in test_results if r["correct"]]
wrong_confidences = [r["confidence"] for r in test_results if not r["correct"]]

print(f"Average confidence (all): {np.mean(confidences):.2%}")
print(f"Average confidence (correct): {np.mean(correct_confidences):.2%}")
if wrong_confidences:
    print(f"Average confidence (wrong): {np.mean(wrong_confidences):.2%}")
print(f"Min confidence: {np.min(confidences):.2%}")
print(f"Max confidence: {np.max(confidences):.2%}")

# 7. Save detailed results
output_file = r"c:\Users\Acer\cassava\model_test_results.json"
with open(output_file, 'w') as f:
    json.dump({
        "accuracy": float(accuracy),
        "total_tests": len(all_labels),
        "model_info": {
            "input_shape": str(model.input_shape),
            "output_shape": str(model.output_shape),
            "total_layers": len(model.layers)
        },
        "test_results": test_results[:10],  # Save first 10 results
        "statistics": {
            "avg_confidence_all": float(np.mean(confidences)),
            "avg_confidence_correct": float(np.mean(correct_confidences)) if correct_confidences else 0,
            "avg_confidence_wrong": float(np.mean(wrong_confidences)) if wrong_confidences else 0,
        }
    }, f, indent=2)

print(f"\n✓ Detailed results saved to: {output_file}")
print("\n" + "=" * 80)