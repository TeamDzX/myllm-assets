# Submit your app to the MyLLMos Gallery

Built something in MyLLM you're proud of? The gallery has a **Community** shelf
for apps made by users. Anyone can submit; every app is human-reviewed before
it goes live, and ships to both iOS and Android at once.

## The easy way (from inside MyLLM)

1. Open your app on the springboard → long-press → **View Code** → copy it.
2. Open **Submit Your App** in the App Gallery.
3. Paste your code — it checks the rules below automatically and packages a
   submission you can email or attach to a GitHub issue.

## The GitHub way

Open an issue using the **App submission** template (or a PR adding
`apps-src/<your-slug>.html`) with:

- **App name** and a one-line pitch
- **Author name/handle** as you want it credited
- **What it needs**: network? AI (`myllmAsk`)? storage? microphone/camera?
- The complete, self-contained HTML file

## The rules (what review checks)

1. **One self-contained file.** All CSS and JavaScript inline. **No remote
   `<script src>`, no remote stylesheets, no remote iframes** — a reviewed app
   must not be able to change after review. Remote *images* are fine. The one
   exception is an official video player: an `<iframe>` pointing literally at
   `https://www.youtube-nocookie.com/embed/…` or `https://player.vimeo.com/video/…`
   is allowed, because the host is fixed and only the video id is yours to choose.
   Write the player origin and `/embed/` path out as literal text — interpolate
   the video id into it, never the host.
2. **Play nice with the sandbox.** Use the `myllm*` bridges (see
   `GALLERY_HANDOVER.md` §6–7): `myllmStorage` not localStorage, `myllmFetch`
   not fetch, no `alert/confirm/prompt`. Feature-detect every bridge.
3. **Be honest about network and AI.** Anything that leaves the device must be
   obvious to the user. Tokens/keys must stay in `myllmStorage` and go only to
   the service they belong to.
4. **Size**: keep the HTML under ~600 KB (embed images as base64 sparingly).
5. **Own it**: only submit code and assets you have the right to publish.
   No trademark-infringing names or art. Credit any libraries you inlined.
6. **Family-friendly** by default; nothing illegal, hateful, or deceptive.
7. **Agree to the [Gallery Terms](GALLERY-TERMS.md)** — the full version of
   rules 5–6 plus the licence you grant us (you keep ownership, we host and
   distribute), how takedowns work, and what users are promised.

## Check it yourself first

Run the submission scanner on your file before you send it — it's the same
mechanical gate we run, and it catches most rejections in one go:

```
python3 scan_app.py apps-src/<your-slug>.html
```

Fix every **BLOCK** (they're all violations of "one self-contained file that
can't change after review") and be ready to explain any **REVIEW** items.

## What happens next

We run the scanner, run your app on a device, and read the code (the reviewer
process is in `GALLERY-REVIEW.md`). If it's a fit we use the icon and banner you
attached (both optional) or make them in the gallery's house style, credit you, and merge — it appears in every MyLLM user's
gallery within minutes. If something needs fixing we'll say exactly what in the
issue thread. Any later update from you is reviewed again as a new submission.
