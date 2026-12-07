// KiddieTour Ep 02 - scene framework + shared backgrounds + scenes 1-5.
'use strict';
const SCN = {};
const BEAT = 60 / 104;

// ------------------------------------------------------------------ shared background painters
function paintHills(R, rows, mist = 'rgba(255,236,205,.5)') {
  const L = layer(), c = L.c;
  rows.forEach(([y0, col, br], ri) => {
    const yy = x => y0 - 40 * Math.sin(x / 260 + ri * 2) - 25 * Math.sin(x / 97 + ri);
    c.fillStyle = col; c.beginPath(); c.moveTo(-300, H + 300);
    for (let x = -300; x <= W + 300; x += 20) c.lineTo(x, yy(x));
    c.lineTo(W + 300, H + 300); c.fill();
    for (let x = -300; x <= W + 300; x += br * 0.8) { const r = br * (0.6 + R() * 0.7); ell(c, x, yy(x) - r * 0.3, r, r * 0.85); c.fill(); }
    c.globalAlpha = 0.18; c.fillStyle = '#fff6d0';
    for (let x = -300; x <= W + 300; x += br * 1.6) { ell(c, x - br * 0.2, yy(x) - br * 0.7, br * 0.5, br * 0.3); c.fill(); }
    c.globalAlpha = 1;
  });
  if (mist) { c.fillStyle = lgrad(c, 0, rows[0][0] - 40, 0, rows[0][0] + 140, [[0, 'rgba(255,255,255,0)'], [0.6, mist], [1, 'rgba(255,255,255,0)']]); c.fillRect(-300, rows[0][0] - 60, W + 600, 220); }
  return blurLayer(L, 3);
}
const LEAF = [[0, '#d2f283'], [0.35, '#74c34e'], [0.8, '#35803a'], [1, '#235d2c']];
function roundTree(c, R, x, y, h, s, stops = LEAF, n = 26, wide = 230) {
  const tw = 34 * s;
  c.fillStyle = lgrad(c, x - tw, 0, x + tw, 0, [[0, '#9b6a3f'], [0.45, '#7a4e2b'], [1, '#4b2e19']]);
  c.beginPath(); c.moveTo(x - tw * 1.6, y); c.quadraticCurveTo(x - tw, y - h * 0.4, x - tw * 0.7, y - h); c.lineTo(x + tw * 0.7, y - h); c.quadraticCurveTo(x + tw, y - h * 0.4, x + tw * 1.6, y); c.fill();
  c.strokeStyle = 'rgba(60,35,15,.35)'; c.lineWidth = 3 * s;
  for (let i = 0; i < 5; i++) { c.beginPath(); const bx = x - tw * 0.6 + i * tw * 0.3; c.moveTo(bx, y - 10); c.quadraticCurveTo(bx + 8, y - h * 0.5, bx, y - h * 0.9); c.stroke(); }
  const blobs = [];
  for (let i = 0; i < n; i++) { const a = R() * TAU, d = Math.sqrt(R()); blobs.push([x + Math.cos(a) * d * wide * s, y - h - 40 * s + Math.sin(a) * d * 120 * s, (60 + R() * 55) * s]); }
  blobs.sort((p, q) => p[1] - q[1]);
  blobs.forEach(([bx, by, r]) => { c.fillStyle = 'rgba(20,60,30,.85)'; ell(c, bx, by + r * 0.25, r, r * 0.82); c.fill(); });
  blobs.forEach(([bx, by, r]) => { c.fillStyle = rgrad(c, bx, by, r, stops); ell(c, bx, by, r, r * 0.8); c.fill(); });
  return blobs;
}
function paintJungle(R, gap = [1050, 1450]) {
  const L = layer(), c = L.c;
  for (let x = -300; x < W + 300; x += 38) { const r = 40 + R() * 40, y = 640 + R() * 20; c.fillStyle = rgrad(c, x, y, r, [[0, '#8fd36a'], [0.5, '#4d9a45'], [1, '#2b6634']]); ell(c, x, y, r, r * 0.8); c.fill(); }
  const palm = (x, y, h, lean, s) => {
    c.strokeStyle = '#8a5d36'; c.lineWidth = 22 * s; c.lineCap = 'round';
    const tx = x + lean * h, ty = y - h;
    c.beginPath(); c.moveTo(x, y); c.quadraticCurveTo(x + lean * h * 0.2, y - h * 0.6, tx, ty); c.stroke();
    for (let i = 0; i < 9; i++) {
      const a = -PI / 2 + (i - 4) * 0.42 + (R() - 0.5) * 0.2, Lf = (170 + R() * 60) * s;
      const ex = tx + Math.cos(a) * Lf, ey = ty + Math.sin(a) * Lf * 0.6 + Lf * 0.45, mx = tx + Math.cos(a) * Lf * 0.5, my = ty + Math.sin(a) * Lf * 0.5 - 30 * s;
      c.fillStyle = i % 2 ? '#4b9e3e' : '#5fb84a';
      c.beginPath(); c.moveTo(tx, ty); c.quadraticCurveTo(mx - 18 * s, my - 22 * s, ex, ey); c.quadraticCurveTo(mx + 18 * s, my + 22 * s, tx, ty); c.fill();
      c.strokeStyle = '#2f6b2e'; c.lineWidth = 2.5 * s; c.beginPath(); c.moveTo(tx, ty); c.quadraticCurveTo(mx, my, ex, ey); c.stroke();
    }
  };
  const backTree = (x, y, h, s) => {
    c.fillStyle = '#6d8f6a'; c.fillRect(x - 10 * s, y - h, 20 * s, h);
    for (let i = 0; i < 14; i++) { const a = R() * TAU, d = Math.sqrt(R()); const bx = x + Math.cos(a) * d * 170 * s, by = y - h + Math.sin(a) * d * 80 * s, r = (55 + R() * 40) * s;
      c.fillStyle = rgrad(c, bx, by, r, [[0, '#c4e6a0'], [0.5, '#7fb279'], [1, '#5d8c62']]); ell(c, bx, by, r, r * 0.8); c.fill(); }
  };
  [[470, 670, 230, 0.75], [760, 660, 260, 0.7], [1230, 660, 240, 0.7], [1600, 668, 140, 0.55]].forEach(a => backTree(...a));
  palm(200, 700, 420, 0.18, 1.1); palm(1250, 660, 300, -0.12, 0.8);
  roundTree(c, R, -40, 720, 380, 1.25); roundTree(c, R, 1900, 720, 420, 1.2);
  palm(1800, 720, 380, -0.12, 1.0);
  for (let i = 0; i < 40; i++) {
    const fx = -300 + R() * (W + 600); if (fx > gap[0] && fx < gap[1]) continue;
    const fy = 690 + R() * 40, s = 0.6 + R() * 0.6;
    for (let k = 0; k < 7; k++) { const a = -PI / 2 + (k - 3) * 0.38; c.strokeStyle = k % 2 ? '#3f8f3a' : '#57a947'; c.lineWidth = 10 * s; c.lineCap = 'round';
      c.beginPath(); c.moveTo(fx, fy); c.quadraticCurveTo(fx + Math.cos(a) * 50 * s, fy + Math.sin(a) * 70 * s, fx + Math.cos(a) * 90 * s, fy + Math.sin(a) * 60 * s + 30 * s); c.stroke(); }
  }
  return blurLayer(L, 1.2);
}
const FLOWERS = ['#ff7aa8', '#ffd23f', '#b68cff', '#ff9f4a', '#ffffff', '#6fc3ff'];
function paintGround(R, o = {}) {
  const L = layer(), c = L.c;
  const y0 = o.y0 || 668, cols = o.cols || ['#9fd86a', '#7cc456', '#3f8f3c'];
  c.fillStyle = lgrad(c, 0, y0 - 28, 0, H + 300, [[0, cols[0]], [0.25, cols[1]], [1, cols[2]]]);
  c.beginPath(); c.moveTo(-300, y0 + 12); for (let x = -300; x <= W + 300; x += 40) c.lineTo(x, y0 + 10 * Math.sin(x / 140)); c.lineTo(W + 300, H + 300); c.lineTo(-300, H + 300); c.fill();
  const sp = o.sunny || [500, 820];
  c.fillStyle = rgrad(c, sp[0], sp[1], 900, [[0, 'rgba(255,240,170,.35)'], [1, 'rgba(255,240,170,0)']], 0, 0); c.fillRect(-300, y0 - 30, W + 600, 900);
  if (o.path) { const p = o.path; [[150, '#d8b27a'], [120, '#ecd09c'], [60, 'rgba(255,240,205,.6)']].forEach(([w, col]) => { c.strokeStyle = col; c.lineWidth = w; c.lineCap = 'round'; c.lineJoin = 'round'; c.beginPath(); c.moveTo(...p[0]); for (let i = 1; i < p.length; i += 3) c.bezierCurveTo(...p[i], ...p[i + 1], ...p[i + 2]); c.stroke(); }); }
  for (let i = 0; i < 60; i++) { const x = R() * W, y = y0 + 30 + R() * 420; c.fillStyle = rgrad(c, x, y, 9, [[0, '#f5ece0'], [1, '#b8a58c']]); ell(c, x, y, 7 + R() * 6, 4 + R() * 3); c.fill(); }
  const gc = o.grass || ['#4f9e3e', '#6cbf4c'];
  for (let i = 0; i < (o.blades || 520); i++) {
    const x = -300 + R() * (W + 600), y = y0 + 12 + Math.pow(R(), 0.8) * 650, s = 0.4 + (y - y0) / 500;
    c.strokeStyle = R() < 0.5 ? gc[0] : gc[1]; c.lineWidth = 3 * s; c.lineCap = 'round';
    for (let k = -1; k <= 1; k++) { c.beginPath(); c.moveTo(x, y); c.quadraticCurveTo(x + k * 6 * s, y - 12 * s, x + k * 12 * s, y - 22 * s); c.stroke(); }
  }
  const FC = o.flowers || FLOWERS;
  for (let i = 0; i < (o.nFlowers ?? 90); i++) {
    const x = -300 + R() * (W + 600), y = y0 + 22 + Math.pow(R(), 0.9) * 600, s = 0.5 + (y - y0) / 450;
    if (o.clear && Math.abs(x - o.clear[0]) < o.clear[1] && y > o.clear[2]) continue;
    c.strokeStyle = '#3f8a35'; c.lineWidth = 2.5 * s; c.beginPath(); c.moveTo(x, y); c.lineTo(x, y - 18 * s); c.stroke();
    const col = FC[i % FC.length];
    for (let p = 0; p < 5; p++) { const a = p / 5 * TAU; c.fillStyle = col; ell(c, x + Math.cos(a) * 6 * s, y - 18 * s + Math.sin(a) * 6 * s, 5 * s, 5 * s); c.fill(); }
    c.fillStyle = '#ffcf33'; ell(c, x, y - 18 * s, 3.5 * s, 3.5 * s); c.fill();
  }
  if (o.extra) o.extra(c, R);
  return L;
}
function fgLeaf(c, x, y, Ln, a, col, colD) {
  c.save(); c.translate(x, y); c.rotate(a);
  c.fillStyle = lgrad(c, 0, -Ln * 0.3, 0, Ln * 0.3, [[0, col], [1, colD]]);
  c.beginPath(); c.moveTo(0, 0); c.bezierCurveTo(Ln * 0.3, -Ln * 0.32, Ln * 0.8, -Ln * 0.25, Ln, 0); c.bezierCurveTo(Ln * 0.8, Ln * 0.25, Ln * 0.3, Ln * 0.32, 0, 0); c.fill();
  c.strokeStyle = 'rgba(20,60,25,.5)'; c.lineWidth = Ln * 0.02; c.beginPath(); c.moveTo(0, 0); c.lineTo(Ln, 0); c.stroke();
  c.restore();
}
function paintFg(o = {}) {
  const L = layer(), c = L.c;
  if (o.vines !== false) [[60, 380, 0.3], [190, 250, -0.2], [1640, 300, 0.25], [1790, 430, -0.3]].forEach(([vx, len, sw]) => {
    c.strokeStyle = '#2e6a2c'; c.lineWidth = 9; c.beginPath(); c.moveTo(vx, -300); c.bezierCurveTo(vx + 60 * sw, -100, vx - 40 * sw, len * 0.6, vx + 10, len); c.stroke();
    for (let y = -280; y < len; y += 34) fgLeaf(c, vx + 10 * Math.sin(y / 60), y, 70, (y / 34) % 2 ? 0.5 : 2.6, '#4f9e41', '#245a28');
    [[vx + 10, len + 10, '#ff5c8a'], [vx - 4, len * 0.55, '#ffd23f']].forEach(([x, y, col]) => { for (let p = 0; p < 5; p++) { const a = p / 5 * TAU; c.fillStyle = col; ell(c, x + Math.cos(a) * 14, y + Math.sin(a) * 14, 13, 10, a); c.fill(); } });
  });
  for (let i = 0; i < 7; i++) fgLeaf(c, -160, H + 120, 520 + i * 30, -1.25 + i * 0.2, '#3d8a3a', '#1d4d25');
  for (let i = 0; i < 5; i++) fgLeaf(c, W + 150, H + 140, 420 + i * 20, -1.75 - i * 0.2, '#468f3d', '#1f5226');
  if (o.top) for (let i = 0; i < 6; i++) fgLeaf(c, W + 180, -160, 480 + i * 25, 1.95 + i * 0.22, '#3a8538', '#1a4722');
  return blurLayer(L, 9);
}
function drawFg(L, t) { applyCam(1.3); X.drawImage(L.o, -L.m + 6 * Math.sin(t * 0.8), -L.m + 4 * Math.sin(t * 0.6)); }
function birdFlock(t, a, b, y0, dir) {
  if (t < a || t > b) return; applyCam(0.3);
  const u = (t - a) / (b - a);
  for (let i = 0; i < 5; i++) {
    const x = dir > 0 ? lerp(-200, W + 200, u) - i * 55 : lerp(W + 200, -200, u) + i * 55;
    const y = y0 + Math.abs(i - 2) * 24 + Math.sin(t * 2 + i) * 8, f = Math.sin(t * 13 + i * 1.7), s = 1.4;
    X.strokeStyle = 'rgba(70,50,70,.75)'; X.lineWidth = 3.2; X.lineCap = 'round';
    X.beginPath(); X.moveTo(x - 16 * s, y - f * 9 * s); X.quadraticCurveTo(x - 7 * s, y - 6 * s, x, y); X.quadraticCurveTo(x + 7 * s, y - 6 * s, x + 16 * s, y - f * 9 * s); X.stroke();
  }
}
const DAY_SKY = ['#4fa3ee', '#8fcaff', '#c8e8ff', '#fff3cf'];
const DAY_CLOUDS = [[260, 190, 1.0], [820, 120, 0.75], [1320, 220, 1.1], [1760, 110, 0.85], [-160, 320, 0.9]];
function sparkleAt(t, x, y, r = 46, n = 4, size = 12) {
  for (let i = 0; i < n; i++) { const a = t * 1.3 + i * TAU / n, tw = Math.max(0, Math.sin(t * 5 + i * 1.7)); star(x + Math.cos(a) * r, y + Math.sin(a) * r * 0.85, size * tw, '#fffbe0'); }
}
// blink schedule shared by all scenes (global time)
const BLINKS = (() => { const R = rnd(42), b = []; for (let t = 1.2; t < 260; t += 2.2 + R() * 2.4) b.push(t); return b; })();
function finishPose(P, T) {
  if (P.happy < 0.5 && P.eyeWide < 0.45) for (const b of BLINKS) { if (b > T + 0.3) break; P.blink = Math.max(P.blink, bell(T, b, b + 0.2, 0.5)); }
  const m = mouthAt(T);
  P.mouth = Math.max(P.mouth, m * (1 - P.mouthO)); P.headBob += -m * 4; P.squash += m * 0.012;
  return P;
}
function lookAt(P, wx, wy, k = 1) {
  const hx = P.x, hy = P.y - (216 + P.jumpH) * P.s;
  P.lookX = lerp(P.lookX, clamp((wx - hx) / (320 * P.s), -1, 1), k); P.lookY = lerp(P.lookY, clamp((wy - hy) / (260 * P.s), -1, 1), k);
}

// =================================================================== 1. MORNING
const HOUSE = [560, 742];
function paintHouse() {
  const L = layer(), c = L.c, [hx, hy] = HOUSE;
  c.fillStyle = 'rgba(30,60,20,.3)'; ell(c, hx, hy + 6, 260, 34); c.fill();
  // stem / walls
  const stem = () => { c.beginPath(); c.moveTo(hx - 190, hy); c.bezierCurveTo(hx - 205, hy - 120, hx - 170, hy - 300, hx - 150, hy - 330); c.lineTo(hx + 150, hy - 330); c.bezierCurveTo(hx + 170, hy - 300, hx + 205, hy - 120, hx + 190, hy); c.closePath(); };
  c.fillStyle = rgrad(c, hx - 40, hy - 180, 260, [[0, '#fff8ea'], [0.5, '#f3e2c3'], [1, '#c9a77c']]); stem(); c.fill();
  c.save(); stem(); c.clip(); c.strokeStyle = 'rgba(150,110,70,.18)'; c.lineWidth = 3;
  for (let i = 0; i < 9; i++) { c.beginPath(); c.moveTo(hx - 200 + i * 50, hy); c.quadraticCurveTo(hx - 190 + i * 48, hy - 160, hx - 160 + i * 40, hy - 330); c.stroke(); }
  c.restore();
  // round window
  c.fillStyle = '#7a4e2b'; ell(c, hx + 100, hy - 210, 46, 46); c.fill();
  c.fillStyle = rgrad(c, hx + 100, hy - 210, 40, [[0, '#fff2b0'], [0.6, '#ffc861'], [1, '#e08d2a']], 0, 0); ell(c, hx + 100, hy - 210, 36, 36); c.fill();
  c.strokeStyle = '#7a4e2b'; c.lineWidth = 6; c.beginPath(); c.moveTo(hx + 64, hy - 210); c.lineTo(hx + 136, hy - 210); c.moveTo(hx + 100, hy - 246); c.lineTo(hx + 100, hy - 174); c.stroke();
  // door frame + glowing doorway (door itself drawn per frame)
  c.fillStyle = '#7a4e2b'; c.beginPath(); c.moveTo(hx - 110, hy); c.lineTo(hx - 110, hy - 190); c.arc(hx - 20, hy - 190, 90, PI, 0); c.lineTo(hx + 70, hy); c.closePath(); c.fill();
  c.fillStyle = rgrad(c, hx - 20, hy - 120, 170, [[0, '#fff6d0'], [0.45, '#ffd27a'], [1, '#e8913a']], 0, 0.2); c.beginPath(); c.moveTo(hx - 96, hy); c.lineTo(hx - 96, hy - 190); c.arc(hx - 20, hy - 190, 76, PI, 0); c.lineTo(hx + 56, hy); c.closePath(); c.fill();
  // steps, lantern, flower pots
  c.fillStyle = '#b9a58a'; c.beginPath(); c.roundRect(hx - 130, hy - 6, 220, 20, 8); c.fill();
  [[hx - 170, hy - 6, '#ff7aa8'], [hx + 120, hy - 6, '#ffd23f']].forEach(([px, py, col]) => { c.fillStyle = '#c0663a'; c.beginPath(); c.moveTo(px - 26, py - 40); c.lineTo(px + 26, py - 40); c.lineTo(px + 18, py); c.lineTo(px - 18, py); c.fill();
    for (let i = 0; i < 5; i++) { c.fillStyle = col; ell(c, px - 18 + i * 9, py - 52 - (i % 2) * 10, 10, 10); c.fill(); } });
  // mushroom cap
  const cap = () => { c.beginPath(); c.moveTo(hx - 330, hy - 300); c.bezierCurveTo(hx - 320, hy - 560, hx - 130, hy - 640, hx, hy - 640); c.bezierCurveTo(hx + 130, hy - 640, hx + 320, hy - 560, hx + 330, hy - 300); c.bezierCurveTo(hx + 200, hy - 250, hx - 200, hy - 250, hx - 330, hy - 300); c.closePath(); };
  c.fillStyle = 'rgba(60,20,10,.3)'; ell(c, hx, hy - 300, 300, 40); c.fill();
  c.fillStyle = rgrad(c, hx - 80, hy - 520, 380, [[0, '#ff8a7a'], [0.4, '#f0443a'], [1, '#a01c1c']]); cap(); c.fill();
  c.save(); cap(); c.clip();
  [[-180, -450, 50], [-40, -560, 42], [110, -480, 58], [240, -380, 36], [-260, -360, 32], [30, -390, 30], [-120, -330, 26], [200, -560, 28]].forEach(([dx, dy, r]) => { c.fillStyle = rgrad(c, hx + dx, hy + dy, r, [[0, '#ffffff'], [1, '#f2dcd0']]); ell(c, hx + dx, hy + dy, r, r * 0.8); c.fill(); });
  c.fillStyle = 'rgba(255,255,255,.25)'; ell(c, hx - 120, hy - 560, 120, 40, -0.4); c.fill();
  c.restore();
  c.fillStyle = '#f6e9d0'; c.beginPath(); c.moveTo(hx - 300, hy - 300); c.bezierCurveTo(hx - 200, hy - 262, hx + 200, hy - 262, hx + 300, hy - 300); c.bezierCurveTo(hx + 200, hy - 280, hx - 200, hy - 280, hx - 300, hy - 300); c.fill();
  // chimney + vines
  c.strokeStyle = '#3f8a35'; c.lineWidth = 6; c.beginPath(); c.moveTo(hx - 180, hy); c.bezierCurveTo(hx - 220, hy - 120, hx - 150, hy - 200, hx - 190, hy - 300); c.stroke();
  for (let k = 0; k < 9; k++) { c.fillStyle = k % 2 ? '#5fae45' : '#78c552'; ell(c, hx - 186 + 14 * Math.sin(k), hy - 20 - k * 32, 13, 8, k % 2 ? 0.6 : -0.6); c.fill(); }
  return L;
}
SCN.morning = {
  cam: [[0, 820, 500, 1.0], [3.6, 700, 600, 1.2], [5.0, 760, 680, 1.3], [7.4, 920, 730, 1.36], [9.6, 960, 760, 1.48], [12.8, 980, 740, 1.42], [13.7, 1120, 520, 1.12], [19.5, 1080, 600, 1.1], [21.6, 1100, 640, 1.15], [25, 1300, 640, 1.22]],
  build() { const R = rnd(11);
    return { hills: paintHills(R, [[560, '#a8cdb4', 26], [600, '#86b996', 34], [640, '#6aa57c', 44]]), mid: paintJungle(R), house: paintHouse(),
      ground: paintGround(R, { path: [[HOUSE[0] - 20, 760], [700, 820], [820, 900], [980, 930], [1300, 900], [1600, 820], [2100, 790]], clear: [960, 260, 860] }), fg: paintFg({ top: true }) }; },
  draw(t, L, T) {
    const k = seg(t, 0, 7);
    const mix = (a, b) => `rgb(${a.map((v, i) => Math.round(lerp(v, b[i], k))).join(',')})`;
    skyGrad([mix([70, 100, 180], [92, 160, 232]), mix([236, 170, 180], [176, 214, 240]), mix([255, 180, 130], [255, 218, 170]), mix([255, 190, 120], [255, 224, 160])]);
    const sx = 380, sy = 330 - 90 * k; sun(sx, sy, 62, 0.8 + 0.2 * k);
    clouds(t, [[300, 210, 1.1], [820, 140, 0.8], [1300, 240, 1.2], [1750, 130, 0.9]], 'rgba(255,226,226,.9)', 'rgba(255,190,170,.85)');
    applyCam(0.25); const rp = seg(t, 13.4, 15.2);
    rainbowArc(1420, 760, 320, 22, 0.55, rp);
    if (rp > 0 && rp < 1) for (let i = 0; i < 8; i++) { const a = PI * 1.02 + PI * 0.96 * rp, rr = 320 + i * 22; star(1420 + Math.cos(a) * rr, 760 + Math.sin(a) * rr, 14 * (0.5 + 0.5 * Math.sin(t * 20 + i)), '#fffbe0'); }
    if (rp >= 1) for (let i = 0; i < 6; i++) { const a = PI * (1.1 + i * 0.14), rr = 340 + (i % 3) * 40; star(1420 + Math.cos(a) * rr, 760 + Math.sin(a) * rr, 10 * Math.max(0, Math.sin(t * 3 + i * 2)), '#fffbe0'); }
    birdFlock(t, 0.5, 9.5, 120, 1); birdFlock(t, 16, 25, 170, -1);
    drawLayer(L.hills, 0.4); drawLayer(L.mid, 0.7); godRays(t, sx, sy, 0.6 + 0.4 * k);
    drawLayer(L.ground, 1); drawLayer(L.house, 1);
    // the round door swings open on its left hinge
    applyCam(1); { const [hx, hy] = HOUSE, o = seg(t, 3.9, 4.6);
      X.save(); X.translate(hx - 96, 0); X.scale(1 - 0.82 * o, 1); X.translate(-(hx - 96), 0);
      const door = () => { X.beginPath(); X.moveTo(hx - 96, hy); X.lineTo(hx - 96, hy - 190); X.arc(hx - 20, hy - 190, 76, PI, 0); X.lineTo(hx + 56, hy); X.closePath(); };
      X.fillStyle = lgrad(X, hx - 96, 0, hx + 56, 0, [[0, '#c98a4f'], [0.5, '#a86a35'], [1, '#7a4a22']]); door(); X.fill();
      X.strokeStyle = 'rgba(70,40,15,.45)'; X.lineWidth = 4; for (let i = 1; i < 4; i++) { X.beginPath(); X.moveTo(hx - 96 + i * 38, hy); X.lineTo(hx - 96 + i * 38, hy - 230); X.stroke(); }
      X.fillStyle = '#ffd23f'; ell(X, hx + 34, hy - 120, 8, 8); X.fill(); X.restore();
      if (o > 0) { X.save(); X.globalCompositeOperation = 'lighter'; X.globalAlpha = 0.35 * o * (1 - seg(t, 7, 9)); X.fillStyle = rgrad(X, hx - 20, hy - 120, 260, [[0, 'rgba(255,220,140,1)'], [1, 'rgba(255,200,120,0)']], 0, 0); ell(X, hx - 20, hy - 100, 300, 260); X.fill(); X.restore(); } }
    const P = newPose(t);
    P.alpha = seg(t, 4.5, 4.9);
    const wu = seg(t, 4.8, 7.4);
    P.x = lerp(HOUSE[0] - 20, 930, wu); P.y = lerp(HOUSE[1] + 2, 905, wu); P.s = lerp(0.6, 0.95, wu);
    P.lookX = 0.5 * (1 - seg(t, 7.0, 7.6)); walkCycle(P, (t - 4.8) * PI / 0.36, bell(t, 4.7, 7.5, 0.08));
    // big stretch + yawn
    const st = bell(t, 7.6, 9.5, 0.35);
    P.squash += 0.14 * st; P.trunkRaise += 1.15 * st; P.earFlap += 0.45 * st; P.happy = Math.max(P.happy, st > 0.3 ? 1 : 0); P.mouthO = Math.max(P.mouthO, 0.9 * bell(t, 7.9, 9.1));
    P.headTilt += 0.12 * Math.sin(clamp((t - 9.2) / 0.5) * TAU * 1.5) * bell(t, 9.15, 9.75);
    // wave + "Good morning, everyone!"
    P.wave = seg(t, 9.6, 9.95) * (1 - seg(t, 12.7, 13.1)); P.waveAng = 2.2 + 0.35 * Math.sin(t * 9);
    P.trunkWave += 0.25 * P.wave; P.headTilt += 0.08 * P.wave * Math.sin(t * 2.5); P.happy = Math.max(P.happy, bell(t, 11.7, 12.5) > 0.5 ? 1 : 0); P.lookY = lerp(P.lookY, 0.2, P.wave);
    // looks up, rainbow, gasp
    const up = seg(t, 13.1, 13.8) * (1 - seg(t, 19.4, 19.9));
    P.lookX = lerp(P.lookX, 0.65, up); P.lookY = lerp(P.lookY, -0.85, up); P.headTilt -= 0.1 * up;
    P.eyeWide = Math.max(P.eyeWide, bell(t, 13.9, 16.5)); P.brow = Math.max(P.brow, bell(t, 13.9, 17)); P.mouthO = Math.max(P.mouthO, bell(t, 14.15, 14.8));
    P.earFlap -= 0.12 * bell(t, 14, 15); P.jumpH += 10 * hop(t, 14.15, 0.3);
    const pt = bell(t, 15.6, 19.3, 0.15); P.trunkRaise += 1.0 * pt; P.trunkSide += 0.35 * pt; P.trunkWave += 0.1 * pt;
    P.happy = Math.max(P.happy, bell(t, 17.6, 18.3) > 0.5 ? 1 : 0);
    jump(P, t, 19.9, 80); jump(P, t, 21.0, 70);
    // walk off toward the rainbow, glance back
    const wo = seg(t, 21.8, 25);
    if (t > 21.7) { P.x = lerp(930, 1650, wo); P.y = lerp(905, 790, wo); P.s = lerp(0.95, 0.68, wo); P.lookX = 0.85 - 1.1 * bell(t, 23.2, 24.4); walkCycle(P, (t - 21.8) * PI / 0.36, seg(t, 21.7, 22.0)); P.happy = Math.max(P.happy, bell(t, 23.5, 24.1) > 0.5 ? 1 : 0); }
    finishPose(P, T); applyCam(1); drawElly(P, t);
    butterflies(t, 6); motes(t); drawFg(L.fg, t);
    grade(0.55 + 0.15 * (1 - k), 0.22);
    // opening title card
    screen(); const tk = elastic((t - 0.4) / 1.0) * (1 - seg(t, 3.6, 4.2));
    if (tk > 0) { X.save(); X.globalAlpha = clamp(tk);
      X.fillStyle = rgrad(X, 960, 400, 700, [[0, 'rgba(255,255,255,.55)'], [1, 'rgba(255,255,255,0)']], 0, 0); X.fillRect(0, 0, W, H);
      logo(960, 330, 1.25, tk);
      X.font = '700 64px Fredoka, system-ui, sans-serif'; X.textAlign = 'center'; X.lineJoin = 'round';
      X.lineWidth = 14; X.strokeStyle = '#ffffff'; X.strokeText('Episode 2', 960, 520); X.fillStyle = '#1c3d8f'; X.fillText('Episode 2', 960, 520);
      X.font = '700 92px Fredoka, system-ui, sans-serif'; X.lineWidth = 18; X.strokeText("Elly's Rainbow of Colours", 960, 630); X.fillStyle = '#ff5fa2'; X.fillText("Elly's Rainbow of Colours", 960, 630);
      X.restore(); }
  },
};

// =================================================================== 2. RED (apple tree)
const TREE = (() => {
  const Rn = rnd(21), blobs = [], apples = [];
  for (let i = 0; i < 48; i++) { const a = Rn() * TAU, d = Math.sqrt(Rn()); blobs.push([790 + Math.cos(a) * d * 480, 320 + Math.sin(a) * d * 185, 70 + Rn() * 70]); }
  blobs.sort((p, q) => p[1] - q[1]);
  for (let i = 0; i < 17; i++) { const a = Rn() * PI, d = 0.3 + 0.7 * Rn(); apples.push([790 + Math.cos(a) * d * 470, 330 + Math.sin(a) * d * 190, 19 + Rn() * 6, Rn() * 6]); }
  return { blobs, apples };
})();
function appleTree(t) {
  applyCam(1); const c = X;
  c.fillStyle = 'rgba(30,60,20,.3)'; ell(c, 785, 732, 270, 42); c.fill();
  const g = lgrad(c, 700, 0, 870, 0, [[0, '#a8744a'], [0.45, '#7e5130'], [1, '#4b2e19']]);
  c.strokeStyle = g; c.lineCap = 'round';
  [[785, 470, 600, 330, 34], [790, 450, 990, 320, 32], [790, 420, 800, 250, 30], [770, 480, 480, 400, 22], [800, 470, 1120, 400, 22]].forEach(([x0, y0, x1, y1, w]) => { c.lineWidth = w; c.beginPath(); c.moveTo(x0, y0); c.quadraticCurveTo((x0 + x1) / 2, y1 + 40, x1, y1); c.stroke(); });
  c.fillStyle = g; c.beginPath(); c.moveTo(650, 735); c.quadraticCurveTo(725, 705, 735, 600); c.lineTo(748, 380); c.lineTo(828, 380); c.lineTo(842, 600); c.quadraticCurveTo(852, 705, 925, 735); c.quadraticCurveTo(787, 750, 650, 735); c.fill();
  c.fillStyle = '#4b2e19'; ell(c, 790, 560, 16, 22); c.fill();
  TREE.blobs.forEach(([bx, by, r]) => { c.fillStyle = '#21522c'; ell(c, bx + 3 * Math.sin(t * 0.8 + by * 0.02), by + r * 0.25, r, r * 0.82); c.fill(); });
  TREE.blobs.forEach(([bx, by, r]) => { const dx = 3 * Math.sin(t * 0.8 + by * 0.02); c.fillStyle = rgrad(c, bx + dx, by, r, LEAF); ell(c, bx + dx, by, r, r * 0.8); c.fill(); });
  TREE.apples.forEach(([ax, ay, r, ph]) => { c.save(); c.translate(ax, ay - r); c.rotate(0.12 * Math.sin(t * 1.6 + ph));
    c.strokeStyle = '#5b3a1c'; c.lineWidth = 3; c.beginPath(); c.moveTo(0, -r * 0.6); c.lineTo(0, 0); c.stroke(); drawApple(c, 0, r * 0.9, r); c.restore(); });
}
const APPLE = [1012, 1000];
SCN.red = {
  cam: [[0, 1060, 520, 1.05], [3.6, 1000, 690, 1.25], [5.6, 990, 830, 1.5], [7.9, 1010, 770, 1.5], [9.7, 1090, 745, 1.42], [11.8, 1170, 725, 1.36], [15.0, 1170, 725, 1.36], [15.8, 1070, 700, 1.2], [20.0, 1070, 700, 1.22], [21.0, 1140, 765, 1.55], [27, 1150, 770, 1.6]],
  build() { const R = rnd(12);
    return { hills: paintHills(R, [[560, '#a9d4b8', 26], [600, '#8cc29b', 34], [640, '#6fae80', 44]], 'rgba(255,255,255,.35)'), mid: paintJungle(R),
      ground: paintGround(R, { path: [[2100, 800], [1700, 830], [1400, 900], [1200, 960], [1050, 1000], [900, 1010], [760, 980]], clear: [960, 220, 900] }), fg: paintFg({ top: true }) }; },
  draw(t, L, T) {
    skyGrad(DAY_SKY); sun(420, 230); clouds(t, DAY_CLOUDS);
    applyCam(0.25); rainbowArc(1470, 720, 340, 20, 0.35);
    drawLayer(L.hills, 0.4); drawLayer(L.mid, 0.7); godRays(t, 420, 230, 0.7); drawLayer(L.ground, 1); appleTree(t);
    const GRAB = 6.9, FROM = [1640, 830, 0.7], SPOT = [960, 965, 1.0];
    const P = newPose(t); P.x = SPOT[0]; P.y = SPOT[1]; P.hold = t >= GRAB ? 'apple' : null;
    if (t < 3.9) { const u = seg(t, 0.1, 3.6); P.x = lerp(FROM[0], SPOT[0], u); P.y = lerp(FROM[1], SPOT[1], u); P.s = lerp(FROM[2], SPOT[2], u);
      P.lookX = -0.85 * (1 - seg(t, 3.2, 3.8)); walkCycle(P, (t - 0.1) * PI / 0.36, bell(t, 0, 3.7, 0.06)); }
    const see = seg(t, 3.7, 4.0) * (1 - seg(t, 7.2, 7.8));
    P.lookY = lerp(P.lookY, 0.95, see); P.lookX += 0.25 * see; P.eyeWide = Math.max(P.eyeWide, 0.7 * bell(t, 3.8, 5.8)); P.brow = Math.max(P.brow, bell(t, 3.8, 6.0));
    P.earFlap += 0.3 * bell(t, 3.8, 4.8); P.jumpH += 14 * hop(t, 3.85, 0.3); P.headTilt += 0.16 * bell(t, 4.6, 5.9);
    P.reach = seg(t, 5.9, 6.75) * (1 - seg(t, GRAB + 0.05, 7.8));
    const dip = bell(t, 5.85, 7.45, 0.4); P.headBob += 26 * dip; P.squash -= 0.05 * dip;
    const show = seg(t, 7.0, 7.9); P.trunkRaise += 0.5 * show; P.trunkCurl += 0.2 * show;
    P.lookY = lerp(P.lookY, 0.15, seg(t, 7.3, 8.0)); P.happy = Math.max(P.happy, bell(t, 7.8, 8.4) > 0.5 ? 1 : 0);
    const talk = bell(t, 8.1, 11.3, 0.08); P.headBob += talk * 3 * Math.sin(t * 6); P.earFlap += talk * 0.08 * Math.sin(t * 8);
    P.headTilt += 0.08 * bell(t, 9.6, 10.8); P.jumpH += 22 * hop(t, 10.6, 0.35); P.eyeWide = Math.max(P.eyeWide, 0.5 * bell(t, 10.5, 11.4));
    [11.9, 12.7, 13.5].forEach(tl => { const b = hop(t, tl, 0.3); P.headBob += 8 * b; P.trunkRaise += 0.25 * b; P.earFlap += 0.15 * b; });
    const red = clamp((t - 14.25) / 0.5); P.jumpH += 40 * Math.sin(red * PI); P.happy = Math.max(P.happy, red > 0.05 && red < 0.95 ? 1 : 0); P.trunkRaise += 0.4 * Math.sin(red * PI);
    danceMove(P, T, bell(t, 15.2, 20.2, 0.06), BEAT);
    const lean = seg(t, 20.2, 20.8);
    P.s *= 1 + 0.16 * lean; P.y += 40 * lean; P.headTilt += 0.1 * lean; P.lookY = lerp(P.lookY, 0.25, lean);
    P.eyeWide = Math.max(P.eyeWide, 0.5 * lean * (1 - seg(t, 22, 23))); P.brow = Math.max(P.brow, lean * 0.8);
    const wait = seg(t, 21.7, 22.1) * (1 - seg(t, 25.2, 25.4));
    P.headTilt += wait * 0.08 * Math.sin((t - 21.7) * 1.6); P.headBob += wait * 4 * Math.sin((t - 21.7) * PI * 1.1); P.earFlap += wait * 0.1 * Math.sin(t * 2.5);
    P.happy = Math.max(P.happy, bell(t, 23.6, 24.3) > 0.5 ? 1 : 0);
    jump(P, t, 25.4, 60);
    finishPose(P, T);
    P.reachT = worldToHead(P, APPLE[0], APPLE[1] - 54);
    applyCam(1);
    if (t < GRAB) { X.fillStyle = 'rgba(30,60,20,.35)'; ell(X, APPLE[0], APPLE[1], 30, 8); X.fill(); }
    drawElly(P, t);
    if (t < GRAB) { applyCam(1); drawApple(X, APPLE[0], APPLE[1] - 28, 28); sparkleAt(t, APPLE[0], APPLE[1] - 30); }
    butterflies(t, 6); motes(t); drawFg(L.fg, t); grade(0.45, 0.25);
    screen();
    label(t, 8.4, 11.4, 1440, 300, 'APPLE', '#2e7d32', (x, y) => drawApple(X, x, y + 4, 44));
    burst(14.35, t, 1490, 600, 46);
    const toBadge = seg(t, 15.1, 15.8), back = t > 21.85;
    if (t > 11.85 && !back) [['R', 11.95, 1270], ['E', 12.75, 1490], ['D', 13.55, 1710]].forEach(([ch, t0, x], i) => {
      const kk = elastic((t - t0) / 0.8) * (1 + 0.18 * hop(t, 14.3, 0.4)) * (1 - seg(t, 21.4, 21.8));
      const y = 500 + 14 * Math.sin(t * 4 + i) - 60 * hop(t, 14.3, 0.45);
      bigText(ch, lerp(x, 1580 + (i - 1) * 100, toBadge), lerp(y, 130 + 6 * Math.sin(t * 6 + i), toBadge), 250, kk * lerp(1, 0.42, toBadge), WORD.RED);
    });
    if (t > 14.25 && t < 15.3) bigText('RED!', 1490, 740, 100, elastic((t - 14.3) / 0.6) * (1 - seg(t, 15.0, 15.3)), WORD.RED);
    colourWord('RED', t, 21.9, 1460, 450, 320, 26.6);
    yourTurn(t, 22.4, 25.25, 1460, 700, '#d81b25');
    burst(21.95, t, 1460, 450, 50); burst(25.45, t, 1460, 450, 60);
  },
};

// =================================================================== 3. YELLOW (sunflower garden)
function sunflower(x, y, h, s, rot, face, t, i) {
  const c = X, hx = x + Math.sin(rot) * h, hy = y - Math.cos(rot) * h;
  c.strokeStyle = '#3f8a35'; c.lineWidth = 12 * s; c.lineCap = 'round'; c.beginPath(); c.moveTo(x, y); c.quadraticCurveTo(x + Math.sin(rot) * h * 0.3, y - h * 0.6, hx, hy); c.stroke();
  [[0.35, -1], [0.55, 1]].forEach(([u, sd]) => { const lx0 = lerp(x, hx, u), ly0 = lerp(y, hy, u); c.save(); c.translate(lx0, ly0); c.rotate(sd * 0.9 + rot);
    c.fillStyle = lgrad(c, 0, -10 * s, 0, 10 * s, [[0, '#6cc552'], [1, '#2f7a35']]); c.beginPath(); c.moveTo(0, 0); c.bezierCurveTo(sd * 20 * s, -30 * s, sd * 70 * s, -26 * s, sd * 84 * s, -4 * s); c.bezierCurveTo(sd * 60 * s, 18 * s, sd * 20 * s, 14 * s, 0, 0); c.fill(); c.restore(); });
  c.save(); c.translate(hx, hy); c.rotate(rot * 0.6);
  for (let ring = 0; ring < 2; ring++) for (let p = 0; p < 20; p++) {
    const a = p / 20 * TAU + ring * 0.16, r = (ring ? 46 : 52) * s;
    c.save(); c.rotate(a); c.fillStyle = rgrad(c, 0, -r, 22 * s, ring ? [[0, '#fff6a0'], [0.5, '#ffd21f'], [1, '#f2a60a']] : [[0, '#ffe46a'], [0.5, '#f7b90c'], [1, '#d98a06']]);
    ell(c, 0, -r, 11 * s, 26 * s); c.fill(); c.restore();
  }
  c.fillStyle = rgrad(c, 0, 0, 34 * s, [[0, '#a8642c'], [0.6, '#6b3b17'], [1, '#43230d']]); ell(c, 0, 0, 33 * s, 33 * s); c.fill();
  c.fillStyle = 'rgba(255,210,120,.45)'; for (let k = 0; k < 18; k++) { const a = k * 2.4, d = Math.sqrt(k / 18) * 26 * s; ell(c, Math.cos(a) * d, Math.sin(a) * d, 2.5 * s, 2.5 * s); c.fill(); }
  if (face) { const bl = Math.sin(t * 0.9 + i * 2) > 0.97;
    c.fillStyle = '#2a1608'; if (!bl) { ell(c, -11 * s, -6 * s, 4.5 * s, 6 * s); c.fill(); ell(c, 11 * s, -6 * s, 4.5 * s, 6 * s); c.fill(); c.fillStyle = '#fff'; ell(c, -12 * s, -8 * s, 1.6 * s, 1.8 * s); c.fill(); ell(c, 10 * s, -8 * s, 1.6 * s, 1.8 * s); c.fill(); }
    c.strokeStyle = '#2a1608'; c.lineWidth = 3 * s; c.beginPath(); c.arc(0, 4 * s, 11 * s, 0.2 * PI, 0.8 * PI); c.stroke();
    c.fillStyle = 'rgba(255,120,120,.5)'; ell(c, -20 * s, 6 * s, 6 * s, 4 * s); c.fill(); ell(c, 20 * s, 6 * s, 6 * s, 4 * s); c.fill(); }
  c.restore();
}
const SUNF = (() => { const R = rnd(31), back = [], front = [];
  for (let i = 0; i < 26; i++) { const x = -120 + i * 84 + R() * 40; if (Math.abs(x - 960) < 140 && R() < 0.7) continue; back.push([x, 690 + R() * 70, 260 + R() * 160, 0.6 + R() * 0.3, R() * 6]); }
  back.sort((a, b) => a[1] - b[1]);
  [[120, 1100, 430, 1.35], [330, 1130, 330, 1.2], [1620, 1120, 360, 1.25], [1830, 1100, 450, 1.4]].forEach(f => front.push([...f, R() * 6]));
  return { back, front }; })();
SCN.yellow = {
  cam: [[0, 860, 520, 1.12], [3.5, 960, 690, 1.3], [8, 960, 700, 1.3], [13.6, 960, 700, 1.3], [14.4, 1090, 740, 1.42], [21, 1100, 750, 1.46]],
  build() { const R = rnd(13);
    return { hills: paintHills(R, [[560, '#b9dcb0', 26], [600, '#9ccc8e', 34], [645, '#86c070', 44]], 'rgba(255,255,255,.3)'),
      ground: paintGround(R, { flowers: ['#ffd23f', '#fff07a', '#ffffff', '#ffb43f'], nFlowers: 70, clear: [960, 260, 860] }), fg: paintFg({ vines: false }) }; },
  draw(t, L, T) {
    skyGrad(['#3f9cf0', '#85c6ff', '#c3e6ff', '#fff6d6']);
    applyCam(0.15); X.save(); X.translate(1500, 180); X.rotate(t * 0.15);
    for (let i = 0; i < 14; i++) { X.rotate(TAU / 14); X.fillStyle = 'rgba(255,240,150,.18)'; X.beginPath(); X.moveTo(0, 0); X.lineTo(900, -70); X.lineTo(900, 70); X.fill(); } X.restore();
    sun(1500, 180, 70); clouds(t, DAY_CLOUDS.slice(0, 4));
    drawLayer(L.hills, 0.4); drawLayer(L.ground, 1);
    const dn = bell(t, 8.2, 13.6, 0.06), bph = T / BEAT * PI;
    applyCam(1); SUNF.back.forEach(([x, y, h, s, ph], i) => sunflower(x, y, h, s, 0.06 * Math.sin(t * 1.4 + ph) + 0.14 * Math.sin(bph / 2 + i * 0.3) * dn, i % 3 === 0, t, i));
    const P = newPose(t); P.x = 960; P.y = 965;
    P.lookX = 0.6 * Math.sin(t * 0.9) * (1 - seg(t, 1.5, 2)); P.eyeWide = Math.max(P.eyeWide, bell(t, 1.7, 3.8)); P.earFlap += 0.35 * bell(t, 1.7, 2.6); P.jumpH += 18 * hop(t, 1.8, 0.35); P.brow = bell(t, 1.7, 4);
    const pt = bell(t, 5.2, 7.8, 0.2); P.trunkRaise += 0.75 * pt; P.trunkSide += 0.45 * pt; P.lookX = lerp(P.lookX, 0.75, pt); P.lookY = lerp(P.lookY, -0.3, pt);
    P.happy = Math.max(P.happy, bell(t, 4.2, 4.9) > 0.5 ? 1 : 0);
    danceMove(P, T, dn, BEAT); P.earFlap += 0.55 * Math.sin(bph) * dn; P.earFwd = 0.3 * dn * Math.sin(bph);
    const lean = seg(t, 13.8, 14.4); P.s *= 1 + 0.14 * lean; P.y += 36 * lean; P.trunkRaise += 0.7 * bell(t, 14.0, 15.8); P.brow = Math.max(P.brow, lean * 0.8);
    const wait = seg(t, 15.8, 16.2) * (1 - seg(t, 18.8, 19.0)); P.headTilt += wait * 0.08 * Math.sin((t - 15.8) * 1.6); P.headBob += wait * 4 * Math.sin((t - 15.8) * PI * 1.1);
    jump(P, t, 19.0, 60);
    finishPose(P, T); applyCam(1); drawElly(P, t);
    applyCam(1); SUNF.front.forEach(([x, y, h, s, ph], i) => sunflower(x, y, h, s, 0.05 * Math.sin(t * 1.2 + ph) + 0.12 * Math.sin(bph / 2 + i) * dn, true, t, i + 7));
    butterflies(t, 4, [300, 520, 420, 120], [BFLY[1], BFLY[4], BFLY[0], BFLY[3]]); motes(t); drawFg(L.fg, t); grade(0.45, 0.22, 0.35);
    screen();
    label(t, 6.0, 7.9, 1380, 240, 'SUNFLOWER', '#c98500', (x, y) => { X.save(); X.translate(x, y + 50); X.scale(0.75, 0.75); X.translate(-x, -(y + 50)); sunflower(x, y + 120, 120, 0.85, 0, true, t, 1); X.restore(); });
    colourWord('YELLOW', t, 15.7, 1450, 400, 210, 20.6);
    yourTurn(t, 16.2, 18.8, 1450, 640, '#c98500');
    burst(15.75, t, 1450, 400, 50, ['#ffd21f', '#ffffff', '#ffb43f', '#fff07a']); burst(19.05, t, 1450, 400, 60);
  },
};

// =================================================================== 4. BLUE (river + glowing butterfly)
SCN.blue = {
  cam: [[0, 960, 560, 1.15], [2.4, 980, 640, 1.35], [6.8, 960, 640, 1.42], [8.4, 940, 660, 1.6], [10.2, 990, 640, 1.38], [14, 1000, 600, 1.3], [19, 1000, 590, 1.25]],
  build() { const R = rnd(14);
    const hills = paintHills(R, [[540, '#a7cfd9', 26], [580, '#8bc0b2', 34], [620, '#76b495', 40]], 'rgba(230,248,255,.45)');
    const far = layer(); { const c = far.c; c.fillStyle = lgrad(c, 0, 600, 0, 760, [[0, '#9fd877'], [1, '#6fbf58']]); c.fillRect(-300, 640, W + 600, 140);
      [[-60, 690, 300, 1.0], [260, 690, 240, 0.8], [1500, 690, 280, 0.9], [1800, 690, 340, 1.1], [1150, 680, 200, 0.7]].forEach(a => roundTree(c, R, ...a));
      for (let i = 0; i < 30; i++) { const x = R() * W, r = 30 + R() * 30; c.fillStyle = rgrad(c, x, 690, r, [[0, '#9fdc6f'], [1, '#3f8f3c']]); ell(c, x, 700, r, r * 0.7); c.fill(); } }
    const ground = paintGround(R, { y0: 880, nFlowers: 60, clear: [900, 260, 950], flowers: ['#6fc3ff', '#ffffff', '#b68cff', '#ffd23f'],
      extra: (c, R) => { for (let i = 0; i < 14; i++) { const x = R() < 0.5 ? R() * 600 : 1300 + R() * 620; for (let k = 0; k < 5; k++) { c.strokeStyle = '#4b8f3a'; c.lineWidth = 5; c.beginPath(); c.moveTo(x + k * 8, 900); c.quadraticCurveTo(x + k * 8 + 10, 820, x + k * 12 - 6, 760 - R() * 40); c.stroke(); }
        c.fillStyle = '#7a4a26'; ell(c, x + 18, 780, 7, 22); c.fill(); }
        for (let i = 0; i < 12; i++) { const x = R() * W, y = 870 + R() * 20; c.fillStyle = rgrad(c, x, y, 26, [[0, '#e8e2d8'], [1, '#8a8478']]); ell(c, x, y, 22 + R() * 18, 12 + R() * 6); c.fill(); } } });
    return { hills, far: blurLayer(far, 1.2), ground, fg: paintFg({ vines: false }) }; },
  draw(t, L, T) {
    skyGrad(['#4ea6f0', '#93d0ff', '#cdeeff', '#f2fbff']); sun(300, 200, 58); clouds(t, DAY_CLOUDS);
    drawLayer(L.hills, 0.4); drawLayer(L.far, 0.7);
    // sparkling river
    applyCam(1);
    const top = x => 760 + 14 * Math.sin(x / 300), bot = x => 892 + 8 * Math.sin(x / 220 + 1);
    X.fillStyle = lgrad(X, 0, 750, 0, 900, [[0, '#bfefff'], [0.4, '#5cc4f2'], [1, '#2a86d6']]);
    X.beginPath(); for (let x = -300; x <= W + 300; x += 40) X.lineTo(x, top(x)); for (let x = W + 300; x >= -300; x -= 40) X.lineTo(x, bot(x)); X.fill();
    X.strokeStyle = 'rgba(255,255,255,.55)'; X.lineWidth = 4; X.lineCap = 'round';
    const Rn = rnd(8);
    for (let i = 0; i < 42; i++) { const y = 775 + Rn() * 110, sp = 40 + Rn() * 50, len = 40 + Rn() * 80; const x = ((Rn() * 2600 + t * sp) % 2600) - 340;
      X.globalAlpha = 0.3 + 0.4 * Math.sin(t * 2 + i); X.beginPath(); X.moveTo(x, y); X.quadraticCurveTo(x + len / 2, y - 5, x + len, y); X.stroke(); }
    X.globalAlpha = 1;
    for (let i = 0; i < 14; i++) { const x = Rn() * W, y = 780 + Rn() * 100; star(x + 10 * Math.sin(t + i), y, 10 * Math.max(0, Math.sin(t * 3 + i * 1.9)), '#ffffff'); }
    // lily pads
    [[300, 820], [420, 850], [1480, 810], [1650, 845]].forEach(([x, y], i) => { const dy = 3 * Math.sin(t * 1.5 + i); X.fillStyle = '#4caf50'; X.beginPath(); X.ellipse(x, y + dy, 46, 16, 0, 0.3, TAU - 0.1); X.lineTo(x, y + dy); X.fill();
      if (i % 2 === 0) { for (let p = 0; p < 6; p++) { const a = p / 6 * TAU; X.fillStyle = '#ffb3cf'; ell(X, x + Math.cos(a) * 10, y + dy - 10 + Math.sin(a) * 5, 9, 6, a); X.fill(); } X.fillStyle = '#ffd23f'; ell(X, x, y + dy - 10, 5, 4); X.fill(); } });
    drawLayer(L.ground, 1);
    // butterfly path
    const P = newPose(t); P.x = 900; P.y = 990;
    const fly = [1080 + 200 * Math.sin(t * 0.9) + lerp(500, 0, seg(t, 0, 2.5)), 560 + 80 * Math.sin(t * 1.7) + 40 * Math.cos(t * 0.9)];
    let bx = fly[0], by = fly[1];
    const land = seg(t, 6.9, 8.0), leave = seg(t, 13.9, 15.2);
    const raise = seg(t, 6.6, 7.6) * (1 - seg(t, 14.2, 15.0));
    P.trunkRaise += 0.5 * raise; P.trunkCurl += 0.05 * raise; P.trunkSide += 0.5 * raise; P.trunkWave = lerp(0.12, 0.03, raise);
    // giggle and song
    const gig = bell(t, 8.6, 9.8); P.happy = Math.max(P.happy, gig > 0.3 ? 1 : 0); P.headBob += 5 * Math.sin(t * 28) * gig; P.squash += 0.02 * Math.sin(t * 28) * gig;
    const sing = bell(t, 10.3, 13.8, 0.1); P.lean += 0.08 * Math.sin((t - 10.3) * 2.6) * sing; P.headTilt += 0.1 * Math.sin((t - 10.3) * 2.6 + 0.5) * sing; P.earFlap += 0.18 * Math.sin(t * 5) * sing;
    [10.4, 11.1, 11.8, 12.9].forEach(w => { P.happy = Math.max(P.happy, bell(t, w, w + 0.5) > 0.5 && w > 11 ? 1 : 0); });
    P.lookY = 0.1; P.brow = bell(t, 2.4, 4.4);
    finishPose(P, T);
    // landing target follows the trunk tip from the previous frame's rig
    { const est = [P.x + 150 * P.s, P.y - 300 * P.s]; bx = lerp(bx, est[0], land * (1 - leave)) + 600 * leave * leave; by = lerp(by, est[1], land * (1 - leave)) - 420 * leave; }
    lookAt(P, bx, by, 0.85 * (1 - seg(t, 15.0, 16)));
    applyCam(1); drawElly(P, t);
    // re-solve so the butterfly sits exactly on this frame's tip
    if (land > 0 && leave < 1) { const z = CAM.z, tw = [(P.tipScreen[0] - (W / 2 - CAM.x * z)) / z, (P.tipScreen[1] - (H / 2 - CAM.y * z)) / z]; bx = lerp(fly[0], tw[0], land * (1 - leave)) + 600 * leave * leave; by = lerp(fly[1], tw[1] - 24, land * (1 - leave)) - 420 * leave; }
    const sitting = land > 0.95 && leave < 0.05;
    X.save(); applyCam(1); const glow = 0.55 + 0.2 * Math.sin(t * 3);
    if (sitting) { X.translate(bx, by); X.scale(1, 1); butterfly(0, 0, 1.25, t * 0.25, 0, '#2f8bff', '#d4f0ff', glow, 0.1); }
    else butterfly(bx, by, 1.35, t, 0, '#2f8bff', '#d4f0ff', glow);
    X.restore();
    applyCam(1); X.save(); X.globalCompositeOperation = 'lighter';
    for (let i = 0; i < 8; i++) { const u = ((t * 0.7 + i / 8) % 1); X.globalAlpha = 0.6 * (1 - u); star(bx - 30 + 60 * Math.sin(i * 2.1 + t), by + u * 70, 7, '#cfe9ff'); } X.restore();
    // music notes while she sings
    applyCam(1); [10.4, 11.1, 11.8, 12.9].forEach((w, i) => { const u = (t - w) / 2.2; if (u < 0 || u > 1) return; X.save(); X.globalAlpha = 1 - u; X.fillStyle = ['#1f86f0', '#3fb8ff', '#0b55b8', '#2f8bff'][i];
      X.font = '700 64px Fredoka, system-ui, sans-serif'; X.fillText(i % 2 ? '♫' : '♪', 760 + i * 50 + 40 * Math.sin(u * 6), 640 - u * 260); X.restore(); });
    motes(t, '220,240,255', 36); drawFg(L.fg, t); grade(0.35, 0.3, 0.38);
    screen();
    const bump = [11.1, 11.8, 12.9].reduce((a, w) => a + 0.12 * hop(t, w, 0.3), 0);
    if (t > 10.35) { X.save(); X.translate(1450, 330); X.scale(1 + bump, 1 + bump); X.translate(-1450, -330); colourWord('BLUE', t, 10.4, 1450, 330, 270); X.restore(); }
    burst(10.45, t, 1450, 330, 46, ['#1f86f0', '#ffffff', '#8fd0ff', '#ffd23f']);
  },
};

// =================================================================== 5. GREEN (forest)
SCN.green = {
  cam: [[0, 800, 600, 1.12], [2.4, 960, 630, 1.25], [9, 980, 640, 1.25], [11.4, 1090, 700, 1.18], [15.5, 1000, 700, 1.22], [19, 980, 680, 1.32]],
  build() { const R = rnd(15);
    const back = layer(); { const c = back.c;
      c.fillStyle = lgrad(c, 0, 0, 0, 800, [[0, '#cfeec0'], [1, '#86c27a']]); c.fillRect(-300, -300, W + 600, 1100);
      for (let i = 0; i < 18; i++) { const x = -260 + i * 140 + R() * 60, w = 30 + R() * 30; c.fillStyle = `rgba(${90 + R() * 30},${130 + R() * 30},${90},.5)`; c.fillRect(x, -300, w, 1000); }
      for (let i = 0; i < 40; i++) { const x = -300 + R() * (W + 600), y = -100 + R() * 450, r = 90 + R() * 120; c.fillStyle = rgrad(c, x, y, r, [[0, 'rgba(170,220,140,.9)'], [1, 'rgba(90,160,90,.9)']]); ell(c, x, y, r, r * 0.7); c.fill(); } }
    const mid = layer(); { const c = mid.c;
      const trunk = (x, w, col) => { c.fillStyle = lgrad(c, x - w, 0, x + w, 0, [[0, col[0]], [0.5, col[1]], [1, col[2]]]); c.beginPath(); c.moveTo(x - w * 1.5, 720); c.quadraticCurveTo(x - w, 400, x - w * 0.8, -300); c.lineTo(x + w * 0.8, -300); c.quadraticCurveTo(x + w, 400, x + w * 1.5, 720); c.fill();
        c.strokeStyle = 'rgba(40,25,10,.3)'; c.lineWidth = 4; for (let k = 0; k < 4; k++) { c.beginPath(); c.moveTo(x - w * 0.5 + k * w * 0.35, 700); c.quadraticCurveTo(x - w * 0.4 + k * w * 0.35 + 10, 300, x - w * 0.5 + k * w * 0.3, -300); c.stroke(); }
        for (let k = 0; k < 6; k++) { c.fillStyle = '#5fae45'; ell(c, x - w + R() * w * 2, 100 + R() * 500, 16, 9, R() * 3); c.fill(); } };
      [[180, 70], [520, 50], [1420, 56], [1760, 80], [-60, 90], [2000, 90]].forEach(([x, w]) => trunk(x, w, ['#8a5d36', '#6b4425', '#3f2614']));
      for (let i = 0; i < 26; i++) { const x = -300 + R() * (W + 600), y = -220 + R() * 300, r = 120 + R() * 110; c.fillStyle = 'rgba(20,70,30,.9)'; ell(c, x, y + r * 0.3, r, r * 0.7); c.fill(); c.fillStyle = rgrad(c, x, y, r, [[0, '#b8ec70'], [0.4, '#5fb848'], [1, '#2a6a30']]); ell(c, x, y, r, r * 0.72); c.fill(); }
      for (let i = 0; i < 16; i++) { const x = -300 + R() * (W + 600); if (Math.abs(x - 960) < 300) continue; const s = 0.9 + R() * 0.6;
        for (let k = 0; k < 9; k++) { const a = -PI / 2 + (k - 4) * 0.33; c.strokeStyle = k % 2 ? '#2f7a35' : '#4c9e42'; c.lineWidth = 12 * s; c.lineCap = 'round'; c.beginPath(); c.moveTo(x, 720); c.quadraticCurveTo(x + Math.cos(a) * 70 * s, 720 + Math.sin(a) * 100 * s, x + Math.cos(a) * 130 * s, 720 + Math.sin(a) * 80 * s + 40 * s); c.stroke(); } } }
    const ground = paintGround(R, { y0: 700, cols: ['#a6e07a', '#7ccb5a', '#3d8f3a'], grass: ['#3f9a3a', '#7fd35a'], blades: 900, nFlowers: 40, flowers: ['#ffffff', '#fff07a', '#bff0a0'], clear: [960, 300, 860],
      extra: (c, R) => { for (let i = 0; i < 40; i++) { const x = R() * W, y = 760 + R() * 360; for (let p = 0; p < 3; p++) { const a = p / 3 * TAU; c.fillStyle = '#4caf50'; ell(c, x + Math.cos(a) * 7, y + Math.sin(a) * 5, 7, 5, a); c.fill(); } } } });
    return { back: blurLayer(back, 6), mid: blurLayer(mid, 1), ground, fg: paintFg({ top: true }) }; },
  draw(t, L, T) {
    screen(); X.fillStyle = '#cfeec0'; X.fillRect(0, 0, W, H);
    drawLayer(L.back, 0.3); drawLayer(L.mid, 0.7);
    // soft light shafts through the canopy
    X.save(); applyCam(0.7); X.globalCompositeOperation = 'lighter';
    for (let i = 0; i < 6; i++) { const x = 300 + i * 280, al = 0.06 + 0.03 * Math.sin(t * 0.8 + i); X.fillStyle = lgrad(X, x, -100, x + 300, 900, [[0, `rgba(255,250,200,${al})`], [1, 'rgba(255,250,200,0)']]); X.beginPath(); X.moveTo(x, -100); X.lineTo(x + 70, -100); X.lineTo(x + 420, 900); X.lineTo(x + 250, 900); X.fill(); }
    X.restore();
    drawLayer(L.ground, 1);
    const P = newPose(t); P.x = 960; P.y = 960;
    if (t < 2.6) { const u = seg(t, 0.1, 2.4); P.x = lerp(380, 960, u); P.y = lerp(930, 960, u); P.s = lerp(0.82, 1, u); P.lookX = 0.7 * (1 - seg(t, 2.0, 2.5)); walkCycle(P, (t - 0.1) * PI / 0.36, bell(t, 0, 2.5, 0.06)); }
    const up = k => { P.lookY = lerp(P.lookY, -0.85, k); P.trunkRaise += 1.1 * k; P.headTilt -= 0.06 * k; P.eyeWide = Math.max(P.eyeWide, 0.6 * k); };
    const down = k => { P.lookY = lerp(P.lookY, 0.95, k); P.headBob += 12 * k; P.trunkCurl -= 0.2 * k; };
    up(bell(t, 2.5, 4.2, 0.2)); down(bell(t, 4.3, 6.1, 0.2));
    up(bell(t, 6.2, 7.3, 0.25)); down(bell(t, 7.3, 8.1, 0.25)); up(bell(t, 8.1, 9.3, 0.25));
    P.lookX += 0.4 * Math.sin(t * 1.2) * bell(t, 2.5, 9.3);
    // spin
    const sp = seg(t, 9.6, 11.0); if (sp > 0 && sp < 1) { P.spin = sp * 2 * TAU; P.lookX = Math.sin(P.spin) * 0.9; P.jumpH += 18 * Math.sin(sp * PI); P.earFlap += 0.4 * Math.sin(sp * PI); P.happy = 1; P.trunkWave += 0.4; }
    // roll on the grass and back
    const r1 = seg(t, 11.6, 13.4), r2 = seg(t, 13.6, 15.4);
    if (t > 11.5 && t < 15.5) { const ang = TAU * (r1 - r2); P.roll = ang; P.x = 960 + 330 * (r1 - r2); P.jumpH += 22 * (1 - Math.cos(ang)) / 2 + 70 * Math.abs(Math.sin(ang)); P.happy = 1; P.mouth = 0.5; P.legs = [12, 12, 10, 10]; P.earFlap += 0.3; }
    jump(P, t, 15.5, 60); P.happy = Math.max(P.happy, bell(t, 15.4, 17) > 0.4 ? 1 : 0);
    finishPose(P, T); applyCam(1); drawElly(P, t);
    // little grass flecks while rolling
    if (t > 11.6 && t < 15.6) { applyCam(1); const Rn = rnd(Math.floor(t * 8)); for (let i = 0; i < 10; i++) { X.fillStyle = i % 2 ? '#5fbf45' : '#9be06a'; ell(X, P.x + (Rn() - 0.5) * 220, P.y - Rn() * 120, 5, 10, Rn() * 3); X.fill(); } }
    // falling leaves
    applyCam(1.05); const Rl = rnd(5);
    for (let i = 0; i < 18; i++) { const sp2 = 40 + Rl() * 50, x0 = Rl() * 2200 - 140, y = ((Rl() * 1300 + t * sp2) % 1300) - 150, x = x0 + 60 * Math.sin(t * 1.2 + i), r = t * 2 + i;
      X.save(); X.translate(x, y); X.rotate(r); X.scale(1, Math.sin(t * 2.5 + i)); X.fillStyle = i % 3 ? '#5cbf43' : '#9be06a'; X.beginPath(); X.moveTo(-14, 0); X.quadraticCurveTo(0, -12, 14, 0); X.quadraticCurveTo(0, 12, -14, 0); X.fill(); X.restore(); }
    butterflies(t, 3, [500, 560, 420, 100], [BFLY[4], BFLY[3], BFLY[0]]); motes(t, '230,255,200', 36); drawFg(L.fg, t); grade(0.4, 0.2, 0.4);
    screen();
    label(t, 2.9, 4.3, 520, 240, 'TREES', '#178a24'); label(t, 4.6, 6.0, 1400, 860, 'GRASS', '#178a24');
    colourWord('GREEN', t, 9.1, 1440, 300, 250);
    burst(9.15, t, 1440, 300, 50, ['#2fbf3a', '#ffffff', '#94ec84', '#ffd23f']);
  },
};
