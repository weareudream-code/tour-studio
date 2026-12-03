"""Walk page: a guided "Start tour" (glides room to room along the NAV paths, with a caption per stop)
and a floor-plan minimap with a "you are here" dot (tap a room on it to go there).
usage: python3 tour_patch.py <walk page.html> ...
Idempotent: a page that already has the tour is left alone. Edit the TOUR list per house."""
import sys, re

MARK = '/* tour_patch */'

CSS = MARK + r'''
.top{position:relative}
.side{display:flex;flex-direction:column;align-items:flex-end}
.tourb,.mapb{pointer-events:auto;appearance:none;cursor:pointer;display:inline-flex;align-items:center;gap:8px;flex:0 0 auto;font:600 13px/1 var(--body);padding:10px 13px;border-radius:11px}
.tourb{margin-left:auto}.tourb + .keys{margin-left:0}
.tourb .ti{width:0;height:0;border-left:8px solid var(--accent);border-top:5px solid transparent;border-bottom:5px solid transparent}
.tourb.on .ti{width:9px;height:9px;border:0;border-radius:2px;background:var(--accent)}
.tourb:disabled{opacity:.45;cursor:default}
.tourb:focus-visible,.mapb:focus-visible,.mm canvas:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.tcap{pointer-events:none;align-self:center;max-width:min(36rem,100%);margin-bottom:12px;border-radius:12px;padding:9px 14px;font-size:13.5px;line-height:1.35;display:flex;gap:10px;align-items:baseline}
.tcap .tp{font:500 11px/1 var(--mono);color:var(--accent);flex:0 0 auto;font-variant-numeric:tabular-nums}
.tcap .tn{font-weight:600}
.mapb{display:none;padding:8px 11px;font-size:12px}
.mapb[aria-expanded=true]{background:var(--fg);color:#1b1d1f;border-color:var(--fg)}
.mm{pointer-events:auto;margin-top:8px;border-radius:12px;padding:6px;line-height:0}
.mm canvas{display:block;width:200px;height:auto;touch-action:manipulation;border-radius:7px}
@media (max-height:520px){.mm canvas{width:140px}}
@media (max-width:560px){
  .mapb{display:inline-flex}
  .mm{position:absolute;right:0;top:calc(100% + 8px);margin:0}
  .mm:not(.open){display:none}
  .mm canvas{width:168px}
  .tcap{font-size:13px;padding:8px 12px}
}
'''

TOUR_BTN = '<button class="tourb glass" id="tourBtn" type="button" disabled aria-pressed="false"><span class="ti" aria-hidden="true"></span><span class="tl">Start tour</span></button>\n        '
CAPTION = '\n      <div class="tcap glass" id="tourCap" aria-live="polite" hidden><span class="tp"></span><span><span class="tn"></span> &middot; <span class="tc"></span></span></div>'
MAP_HTML = '<button class="mapb glass" id="mapBtn" type="button" aria-expanded="false" aria-controls="mm">Map</button><div class="mm glass" id="mm"><canvas id="mmc" role="img" aria-label="Floor plan with your position. Tap a room to go there."></canvas></div>'

JS = r'''// ===== guided tour and floor-plan map (tour_patch.py) =====
// HOUSE CONFIG: tour stops in the order a buyer walks the home. room = a ROOMS name (stops naming a room this page
// doesn't have are skipped), hold = seconds to stop and look around, yaw = where to face (default: the room's own).
const TOUR = [
  { room: 'Front of the house', hold: 6, cap: 'A 1954 board-and-batten front, up the steps through the ivy and bougainvillea.' },
  { room: 'Living room',        hold: 6, cap: 'Straight in from the porch: the room for slow mornings and movie nights.' },
  { room: 'Kitchen & dining',   hold: 6, cap: 'Cook, eat and catch up together, all in one room.' },
  { room: 'Hallway',            hold: 4, cap: 'The hall keeps the bedrooms tucked away from the living space.' },
  { room: 'Bedroom three',      hold: 5, cap: 'Ready to be a nursery, a guest room or a home office.' },
  { room: 'Bedroom two',        hold: 5, cap: 'Room for a growing kid, visiting family or a creative studio.' },
  { room: 'Primary bedroom',    hold: 6, cap: 'The primary suite, with its own bath: a calm place to end the day.' },
  { room: 'Kitchen & dining',   hold: 4, yaw: 0.55, cap: 'Back through the kitchen and out the back door to the yard.' },
  { room: 'Backyard',           hold: 6, cap: 'Concrete yard for a grill and a table, with the oak-covered hill behind.' },
  { room: 'Garage',             hold: 6, cap: 'Cream stucco garage for parking, storage or a weekend workshop.' },
];
const RM = matchMedia('(prefers-reduced-motion: reduce)');
const tourBtn = document.getElementById('tourBtn'), tourCap = document.getElementById('tourCap');
let tour = null, capTimer = 0; window.__tour = () => tour;
function tourShow(n, name, text) {
  clearTimeout(capTimer);
  tourCap.querySelector('.tp').textContent = n; tourCap.querySelector('.tn').textContent = name; tourCap.querySelector('.tc').textContent = text;
  tourCap.hidden = false;
  if (!RM.matches && tourCap.animate) tourCap.animate([{ opacity: 0, transform: 'translateY(4px)' }, { opacity: 1, transform: 'none' }], { duration: 260, easing: 'ease-out' });
}
function tourButton(on) { tourBtn.classList.toggle('on', on); tourBtn.setAttribute('aria-pressed', String(on)); tourBtn.querySelector('.tl').textContent = on ? 'Stop tour' : 'Start tour'; }
// glide to stop i along the NAV paths; a stop with no path through the doorways is skipped (never a straight line through a wall)
function tourGo(i) {
  for (; i < tour.stops.length; i++) {
    const s = tour.stops[i], r = s.yaw == null ? s.r : { ...s.r, yaw: s.yaw };
    const end = { x: bx(r.at[0]), y: by(r.at[1]) }, a = nearestSpot(P.x, P.y), b = nearestSpot(end.x, end.y);
    if (a !== b && !(NAV && NAV[a][b])) continue;
    tour.i = i; tour.phase = 'go'; goTo(r);
    tourShow(`${i + 1} / ${tour.stops.length}`, s.room, s.cap); return;
  }
  endTour(true);
}
function startTour() {
  if (!NAV) return;
  const stops = TOUR.map(s => ({ ...s, hold: s.hold || 5, r: ROOMS.find(r => r.name === s.room) })).filter(s => s.r);
  if (!stops.length) return;
  tour = { stops, i: 0, phase: 'go', t: 0, base: 0 }; tourButton(true); tourGo(0);
}
// end the tour where the viewer is: no glide or tween left running, so walking takes over at once
function endTour(done) {
  if (!tour) return;
  tour = null; glide = null; tween = null; push = 0; anchor = nearestSpot(P.x, P.y); tourButton(false);
  if (done) { tourShow('Done', 'That\u2019s the tour', 'walk around, or pick a room below.'); capTimer = setTimeout(() => { tourCap.hidden = true; }, 5000); }
  else { clearTimeout(capTimer); tourCap.hidden = true; }
}
function tourTick(dt) {
  if (!tour) return;
  P.pitch += (-0.05 - P.pitch) * Math.min(1, dt * 2);   // level the view
  if (tour.phase === 'go') { if (glide || tween) return; tour.phase = 'look'; tour.t = 0; tour.base = P.yaw; return; }
  const s = tour.stops[tour.i]; tour.t += dt; const u = Math.min(1, tour.t / s.hold);
  if (!RM.matches) P.yaw = tour.base + 0.65 * Math.sin(2 * Math.PI * u) * Math.sin(Math.PI * u);   // a slow look left and right, still at both ends
  if (u >= 1) tourGo(tour.i + 1);
}
tourBtn.addEventListener('click', () => (tour ? endTour(false) : startTour()));
const tourInput = () => { if (tour) endTour(false); };
stage.addEventListener('pointerdown', tourInput); joy.addEventListener('pointerdown', tourInput);
dock.addEventListener('click', tourInput, true);   // capture: ends the tour before the room button starts its own glide
addEventListener('keydown', e => { if (!['Tab', 'Enter', ' ', 'Shift', 'Control', 'Alt', 'Meta'].includes(e.key)) tourInput(); });
colReady.then(() => { tourBtn.disabled = !NAV; });

// floor-plan map, plan-up (street at the bottom): the plan is drawn once to an offscreen canvas, each frame adds the dot
const mm = document.getElementById('mm'), mmc = document.getElementById('mmc'), mapBtn = document.getElementById('mapBtn');
const PHONE = matchMedia('(max-width:560px)');
let mmBase = null, mmKey = '', mmOpen = false, mmK = 1, mmDpr = 1;
const MB = (() => {
  const pts = [];
  EXT.house.forEach(r => pts.push([r[0], r[1]], [r[2], r[3]]));
  if (EXT.garage) EXT.garage.poly.forEach(p => pts.push(p));
  const hx0 = Math.min(...pts.map(p => p[0])), hx1 = Math.max(...pts.map(p => p[0])), hy0 = Math.min(...pts.map(p => p[1])), hy1 = Math.max(...pts.map(p => p[1]));
  // outdoor spots stretch the map at most 3 m past the buildings, so the house stays big; further out the dot waits at the edge
  (EXT.spots || []).forEach(s => pts.push([Math.max(hx0 - 3, Math.min(hx1 + 3, bx(s.at[0]))), Math.max(hy0 - 3, Math.min(hy1 + 3, by(s.at[1])))]));
  let x0 = Math.min(...pts.map(p => p[0])) - 0.9, x1 = Math.max(...pts.map(p => p[0])) + 0.9;
  let y0 = Math.min(...pts.map(p => p[1])) - 0.9, y1 = Math.max(...pts.map(p => p[1])) + 0.9;
  const w = x1 - x0, h = y1 - y0;   // keep the map between 4:5 and 8:5, widening the short side
  if (w / h < 0.8) { const d = (0.8 * h - w) / 2; x0 -= d; x1 += d; } else if (w / h > 1.6) { const d = (w / 1.6 - h) / 2; y0 -= d; y1 += d; }
  return { x0, y0, x1, y1 };
})();
mmc.style.aspectRatio = `${(MB.x1 - MB.x0).toFixed(3)} / ${(MB.y1 - MB.y0).toFixed(3)}`;
const mmX = x => (x - MB.x0) * mmK, mmY = y => (MB.y1 - y) * mmK;
const rgba = (hex, a) => { const m = /^#?([0-9a-f]{6})$/i.exec(hex.trim()); const n = m ? parseInt(m[1], 16) : 0xf0b48a; return `rgba(${n >> 16},${(n >> 8) & 255},${n & 255},${a})`; };
const ACC = getComputedStyle(document.documentElement).getPropertyValue('--accent').trim() || '#f0b48a';
function mmBuild() {
  const w = mmc.clientWidth, h = mmc.clientHeight; if (!w || !h) return;
  mmDpr = Math.min(devicePixelRatio || 1, 2); mmc.width = Math.round(w * mmDpr); mmc.height = Math.round(h * mmDpr);
  mmK = mmc.width / (MB.x1 - MB.x0);
  const off = document.createElement('canvas'); off.width = mmc.width; off.height = mmc.height;
  const g = off.getContext('2d'), k = mmK, px = Math.max(1, 1.2 * mmDpr);
  const box = (r, c) => { g.fillStyle = c; g.fillRect(mmX(r[0]), mmY(r[3]), (r[2] - r[0]) * k, (r[3] - r[1]) * k); };
  const poly = (pp, c) => { g.beginPath(); pp.forEach(([x, y], i) => (i ? g.lineTo(mmX(x), mmY(y)) : g.moveTo(mmX(x), mmY(y)))); g.closePath(); g.fillStyle = c; g.fill(); };
  const ST = EXT.street;
  if (ST && mmY(ST.curb) < off.height) {   // the street below the curb
    g.fillStyle = 'rgba(0,0,0,.3)'; g.fillRect(0, mmY(ST.curb), off.width, off.height);
    g.fillStyle = 'rgba(255,255,255,.35)'; g.fillRect(0, mmY(ST.curb), off.width, px);
    g.font = `500 ${8 * mmDpr}px ${getComputedStyle(document.body).getPropertyValue('--mono') || 'monospace'}`; g.textBaseline = 'top';
    if (off.height - mmY(ST.curb) > 11 * mmDpr) g.fillText('STREET', 5 * mmDpr, mmY(ST.curb) + 3 * mmDpr);
  }
  const pave = 'rgba(255,255,255,.05)';
  if (EXT.drive && EXT.garage && ST) box([EXT.drive.x0, ST.curb, EXT.drive.x1, EXT.garage.poly[0][1]], pave);
  if (EXT.steps) box([EXT.steps.x0, EXT.steps.y0, EXT.steps.x1, EXT.steps.y1], pave);
  [EXT.porch, EXT.landing, ...(EXT.paved || [])].forEach(r => r && box(r, pave));
  if (EXT.yard && EXT.lot) {   // retaining wall where the yard meets the hill
    g.strokeStyle = 'rgba(255,255,255,.28)'; g.lineWidth = px; g.setLineDash([3 * mmDpr, 3 * mmDpr]);
    g.beginPath(); g.moveTo(mmX(EXT.lot.x0), mmY(EXT.yard)); g.lineTo(mmX(EXT.lot.x1), mmY(EXT.yard)); g.stroke(); g.setLineDash([]);
  }
  EXT.house.forEach(r => box(r, 'rgba(255,255,255,.11)'));
  if (EXT.garage) poly(EXT.garage.poly, 'rgba(255,255,255,.08)');
  // walls: the thin collider boxes (doorways are the gaps), the closed door slabs left out
  const WALL = 'rgba(246,243,238,.9)', isDoor = c => (EXT.doors || []).some(d => d.box.every((v, i) => Math.abs(v - c[i]) < 0.01));
  g.fillStyle = WALL;
  COL0.filter(c => Math.min(c[2] - c[0], c[3] - c[1]) < 0.3 && !isDoor(c)).forEach(c => {
    let x = mmX(c[0]), y = mmY(c[3]), w = (c[2] - c[0]) * k, h = (c[3] - c[1]) * k;
    if (w < px) { x -= (px - w) / 2; w = px; } if (h < px) { y -= (px - h) / 2; h = px; }
    g.fillRect(x, y, w, h);
  });
  if (EXT.garage) {   // garage walls, with gaps for its open doors
    const G = EXT.garage.poly, gaps = [];
    if (EXT.garage.open && EXT.garage.door) gaps.push([G[0][1], ...EXT.garage.door]);
    if (EXT.garage.open && EXT.garage.back) gaps.push([G[3][1], ...EXT.garage.back]);
    g.strokeStyle = WALL; g.lineWidth = Math.max(px, (EXT.garage.wall || 0.12) * k); g.lineCap = 'butt'; g.beginPath();
    G.forEach((p, i) => {
      if (i === EXT.garage.shared) return;
      const q = G[(i + 1) % G.length], gap = Math.abs(p[1] - q[1]) < 0.01 && gaps.find(d => Math.abs(d[0] - p[1]) < 0.01);
      if (!gap) { g.moveTo(mmX(p[0]), mmY(p[1])); g.lineTo(mmX(q[0]), mmY(q[1])); return; }
      const xa = Math.min(p[0], q[0]), xb = Math.max(p[0], q[0]), ga = Math.min(gap[1], gap[2]), gb = Math.max(gap[1], gap[2]);
      if (ga > xa) { g.moveTo(mmX(xa), mmY(p[1])); g.lineTo(mmX(ga), mmY(p[1])); }
      if (gb < xb) { g.moveTo(mmX(gb), mmY(p[1])); g.lineTo(mmX(xb), mmY(p[1])); }
    });
    g.stroke();
  }
  (EXT.doors || []).forEach(d => box(d.panel, 'rgba(246,243,238,.5)'));   // the open door leaves
  if (EXT.porch && EXT.gate) {   // porch railing
    const p = EXT.porch; g.strokeStyle = 'rgba(246,243,238,.45)'; g.lineWidth = px; g.beginPath();
    g.moveTo(mmX(p[0]), mmY(p[1])); g.lineTo(mmX(EXT.gate[0]), mmY(p[1])); g.moveTo(mmX(EXT.gate[1]), mmY(p[1])); g.lineTo(mmX(p[2]), mmY(p[1])); g.lineTo(mmX(p[2]), mmY(p[3])); g.stroke();
  }
  mmBase = off; mmKey = '';
}
const mmCtx = mmc.getContext('2d');
function mmTick() {
  if (!mmBase || (PHONE.matches && !mmOpen)) return;
  const key = `${P.x.toFixed(3)},${P.y.toFixed(3)},${P.yaw.toFixed(3)},${curRoom && curRoom.name}`;
  if (key === mmKey) return; mmKey = key;
  const g = mmCtx, W = mmc.width, H = mmc.height, d = mmDpr;
  g.clearRect(0, 0, W, H); g.drawImage(mmBase, 0, 0);
  if (curRoom && curRoom.rect) { const r = curRoom.rect; g.fillStyle = rgba(ACC, 0.2); g.fillRect(mmX(bx(r[0])), mmY(by(r[2])), (bx(r[1]) - bx(r[0])) * mmK, (by(r[2]) - by(r[3])) * mmK); }
  else if (curRoom && curRoom.out === 'garage' && EXT.garage) { g.beginPath(); EXT.garage.poly.forEach(([x, y], i) => (i ? g.lineTo(mmX(x), mmY(y)) : g.moveTo(mmX(x), mmY(y)))); g.closePath(); g.fillStyle = rgba(ACC, 0.16); g.fill(); }
  const m = 6 * d, x = Math.max(m, Math.min(W - m, mmX(P.x))), y = Math.max(m, Math.min(H - m, mmY(P.y)));   // off the map: held at its edge
  const a = Math.atan2(-Math.cos(P.yaw), -Math.sin(P.yaw)), R = 26 * d;   // forward is (-sin yaw, cos yaw); plan y points up
  const gr = g.createRadialGradient(x, y, 0, x, y, R); gr.addColorStop(0, rgba(ACC, 0.55)); gr.addColorStop(1, rgba(ACC, 0));
  g.beginPath(); g.moveTo(x, y); g.arc(x, y, R, a - 0.55, a + 0.55); g.closePath(); g.fillStyle = gr; g.fill();
  g.beginPath(); g.arc(x, y, 4.5 * d, 0, Math.PI * 2); g.fillStyle = ACC; g.fill(); g.lineWidth = 1.6 * d; g.strokeStyle = '#14161a'; g.stroke();
}
// tap the map: a room's dock entry, the garage, or the nearest outdoor spot
function mmTarget(e) {
  const b = mmc.getBoundingClientRect(); if (!b.width) return null;
  const x = MB.x0 + (e.clientX - b.left) / b.width * (MB.x1 - MB.x0), y = MB.y1 - (e.clientY - b.top) / b.height * (MB.y1 - MB.y0);
  if (inHouse(x, y)) { const [qx, qy] = toPx(x, y), r = ROOMS.find(r => r.rect && qx >= r.rect[0] && qx <= r.rect[1] && qy >= r.rect[2] && qy <= r.rect[3]); return r && !r.hide ? r : null; }
  const sp = (EXT.spots || []).filter(s => !s.hide);
  if (EXT.garage && inGarage(x, y)) return sp.find(s => s.out === 'garage') || null;
  let best = null, bd = Infinity;
  sp.filter(s => s.out !== 'garage').forEach(s => { const dd = Math.hypot(bx(s.at[0]) - x, by(s.at[1]) - y); if (dd < bd) { bd = dd; best = s; } });
  return best;
}
mmc.addEventListener('click', e => { const t = mmTarget(e); if (!t) return; tourInput(); goTo(t); });
mmc.addEventListener('pointermove', e => { const t = mmTarget(e); mmc.style.cursor = t ? 'pointer' : 'default'; mmc.title = t ? `Go to: ${t.name}` : ''; });
mapBtn.addEventListener('click', () => { mmOpen = !mmOpen; mm.classList.toggle('open', mmOpen); mapBtn.setAttribute('aria-expanded', String(mmOpen)); mmKey = ''; });
new ResizeObserver(() => mmBuild()).observe(mmc);
colReady.then(() => mmBuild());

'''


def patch(f):
    s = open(f, encoding='utf-8').read()
    if MARK in s:
        print(f, 'already patched'); return

    def once(old, new):
        nonlocal s
        n = s.count(old); assert n == 1, (f, old[:60], n)
        s = s.replace(old, new, 1)

    once('@media (prefers-reduced-motion:reduce){.loading{transition:none}}', CSS + '@media (prefers-reduced-motion:reduce){.loading{transition:none}}')
    # the top-right column: room label, then the map (a Map button opens it on phones)
    m = re.findall(r'<div style="display:flex;flex-direction:column;align-items:flex-end">(<div class="room glass"[^>]*>.*?id="roomName"[^<]*</div></div>)</div>', s)
    assert len(m) == 1, (f, 'room column', len(m))
    s = re.sub(r'<div style="display:flex;flex-direction:column;align-items:flex-end">(<div class="room glass"[^>]*>.*?id="roomName"[^<]*</div></div>)</div>',
               lambda mo: '<div class="side">' + mo.group(1) + MAP_HTML + '</div>', s, count=1)
    once('<div class="bottom">', '<div class="bottom">' + CAPTION)
    once('<div class="keys glass">', TOUR_BTN + '<div class="keys glass">')
    once('function resize() {', JS + 'function resize() {')
    once('const dt = Math.min(0.05, (now - last) / 1000); last = now;\n', 'const dt = Math.min(0.05, (now - last) / 1000); last = now;\n  tourTick(dt);\n')
    once('\n  updateRoom();\n', '\n  updateRoom(); mmTick();\n')
    # names the tour code relies on
    for need in ('function goTo(r)', 'function nearestSpot(', 'let anchor = 0, NAV = null, glide = null, push = 0;', 'let tween = null;',
                 'const toPx = ', 'const inGarage = ', 'let COL0 = []', 'const colReady = ', "const dock = document.getElementById('dock');",
                 "const joy = document.getElementById('joy')", 'let curRoom = null;'):
        assert need in s, (f, 'missing', need)
    open(f, 'w', encoding='utf-8').write(s); print(f, 'tour + map')


for f in sys.argv[1:]:
    patch(f)
