# Third-party components

Gallery apps are self-contained: every library an app needs is vendored into
its own file, so nothing is fetched from a CDN at runtime and nothing can be
swapped after review (see `bundle_libs.py` and `GALLERY-REVIEW.md`).

The libraries below are **not ours**. They remain under their own licences,
which permit the use made of them here, and nothing in [LICENSE](LICENSE)
restricts your rights under them. This file is the attribution notice those
licences ask for.

| Library | Version | Licence | Copyright | Used by |
|---|---|---|---|---|
| [jsnes](https://github.com/bfirsh/jsnes) | bundled | Apache-2.0 | Ben Firshman and contributors | `nes-emulator` |
| [binjgb](https://github.com/binji/binjgb) | bundled | MIT | Ben Smith | `gb-player` |
| [chess.js](https://github.com/jhlywa/chess.js) | bundled | BSD-2-Clause | Jeff Hlywa | `chess` |
| [Leaflet](https://leafletjs.com) | 1.9.4 | BSD-2-Clause | Volodymyr Agafonkin, CloudMade | `near-me` |
| [HanziWriter](https://chanind.github.io/hanzi-writer) | 3.5 | MIT | Chris Chan | `hanyu` |

Pinned copies of the libraries we vendor through `bundle_libs.py` live in
`libs/`, so the exact bytes we ship are the bytes in this repository.

## Data and services

- **`hanyu`** fetches stroke-order data from `hanzi-writer-data`, which derives
  from [Make Me a Hanzi](https://github.com/skishore/makemeahanzi) — graphics
  under the Arphic Public Licence, dictionary data under CC BY-SA 4.0.
- **`near-me`** renders OpenStreetMap tiles, and looks places up by distance
  through [Photon](https://photon.komoot.io) (komoot's public server, fair
  use) when Apple Maps answers from the wrong town. Map data © OpenStreetMap
  contributors, ODbL.
- **`earth-live`** carries, packed inline, coastlines and country borders
  from [Natural Earth](https://www.naturalearthdata.com) (public domain) and
  small copies of NASA's Blue Marble and Black Marble Earth imagery (NASA
  Earth Observatory / GIBS, not subject to copyright in the United States);
  the full-size pictures are in `myllm-assets-xl/apps/earth/`. At runtime it
  fetches aircraft positions from [adsb.lol](https://adsb.lol) (ODbL 1.0),
  orbital elements from [CelesTrak](https://celestrak.org), earthquakes from
  the USGS and natural events from NASA EONET (U.S. public domain), and
  launches from [The Space Devs](https://thespacedevs.com) Launch Library 2.
  The idea of one globe for the planet's public signals comes from Bilawal
  Sidhu's God's Eye View (MIT); no code, data or assets of that project are
  used, and the app does not use its name, which is a trademark.
- **`sky-tonight`** carries, packed inline, the positions of 632 bright stars
  and the constellation figures from
  [d3-celestial](https://github.com/ofrohn/d3-celestial) (BSD-3-Clause,
  © 2015 Olaf Frohn), and the IGRF-14 geomagnetic field coefficients (IAGA
  Division V-MOD, public). It fetches cloud forecasts from
  [Open-Meteo](https://open-meteo.com) (CC BY 4.0) and the Space Station's
  orbit from wheretheiss.at.

## Adding one

Vendor it with `bundle_libs.py`, add the pinned file to `libs/`, add a row
above, and note the licence in the app's header line if it is not permissive.
An app whose licence would restrict how the Gallery distributes it does not
ship — check before you build on it, not after.
