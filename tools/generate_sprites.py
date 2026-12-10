"""Compile the first complete crawl cycle from the supplied GIF."""

from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[1]
MOD = ROOT / "worm-babah"
FRAME = (104, 112)
POSES = 26
GROUND = 108


def read_cycle():
    frames = []
    with Image.open(ROOT / "assets" / "crawl.gif") as source:
        for i in range(POSES):
            source.seek(i)
            rgba = source.convert("RGBA")
            bounds = rgba.getchannel("A").getbbox()
            if not bounds or bounds[0] == 0 or bounds[2] == source.width:
                raise ValueError(f"Source frame {i} is empty or clipped")
            body = rgba.crop(bounds)
            # One scale for all poses preserves the contraction of the worm.
            size = tuple(round(n / 3) for n in body.size)
            body = body.resize(size, Image.Resampling.LANCZOS)
            cell = Image.new("RGBA", FRAME)
            cell.paste(body, ((FRAME[0] - body.width) // 2, GROUND - body.height))
            frames.append(cell)
    return frames


def main():
    frames = read_cycle()
    folder = MOD / "graphics"
    folder.mkdir(exist_ok=True)
    sheet = Image.new("RGBA", (FRAME[0] * POSES, FRAME[1] * 2))
    for i, frame in enumerate(frames):
        x = i * FRAME[0]
        sheet.paste(frame, (x, 0))
        sheet.paste(ImageOps.mirror(frame), (x, FRAME[1]))
    sheet.save(folder / "crawl.png", optimize=True)

    fallen = frames[13].transpose(Image.Transpose.ROTATE_90)
    fallen = fallen.crop(fallen.getbbox()).resize((98, 56), Image.Resampling.LANCZOS)
    corpse = Image.new("RGBA", (224, 72))
    corpse.paste(fallen, (7, 8))
    corpse.paste(ImageOps.mirror(fallen), (119, 8))
    corpse.save(folder / "corpse.png", optimize=True)

    icon = Image.new("RGBA", (144, 144))
    subject = frames[5].crop(frames[5].getbbox())
    subject = ImageOps.contain(subject, (132, 132), Image.Resampling.LANCZOS)
    icon.paste(subject, ((144 - subject.width) // 2, (144 - subject.height) // 2))
    icon.save(MOD / "thumbnail.png", optimize=True)

    # Opaque matte keeps transparent GIF disposal differences out of the preview.
    preview = []
    for frame in frames:
        background = Image.new("RGB", FRAME, "#30363b")
        background.paste(frame, mask=frame.getchannel("A"))
        preview.append(background)
    preview[0].save(ROOT / "assets" / "preview.gif", save_all=True,
                    append_images=preview[1:], duration=40, loop=0)


if __name__ == "__main__":
    main()
