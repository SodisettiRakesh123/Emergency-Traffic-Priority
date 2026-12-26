
import os
import numpy as np
import pandas as pd
import tensorflow as tf

from pathlib import Path
from tensorflow.keras.applications.mobilenet_v2 import preprocess_input
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    roc_auc_score,
    classification_report
)

BASE_DIR = Path(__file__).resolve().parent

DATA_DIR = (
    BASE_DIR / "data" / "raw" /
    "EMERGENCY-VEHICLES-ON-ROAD-NETWORKS-A-NOVEL-GENERATED-DATASET-USING-GANs-main" /
    "Src" / "Dataset"
)

IMAGE_DIR = DATA_DIR / "Main Dataset"
CSV_PATH = DATA_DIR / "train1.csv"
MODEL_PATH = BASE_DIR / "pretrained_models" / "emergency_vehicle_mnv2.keras"

RESULT_DIR = BASE_DIR / "results"
RESULT_DIR.mkdir(exist_ok=True)

BATCH_SIZE = 32
THRESHOLD = 0.5

print("Loading dataset...")
df = pd.read_csv(CSV_PATH)

print("Loading trained model...")
model = tf.keras.models.load_model(MODEL_PATH, compile=False)

print("Model input:", model.input_shape)
print("Model output:", model.output_shape)

if model.input_shape[1:] != (224, 224, 3):
    raise ValueError("Unexpected model input shape.")

y_true = []
y_scores = []
image_names = []

batch_images = []
batch_labels = []
batch_names = []

missing = 0
failed = 0
processed = 0

def predict_batch():
    global processed

    images = np.array(batch_images, dtype=np.float32)
    images = preprocess_input(images)

    predictions = model.predict(images, verbose=0).reshape(-1)

    y_true.extend(batch_labels)
    y_scores.extend(predictions.tolist())
    image_names.extend(batch_names)

    processed += len(batch_names)

    if processed % 500 < BATCH_SIZE:
        print("Processed:", processed)

    batch_images.clear()
    batch_labels.clear()
    batch_names.clear()


print("\nStarting evaluation...")

for _, row in df.iterrows():

    filename = str(row["image name"])
    image_path = IMAGE_DIR / filename

    if not image_path.is_file():
        missing += 1
        continue

    try:
        image = tf.keras.utils.load_img(
            image_path,
            target_size=(224, 224),
            color_mode="rgb"
        )

        image_array = tf.keras.utils.img_to_array(image)

        batch_images.append(image_array)
        batch_labels.append(int(row["emergency"]))
        batch_names.append(filename)

        if len(batch_images) >= BATCH_SIZE:
            predict_batch()

    except Exception as error:
        failed += 1
        print("Failed:", filename, error)

if batch_images:
    predict_batch()

y_true = np.array(y_true)
y_scores = np.array(y_scores)

y_pred = (y_scores >= THRESHOLD).astype(int)

print("\n========== VISION MODEL RESULTS ==========")

print("Total CSV records:", len(df))
print("Successfully evaluated:", len(y_true))
print("Missing images:", missing)
print("Failed images:", failed)

print("Accuracy:", round(accuracy_score(y_true, y_pred), 4))
print("Precision:", round(precision_score(y_true, y_pred, zero_division=0), 4))
print("Recall:", round(recall_score(y_true, y_pred, zero_division=0), 4))
print("F1 Score:", round(f1_score(y_true, y_pred, zero_division=0), 4))
print("ROC-AUC:", round(roc_auc_score(y_true, y_scores), 4))

print("\nConfusion Matrix:")
print(confusion_matrix(y_true, y_pred))

print("\nClassification Report:")
print(classification_report(
    y_true,
    y_pred,
    target_names=["Non-Emergency", "Emergency"],
    zero_division=0
))

results = pd.DataFrame({
    "Image": image_names,
    "Actual": y_true,
    "Confidence": y_scores,
    "Predicted": y_pred
})

results.to_csv(
    RESULT_DIR / "vision_evaluation_predictions.csv",
    index=False
)

with open(RESULT_DIR / "vision_evaluation_metrics.txt", "w") as f:
    f.write("VISION MODEL EVALUATION\n")
    f.write(f"Evaluated images: {len(y_true)}\n")
    f.write(f"Missing images: {missing}\n")
    f.write(f"Failed images: {failed}\n")
    f.write(f"Accuracy: {accuracy_score(y_true, y_pred):.4f}\n")
    f.write(f"Precision: {precision_score(y_true, y_pred, zero_division=0):.4f}\n")
    f.write(f"Recall: {recall_score(y_true, y_pred, zero_division=0):.4f}\n")
    f.write(f"F1 Score: {f1_score(y_true, y_pred, zero_division=0):.4f}\n")
    f.write(f"ROC-AUC: {roc_auc_score(y_true, y_scores):.4f}\n")
    f.write(f"Confusion Matrix:\n{confusion_matrix(y_true, y_pred)}\n")

print("\nEvaluation completed!")
print("Results saved in:", RESULT_DIR)
