
import csv
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    classification_report
)

from ai_models.image_detection.yolo_emergency_detector import (
    detect_emergency_vehicles
)


BASE_DIR = Path(__file__).resolve().parent

DATA_DIR = (
    BASE_DIR
    / "data"
    / "raw"
    / "EMERGENCY-VEHICLES-ON-ROAD-NETWORKS-A-NOVEL-GENERATED-DATASET-USING-GANs-main"
    / "Src"
    / "Dataset"
)

IMAGE_DIR = DATA_DIR / "Main Dataset"
CSV_PATH = DATA_DIR / "train1.csv"

OUTPUT_DIR = BASE_DIR / "results"
OUTPUT_DIR.mkdir(exist_ok=True)

THRESHOLD = 0.50


def main():

    print("\nLoading dataset...")

    df = pd.read_csv(CSV_PATH)

    files = df["image name"].astype(str).to_numpy()
    labels = df["emergency"].astype(int).to_numpy()

    # Reproduce original 70/15/15 split.
    train_files, temp_files, train_y, temp_y = train_test_split(
        files,
        labels,
        test_size=0.30,
        stratify=labels,
        random_state=42
    )

    val_files, test_files, val_y, test_y = train_test_split(
        temp_files,
        temp_y,
        test_size=0.50,
        stratify=temp_y,
        random_state=42
    )

    print("Training images:", len(train_files))
    print("Validation images:", len(val_files))
    print("Held-out test images:", len(test_files))

    print("\nStarting YOLO + MobileNetV2 evaluation...")

    records = []
    skipped = 0
    start = time.time()

    for index, (filename, actual) in enumerate(
        zip(test_files, test_y), start=1
    ):

        image_path = IMAGE_DIR / filename

        if not image_path.is_file():
            skipped += 1
            continue

        try:

            detections = detect_emergency_vehicles(image_path)

            emergency_scores = [
                item["emergency_confidence"]
                for item in detections
            ]

            max_score = (
                max(emergency_scores)
                if emergency_scores
                else 0.0
            )

            # Image-level prediction:
            # Any emergency vehicle crop above threshold
            # makes the entire image an emergency prediction.
            predicted = int(
                any(score >= THRESHOLD for score in emergency_scores)
            )

            records.append({
                "filename": filename,
                "actual": int(actual),
                "predicted": predicted,
                "max_emergency_confidence": max_score,
                "vehicle_detections": len(detections),
                "emergency_detections": sum(
                    item["is_emergency"] for item in detections
                ),
                "correct": int(predicted == int(actual))
            })

        except Exception as error:

            skipped += 1

            records.append({
                "filename": filename,
                "actual": int(actual),
                "predicted": -1,
                "max_emergency_confidence": "",
                "vehicle_detections": -1,
                "emergency_detections": -1,
                "correct": 0,
                "error": str(error)
            })

        if index % 25 == 0:
            print(
                f"Processed {index}/{len(test_files)} | "
                f"Valid: {len([r for r in records if r['predicted'] != -1])} | "
                f"Skipped/errors: {skipped}"
            )

    valid = [
        record for record in records
        if record["predicted"] in (0, 1)
    ]

    if not valid:
        print("No valid predictions. Evaluation stopped.")
        return

    y_true = [record["actual"] for record in valid]
    y_pred = [record["predicted"] for record in valid]

    accuracy = accuracy_score(y_true, y_pred)
    precision = precision_score(
        y_true, y_pred, zero_division=0
    )
    recall = recall_score(
        y_true, y_pred, zero_division=0
    )
    f1 = f1_score(
        y_true, y_pred, zero_division=0
    )

    matrix = confusion_matrix(
        y_true, y_pred, labels=[0, 1]
    )

    elapsed = time.time() - start

    output_csv = OUTPUT_DIR / "yolo_mobilenet_holdout_predictions.csv"
    output_txt = OUTPUT_DIR / "yolo_mobilenet_holdout_metrics.txt"

    pd.DataFrame(records).to_csv(output_csv, index=False)

    metrics = f"""
YOLO + MOBILENETV2 HELD-OUT EVALUATION

Expected test images: {len(test_files)}
Valid evaluated images: {len(valid)}
Skipped/errors: {skipped}

Accuracy: {accuracy:.4f} ({accuracy * 100:.2f}%)
Precision: {precision:.4f}
Recall: {recall:.4f}
F1 Score: {f1:.4f}

Confusion Matrix:
{matrix}

Classification Report:
{classification_report(
    y_true,
    y_pred,
    target_names=["Normal", "Emergency"],
    zero_division=0
)}

Elapsed seconds: {elapsed:.2f}
Threshold: {THRESHOLD}
"""

    print(metrics)

    output_txt.write_text(metrics, encoding="utf-8")

    print("Predictions saved:", output_csv)
    print("Metrics saved:", output_txt)


if __name__ == "__main__":
    main()
