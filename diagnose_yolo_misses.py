
import pandas as pd
import cv2
from pathlib import Path
from ultralytics import YOLO

# Paths
BASE_DIR = Path(__file__).resolve().parent

CSV_PATH = BASE_DIR / "results" / "yolo_mobilenet_holdout_predictions.csv"

IMAGE_DIR = (
    BASE_DIR
    / "data"
    / "raw"
    / "EMERGENCY-VEHICLES-ON-ROAD-NETWORKS-A-NOVEL-GENERATED-DATASET-USING-GANs-main"
    / "Src"
    / "Dataset"
    / "Main Dataset"
)

MODEL_PATH = BASE_DIR / "pretrained_models" / "yolo11n.pt"

OUTPUT_PATH = (
    BASE_DIR / "results" / "yolo_missed_detection_diagnostic.csv"
)

# Load false-negative images where YOLO detected no vehicles
df = pd.read_csv(CSV_PATH)

missed = df[
    (df["actual"] == 1)
    & (df["predicted"] == 0)
    & (df["vehicle_detections"] == 0)
]

print("Images to investigate:", len(missed))

# Load YOLO
model = YOLO(str(MODEL_PATH))

vehicle_ids = [
    class_id
    for class_id, class_name in model.names.items()
    if class_name in {"car", "bus", "truck", "motorcycle"}
]

rows = []

# Test multiple confidence thresholds
for index, row in enumerate(missed.itertuples(), start=1):

    image_path = IMAGE_DIR / row.filename

    image = cv2.imread(str(image_path))

    if image is None:
        print("Could not read:", row.filename)
        continue

    result = model.predict(
        source=image,
        conf=0.05,
        verbose=False
    )[0]

    confidences = [
        float(box.conf[0])
        for box in result.boxes
        if int(box.cls[0]) in vehicle_ids
    ]

    rows.append({
        "filename": row.filename,
        "n05": sum(c >= 0.05 for c in confidences),
        "n10": sum(c >= 0.10 for c in confidences),
        "n20": sum(c >= 0.20 for c in confidences),
        "n35": sum(c >= 0.35 for c in confidences),
        "best": max(confidences, default=0.0)
    })

    if index % 10 == 0:
        print(f"Processed {index}/{len(missed)}")

# Save results
output = pd.DataFrame(rows)
output.to_csv(OUTPUT_PATH, index=False)

print("\nRECOVERED VEHICLE DETECTIONS")
print("At 0.05:", (output["n05"] > 0).sum())
print("At 0.10:", (output["n10"] > 0).sum())
print("At 0.20:", (output["n20"] > 0).sum())
print("At 0.35:", (output["n35"] > 0).sum())

print("\nFIRST 30 RESULTS")
print(output.head(30).to_string(index=False))

print("\nSaved:", OUTPUT_PATH)
