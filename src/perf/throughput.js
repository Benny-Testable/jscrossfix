'use strict';

/**
 * Throughput window for the plot-booking API: how many requests fit in a sliding
 * window, and whether the next one has to wait. Lives under src/perf/ so the
 * performance test coverage row has a performance path to measure.
 */

function requestsPerSecond(timestamps, windowMs) {
  if (!Array.isArray(timestamps) || timestamps.length === 0) {
    return 0;
  }
  if (!Number.isFinite(windowMs) || windowMs <= 0) {
    throw new RangeError('windowMs must be a positive number');
  }
  const newest = Math.max(...timestamps);
  const inWindow = timestamps.filter((t) => newest - t < windowMs).length;
  return (inWindow * 1000) / windowMs;
}

function waitBeforeNext(timestamps, limit, windowMs, now) {
  if (!Number.isInteger(limit) || limit <= 0) {
    throw new RangeError('limit must be a positive integer');
  }
  const recent = timestamps.filter((t) => now - t < windowMs).sort((a, b) => a - b);
  if (recent.length < limit) {
    return 0;
  }
  const oldest = recent[recent.length - limit];
  return Math.max(0, oldest + windowMs - now);
}

module.exports = { requestsPerSecond, waitBeforeNext };
