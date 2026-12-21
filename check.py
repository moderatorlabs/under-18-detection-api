"""Check one photo with the Moderator Labs API.

    pip install requests
    export MODERATOR_LABS_KEY=...        # free key: https://moderatorlabs.com/account
    python check.py photo.jpg            # the line is 18
    python check.py photo.jpg 21         # anyone who looks under 21
"""
import json
import os
import sys
import time

import requests

API = "https://api.moderatorlabs.com/v1/check"


def check(photo, min_age=18, session=None):
    """Send one photo (a path or bytes) and return the API's answer.

    Raises when the photo was not checked. An error is never an answer:
    any status other than 200 means "not checked", never "not underage".
    """
    if not isinstance(photo, bytes):
        with open(photo, "rb") as f:
            photo = f.read()
    http = session or requests
    for wait in (1, 2, 4, None):         # 500 and 503: retry after 1, 2, then 4 seconds
        r = http.post(
            API,
            params={"min_age": min_age},  # read from the URL only, from 13 to 25
            headers={"Authorization": f"Bearer {os.environ['MODERATOR_LABS_KEY']}"},
            files={"image": photo},
            timeout=20,
        )
        if r.status_code not in (500, 503) or wait is None:
            break
        time.sleep(wait)
    r.raise_for_status()
    return r.json()


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("usage: python check.py photo.jpg [min_age]")
    answer = check(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else 18)
    print(json.dumps(answer, indent=2))
    for face in answer["faces"]:
        print(f"looks {face['apparent_age']}: {'underage' if face['underage'] else 'not underage'}")
    print("hold for review" if answer["underage"] else f"no one looks under {answer['min_age']}")
