"""Check every photo in a folder and write one CSV line per photo.

    pip install requests
    export MODERATOR_LABS_KEY=...
    python check_folder.py photos/ > results.csv
    python check_folder.py photos/ 21 > results.csv      # anyone who looks under 21

Columns: file, underage, faces, youngest (the lowest apparent_age), status.
A photo that was not checked has an empty underage column and the error in status.
"""
import csv
import pathlib
import sys
import time

import requests

from check import check

FORMATS = {".jpg", ".jpeg", ".png", ".webp", ".gif", ".bmp", ".tif", ".tiff"}


def main(folder, min_age=18):
    out = csv.writer(sys.stdout)
    out.writerow(["file", "underage", "faces", "youngest", "status"])
    session = requests.Session()         # one connection for every photo
    for path in sorted(pathlib.Path(folder).iterdir()):
        if path.suffix.lower() not in FORMATS:
            continue
        while True:
            try:
                answer = check(path, min_age, session)
            except requests.HTTPError as e:
                try:
                    error = e.response.json()["error"]
                except (ValueError, KeyError):
                    error = {}
                if error.get("code") == "rate_limited":   # over the plan's requests in 10 seconds
                    time.sleep(10)
                    continue
                out.writerow([path.name, "", "", "", error.get("code", e.response.status_code)])
                if error.get("code") == "free_allowance_used":
                    sys.exit("The free plan's 2,000 images of this month are used.")
            else:
                ages = [f["apparent_age"] for f in answer["faces"] if f["apparent_age"] is not None]
                out.writerow([path.name, str(answer["underage"]).lower(), len(answer["faces"]),
                              min(ages) if ages else "", "checked"])
            break


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("usage: python check_folder.py folder [min_age] > results.csv")
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else 18)
