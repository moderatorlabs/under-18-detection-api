"""For image generators: check each generated image before it is served.

Works with any Pillow image, which is what diffusers pipelines return.

    pip install requests pillow
    export MODERATOR_LABS_KEY=...

    from gate import looks_underage

    image = pipe(prompt).images[0]
    if looks_underage(image, min_age=18):
        ...                              # do not serve it
"""
import io
import os

import requests

API = "https://api.moderatorlabs.com/v1/check"
session = requests.Session()             # keeps the connection open between images


def looks_underage(image, min_age=18):
    """True when at least one face in the image looks under min_age.

    Raises when the image was not checked, so that an error never lets an image through.
    """
    jpeg = io.BytesIO()
    image.convert("RGB").save(jpeg, "JPEG", quality=90)   # a JPEG uploads faster than a PNG
    r = session.post(
        API,
        params={"min_age": min_age},
        headers={"Authorization": f"Bearer {os.environ['MODERATOR_LABS_KEY']}"},
        files={"image": jpeg.getvalue()},
        timeout=20,
    )
    r.raise_for_status()
    return r.json()["underage"]


if __name__ == "__main__":
    import sys

    from PIL import Image

    print(looks_underage(Image.open(sys.argv[1]), sys.argv[2] if len(sys.argv) > 2 else 18))
