"""Reproduire les illustrations de suivi à partir des cinq JPEG fictifs du clone."""
import argparse
from io import BytesIO
from pathlib import Path
import sqlite3
from contextlib import closing

from PIL import Image, ImageDraw

DEMO = Path(__file__).resolve().parents[1]
def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--verifier", action="store_true")
    verify = cli.parse_args().verifier
    directory = DEMO / "photos"
    originals = sorted(directory.glob("photo_*.jpg"))
    if len(originals) != 5:
        raise ValueError("Cinq illustrations sources attendues.")
    order = {}
    with closing(sqlite3.connect((DEMO / "montagny.sqlite").resolve().as_uri() + "?mode=ro", uri=True)) as db:
        captures = [(observation, day, Path(key).name, Path(key).stem.rsplit("-", 1)[1])
                    for observation, day, key in db.execute(
                        "SELECT observation_id,date_photo,storage_key FROM photos ORDER BY rowid")]
    if len(captures) != 215 or len({r[2] for r in captures}) != len(captures):
        raise ValueError("215 références photographiques distinctes attendues.")
    for observation, day, filename, number in captures:
        i = order.setdefault(observation, len(order))
        j = int(number)
        if filename != f"constat-{observation}-{j}.jpg":
            raise ValueError(f"Référence photographique incohérente : {filename}")
        with Image.open(originals[(i+j-1) % len(originals)]) as original:
            im = original.convert("RGB")
        im.thumbnail((480,480))
        draw = ImageDraw.Draw(im)
        draw.rectangle((0, im.height-20, im.width, im.height), fill="#263c36")
        draw.text((5,im.height-17), f"Illustration fictive  |  {day}  |  {i+1:03d}.{j}", fill="white")
        stream = BytesIO()
        im.save(stream, "JPEG", quality=75, optimize=True)
        path = directory / filename
        if verify:
            if path.read_bytes() != stream.getvalue():
                cli.exit(1, f"Photographie à régénérer : {filename}\n")
        else:
            path.write_bytes(stream.getvalue())


if __name__ == "__main__":
    main()
