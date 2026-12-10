
from PIL import Image, ImageDraw
from pathlib import Path

folder = Path("data/figures")
folder.mkdir(parents=True, exist_ok=True)

image = Image.new("RGB", (1000, 400), "white")

draw = ImageDraw.Draw(image)

draw.text(
    (30, 30),
    "DEMO ONLY - Sample RAG Architecture",
    fill="black"
)

labels = [
    "User Query",
    "Paper Router",
    "Chunk Retrieval",
    "AI Answer"
]

for i, label in enumerate(labels):

    x = 30 + i * 250

    draw.rectangle(
        (x, 150, x + 190, 250),
        fill="#e8f1ff",
        outline="#2563eb",
        width=3
    )

    draw.text((x + 20, 190), label, fill="black")

    if i < len(labels) - 1:
        draw.line(
            (x + 190, 200, x + 250, 200),
            fill="black",
            width=3
        )

        draw.polygon(
            [
                (x + 250, 200),
                (x + 240, 193),
                (x + 240, 207)
            ],
            fill="black"
        )

image.save(folder / "sample.png")

print("Sample image created successfully.")
