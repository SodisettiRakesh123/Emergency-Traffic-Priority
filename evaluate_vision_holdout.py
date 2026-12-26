
import os
import glob
import csv
import numpy as np
import pandas as pd
import tensorflow as tf

from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score,
    f1_score, confusion_matrix, roc_auc_score,
    classification_report
)
from tensorflow.keras.applications.mobilenet_v2 import preprocess_input

BASE = Path(__file__).resolve().parent

DATA = BASE / "data" / "raw" / (
    "EMERGENCY-VEHICLES-ON-ROAD-NETWORKS-A-NOVEL-GENERATED-DATASET-USING-GANs-main"
) / "Src" / "Dataset"

IMAGE_DIR = DATA / "Main Dataset"
CSV_PATH = DATA / "train1.csv"
MODEL_PATH = BASE / "pretrained_models" / "emergency_vehicle_mnv2.keras"
RESULTS = BASE / "results"

RESULTS.mkdir(exist_ok=True)

print("Reading original dataset labels...")

labels = {}

with open(CSV_PATH, encoding="utf-8") as f:
    reader = csv.reader(f)
    next(reader)

    for row in reader:
        if len(row) >= 2 and row[0].strip():
            labels[row[0].strip()] = int(row[1])

# Reproduce the original notebook's sorted file list.
files = sorted(
    glob.glob(str(IMAGE_DIR / "*.jpeg")) +
    glob.glob(str(IMAGE_DIR / "*.jpg")) +
    glob.glob(str(IMAGE_DIR / "*.png"))
)

files = [
    p for p in files
    if os.path.basename(p) in labels
]

y_all = np.array(
    [labels[os.path.basename(p)] for p in files]
)

print("Available labeled images:", len(files))

# EXACT original notebook split.
f_tr, f_tmp, y_tr, y_tmp = train_test_split(
    files, y_all,
    test_size=0.30,
    stratify=y_all,
    random_state=42
)

f_va, f_te, y_va, y_te = train_test_split(
    f_tmp, y_tmp,
    test_size=0.50,
    stratify=y_tmp,
    random_state=42
)

print("Training images:", len(f_tr))
print("Validation images:", len(f_va))
print("Held-out test images:", len(f_te))

print("\nLoading original trained model...")
model = tf.keras.models.load_model(
    MODEL_PATH,
    compile=False
)

print("Model input:", model.input_shape)
print("Model output:", model.output_shape)

IMG = 224
BATCH_SIZE = 64

# Same image loading and preprocessing as original notebook.
def load_image(path, label):
    img = tf.io.read_file(path)
    img = tf.image.decode_image(
        img,
        channels=3,
        expand_animations=False
    )
    img = tf.image.resize(img, [IMG, IMG])
    return preprocess_input(img), label


test_ds = tf.data.Dataset.from_tensor_slices(
    (f_te, np.array(y_te, dtype=np.float32))
)

test_ds = (
    test_ds
    .map(load_image, num_parallel_calls=tf.data.AUTOTUNE)
    .batch(BATCH_SIZE)
    .prefetch(tf.data.AUTOTUNE)
)

print("\nEvaluating held-out test images...")

scores = model.predict(test_ds, verbose=1).reshape(-1)

predictions = (scores >= 0.5).astype(int)
actual = np.array(y_te)

accuracy = accuracy_score(actual, predictions)
precision = precision_score(actual, predictions, zero_division=0)
recall = recall_score(actual, predictions, zero_division=0)
f1 = f1_score(actual, predictions, zero_division=0)
auc = roc_auc_score(actual, scores)
cm = confusion_matrix(actual, predictions)

print("\n========== HELD-OUT VISION RESULTS ==========")
print("Test images:", len(actual))
print("Accuracy:", round(accuracy * 100, 2), "%")
print("Precision:", round(precision * 100, 2), "%")
print("Recall:", round(recall * 100, 2), "%")
print("F1-score:", round(f1 * 100, 2), "%")
print("ROC-AUC:", round(auc, 4))

print("\nConfusion Matrix:")
print(cm)

print("\nClassification Report:")
print(classification_report(
    actual,
    predictions,
    target_names=["Non-Emergency", "Emergency"],
    zero_division=0
))

prediction_df = pd.DataFrame({
    "Image": [os.path.basename(p) for p in f_te],
    "Actual": actual,
    "Confidence": scores,
    "Predicted": predictions
})

prediction_df.to_csv(
    RESULTS / "vision_holdout_predictions.csv",
    index=False
)

with open(RESULTS / "vision_holdout_metrics.txt", "w") as f:
    f.write("HELD-OUT VISION EVALUATION\n")
    f.write(f"Test images: {len(actual)}\n")
    f.write(f"Accuracy: {accuracy:.4f}\n")
    f.write(f"Precision: {precision:.4f}\n")
    f.write(f"Recall: {recall:.4f}\n")
    f.write(f"F1-score: {f1:.4f}\n")
    f.write(f"ROC-AUC: {auc:.4f}\n")
    f.write(f"Confusion Matrix:\n{cm}\n")

print("\nEvaluation completed.")
print("Results saved in:", RESULTS)
