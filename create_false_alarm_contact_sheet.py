import pandas as pd
from pathlib import Path
from PIL import Image, ImageDraw

BASE_DIR = Path(__file__).resolve().parent

CSV_PATH = BASE_DIR / "results" / "false_alarms_at_020.csv"

IMAGE_DIR = (
    BASE_DIR / "data" / "raw"
    / "EMERGENCY-VEHICLES-ON-ROAD-NETWORKS-A-NOVEL-GENERATED-DATASET-USING-GANs-main"
    / "Src" / "Dataset" / "Main Dataset"
)

OUTPUT_PATH = BASE_DIR / "results" / "false_alarms_contact_sheet_020.jpg"

df = pd.read_csv(CSV_PATH)

thumb_width = 180
thumb_height = 140
label_height = 25
columns = 5
rows_per_page = 50

for page_start in range(0, len(df), rows_per_page):
    page = df.iloc[page_start:page_start + rows_per_page]

    rows = (len(page) + columns - 1) // columns

    sheet = Image.new(
        "RGB",
        (columns * thumb_width, rows * (thumb_height + label_height)),
        "white"
    )

    draw = ImageDraw.Draw(sheet)

    for i, record in enumerate(page.itertuples(index=False)):
        image_path = IMAGE_DIR / record.filename

        if not image_path.exists():
            continue

        image = Image.open(image_path).convert("RGB")
        image.thumbnail((thumb_width - 10, thumb_height - 10))

        x = (i % columns) * thumb_width
        y = (i // columns) * (thumb_height + label_height)

        sheet.paste(image, (x + 5, y + 5))

        draw.text(
            (x + 5, y + thumb_height),
            record.filename,
            fill="black"
        )

    page_number = page_start // rows_per_page + 1
    page_path = OUTPUT_PATH.with_name(
        f"false_alarms_contact_sheet_020_page_{page_number}.jpg"
    )

    sheet.save(page_path, quality=90)
    print("Saved:", page_path)

print("Contact sheets created.")