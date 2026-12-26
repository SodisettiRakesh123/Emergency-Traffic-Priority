import pandas as pd
from pathlib import Path
from PIL import Image, ImageDraw
import random

BASE = Path(__file__).resolve().parent

CSV = BASE / "data/raw/EMERGENCY-VEHICLES-ON-ROAD-NETWORKS-A-NOVEL-GENERATED-DATASET-USING-GANs-main/Src/Dataset/train1.csv"
IMG_DIR = BASE / "data/raw/EMERGENCY-VEHICLES-ON-ROAD-NETWORKS-A-NOVEL-GENERATED-DATASET-USING-GANs-main/Src/Dataset/Main Dataset"

df = pd.read_csv(CSV)
random.seed(42)

samples = []

for label in [1, 0]:
    available = [
        name for name in df[df["emergency"] == label]["image name"]
        if (IMG_DIR / name.strip()).exists()
    ]
    chosen = random.sample(available, min(20, len(available)))

    for name in chosen:
        samples.append((name.strip(), label))

thumb_w = 220
thumb_h = 160
label_h = 30
columns = 4
rows = (len(samples) + columns - 1) // columns

sheet = Image.new(
    "RGB",
    (columns * thumb_w, rows * (thumb_h + label_h)),
    "white"
)

draw = ImageDraw.Draw(sheet)

for i, (name, label) in enumerate(samples):
    img = Image.open(IMG_DIR / name).convert("RGB")
    img.thumbnail((thumb_w - 10, thumb_h - 10))

    x = (i % columns) * thumb_w
    y = (i // columns) * (thumb_h + label_h)

    sheet.paste(img, (x + 5, y + 5))

    category = "EMERGENCY" if label == 1 else "NORMAL"
    draw.text((x + 5, y + thumb_h), f"{category}: {name}", fill="black")

output = BASE / "results" / "original_dataset_sample.jpg"
sheet.save(output, quality=90)

print("Images inspected:", len(samples))
print("Saved:", output)