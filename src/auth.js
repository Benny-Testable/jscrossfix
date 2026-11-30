'use strict';

function authorize(actor, action) {
  if (!actor || typeof actor.role !== 'string') {
    return { allowed: false, reason: 'unknown-actor' };
  }
  if (actor.role === 'viewer' && action === 'write') {
    return { allowed: false, reason: 'viewer-cannot-write' };
  }
  if (action === 'delete' && actor.role !== 'admin') {
    return { allowed: false, reason: 'only-admin-can-delete' };
  }
  return { allowed: true, reason: 'ok' };
}

module.exports = { authorize };
