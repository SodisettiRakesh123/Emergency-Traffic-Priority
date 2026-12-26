
import time
from pathlib import Path

import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix
)

import ai_models.image_detection.yolo_emergency_detector as detector


BASE_DIR = Path(__file__).resolve().parent

DATA_DIR = (
    BASE_DIR / "data" / "raw"
    / "EMERGENCY-VEHICLES-ON-ROAD-NETWORKS-A-NOVEL-GENERATED-DATASET-USING-GANs-main"
    / "Src" / "Dataset"
)

IMAGE_DIR = DATA_DIR / "Main Dataset"
CSV_PATH = DATA_DIR / "train1.csv"

OUTPUT_DIR = BASE_DIR / "results"
OUTPUT_DIR.mkdir(exist_ok=True)

YOLO_THRESHOLDS = [0.05, 0.10, 0.20, 0.35]
MOBILENET_THRESHOLD = 0.50


def main():

    print("\nLoading dataset...")

    df = pd.read_csv(CSV_PATH)

    files = df["image name"].astype(str).to_numpy()
    labels = df["emergency"].astype(int).to_numpy()

    # Reproduce the original 70/15/15 split.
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

    print("Expected test images:", len(test_files))
    print("YOLO thresholds:", YOLO_THRESHOLDS)
    print("MobileNet threshold:", MOBILENET_THRESHOLD)

    # Run YOLO only once per image at the lowest threshold.
    detector.YOLO_CONFIDENCE = min(YOLO_THRESHOLDS)

    print("\nYOLO confidence set to:", detector.YOLO_CONFIDENCE)
    print("Starting full threshold evaluation...")

    records = []
    skipped = 0
    start = time.time()

    for index, (filename, actual) in enumerate(
        zip(test_files, test_y), start=1
    ):

        image_path = IMAGE_DIR / filename

        if not image_path.is_file():
            skipped += 1
            print("Missing image:", filename)
            continue

        try:

            detections = detector.detect_emergency_vehicles(image_path)

            # Evaluate the same detections at each YOLO threshold.
            for yolo_threshold in YOLO_THRESHOLDS:

                filtered = [
                    item for item in detections
                    if item["yolo_confidence"] >= yolo_threshold
                ]

                emergency_scores = [
                    item["emergency_confidence"]
                    for item in filtered
                ]

                max_score = (
                    max(emergency_scores)
                    if emergency_scores else 0.0
                )

                predicted = int(
                    any(
                        score >= MOBILENET_THRESHOLD
                        for score in emergency_scores
                    )
                )

                records.append({
                    "filename": filename,
                    "actual": int(actual),
                    "yolo_threshold": yolo_threshold,
                    "mobilenet_threshold": MOBILENET_THRESHOLD,
                    "predicted": predicted,
                    "max_emergency_confidence": max_score,
                    "vehicle_detections": len(filtered),
                    "emergency_detections": sum(
                        item["emergency_confidence"]
                        >= MOBILENET_THRESHOLD
                        for item in filtered
                    ),
                    "correct": int(predicted == int(actual))
                })

        except Exception as error:

            skipped += 1

            print("ERROR:", filename, str(error))

        if index % 25 == 0:
            print(
                f"Processed {index}/{len(test_files)} | "
                f"Valid images: {index - skipped} | "
                f"Errors: {skipped} | "
                f"Elapsed: {(time.time() - start) / 60:.1f} minutes"
            )

    if not records:
        print("No predictions generated. Evaluation stopped.")
        return

    results = pd.DataFrame(records)

    # Save every image's prediction at every threshold.
    detailed_path = OUTPUT_DIR / "yolo_threshold_detailed_results.csv"
    results.to_csv(detailed_path, index=False)

    summaries = []

    for threshold in YOLO_THRESHOLDS:

        subset = results[
            results["yolo_threshold"] == threshold
        ]

        y_true = subset["actual"]
        y_pred = subset["predicted"]

        matrix = confusion_matrix(
            y_true, y_pred, labels=[0, 1]
        )

        tn, fp, fn, tp = matrix.ravel()

        summaries.append({
            "yolo_threshold": threshold,
            "images_evaluated": len(subset),
            "accuracy": accuracy_score(y_true, y_pred),
            "precision": precision_score(
                y_true, y_pred, zero_division=0
            ),
            "recall": recall_score(
                y_true, y_pred, zero_division=0
            ),
            "f1_score": f1_score(
                y_true, y_pred, zero_division=0
            ),
            "true_negatives": tn,
            "false_positives": fp,
            "false_negatives": fn,
            "true_positives": tp
        })

    summary = pd.DataFrame(summaries)

    summary_path = OUTPUT_DIR / "yolo_threshold_comparison.csv"
    summary.to_csv(summary_path, index=False)

    metrics_path = OUTPUT_DIR / "yolo_threshold_comparison.txt"

    report = (
        "YOLO + MOBILENETV2 FULL THRESHOLD EVALUATION\n"
        "Original dataset labels; no label corrections applied.\n"
        f"Expected test images: {len(test_files)}\n"
        f"Skipped/errors: {skipped}\n"
        f"MobileNet threshold: {MOBILENET_THRESHOLD}\n\n"
        + summary.to_string(index=False, float_format=lambda x: f"{x:.4f}")
        + f"\n\nElapsed minutes: {(time.time() - start) / 60:.2f}\n"
    )

    print("\n", report)

    metrics_path.write_text(report, encoding="utf-8")

    print("\nSaved detailed results:", detailed_path)
    print("Saved threshold comparison:", summary_path)
    print("Saved metrics report:", metrics_path)


if __name__ == "__main__":
    main()
