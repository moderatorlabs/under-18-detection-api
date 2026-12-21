"""Draw the API's answer on a photo: a box and the apparent age on every face.

    pip install requests pillow
    export MODERATOR_LABS_KEY=...
    python draw_boxes.py photo.jpg answer.jpg            # the line is 18
    python draw_boxes.py photo.jpg answer.jpg 21

Orange is a face that looks under the line, white is every other face.
"""
import sys

from PIL import Image, ImageDraw, ImageFont, ImageOps

from check import check

ORANGE, WHITE, INK = (255, 122, 26), (255, 255, 255), (22, 20, 15)


def draw(photo, out, min_age=18):
    answer = check(photo, min_age)
    image = ImageOps.exif_transpose(Image.open(photo)).convert("RGB")   # boxes match the photo as people see it
    pen = ImageDraw.Draw(image)
    size = max(14, image.width // 45)
    try:
        font = ImageFont.load_default(size)
    except TypeError:                    # Pillow before 10.1
        font = ImageFont.load_default()
    for face in answer["faces"]:
        x, y, w, h = face["box"]         # left, top, width, height, in pixels of the photo sent
        colour = ORANGE if face["underage"] else WHITE
        age = "?" if face["apparent_age"] is None else face["apparent_age"]
        if answer["min_age"] == 18:
            label = f"{age} ({'minor' if face['underage'] else 'adult'})"
        else:
            label = f"{age} ({'under ' if face['underage'] else ''}{answer['min_age']}{'' if face['underage'] else '+'})"
        pen.rectangle([x, y, x + w, y + h], outline=colour, width=max(2, size // 6))
        left, top, right, bottom = pen.textbbox((0, 0), label, font=font)
        pad = size // 3
        tag = [x, y - (bottom - top) - 3 * pad, x + (right - left) + 2 * pad, y]
        pen.rectangle(tag, fill=colour)
        pen.text((x + pad, tag[1] + pad - top), label, fill=INK, font=font)
    image.save(out, quality=90)
    return answer


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit("usage: python draw_boxes.py photo.jpg answer.jpg [min_age]")
    answer = draw(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else 18)
    print(f"underage: {str(answer['underage']).lower()}")
