import { check } from 'k6';
import { HmacSHA256 } from 'k6/crypto';
import http from 'k6/http';

const BASE_URL = __ENV.BASE_URL || 'http://localhost:8000';
const SECRET_KEY = __ENV.APP_SECRET_KEY;

export const options = {
  vus: 10,
  duration: '30s',
};

// Mirrors src/core/api/signing.py: HMAC-SHA256 hexdigest of "{method}|{body}|{timestamp}".
function sign(method, body, timestamp) {
  const hmac = new HmacSHA256(SECRET_KEY);
  hmac.update(`${method}|${body}|${timestamp}`);
  return hmac.hexdigest();
}

function authHeaders(method, body) {
  const timestamp = String(Date.now());
  return {
    'x-signature': sign(method, body, timestamp),
    'x-timestamp': timestamp,
    'Content-Type': 'application/json',
  };
}

export default function () {
  const name = `Hero ${__VU}-${__ITER}`;

  // Birth
  const createBody = JSON.stringify({
    name,
    secret_name: `${name} the Brave`,
    age: 14 + Math.floor(Math.random() * 10),
  });
  const createRes = http.post(`${BASE_URL}/api/heroes/`, createBody, authHeaders('POST', createBody));
  check(createRes, {
    'create: status 201': (r) => r.status === 201,
    'create: returns uuid': (r) => r.json('uuid') !== null,
  });

  const heroId = createRes.json('uuid');
  if (heroId === null) {
    return;
  }

  // Life
  const getRes = http.get(`${BASE_URL}/api/heroes/${heroId}`, null, authHeaders('GET', ''));
  check(getRes, {
    'get: status 200': (r) => r.status === 200,
    'get: same hero': (r) => r.json('uuid') === heroId,
  });

  const updateBody = JSON.stringify({ age: 70 + Math.floor(Math.random() * 51) });
  const updateRes = http.put(
    `${BASE_URL}/api/heroes/${heroId}`,
    updateBody,
    authHeaders('PUT', updateBody)
  );
  check(updateRes, {
    'update: status 200': (r) => r.status === 200,
    'update: same hero': (r) => r.json('uuid') === heroId,
  });

  // Death
  const deleteRes = http.del(`${BASE_URL}/api/heroes/${heroId}`, null, authHeaders('DELETE', ''));
  check(deleteRes, { 'delete: status 204': (r) => r.status === 204 });
}
