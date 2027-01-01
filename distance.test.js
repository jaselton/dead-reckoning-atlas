const test = require('node:test');
const assert = require('node:assert/strict');
const distance = require('./distance.js');

test('Philippine Sea reports', () => {
  assert.equal(distance(12 + 22/60, 137 + 4/60, 12.4, 137 + 20/60).toFixed(1), '15.8');
});
test('coincident points', () => assert.equal(distance(2, 3, 2, 3), 0));
test('short path across date line', () => {
  assert.equal(Math.round(distance(0, 179, 0, -179)), 120);
});
test('invalid readings', () => {
  for (const x of [91, NaN, Infinity, null]) assert.throws(() => distance(x, 0, 0, 0));
  assert.throws(() => distance(0, -181, 0, 0));
});
test('the source file picker is outside the four coordinate inputs', () => {
  const page = require('node:fs').readFileSync(require('node:path').join(__dirname, 'index.html'), 'utf8');
  const form = page.match(/<form>([\s\S]*?)<\/form>/)[1];
  assert.equal((form.match(/<input type="number"/g) || []).length, 4);
  assert.match(page, /querySelectorAll\('form input\[type=number\]'\)/);
});
