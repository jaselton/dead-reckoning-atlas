# Dead Reckoning Atlas

An interactive study of ship movements during the First and Second World Wars. The project asks what we can reconstruct from naval records and where the evidence runs out.

### Where was Taihō?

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

This first release contains the position comparison. The full animated atlas, archival material and review system remain in private testing.

If you have evidence for a correction, open an issue with the archive identifier, page or image, original coordinates, time and time zone as written, and your interpretation. Link to public sources. Keep private material and restricted scans out of issues.
