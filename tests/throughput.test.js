'use strict';

const assert = require('node:assert/strict');
const { requestsPerSecond, waitBeforeNext } = require('../src/perf/throughput');

describe('performance: throughput window', () => {
  it('returns 0 requests per second for no requests', () => {
    assert.equal(requestsPerSecond([], 1000), 0);
    assert.equal(requestsPerSecond(null, 1000), 0);
  });

  it('counts only the requests inside the window', () => {
    assert.equal(requestsPerSecond([0, 100, 900, 1500, 1900], 1000), 2);
  });

  it('rejects a window that is not positive', () => {
    assert.throws(() => requestsPerSecond([1], 0), RangeError);
    assert.throws(() => requestsPerSecond([1], Number.NaN), RangeError);
  });

  it('lets the next request through while under the limit', () => {
    assert.equal(waitBeforeNext([100, 200], 3, 1000, 500), 0);
  });

  it('waits until the oldest request in the limit leaves the window', () => {
    assert.equal(waitBeforeNext([100, 200, 300], 3, 1000, 500), 600);
  });

  it('ignores requests that already left the window', () => {
    assert.equal(waitBeforeNext([0, 50, 900, 950], 2, 1000, 1200), 700);
  });

  it('rejects a limit that is not a positive integer', () => {
    assert.throws(() => waitBeforeNext([], 0, 1000, 0), RangeError);
    assert.throws(() => waitBeforeNext([], 1.5, 1000, 0), RangeError);
  });
});
