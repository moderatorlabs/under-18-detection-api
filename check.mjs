// Check one photo with the Moderator Labs API. Node.js 18 or later, no dependency.
//
//   export MODERATOR_LABS_KEY=...       # free key: https://moderatorlabs.com/account
//   node check.mjs photo.jpg            # the line is 18
//   node check.mjs photo.jpg 21         # anyone who looks under 21

import { readFile } from "node:fs/promises";

const API = "https://api.moderatorlabs.com/v1/check";

// Returns the API's answer. Throws when the photo was not checked:
// any status other than 200 means "not checked", never "not underage".
export async function check(photo, minAge = 18) {
  const body = typeof photo === "string" ? await readFile(photo) : photo;
  let res;
  for (const wait of [1, 2, 4, null]) {  // 500 and 503: retry after 1, 2, then 4 seconds
    res = await fetch(`${API}?min_age=${minAge}`, {   // min_age is read from the URL only
      method: "POST",
      headers: { Authorization: `Bearer ${process.env.MODERATOR_LABS_KEY}` },
      body,                              // the raw file bytes
      signal: AbortSignal.timeout(20_000),
    });
    if (![500, 503].includes(res.status) || wait === null) break;
    await new Promise((r) => setTimeout(r, wait * 1000));
  }
  if (!res.ok) throw new Error(`not checked: ${res.status} ${await res.text()}`);
  return res.json();
}

if (import.meta.url === `file://${process.argv[1]}`) {
  const [path, minAge] = process.argv.slice(2);
  if (!path) {
    console.error("usage: node check.mjs photo.jpg [min_age]");
    process.exit(1);
  }
  const answer = await check(path, minAge ?? 18);
  console.log(JSON.stringify(answer, null, 2));
  console.log(answer.underage ? "hold for review" : `no one looks under ${answer.min_age}`);
}
