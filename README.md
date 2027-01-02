[![Play Dead Reckoning — 31 seconds of World War I and II ship traffic, ONS-5 and the Pacific](media/traffic.gif)](https://dead-reckoning-review-v6.aselton-home.workers.dev/review/#film)

**[▶ Watch with sound · 31 seconds](https://dead-reckoning-review-v6.aselton-home.workers.dev/review/#film)** &nbsp; · &nbsp; **[Explore the live Atlas](https://dead-reckoning-review-v6.aselton-home.workers.dev/)** &nbsp; · &nbsp; [Download HD](https://github.com/jaselton/dead-reckoning-atlas/raw/refs/heads/main/media/ship-traffic.mp4)

# Dead Reckoning Atlas

Follow the Royal Navy across two world wars, watch convoy ONS-5 cross the North Atlantic and trace American ship movements in the Pacific. Fading trails show recent travel. The film skips a gap in 1940 and includes estimated positions.

[Explore ONS-5 weather](https://dead-reckoning-review-v6.aselton-home.workers.dev/#weather) · [Open the Battle of the Philippine Sea](https://dead-reckoning-review-v6.aselton-home.workers.dev/battle/#case0)


<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="launch-still.webp">
  <img src="launch.webp" width="100%" alt="Dead Reckoning Atlas. Compare reported positions.">
</picture>

### Where was Taihō?

![A local plot showing the submarine and carrier reports separated by 15.8 nautical miles](media/comparison.png)

On 19 June 1944, USS *Albacore* reported a firing range of 1,400 yards. Plot the submarine’s reported firing position beside the Japanese carrier’s reported hit position and the two points are **15.8 nautical miles apart**.

| Report | Latitude | Longitude |
|---|---|---|
| [USS Albacore patrol report, PDF page 144](https://wwiisubs.com/download/SS-218_ALBACORE_Part2.pdf#page=144) | 12°22′ N | 137°04′ E |
| [First Mobile Fleet, JACAR C08030710900, image 0100](https://www.jacar.archives.go.jp/das/image/C08030710900) | 12°24′ N | 137°20′ E |

The two reports describe different events. The separation alone cannot establish the torpedo’s path or tell us which fix to trust.

### Try the comparison

Download the repository, extract it and open `index.html` in a browser. Change either reported position to test an alternative reading. Everything runs locally. The plot uses a local plane at mean latitude and the numeric readout uses great-circle distance on a sphere of radius 3,440.065 nautical miles.

Run `node --test` with Node.js 20 or later to check the calculation.

### Scope and contributions

This repository contains the standalone position comparison and film. The live Atlas is open to visitors. Reviewer accounts, submissions and archival downloads remain restricted.

If you have evidence for a correction, open an issue with the archive identifier, page or image, original coordinates, time and time zone as written, and your interpretation. Link to public sources. Keep private material and restricted scans out of issues.

### Film credits

The film animates selected positions with time compression, filtered interpolation and fading trails. Convoy routes draw on [Paul Heersink’s WWII Convoy Atlas](https://ww2sunkenships.ca/2025/09/15/the-world-war-ii-convoy-atlas/), convoy reports and German command diaries via [U-boat Archive](https://www.uboatarchive.net/). Thanks to [oldWeather volunteers](https://oldweather.wordpress.com/results/), [Royal Navy WWII](https://github.com/oldweather/RN-WW2) and [Natural Earth](https://www.naturalearthdata.com/). Contains public sector information licensed under the [Open Government Licence v2.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/2/). U.S. positions adapted from [Teleti and Hawkins, OW WW2, 2023](https://doi.org/10.5281/zenodo.7781108), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

## Optional Library of Congress searches

Use Python 3.9+ to search [loc.gov](https://www.loc.gov/apis/json-and-yaml/) for public terms. Only the command contacts the API. It reads no tree, track, DNA or other project data. Do not enter private names. Run from this repository.

```sh
python3 loc_search.py '"USS Salt Lake City"' --count 5 > ~/loc-leads.json
python3 loc_search.py '"USS Salt Lake City"' --count 5 --offline --html > ~/loc-leads.html
```

Open **Library of Congress** in the local index.html and select the JSON file. The list stays local until you follow an item link. Existing exported pages are unchanged. The printable HTML also works independently. Verify identity, original date, provenance and reuse rights before citing a match.

Use `--collection papers` for Chronicling America, or select `maps`, `manuscripts`, `veterans` or `all`. Optional filters include `--dates 1941-03-01/1941-03-31` and `--page 2`. A date filter may hide later oral histories. Each invocation requests one page, with a maximum of 50 results. Only use an export after the command succeeds.

Local cache at `~/.cache/loc-research/DeadReckoning.db` includes query text. Remove the file to clear it. Use `--refresh` for a new response. A shared timestamp spaces outgoing searches by at least five seconds. A challenge, HTTP error or timeout ends the command without automatic retries. Follow the [Library limits](https://www.loc.gov/apis/json-and-yaml/working-within-limits/). Only if approved for this project, set `DEAD_RECKONING_LOC_USER_AGENT` privately in your environment. Never commit an issued identifier or include it in exports.
