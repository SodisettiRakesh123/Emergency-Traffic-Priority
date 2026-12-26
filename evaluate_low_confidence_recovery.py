
import cv2
import pandas as pd
from pathlib import Path

from ai_models.image_detection.yolo_emergency_detector import (
    yolo_model,
    classify_vehicle_crop
)

BASE_DIR = Path(__file__).resolve().parent

CSV_PATH = BASE_DIR / "results" / "yolo_mobilenet_holdout_predictions.csv"

IMAGE_DIR = (
    BASE_DIR / "data" / "raw"
    / "EMERGENCY-VEHICLES-ON-ROAD-NETWORKS-A-NOVEL-GENERATED-DATASET-USING-GANs-main"
    / "Src" / "Dataset" / "Main Dataset"
)

OUTPUT_PATH = BASE_DIR / "results" / "low_confidence_recovery_results.csv"

EMERGENCY_THRESHOLD = 0.50
YOLO_THRESHOLDS = [0.05, 0.10, 0.20, 0.35]

df = pd.read_csv(CSV_PATH)

missed = df[
    (df["actual"] == 1)
    & (df["predicted"] == 0)
    & (df["vehicle_detections"] == 0)
]

print("Emergency images being tested:", len(missed))

vehicle_ids = {
    class_id
    for class_id, class_name in yolo_model.names.items()
    if class_name in {"car", "bus", "truck", "motorcycle"}
}

rows = []

for index, row in enumerate(missed.itertuples(), start=1):

    image_path = IMAGE_DIR / row.filename
    image = cv2.imread(str(image_path))

    if image is None:
        print("Cannot read:", row.filename)
        continue

    height, width = image.shape[:2]

    result = yolo_model.predict(
        source=image,
        conf=0.05,
        verbose=False
    )[0]

    detections = []

    for box in result.boxes:

        class_id = int(box.cls[0])

        if class_id not in vehicle_ids:
            continue

        x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())

        x1 = max(0, x1)
        y1 = max(0, y1)
        x2 = min(width, x2)
        y2 = min(height, y2)

        crop = image[y1:y2, x1:x2]

        score = classify_vehicle_crop(crop)

        if score is None:
            continue

        detections.append({
            "yolo_confidence": float(box.conf[0]),
            "emergency_score": score
        })

    output_row = {"filename": row.filename}

    for threshold in YOLO_THRESHOLDS:

        selected = [
            d for d in detections
            if d["yolo_confidence"] >= threshold
        ]

        output_row[f"vehicles_{threshold:.2f}"] = len(selected)

        output_row[f"emergency_{threshold:.2f}"] = sum(
            d["emergency_score"] >= EMERGENCY_THRESHOLD
            for d in selected
        )

        output_row[f"predicted_emergency_{threshold:.2f}"] = int(
            any(
                d["emergency_score"] >= EMERGENCY_THRESHOLD
                for d in selected
            )
        )

    rows.append(output_row)

    if index % 10 == 0:
        print(f"Processed {index}/{len(missed)}")

results = pd.DataFrame(rows)
results.to_csv(OUTPUT_PATH, index=False)

print("\nEMERGENCY IMAGE RECOVERY AFTER MOBILENETV2")

for threshold in YOLO_THRESHOLDS:

    recovered = results[
        f"predicted_emergency_{threshold:.2f}"
    ].sum()

    print(
        f"YOLO {threshold:.2f}: "
        f"{recovered}/{len(results)} images classified as emergency"
    )

print("\nSaved:", OUTPUT_PATH)
