'use strict';

function distanceNM(lat1, lon1, lat2, lon2) {
  for (const [lat, lon] of [[lat1, lon1], [lat2, lon2]]) {
    if (!Number.isFinite(lat) || !Number.isFinite(lon) ||
        Math.abs(lat) > 90 || Math.abs(lon) > 180) {
      throw new RangeError('Check latitude and longitude bounds.');
    }
  }
  const rad = Math.PI / 180;
  const a = Math.sin((lat2 - lat1) * rad / 2) ** 2 +
    Math.cos(lat1 * rad) * Math.cos(lat2 * rad) *
    Math.sin((lon2 - lon1) * rad / 2) ** 2;
  return 2 * 3440.065 * Math.asin(Math.sqrt(Math.min(1, a)));
}

if (typeof module !== 'undefined') module.exports = distanceNM;
