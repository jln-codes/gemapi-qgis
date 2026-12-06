"""Reproduire les illustrations de suivi à partir des cinq JPEG fictifs du clone."""
import argparse
from io import BytesIO
from pathlib import Path
import json

from PIL import Image, ImageDraw

DEMO = Path(__file__).resolve().parents[1]
def generate(directory, verify=False):
    originals = sorted((DEMO / "photos").glob("photo_*.jpg"))
    if len(originals) != 5:
        raise ValueError("Cinq illustrations sources attendues.")
    order = {}
    rows = json.loads((DEMO / "data/16_suivi.json").read_text(encoding="utf-8"))
    captures = [(row["observation_id"], row["date_photo"], Path(row["storage_key"]).name,
                 Path(row["storage_key"]).stem.rsplit("-", 1)[1]) for table, row in rows if table == "photos"]
    if len(captures) != 215 or len({r[2] for r in captures}) != len(captures):
        raise ValueError("215 références photographiques distinctes attendues.")
    thumbnails = []
    for path in originals:
        with Image.open(path) as original:
            image = original.convert("RGB")
        image.thumbnail((480, 480))
        thumbnails.append(image)
    for observation, day, filename, number in captures:
        i = order.setdefault(observation, len(order))
        j = int(number)
        if filename != f"constat-{observation}-{j}.jpg":
            raise ValueError(f"Référence photographique incohérente : {filename}")
        im = thumbnails[(i+j-1) % len(originals)].copy()
        draw = ImageDraw.Draw(im)
        draw.rectangle((0, im.height-20, im.width, im.height), fill="#263c36")
        draw.text((5,im.height-17), f"Illustration fictive  |  {day}  |  {i+1:03d}.{j}", fill="white")
        stream = BytesIO()
        im.save(stream, "JPEG", quality=75, optimize=True)
        path = directory / filename
        if verify:
            if path.read_bytes() != stream.getvalue():
                raise ValueError(f"Photographie à régénérer : {filename}")
        else:
            path.write_bytes(stream.getvalue())


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("destination", type=Path, help="Dossier photos des illustrations à produire ou vérifier")
    cli.add_argument("--verifier", action="store_true")
    args = cli.parse_args()
    generate(args.destination, args.verifier)
