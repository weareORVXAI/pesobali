// PESO site worker: static assets + guestlist API.
// Public:  POST /api/guestlist            (form submissions)
//          POST /api/enquiry              (venue hire enquiries)
// Team:    GET  /api/door/enquiries, POST /api/door/enquiry-status (door key)
// Door:    GET  /api/door/list?night=     (needs X-Door-Key)
//          POST /api/door/checkin         (needs X-Door-Key)
//          GET  /api/door/tally?from=&to= (needs X-Door-Key)
//          GET  /api/door/csv?from=&to=&k=(key in query so the browser can download)
// Everything else is served from ./public.

// The DJs and promoters whose guestlists run every night at PESO (spellings match the Christmas Eve poster).
const PROMOTERS = ["It’s Blvke", "Venuto", "Teasy", "Lukeybagus", "Edger", "Colas", "3IZ", "Fitzperc", "Demian Muller", "Captain Connor", "Brad Watts", "Scotty Cal", "Discrow", "Kaiser Waldon", "Morvae"];
// Older spellings still accepted, and renamed in stored guests the first time the door list is opened.
const RENAMED = {"BLKE": "It’s Blvke", "Brad Watto": "Brad Watts", "Captain Conor": "Captain Connor", "Kaiser": "Kaiser Waldon", "Clay Edger": "Edger"};
let renamedDone = false;
async function renameOld(env) {
  if (renamedDone) return;
  for (const [o, n] of Object.entries(RENAMED)) await env.DB.prepare('UPDATE guests SET promoter=? WHERE promoter=?').bind(n, o).run();
  renamedDone = true;
}
const listFor = () => PROMOTERS;
// Ticketed event nights are sold on Megatix, not through the guestlist.
const TICKETED = ['2026-12-24', '2026-12-31'];
const pick = (night, v) => { const k = Object.keys(RENAMED).find((o) => o.toLowerCase() === String(v || '').toLowerCase()); const want = (k ? RENAMED[k] : String(v || '')).toLowerCase(); return listFor(night).find((p) => p.toLowerCase() === want); };
const HOSTS = ['pesobali.com', 'www.pesobali.com'];

const json = (data, status = 200) =>
  new Response(JSON.stringify(data), {
    status,
    headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' },
  });

function baliToday() {
  return new Date(Date.now() + 8 * 3600e3).toISOString().slice(0, 10);
}
const isDate = (s) => /^\d{4}-\d{2}-\d{2}$/.test(s || '');
const clean = (s, n) => String(s || '').replace(/[\u0000-\u001f]/g, ' ').trim().slice(0, n);

async function sha256(s) {
  const buf = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(s));
  return [...new Uint8Array(buf)].map((b) => b.toString(16).padStart(2, '0')).join('');
}

async function doorOK(request, env, url) {
  const host = url.hostname;
  if (!HOSTS.includes(host) && host !== 'localhost') return false;
  const key = request.headers.get('x-door-key') || url.searchParams.get('k') || '';
  if (key.length < 16) return false;
  const row = await env.DB.prepare("SELECT v FROM config WHERE k='door_key_sha256'").first();
  if (!row) return false;
  const h = await sha256(key);
  // constant-time-ish compare
  let d = h.length ^ row.v.length;
  for (let i = 0; i < Math.min(h.length, row.v.length); i++) d |= h.charCodeAt(i) ^ row.v.charCodeAt(i);
  return d === 0;
}

async function signup(request, env) {
  let b;
  try { b = await request.json(); } catch { return json({ ok: false, error: 'bad_request' }, 400); }
  if (b.company) return json({ ok: true }); // honeypot
  const name = clean(b.name, 80);
  const email = clean(b.email, 120).toLowerCase();
  const phone = clean(b.phone, 30);
  const night = clean(b.night, 10);
  const promoter = pick(night, b.promoter);
  const today = baliToday();
  if (name.length < 2) return json({ ok: false, error: 'name' }, 400);
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) return json({ ok: false, error: 'email' }, 400);
  if (phone.replace(/\D/g, '').length < 8) return json({ ok: false, error: 'phone' }, 400);
  if (!promoter) return json({ ok: false, error: 'promoter' }, 400);
  if (!isDate(night) || night < today || night > new Date(Date.now() + 8 * 3600e3 + 60 * 864e5).toISOString().slice(0, 10))
    return json({ ok: false, error: 'night' }, 400);
  if (!b.over18) return json({ ok: false, error: 'age' }, 400);
  if (TICKETED.includes(night)) return json({ ok: false, error: 'ticketed' }, 400);
  const ip = request.headers.get('cf-connecting-ip') || '';
  // light abuse limit: 20 sign-ups per IP per hour
  const recent = await env.DB.prepare(
    "SELECT COUNT(*) AS n FROM guests WHERE ip=? AND created_at > datetime('now','-1 hour')"
  ).bind(ip).first();
  if (recent && recent.n >= 20) return json({ ok: false, error: 'rate' }, 429);
  // First promoter to add a guest for a night keeps them (fair for payment).
  const existing = await env.DB.prepare('SELECT promoter FROM guests WHERE email=? AND night=?').bind(email, night).first();
  if (existing) return json({ ok: true, duplicate: true, promoter: existing.promoter });
  await env.DB.prepare(
    "INSERT INTO guests (created_at, night, name, email, phone, promoter, source, news, ip) VALUES (datetime('now'), ?, ?, ?, ?, ?, 'form', ?, ?)"
  ).bind(night, name, email, phone, promoter, b.news ? 1 : 0, ip).run();
  return json({ ok: true, promoter });
}

async function list(env, url) {
  const night = isDate(url.searchParams.get('night')) ? url.searchParams.get('night') : baliToday();
  await renameOld(env);
  const { results } = await env.DB.prepare(
    'SELECT id, name, email, phone, promoter, source, arrived, arrived_at, created_at FROM guests WHERE night=? ORDER BY promoter COLLATE NOCASE, name COLLATE NOCASE'
  ).bind(night).all();
  return json({ ok: true, night, promoters: listFor(night), guests: results });
}

async function doorAdd(request, env) {
  const b = await request.json().catch(() => ({}));
  const name = clean(b.name, 80);
  const phone = clean(b.phone, 30) || null;
  const email = clean(b.email, 120).toLowerCase() || null;
  const night = isDate(b.night) ? b.night : baliToday();
  const promoter = b.promoter === 'Door' ? 'Door' : pick(night, b.promoter);
  if (name.length < 2) return json({ ok: false, error: 'name' }, 400);
  if (!promoter) return json({ ok: false, error: 'promoter' }, 400);
  if (email) {
    const ex = await env.DB.prepare('SELECT id, promoter FROM guests WHERE email=? AND night=?').bind(email, night).first();
    if (ex) return json({ ok: true, duplicate: true, id: ex.id, promoter: ex.promoter });
  }
  const arrived = b.arrived ? 1 : 0;
  const r = await env.DB.prepare(
    "INSERT INTO guests (created_at, night, name, email, phone, promoter, source, arrived, arrived_at) VALUES (datetime('now'), ?, ?, ?, ?, ?, 'door', ?, CASE WHEN ?=1 THEN datetime('now') ELSE NULL END)"
  ).bind(night, name, email, phone, promoter, arrived, arrived).run();
  return json({ ok: true, id: r.meta.last_row_id });
}

async function doorRemove(request, env) {
  const b = await request.json().catch(() => ({}));
  const id = Number(b.id);
  if (!Number.isInteger(id)) return json({ ok: false }, 400);
  await env.DB.prepare("DELETE FROM guests WHERE id=? AND source='door'").bind(id).run();
  return json({ ok: true });
}

async function checkin(request, env) {
  const b = await request.json().catch(() => ({}));
  const id = Number(b.id);
  if (!Number.isInteger(id)) return json({ ok: false }, 400);
  const arrived = b.arrived ? 1 : 0;
  await env.DB.prepare(
    "UPDATE guests SET arrived=?, arrived_at=CASE WHEN ?=1 THEN datetime('now') ELSE NULL END WHERE id=?"
  ).bind(arrived, arrived, id).run();
  return json({ ok: true, id, arrived });
}

function range(url) {
  const t = baliToday();
  const from = isDate(url.searchParams.get('from')) ? url.searchParams.get('from') : t.slice(0, 8) + '01';
  const to = isDate(url.searchParams.get('to')) ? url.searchParams.get('to') : t;
  return [from, to];
}

async function tally(env, url) {
  const [from, to] = range(url);
  await renameOld(env);
  const { results } = await env.DB.prepare(
    'SELECT promoter, COUNT(*) AS signed_up, SUM(arrived) AS arrived FROM guests WHERE night BETWEEN ? AND ? GROUP BY promoter ORDER BY arrived DESC, signed_up DESC'
  ).bind(from, to).all();
  const byNight = await env.DB.prepare(
    'SELECT night, promoter, COUNT(*) AS signed_up, SUM(arrived) AS arrived FROM guests WHERE night BETWEEN ? AND ? GROUP BY night, promoter ORDER BY night DESC, promoter'
  ).bind(from, to).all();
  return json({ ok: true, from, to, promoters: PROMOTERS, totals: results, nights: byNight.results });
}

async function csv(env, url) {
  const [from, to] = range(url);
  await renameOld(env);
  const { results } = await env.DB.prepare(
    'SELECT night, promoter, name, phone, email, source, arrived, arrived_at, created_at, news FROM guests WHERE night BETWEEN ? AND ? ORDER BY night, promoter, name'
  ).bind(from, to).all();
  const esc = (v) => {
    let s = v == null ? '' : String(v);
    if (/^[=+\-@]/.test(s)) s = "'" + s; // stop spreadsheet formula injection
    return /[",\n]/.test(s) ? '"' + s.replace(/"/g, '""') + '"' : s;
  };
  const head = ['Night', 'Promoter', 'Name', 'Mobile', 'Email', 'Added by', 'Arrived', 'Arrived at (UTC)', 'Signed up (UTC)', 'News opt-in'];
  const lines = [head.join(',')].concat(
    results.map((r) => [r.night, r.promoter, r.name, r.phone, r.email, r.source === 'door' ? 'Door' : 'Form', r.arrived ? 'Yes' : 'No', r.arrived_at, r.created_at, r.news ? 'Yes' : 'No'].map(esc).join(','))
  );
  return new Response(lines.join('\n'), {
    headers: {
      'content-type': 'text/csv; charset=utf-8',
      'content-disposition': `attachment; filename="peso-guestlist-${from}-to-${to}.csv"`,
      'cache-control': 'no-store',
    },
  });
}

// Video files: static assets don't answer byte-range requests, and iPhone Safari won't play a video without them.
async function video(request, env) {
  const plain = new Request(new URL(request.url).toString(), { method: 'GET' });
  const res = await env.ASSETS.fetch(plain);
  if (!res.ok) return res;
  const buf = await res.arrayBuffer();
  const size = buf.byteLength;
  const h = new Headers();
  h.set('Content-Type', res.headers.get('Content-Type') || 'video/mp4');
  h.set('Accept-Ranges', 'bytes');
  h.set('Cache-Control', 'public, max-age=604800');
  const m = /^bytes=(\d*)-(\d*)$/.exec(request.headers.get('Range') || '');
  if (!m || (m[1] === '' && m[2] === '')) {
    h.set('Content-Length', String(size));
    return new Response(request.method === 'HEAD' ? null : buf, { status: 200, headers: h });
  }
  let start, end;
  if (m[1] === '') { start = Math.max(0, size - Number(m[2])); end = size - 1; }
  else { start = Number(m[1]); end = m[2] === '' ? size - 1 : Math.min(Number(m[2]), size - 1); }
  if (start > end || start >= size) { h.set('Content-Range', 'bytes */' + size); return new Response(null, { status: 416, headers: h }); }
  h.set('Content-Range', 'bytes ' + start + '-' + end + '/' + size);
  h.set('Content-Length', String(end - start + 1));
  return new Response(request.method === 'HEAD' ? null : buf.slice(start, end + 1), { status: 206, headers: h });
}

// Venue hire enquiries (public form on /venue-hire), read back on /enquiries with the door key.
const SPACES = ['The whole venue', 'The Courtyard', 'PESO Rooftop', 'The Cocktail Lounge', 'The Kitchen', 'Bespoke'];
async function enquiry(request, env) {
  let b;
  try { b = await request.json(); } catch { return json({ ok: false, error: 'bad_request' }, 400); }
  if (b.website) return json({ ok: true }); // honeypot
  const space = SPACES.find((x) => x === b.space);
  const name = clean(b.name, 80);
  const email = clean(b.email, 120).toLowerCase();
  const phone = clean(b.phone, 30);
  const date = clean(b.date, 10);
  const guests = Math.max(0, Math.min(2000, parseInt(b.guests, 10) || 0));
  if (!space) return json({ ok: false, error: 'space' }, 400);
  if (name.length < 2) return json({ ok: false, error: 'name' }, 400);
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) return json({ ok: false, error: 'email' }, 400);
  if (phone.replace(/\D/g, '').length < 8) return json({ ok: false, error: 'phone' }, 400);
  if (date && (!isDate(date) || date < baliToday())) return json({ ok: false, error: 'date' }, 400);
  if (!guests) return json({ ok: false, error: 'guests' }, 400);
  const ip = request.headers.get('cf-connecting-ip') || '';
  const recent = await env.DB.prepare("SELECT COUNT(*) AS n FROM enquiries WHERE ip=? AND created_at > datetime('now','-1 hour')").bind(ip).first();
  if (recent && recent.n >= 10) return json({ ok: false, error: 'rate' }, 429);
  const r = await env.DB.prepare('INSERT INTO enquiries (space, event_type, event_date, guests, format, budget, name, email, phone, company, notes, ip) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)')
    .bind(space, clean(b.event_type, 60), date, guests, clean(b.format, 30), clean(b.budget, 60), name, email, phone, clean(b.company, 100), clean(b.notes, 1500), ip).run();
  return json({ ok: true, id: r.meta && r.meta.last_row_id });
}
async function enquiryList(env) {
  const r = await env.DB.prepare('SELECT id, created_at, space, event_type, event_date, guests, format, budget, name, email, phone, company, notes, status FROM enquiries ORDER BY id DESC LIMIT 500').all();
  return json({ ok: true, enquiries: r.results || [] });
}
async function enquiryStatus(request, env) {
  let b; try { b = await request.json(); } catch { return json({ ok: false }, 400); }
  const st = ['new', 'replied', 'quoted', 'booked', 'lost'].find((x) => x === b.status);
  if (!st || !b.id) return json({ ok: false }, 400);
  await env.DB.prepare('UPDATE enquiries SET status=? WHERE id=?').bind(st, parseInt(b.id, 10)).run();
  return json({ ok: true });
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const p = url.pathname;
    if (p === '/breakfast' || p === '/breakfast/' || p === '/breakfast.html') return Response.redirect(url.origin + '/menu', 301);
    if (p.startsWith('/v/') && p.endsWith('.mp4') && (request.method === 'GET' || request.method === 'HEAD')) return video(request, env);
    if (p === '/api/guestlist' && request.method === 'POST') return signup(request, env);
    if (p === '/api/enquiry' && request.method === 'POST') return enquiry(request, env);
    if (p.startsWith('/api/door/')) {
      if (!(await doorOK(request, env, url))) return json({ ok: false, error: 'unauthorised' }, 401);
      if (p === '/api/door/list' && request.method === 'GET') return list(env, url);
      if (p === '/api/door/checkin' && request.method === 'POST') return checkin(request, env);
      if (p === '/api/door/add' && request.method === 'POST') return doorAdd(request, env);
      if (p === '/api/door/remove' && request.method === 'POST') return doorRemove(request, env);
      if (p === '/api/door/tally' && request.method === 'GET') return tally(env, url);
      if (p === '/api/door/csv' && request.method === 'GET') return csv(env, url);
      if (p === '/api/door/enquiries' && request.method === 'GET') return enquiryList(env);
      if (p === '/api/door/enquiry-status' && request.method === 'POST') return enquiryStatus(request, env);
      return json({ ok: false }, 404);
    }
    if (p.startsWith('/api/')) return json({ ok: false }, 404);
    return env.ASSETS.fetch(request);
  },
};
