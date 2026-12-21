# Under-18 detection API: examples

Code examples for the [Moderator Labs API](https://moderatorlabs.com). You send one photo, and the answer says whether anyone in it looks under 18, with an apparent age and a box for every face. Camera photos and AI-generated images go through the same call.

![The example photo with the API's answer drawn on it: a woman tagged 36 (adult) and a teenage boy tagged 16 (minor)](answer.jpg)

`photo.jpg` in this repository is an AI-generated example. The picture above is the API's answer to it, drawn by [`draw_boxes.py`](draw_boxes.py).

## First call

Get a key on your [account page](https://moderatorlabs.com/account): 2,000 images a month are free, no card.

```bash
export MODERATOR_LABS_KEY=...

curl "https://api.moderatorlabs.com/v1/check?min_age=18" \
  -H "Authorization: Bearer $MODERATOR_LABS_KEY" \
  -F image=@photo.jpg
```

```json
{
  "id": "chk_1mswaDdbgtBkq3w1",
  "underage": true,
  "min_age": 18,
  "faces": [
    { "apparent_age": 36, "underage": false, "box": [282, 126, 90, 111] },
    { "apparent_age": 16, "underage": true, "box": [454, 116, 96, 112] }
  ],
  "model": "2026-12-18.2"
}
```

- `underage` is true when at least one face looks under `min_age`. It is false when the photo has no face.
- `min_age` is your line, from 13 to 25. Without it the line is 18.
- `box` is left, top, width and height, in pixels of the photo you sent.

## The examples

| File | What it does | Needs |
| --- | --- | --- |
| [`check.py`](check.py) | Checks one photo and prints the answer | `requests` |
| [`check.mjs`](check.mjs) | The same in Node.js 18 or later | no dependency |
| [`check_folder.py`](check_folder.py) | Checks every photo in a folder and writes one CSV line per photo | `requests` |
| [`gate.py`](gate.py) | For image generators: checks a Pillow image before it is served | `requests`, `pillow` |
| [`draw_boxes.py`](draw_boxes.py) | Draws the boxes and ages on a photo | `requests`, `pillow` |
| [`openapi.yaml`](openapi.yaml) | The API as an OpenAPI 3.0 file, for a client generator | |
| [`postman_collection.json`](postman_collection.json) | The two ways to send a photo, as a Postman collection | |

```bash
pip install requests pillow

python check.py photo.jpg
python check.py photo.jpg 21          # anyone who looks under 21
node check.mjs photo.jpg
python check_folder.py photos/ > results.csv
python draw_boxes.py photo.jpg answer.jpg
```

## For image generators

```python
from gate import looks_underage

image = pipe(prompt).images[0]        # any Pillow image
if looks_underage(image, min_age=18):
    ...                               # do not serve it
```

`looks_underage` raises when the image was not checked, so an error never lets an image through. See [where the call goes and which line to choose](https://moderatorlabs.com/ai-generated-images).

## Three rules

1. Any status other than 200 means "not checked", never "not underage". Every example here raises in that case.
2. `min_age` is read from the URL only. Sent as a form field it is not read, and the line is 18.
3. One photo per request, up to 10 MB: JPEG, PNG, WebP, GIF, BMP or TIFF.

The [docs](https://moderatorlabs.com/docs) have every error code, the requests allowed per plan, and the figures to choose `min_age`.

## How it is measured

We ran 6,980 photos from four public benchmarks (LAGENDA, FairFace, APPA-REAL, FG-NET) through this API and through Amazon Rekognition: more correct answers on three sets, the same on the fourth. The figures per set are on the [home page](https://moderatorlabs.com), and the page on [switching from Amazon Rekognition](https://moderatorlabs.com/switching-from-amazon-rekognition) gives the `min_age` that matches each rule on its age range.

## Links

- [API docs](https://moderatorlabs.com/docs)
- [Pricing](https://moderatorlabs.com/#pricing): free for 2,000 images a month, paid plans from $29 a month
- [Status](https://moderatorlabs.com/status): response time over the last 24 hours, measured live
- Questions: hello@moderatorlabs.com

## License

The code in this repository is under the [MIT license](LICENSE). Use of the API is under its [terms](https://moderatorlabs.com/terms).
