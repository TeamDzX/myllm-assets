# Shared data formats (v1)

Apps keep their own state in `myllmStorage`, which only that app can read. When another app should be able to use the data (a dashboard, a calendar, a heatmap), the owning app ALSO publishes it to the shared workspace with `myllmFiles.write`, in the format below. Readers depend on these formats and nothing else.

**Rules**
- **One writer per file.** Only the named source app writes it. The exception is `data/activity.json`, which several apps append to (see below).
- **Whole snapshots, not deltas.** The writer rewrites the file with its full current list after every change. Readers never need history.
- **Every file has `schema`, `version`, `source` and `updated`.**
  - Readers accept `version` 1. They ignore fields they don't know, and treat a missing file, or a file that isn't JSON, as empty.
  - A breaking change gets version 2, and readers say "this app needs updating" rather than guessing.
- **Dates:**
  - A day is local `YYYY-MM-DD`.
  - A moment is ISO 8601 with offset (`new Date().toISOString()`).
  - Money is a number in the receipt's own currency, plus a `currency` string.
- **Ids are stable strings,** so a reader can remember things per item (a category, a dismissal).
- **Publishing is best-effort.** If `myllmFiles` is missing or the user switched shared files off, the source app carries on normally, and readers show how to turn it on.

## data/receipts.json (source: receipt-logger)
```json
{ "schema": "myllm.receipts", "version": 1, "source": "receipt-logger", "updated": "2026-10-07T08:00:00Z",
  "items": [ { "id": "r_1759820000000", "merchant": "Tesco", "total": 23.4, "currency": "£",
               "date": "2026-10-06", "added": "2026-10-06T18:12:00Z", "category": "Groceries" } ] }
```
- `total` may be `null` when the receipt couldn't be read.
- `date` is the receipt's date when it could be read, otherwise the day it was added.
- `category` may be `null`.

## data/todos.json (source: quick-todo)
```json
{ "schema": "myllm.todos", "version": 1, "source": "quick-todo", "updated": "…",
  "items": [ { "id": "t_1759820000000", "text": "Book MOT", "done": false, "due": "2026-10-10",
               "added": "…", "doneAt": null } ] }
```
- `due` is optional; `null` means the item is undated.

## data/habits.json (source: habit-streaks)
```json
{ "schema": "myllm.habits", "version": 1, "source": "habit-streaks", "updated": "…",
  "habits": [ { "id": "h_1759820000000", "name": "Read 20 min", "days": ["2026-10-05", "2026-10-06"] } ] }
```

## data/activity.json (appended by several apps)
```json
{ "schema": "myllm.activity", "version": 1, "source": "shared", "updated": "…",
  "events": [ { "app": "box-breathing", "kind": "session", "date": "2026-10-06", "at": "…", "minutes": 4 } ] }
```
- **Appending:** read the file, append the event, keep the newest 3000, then write. Each event carries the app's gallery id in `app`.
- **Known kinds so far:**
  - `box-breathing/session`
  - `stretch/session`, with `minutes` and an optional `title`

## data/pet.json (source: mochi)
```json
{ "schema": "myllm.pet", "version": 1, "source": "mochi", "updated": "…",
  "name": "Mochi", "hatched": true, "wearing": { "head": "crown", "eyes": null, "neck": "bowtie" } }
```
- `wearing` holds Mochi wardrobe ids (beanie, bucket_hat, crown, flower, bow, sunglasses, heart_glasses, round_glasses, bowtie, chain) or `null` per slot.
- Readers ignore the file until `hatched` is true.
- Optional since Mochi v20: `sleeping` (true or false) and `energy` (0 to 100, in steps of 10). Energy falls by about 4 an hour awake and rises by about 18 an hour asleep, so a reader can work out today's value from `updated`.

## data/mochi-adventure.json (source: mochi-adventure)
```json
{ "schema": "myllm.mochi-adventure", "version": 1, "source": "mochi-adventure", "updated": "…",
  "cleared": 3, "levels": 15, "stars": 7, "starsTotal": 45,
  "last": { "level": 3, "name": "Lily Pond", "world": "Sunny Meadow", "at": "…", "stars": 2, "seconds": 41.2, "finished": false } }
```
- `last` is the most recent finished level; `at` is how a reader tells a new run from one it has already seen.
- `finished` is true only for the final level.

## data/mochi-3d.json (source: mochi-3d-adventure)
```json
{ "schema": "myllm.mochi-3d", "version": 1, "source": "mochi-3d-adventure", "updated": "…",
  "missions": 6, "gems": 48, "slept": { "at": "…", "kind": "night" },
  "last": { "mission": "Home Sweet Home", "at": "…" } }
```
- `slept` is Mochi's latest sleep in the cottage (`kind` is `night` or `nap`), `last` the latest finished mission; either can be `null`. `at` is how a reader tells a new event from one it has already used.

## Who reads what
| File | Written by | Read by |
|---|---|---|
| data/receipts.json | Receipt Logger | Budget Dashboard |
| data/todos.json | Quick Todo | Calendar Planner |
| data/habits.json | Habit Streaks | Habit Streaks heatmap; any app |
| data/activity.json | Box Breathing, Stretch | Habit Streaks heatmap |
| data/pet.json | Mochi | Mochi's Adventure (hero name and outfit), Mochi 3D Adventure (name, outfit, sleepiness) |
| data/mochi-adventure.json | Mochi's Adventure | Mochi (comes home happy, adventure chatter) |
| data/mochi-3d.json | Mochi 3D Adventure | Mochi (a sleep in the cottage restores energy, missions become stories) |
