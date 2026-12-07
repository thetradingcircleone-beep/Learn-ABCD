// KiddieTour Ep 02 - shared helpers, Elly's rig (matched to the character sheet) and shared effects.
'use strict';
const W = 1920, H = 1080;
const PI = Math.PI, TAU = PI * 2;
let X = null;                                   // current drawing context (swapped for transitions)
const clamp = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x;
const lerp = (a, b, k) => a + (b - a) * k;
const sm = x => { x = clamp(x); return x * x * (3 - 2 * x); };
const seg = (t, a, b) => sm((t - a) / (b - a));
const bell = (t, a, b, e = 0.25) => seg(t, a, a + (b - a) * e) * (1 - seg(t, b - (b - a) * e, b));
const hop = (t, t0, d = 0.4) => Math.sin(clamp((t - t0) / d) * PI);
const elastic = x => { x = clamp(x); return x === 0 || x === 1 ? x : Math.pow(2, -10 * x) * Math.sin((x * 10 - 0.75) * TAU / 3) + 1; };
function rnd(seed) { let s = seed >>> 0; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296); }
function keys(t, k) {
  if (t <= k[0][0]) return k[0].slice(1);
  for (let i = 0; i < k.length - 1; i++) if (t < k[i + 1][0]) {
    const u = sm((t - k[i][0]) / (k[i + 1][0] - k[i][0]));
    return k[i].slice(1).map((v, j) => lerp(v, k[i + 1][j + 1], u));
  }
  return k[k.length - 1].slice(1);
}
function ell(c, x, y, rx, ry, rot = 0) { c.beginPath(); c.ellipse(x, y, Math.abs(rx), Math.abs(ry), rot, 0, TAU); }
function rgrad(c, x, y, r, stops, ox = -0.35, oy = -0.45) {
  const g = c.createRadialGradient(x + r * ox, y + r * oy, r * 0.05, x + r * ox * 0.4, y + r * oy * 0.4, r * 1.45);
  stops.forEach(([o, col]) => g.addColorStop(o, col)); return g;
}
function lgrad(c, x0, y0, x1, y1, stops) { const g = c.createLinearGradient(x0, y0, x1, y1); stops.forEach(([o, col]) => g.addColorStop(o, col)); return g; }
const MARGIN = 300;
function layer() { const o = document.createElement('canvas'); o.width = W + 2 * MARGIN; o.height = H + 2 * MARGIN; const c = o.getContext('2d'); c.translate(MARGIN, MARGIN); return { o, c, m: MARGIN }; }
function blurLayer(L, px) { const o = document.createElement('canvas'); o.width = L.o.width; o.height = L.o.height; const c = o.getContext('2d'); c.filter = `blur(${px}px)`; c.drawImage(L.o, 0, 0); return { o, c, m: L.m }; }

// ------------------------------------------------------------------ camera
let CAM = { x: 960, y: 540, z: 1 };
function applyCam(f) {
  const z = 1 + (CAM.z - 1) * f, cx = 960 + (CAM.x - 960) * f, cy = 540 + (CAM.y - 540) * f;
  X.setTransform(z, 0, 0, z, W / 2 - cx * z, H / 2 - cy * z);
}
function drawLayer(L, f, dx = 0, dy = 0) { applyCam(f); X.drawImage(L.o, -L.m + dx, -L.m + dy); }
function screen() { X.setTransform(1, 0, 0, 1, 0, 0); }

// ------------------------------------------------------------------ Elly's palette (from the character sheet)
const SK = { light: '#e3f1ff', mid: '#acd0f7', base: '#86b3ec', dark: '#5f8dd6', deep: '#4672bd', line: '#3d5f9e' };
const CAP = { y: '#ffd62e', yl: '#fff1a0', yd: '#e8a50f', b: '#2a6fe0', bl: '#6fa8ff', bd: '#163f94' };
const SKIN_STOPS = [[0, SK.light], [0.28, SK.mid], [0.6, SK.base], [1, SK.dark]];
const SKIN_DARK = [[0, SK.mid], [0.5, SK.base], [1, SK.deep]];
function shade(c, path, x, y, r, stops, rim = true, rimShift = 0.08) {
  c.fillStyle = rgrad(c, x, y, r, stops); path(); c.fill();
  if (rim) { c.save(); path(); c.clip(); c.translate(r * rimShift, r * rimShift * 0.6); c.strokeStyle = 'rgba(255,240,200,.32)'; c.lineWidth = r * 0.07; path(); c.stroke(); c.restore(); }
}
function starPath(c, x, y, r, rot = 0, inner = 0.45) {
  c.beginPath();
  for (let i = 0; i < 10; i++) { const rr = i % 2 ? r * inner : r, a = -PI / 2 + rot + i * PI / 5; c.lineTo(x + Math.cos(a) * rr, y + Math.sin(a) * rr); }
  c.closePath();
}
function blueStar(c, x, y, r, rot = 0) {
  starPath(c, x, y, r, rot); c.fillStyle = rgrad(c, x, y, r, [[0, '#7fb2ff'], [0.5, CAP.b], [1, CAP.bd]]); c.fill();
  c.lineJoin = 'round'; c.strokeStyle = 'rgba(20,50,120,.35)'; c.lineWidth = r * 0.08; c.stroke();
}

// ------------------------------------------------------------------ props Elly can hold
function drawApple(c, x, y, r, rot = 0) {
  c.save(); c.translate(x, y); c.rotate(rot);
  c.fillStyle = rgrad(c, 0, 0, r, [[0, '#ff9a8c'], [0.28, '#f2262c'], [0.75, '#b0101a'], [1, '#6e070d']]);
  c.beginPath(); c.moveTo(0, -r * 0.68); c.bezierCurveTo(r * 0.6, -r * 1.15, r * 1.25, -r * 0.6, r * 1.05, r * 0.2);
  c.bezierCurveTo(r * 0.92, r * 0.95, r * 0.35, r * 1.1, 0, r * 0.9); c.bezierCurveTo(-r * 0.35, r * 1.1, -r * 0.92, r * 0.95, -r * 1.05, r * 0.2);
  c.bezierCurveTo(-r * 1.25, -r * 0.6, -r * 0.6, -r * 1.15, 0, -r * 0.68); c.fill();
  c.strokeStyle = '#6b3d1f'; c.lineWidth = r * 0.13; c.lineCap = 'round'; c.beginPath(); c.moveTo(0, -r * 0.6); c.quadraticCurveTo(0, -r * 1.0, r * 0.14, -r * 1.2); c.stroke();
  c.fillStyle = '#4fb341'; c.beginPath(); c.moveTo(r * 0.08, -r * 0.98); c.quadraticCurveTo(r * 0.4, -r * 1.45, r * 0.85, -r * 1.2); c.quadraticCurveTo(r * 0.45, -r * 0.85, r * 0.08, -r * 0.98); c.fill();
  c.fillStyle = 'rgba(255,255,255,.85)'; ell(c, -r * 0.48, -r * 0.28, r * 0.15, r * 0.3, 0.35); c.fill();
  c.restore();
}
function drawOrange(c, x, y, r, rot = 0) {
  c.save(); c.translate(x, y); c.rotate(rot);
  c.fillStyle = rgrad(c, 0, 0, r, [[0, '#ffd08a'], [0.3, '#ff9a1f'], [0.8, '#e06a00'], [1, '#a84a00']]); ell(c, 0, 0, r, r * 0.95); c.fill();
  c.fillStyle = 'rgba(180,80,0,.25)'; const Rn = rnd(7); for (let i = 0; i < 26; i++) { const a = Rn() * TAU, d = Rn() * r * 0.85; ell(c, Math.cos(a) * d, Math.sin(a) * d, r * 0.03, r * 0.03); c.fill(); }
  c.fillStyle = '#5a3a1c'; ell(c, 0, -r * 0.9, r * 0.1, r * 0.07); c.fill();
  c.fillStyle = '#3fa63a'; c.beginPath(); c.moveTo(0, -r * 0.92); c.quadraticCurveTo(r * 0.45, -r * 1.45, r * 0.9, -r * 1.05); c.quadraticCurveTo(r * 0.4, -r * 0.8, 0, -r * 0.92); c.fill();
  c.fillStyle = 'rgba(255,255,255,.75)'; ell(c, -r * 0.42, -r * 0.35, r * 0.16, r * 0.26, 0.5); c.fill();
  c.restore();
}

// ------------------------------------------------------------------ Elly
function newPose(t) {
  return { x: 960, y: 960, s: 1, lean: 0, squash: 1 + 0.012 * Math.sin(t * 2.4), jumpH: 0, lookX: 0, lookY: 0.1, headTilt: 0, headBob: 0,
    blink: 0, happy: 0, eyeWide: 0, brow: 0, earFlap: 0.06 * Math.sin(t * 1.8), earL: 1, earR: 1, earFwd: 0,
    trunkRaise: 0, trunkCurl: 0, trunkWave: 0.12, trunkSide: 0, mouth: 0, mouthO: 0, legs: [0, 0, 0, 0], wave: 0, waveAng: 0,
    clap: 0, clapPh: 0, tailWag: 0.6, reach: 0, reachT: null, hold: null, spin: 0, roll: 0, capBounce: 0.25 * Math.sin(t * 2.2), alpha: 1 };
}
function walkCycle(P, ph, amt) {
  const s1 = Math.sin(ph);
  P.legs = P.legs.map((v, i) => v + [Math.max(0, s1) * 20, Math.max(0, -s1) * 20, Math.max(0, -s1) * 14, Math.max(0, s1) * 14][i] * amt);
  P.jumpH += Math.abs(s1) * 7 * amt; P.lean += s1 * 0.035 * amt; P.headBob -= Math.abs(Math.cos(ph)) * 4 * amt;
  P.earFlap += 0.08 * Math.sin(ph * 2) * amt; P.capBounce += 0.5 * Math.sin(ph * 2) * amt;
}
function danceMove(P, t, amt, beat) {
  if (amt <= 0) return;
  const ph = t / beat * PI;
  P.x += 36 * Math.sin(ph / 2) * amt; P.lean += 0.12 * Math.sin(ph / 2) * amt; P.jumpH += 20 * Math.abs(Math.sin(ph)) * amt;
  P.legs = P.legs.map((v, i) => v + Math.max(0, Math.sin(ph + (i % 2) * PI)) * 16 * amt);
  P.lookX += 0.3 * Math.sin(ph / 2) * amt; P.headTilt += 0.1 * Math.sin(ph / 2 + 0.6) * amt;
  P.trunkRaise += 0.3 * amt; P.trunkWave += 0.3 * amt; P.earFlap += 0.25 * Math.sin(ph) * amt;
  P.happy = Math.max(P.happy, Math.sin(ph / 4) > 0 ? amt : 0); P.mouth = Math.max(P.mouth, 0.35 * amt); P.tailWag = 1.6; P.squash += 0.04 * Math.sin(ph) * amt;
}
function jump(P, t, t0, h = 70, d = 0.6) {
  const u = (t - t0) / d;
  if (u > -0.25 && u < 0) P.squash -= 0.1 * Math.sin((u + 0.25) * 4 * PI / 2);      // crouch
  if (u >= 0 && u <= 1) { P.jumpH += h * Math.sin(u * PI); P.squash += 0.1 * Math.sin(u * PI) * (u < 0.5 ? 1 : 0.4); P.earFlap += 0.4 * Math.sin(u * PI); P.trunkRaise += 0.4 * Math.sin(u * PI); P.happy = Math.max(P.happy, 1); }
  if (u > 1 && u < 1.25) P.squash -= 0.12 * Math.sin((u - 1) * 4 * PI);              // land
}
function worldToHead(P, wx, wy) {
  let x = (wx - P.x) / P.s, y = (wy - P.y + P.jumpH * P.s) / P.s;
  let c = Math.cos(P.lean), s = Math.sin(P.lean); [x, y] = [x * c + y * s, -x * s + y * c];
  x *= Math.sqrt(P.squash); y = y / P.squash + 140;
  c = Math.cos(P.headTilt); s = Math.sin(P.headTilt); [x, y] = [x * c + y * s, -x * s + y * c];
  return [x, y - 140 - P.headBob];
}
let MOUTH = null;
function mouthAt(T) { if (!MOUTH) return 0; const f = T * 30, i = Math.floor(f), k = f - i; return lerp(MOUTH[i] || 0, MOUTH[i + 1] || 0, k); }

function drawElly(P, t) {
  const c = X;
  c.save();
  c.globalAlpha = P.alpha;
  c.translate(P.x, P.y);
  const sh = 1 / (1 + P.jumpH / 140);
  c.fillStyle = rgrad(c, 0, 0, 130 * P.s * sh, [[0, 'rgba(20,40,40,.42)'], [0.6, 'rgba(20,40,40,.18)'], [1, 'rgba(20,40,40,0)']], 0, 0);
  ell(c, 0, 0, 135 * P.s * sh, 26 * P.s * sh); c.fill();
  c.translate(0, -P.jumpH * P.s);
  c.scale(P.s, P.s);
  if (P.roll) { c.translate(0, -190); c.rotate(P.roll); c.translate(0, 190); }
  if (P.spin) { const k = Math.cos(P.spin); c.scale(Math.sign(k || 1) * Math.max(0.12, Math.abs(k)), 1); }
  c.rotate(P.lean);
  c.scale(1 / Math.sqrt(P.squash), P.squash);
  const lx = P.lookX, ly = P.lookY;
  const fx = lx * 24, fy = ly * 15;
  // ---- tail with navy tuft
  c.save(); c.translate(-70 + lx * 30, -80); c.rotate(-0.5 + 0.35 * Math.sin(t * 6 + 1) * P.tailWag);
  c.strokeStyle = SK.dark; c.lineWidth = 8; c.lineCap = 'round'; c.beginPath(); c.moveTo(0, 0); c.quadraticCurveTo(-30, 10, -38, 40); c.stroke();
  c.fillStyle = '#26306a'; c.beginPath(); c.moveTo(-34, 36); c.quadraticCurveTo(-58, 62, -44, 84); c.quadraticCurveTo(-36, 70, -32, 86); c.quadraticCurveTo(-24, 66, -26, 40); c.closePath(); c.fill();
  c.restore();
  // ---- back legs
  [[-1, P.legs[2]], [1, P.legs[3]]].forEach(([sd, lift]) => {
    c.save(); c.translate(sd * 76 - lx * 12, -lift);
    shade(c, () => { c.beginPath(); c.roundRect(-22, -78, 44, 74, [10, 10, 18, 18]); }, 0, -40, 50, SKIN_DARK, false);
    c.fillStyle = '#eef6fb'; [-12, 0, 12].forEach(n => { ell(c, n, -8, 6.5, 5.5); c.fill(); });
    c.restore();
  });
  // ---- body
  const body = () => ell(c, lx * 6, -102, 100, 80);
  shade(c, body, lx * 6, -102, 100, SKIN_STOPS);
  c.save(); body(); c.clip();
  c.fillStyle = 'rgba(240,250,255,.32)'; ell(c, lx * 10, -78, 55, 40); c.fill();
  c.fillStyle = 'rgba(30,50,110,.22)'; ell(c, fx * 0.6, -150, 92, 34); c.fill();
  c.restore();
  // ---- front legs
  const frontLeg = (sd, lift) => {
    c.save(); c.translate(sd * 44 + lx * 8, -lift);
    shade(c, () => { c.beginPath(); c.roundRect(-26, -100, 52, 97, [14, 14, 22, 22]); }, 0, -55, 55, SKIN_STOPS);
    c.fillStyle = 'rgba(30,50,110,.16)'; ell(c, 0, -4, 26, 6); c.fill();
    c.fillStyle = '#f6fafd'; [-15, 0, 15].forEach(n => { ell(c, n, -9, 8, 7); c.fill(); });
    c.fillStyle = 'rgba(255,255,255,.9)'; [-15, 0, 15].forEach(n => { ell(c, n - 2, -11, 3, 2); c.fill(); });
    c.restore();
  };
  if (P.clap <= 0.01) { frontLeg(-1, P.legs[0]); if (P.wave <= 0.01) frontLeg(1, P.legs[1]); }
  // ---- yellow bandana with blue stitching and a blue star
  c.save(); c.translate(lx * 10, 0);
  const band = () => { c.beginPath(); c.moveTo(-92, -168); c.quadraticCurveTo(0, -150, 92, -168); c.quadraticCurveTo(70, -110, lx * 8, -58); c.quadraticCurveTo(-70, -110, -92, -168); c.closePath(); };
  c.fillStyle = rgrad(c, -10, -140, 110, [[0, CAP.yl], [0.4, CAP.y], [1, CAP.yd]]); band(); c.fill();
  c.save(); band(); c.clip(); c.fillStyle = 'rgba(160,90,0,.18)'; ell(c, 40, -90, 70, 50); c.fill(); c.restore();
  c.setLineDash([7, 6]); c.strokeStyle = CAP.b; c.lineWidth = 2.6;
  c.beginPath(); c.moveTo(-80, -158); c.quadraticCurveTo(-60, -108, lx * 8, -70); c.quadraticCurveTo(60, -108, 80, -158); c.stroke(); c.setLineDash([]);
  blueStar(c, lx * 7, -92, 17, 0.1);
  c.restore();
  // ---- head group
  c.save();
  c.translate(0, -140); c.rotate(P.headTilt); c.translate(0, 140 + P.headBob);
  const ear = (sd) => {
    const scl = 1.12 * (1 + sd * lx * 0.16);
    c.save(); c.translate(sd * 82 - fx * 0.55, -238 + fy * 0.3);
    c.rotate(sd * (0.16 + P.earFlap * (sd < 0 ? P.earL : P.earR)));
    c.scale(sd * scl * (1 - 0.18 * Math.abs(P.earFwd)), scl);
    const outer = () => { c.beginPath(); c.moveTo(-4, -50); c.bezierCurveTo(72, -98, 156, -40, 142, 42); c.bezierCurveTo(134, 116, 60, 134, 20, 94); c.bezierCurveTo(0, 72, -8, 30, -4, -50); };
    shade(c, outer, 60, 10, 112, SKIN_STOPS, true, 0.05);
    const inner = () => { c.beginPath(); c.moveTo(10, -32); c.bezierCurveTo(66, -70, 128, -28, 120, 36); c.bezierCurveTo(114, 92, 62, 104, 32, 76); c.bezierCurveTo(16, 58, 6, 24, 10, -32); };
    c.fillStyle = rgrad(c, 64, 22, 82, [[0, '#ff8fae'], [0.5, '#ffa6c0'], [1, '#ffd0dd']], 0.1, 0.1); inner(); c.fill();
    c.fillStyle = 'rgba(40,60,120,.16)'; ell(c, 8, 20, 18, 60); c.fill();
    c.restore();
  };
  ear(-1); ear(1);
  const head = () => ell(c, fx * 0.25, -216, 114, 102);
  shade(c, head, fx * 0.25, -216, 114, SKIN_STOPS);
  // cheeks
  [-1, 1].forEach(sd => { c.fillStyle = rgrad(c, sd * 68 + fx * 0.85, -176 + fy, 34, [[0, 'rgba(255,130,170,.7)'], [0.6, 'rgba(255,150,180,.3)'], [1, 'rgba(255,150,180,0)']], 0, 0); ell(c, sd * 68 + fx * 0.85, -176 + fy, 36, 27); c.fill(); });
  // mouth
  const mx = fx * 1.05 + 10, my = -158 + fy;
  const mo = clamp(P.mouth), O = clamp(P.mouthO);
  if (mo + O > 0.05) {
    const mw = lerp(lerp(38, 50, mo), 30, O), mh = lerp(4 + 28 * mo, 34, O);
    c.fillStyle = '#7a1f3a'; c.beginPath(); c.moveTo(mx - mw, my - 4);
    c.bezierCurveTo(mx - mw * 0.9, my + mh * 1.2, mx + mw * 0.9, my + mh * 1.2, mx + mw, my - 4);
    c.quadraticCurveTo(mx, my + 4 - O * 10, mx - mw, my - 4); c.fill();
    c.save(); c.clip(); c.fillStyle = '#ff7f9c'; ell(c, mx, my + mh * 0.95, mw * 0.7, mh * 0.45); c.fill(); c.restore();
  } else {
    c.strokeStyle = SK.line; c.lineWidth = 4; c.lineCap = 'round';
    c.beginPath(); c.moveTo(mx - 42, my - 6); c.quadraticCurveTo(mx, my + 20, mx + 42, my - 6); c.stroke();
  }
  // eyes: big blue irises, sparkles, lashes
  const eyeS = 1 + 0.12 * P.eyeWide;
  [-1, 1].forEach(sd => {
    const ex = sd * 45 + fx * (sd * lx > 0 ? 0.85 : 1.05), ey = -218 + fy * 0.8, rx = 26 * eyeS * (1 - sd * lx * 0.08), ry = 33 * eyeS;
    if (P.happy > 0.5) {
      c.strokeStyle = '#1d2244'; c.lineWidth = 7; c.lineCap = 'round';
      c.beginPath(); c.moveTo(ex - rx * 0.9, ey + 6); c.quadraticCurveTo(ex, ey - ry * 0.9, ex + rx * 0.9, ey + 6); c.stroke();
      c.lineWidth = 3.5; c.beginPath(); c.moveTo(ex + sd * rx * 0.85, ey + 2); c.lineTo(ex + sd * rx * 1.25, ey - 8); c.stroke();
      return;
    }
    c.fillStyle = '#ffffff'; ell(c, ex, ey, rx + 3, ry + 3); c.fill();
    c.save(); ell(c, ex, ey, rx + 3, ry + 3); c.clip();
    const px = ex + lx * 6, py = ey + ly * 7;
    const ig = c.createRadialGradient(px, py + ry * 0.4, 2, px, py, ry * 1.05);
    ig.addColorStop(0, '#9fdcff'); ig.addColorStop(0.35, '#3d8fe6'); ig.addColorStop(0.75, '#1b4fa8'); ig.addColorStop(1, '#0e2a66');
    c.fillStyle = ig; ell(c, px, py, rx, ry); c.fill();
    c.fillStyle = '#08122e'; ell(c, px, py - 2, rx * 0.5, ry * 0.52); c.fill();
    c.fillStyle = '#fff'; ell(c, px - rx * 0.32, py - ry * 0.36, rx * 0.36, ry * 0.31); c.fill();
    ell(c, px + rx * 0.35, py + ry * 0.38, rx * 0.15, ry * 0.13); c.fill();
    c.fillStyle = 'rgba(255,255,255,.6)'; ell(c, px + rx * 0.15, py - ry * 0.55, rx * 0.08, ry * 0.07); c.fill();
    if (P.blink > 0.02) {
      const lidY = ey - ry - 6 + P.blink * (2 * ry + 12);
      c.fillStyle = SK.base; c.fillRect(ex - rx - 8, ey - ry - 10, 2 * rx + 16, lidY - (ey - ry - 10));
      c.strokeStyle = '#1d2244'; c.lineWidth = 4; c.beginPath(); c.moveTo(ex - rx - 6, lidY - 4); c.quadraticCurveTo(ex, lidY + 6, ex + rx + 6, lidY - 4); c.stroke();
    }
    c.restore();
    if (P.blink < 0.6) {
      c.strokeStyle = '#1d2244'; c.lineWidth = 4.5; c.lineCap = 'round';
      c.beginPath(); c.ellipse(ex, ey, rx + 4, ry + 4, 0, PI * 1.12, PI * 1.88); c.stroke();
      // lashes on the outer corner
      c.lineWidth = 3.5;
      for (let k = 0; k < 3; k++) { const a = sd > 0 ? PI * (1.78 + k * 0.08) : PI * (1.22 - k * 0.08), r0 = 1.0;
        const x0 = ex + Math.cos(a) * (rx + 4) * r0, y0 = ey + Math.sin(a) * (ry + 4) * r0;
        c.beginPath(); c.moveTo(x0, y0); c.lineTo(x0 + Math.cos(a) * 11 + sd * 4, y0 + Math.sin(a) * 11 - 2); c.stroke(); }
    }
    c.strokeStyle = '#2a3156'; c.lineWidth = 5.5; c.lineCap = 'round';
    const by = ey - ry - 18 - P.brow * 10;
    c.beginPath(); c.moveTo(ex - 15 - sd * 2, by + 3 - sd * P.brow * 2); c.quadraticCurveTo(ex, by - 6, ex + 15 + sd * 2, by + 3 + sd * P.brow * 2); c.stroke();
  });
  // trunk
  const N = 20, L = 136;
  const bx = fx * 1.12, by0 = -206 + fy;
  const tr = Math.min(1.25, P.trunkRaise);
  const a = PI / 2 + lx * 0.28 - tr * 0.75 - P.trunkSide;
  const bend = -0.75 - tr * 2.05 + P.trunkCurl * 0.5;
  const pts = [[bx, by0]];
  for (let i = 1; i <= N; i++) {
    const u = i / N;
    const ang = a + bend * Math.pow(u, 1.6) + P.trunkWave * Math.sin(t * 5 - i * 0.35) * u * 0.9 + 0.06 * Math.sin(t * 1.7 - i * 0.3) * u;
    const p = pts[i - 1]; pts.push([p[0] + Math.cos(ang) * L / N, p[1] + Math.sin(ang) * L / N]);
  }
  if (P.reach > 0 && P.reachT) {
    const T = P.reachT;
    for (let i = 1; i <= N; i++) { const u = i / N, w = P.reach * Math.pow(u, 0.6);
      const sx = lerp(bx, T[0], u) + 18 * Math.sin(u * PI), sy = lerp(by0, T[1], u);
      pts[i] = [lerp(pts[i][0], sx, w), lerp(pts[i][1], sy, w)]; }
  }
  const rad = i => 28 - 12 * (i / N);
  const Lp = [], Rp = [];
  pts.forEach((p, i) => {
    const q = pts[Math.min(N, i + 1)], o = pts[Math.max(0, i - 1)];
    const dx = q[0] - o[0], dy = q[1] - o[1], d = Math.hypot(dx, dy) || 1, nx = -dy / d, ny = dx / d, r = rad(i);
    Lp.push([p[0] + nx * r, p[1] + ny * r]); Rp.push([p[0] - nx * r, p[1] - ny * r]);
  });
  const tip = pts[N], tdir = Math.atan2(tip[1] - pts[N - 1][1], tip[0] - pts[N - 1][0]);
  const trunkPath = () => { c.beginPath(); c.moveTo(Lp[0][0], Lp[0][1] - 14); Lp.forEach(p => c.lineTo(p[0], p[1])); c.arc(tip[0], tip[1], rad(N), tdir + PI / 2, tdir - PI / 2, true); for (let i = N; i >= 0; i--) c.lineTo(Rp[i][0], Rp[i][1]); c.lineTo(Rp[0][0], Rp[0][1] - 14); c.closePath(); };
  const zz = P.s * CAM.z;
  c.save(); c.shadowColor = 'rgba(30,40,90,.28)'; c.shadowBlur = 14 * zz; c.shadowOffsetX = 7 * zz; c.shadowOffsetY = 8 * zz;
  c.fillStyle = rgrad(c, fx * 0.25, -216, 114, SKIN_STOPS); trunkPath(); c.fill(); c.restore();
  c.save(); trunkPath(); c.clip();
  c.lineCap = 'round'; c.lineJoin = 'round';
  const strokeOff = (off, col, w) => { c.strokeStyle = col; c.lineWidth = w; c.beginPath(); pts.forEach((p, i) => { const q = Lp[i], s = Rp[i]; const x = lerp(p[0], off < 0 ? q[0] : s[0], Math.abs(off)), y = lerp(p[1], off < 0 ? q[1] : s[1], Math.abs(off)); i ? c.lineTo(x, y) : c.moveTo(x, y - 14); }); c.stroke(); };
  strokeOff(0.95, 'rgba(50,80,150,.3)', 14);
  strokeOff(-0.45, 'rgba(240,250,255,.35)', 10);
  c.strokeStyle = 'rgba(60,90,160,.4)'; c.lineWidth = 2.4;
  for (let i = 4; i < N - 2; i += 2) { const l = Lp[i], r = Rp[i], p = pts[i + 1]; c.beginPath(); c.moveTo(l[0], l[1]); c.quadraticCurveTo(lerp(l[0], r[0], 0.5) + (p[0] - pts[i][0]) * 0.8, lerp(l[1], r[1], 0.5) + (p[1] - pts[i][1]) * 0.8, r[0], r[1]); c.stroke(); }
  c.restore();
  c.strokeStyle = 'rgba(55,85,155,.35)'; c.lineWidth = 2.2; c.beginPath(); Lp.forEach((p, i) => i > 1 && c.lineTo(p[0], p[1])); c.stroke(); c.beginPath(); Rp.forEach((p, i) => i > 1 && c.lineTo(p[0], p[1])); c.stroke();
  c.save(); c.translate(tip[0], tip[1]); c.rotate(tdir);
  c.fillStyle = SK.dark; ell(c, 2, 0, 6, rad(N) * 0.95); c.fill();
  c.fillStyle = '#2c3b6e'; ell(c, 3, -5, 3, 4.5); c.fill(); ell(c, 3, 5, 3, 4.5); c.fill();
  c.restore();
  { const m = c.getTransform(), hx = tip[0] + Math.cos(tdir) * 26, hy = tip[1] + Math.sin(tdir) * 26;
    P.tipScreen = [m.a * hx + m.c * hy + m.e, m.b * hx + m.d * hy + m.f]; }
  if (P.hold) {
    const hx = tip[0] + Math.cos(tdir) * 26, hy = tip[1] + Math.sin(tdir) * 26, wob = 0.15 * Math.sin(t * 3);
    if (P.hold === 'apple') drawApple(c, hx, hy, 28, wob); else if (P.hold === 'orange') drawOrange(c, hx, hy, 29, wob);
    c.save(); c.translate(tip[0], tip[1]); c.rotate(tdir);
    c.fillStyle = rgrad(c, 0, 0, 20, SKIN_STOPS); ell(c, 6, 0, 13, rad(N) * 1.05); c.fill();
    c.strokeStyle = 'rgba(55,85,155,.45)'; c.lineWidth = 2; c.beginPath(); c.ellipse(6, 0, 13, rad(N) * 1.05, 0, -PI / 2, PI / 2); c.stroke();
    c.restore();
  }
  // ---- baseball cap: blue crown panels, yellow front panel with a blue star, blue brim and button
  c.save(); c.translate(fx * 0.45, Math.min(0, fy) * 0.9 + Math.max(0, fy) * 0.3);
  c.translate(0, -290); c.rotate(-0.07 + lx * 0.06 + 0.03 * P.capBounce); c.translate(0, 290);
  const cb = P.capBounce || 0;
  c.fillStyle = 'rgba(20,40,100,.25)'; ell(c, 0, -276, 104, 16); c.fill();
  const crown = () => { c.beginPath(); c.moveTo(-108, -282); c.bezierCurveTo(-110, -360, -54, -392, 0, -392 - cb * 2); c.bezierCurveTo(54, -392, 110, -360, 108, -282); c.quadraticCurveTo(0, -266, -108, -282); c.closePath(); };
  c.fillStyle = rgrad(c, -20, -350, 130, [[0, CAP.bl], [0.45, CAP.b], [1, CAP.bd]]); crown(); c.fill();
  c.save(); crown(); c.clip();
  const ox = lx * 26;
  const front = () => { c.beginPath(); c.moveTo(ox - 66, -276); c.bezierCurveTo(ox - 72, -340, ox - 36, -390, ox, -392); c.bezierCurveTo(ox + 36, -390, ox + 72, -340, ox + 66, -276); c.closePath(); };
  c.fillStyle = rgrad(c, ox - 10, -345, 90, [[0, CAP.yl], [0.45, CAP.y], [1, CAP.yd]]); front(); c.fill();
  c.setLineDash([6, 5]); c.strokeStyle = 'rgba(20,60,150,.7)'; c.lineWidth = 2.4; c.beginPath(); c.moveTo(ox - 58, -282); c.bezierCurveTo(ox - 62, -336, ox - 32, -380, ox, -383); c.bezierCurveTo(ox + 32, -380, ox + 62, -336, ox + 58, -282); c.stroke(); c.setLineDash([]);
  blueStar(c, ox + 2, -330, 30, 0.08);
  c.fillStyle = lgrad(c, -110, 0, 110, 0, [[0, 'rgba(255,255,255,.22)'], [0.45, 'rgba(255,255,255,0)'], [1, 'rgba(10,20,80,.28)']]); c.fillRect(-120, -400, 240, 130);
  c.restore();
  c.fillStyle = CAP.bd; ell(c, ox * 0.4, -391 - cb * 2, 11, 7); c.fill();
  // brim (points forward and a little to her left, like the sheet)
  const bxo = 34 + lx * 46;
  const brim = () => { c.beginPath(); c.moveTo(-86 + bxo * 0.3, -284); c.bezierCurveTo(-60 + bxo, -262, 120 + bxo, -258, 150 + bxo, -282); c.bezierCurveTo(130 + bxo, -300, -20 + bxo * 0.6, -302, -86 + bxo * 0.3, -284); c.closePath(); };
  c.fillStyle = lgrad(c, 0, -300, 0, -262, [[0, CAP.bl], [0.5, CAP.b], [1, CAP.bd]]); brim(); c.fill();
  c.strokeStyle = 'rgba(255,255,255,.45)'; c.lineWidth = 2; c.setLineDash([6, 5]); c.beginPath(); c.moveTo(-60 + bxo * 0.4, -280); c.bezierCurveTo(-30 + bxo, -268, 110 + bxo, -266, 132 + bxo, -282); c.stroke(); c.setLineDash([]);
  c.restore();
  c.restore(); // head group
  // ---- waving leg
  if (P.wave > 0.01) {
    c.save(); c.translate(52 + lx * 8, -96); c.rotate(-P.waveAng);
    shade(c, () => { c.beginPath(); c.roundRect(-26, -6, 52, 96, [16, 16, 24, 24]); }, 0, 40, 55, SKIN_STOPS);
    const sole = Math.min(1, P.waveAng / 1.6);
    c.fillStyle = `rgba(232,238,248,${0.95 * sole})`; ell(c, 0, 86, 22, 9 * sole + 2); c.fill();
    c.fillStyle = '#f6fafd'; [-15, 0, 15].forEach(n => { ell(c, n, 82, 8, 7); c.fill(); });
    c.restore();
  }
  // ---- clapping front legs (foreshortened, feet meeting in front of the chest)
  if (P.clap > 0.01) {
    const open = 0.5 + 0.5 * Math.cos(P.clapPh);
    [-1, 1].forEach(sd => {
      const th = lerp(0, 2.15 - 0.4 * open, P.clap);
      c.save(); c.translate(sd * 44 + lx * 8, -98); c.rotate(-sd * th); c.scale(1, lerp(1, 0.8, P.clap));
      shade(c, () => { c.beginPath(); c.roundRect(-26, -6, 52, 96, [16, 16, 24, 24]); }, 0, 40, 55, SKIN_STOPS);
      c.fillStyle = 'rgba(232,238,248,.9)'; ell(c, 0, 86, 22, 9); c.fill();
      c.fillStyle = '#f6fafd'; [-15, 0, 15].forEach(n => { ell(c, n, 82, 8, 7); c.fill(); });
      c.restore();
    });
  }
  c.restore();
}

// ------------------------------------------------------------------ shared effects
function star(x, y, r, col) {
  if (r < 0.5) return;
  X.fillStyle = col; X.beginPath();
  for (let i = 0; i < 8; i++) { const rr = i % 2 ? r * 0.28 : r, a = i * PI / 4; X.lineTo(x + Math.cos(a) * rr, y + Math.sin(a) * rr); }
  X.fill();
}
const WORD = {
  RED: ['#ff7b7b', '#ef1d26', '#a80c15', '#5a0710'], ORANGE: ['#ffc070', '#ff8a00', '#cc5a00', '#6b2e00'],
  YELLOW: ['#fff59a', '#ffd400', '#f0a800', '#7a4b00'], GREEN: ['#94ec84', '#2fbf3a', '#168a24', '#0b4a14'],
  BLUE: ['#8fd0ff', '#1f86f0', '#0b55b8', '#082c6a'], PURPLE: ['#d3a8ff', '#9b4dea', '#6a22b5', '#36105f'],
  PINK: ['#ffc2dc', '#ff5fa2', '#d6307a', '#6e1040'],
};
function bigText(txt, x, y, size, k, pal = WORD.RED, rot = 0) {
  if (k <= 0.001) return;
  X.save(); X.translate(x, y); X.rotate(rot); X.scale(k, k);
  X.font = `700 ${size}px Fredoka, system-ui, sans-serif`; X.textAlign = 'center'; X.textBaseline = 'middle'; X.lineJoin = 'round';
  X.fillStyle = 'rgba(0,0,30,.28)'; X.fillText(txt, 8, 14);
  X.lineWidth = size * 0.2; X.strokeStyle = pal[3]; X.strokeText(txt, 0, 0);
  X.lineWidth = size * 0.11; X.strokeStyle = '#ffffff'; X.strokeText(txt, 0, 0);
  X.fillStyle = lgrad(X, 0, -size / 2, 0, size / 2, [[0, pal[0]], [0.5, pal[1]], [1, pal[2]]]); X.fillText(txt, 0, 0);
  X.globalAlpha = 0.35; X.fillStyle = '#fff'; X.save(); X.beginPath(); X.rect(-size * 4, -size * 0.55, size * 8, size * 0.3); X.clip(); X.fillText(txt, 0, 0); X.restore();
  X.restore();
}
function burst(t0, t, cx, cy, n = 40, cols = ['#ff3b3b', '#ffffff', '#ffd23f', '#3fb8ff', '#7be06a', '#ff7ab8']) {
  const u = t - t0; if (u < 0 || u > 1.6) return;
  const Rn = rnd(Math.floor(t0 * 100) + cx);
  for (let i = 0; i < n; i++) {
    const a = Rn() * TAU, v = 300 + Rn() * 500, x = cx + Math.cos(a) * v * u, y = cy + Math.sin(a) * v * u + 400 * u * u;
    X.globalAlpha = clamp(1.6 - u); const col = cols[i % cols.length];
    if (i % 3) { X.fillStyle = col; ell(X, x, y, 9, 9); X.fill(); } else star(x, y, 16, col);
  }
  X.globalAlpha = 1;
}
// pop-in word with a soft glow, bounces, optional exit
function colourWord(txt, t, t0, x, y, size, tOut = 1e9) {
  const k = elastic((t - t0) / 0.8) * (1 - seg(t, tOut, tOut + 0.4));
  if (k <= 0) return;
  const pal = WORD[txt.replace(/[^A-Z]/g, '')] || WORD.RED;
  X.save(); X.globalAlpha = 0.35 * k * (0.6 + 0.4 * Math.sin(t * 4));
  X.fillStyle = rgrad(X, x, y, size * 1.4, [[0, pal[1]], [1, 'rgba(255,255,255,0)']], 0, 0); ell(X, x, y, size * 1.8, size * 0.95); X.fill(); X.restore();
  bigText(txt, x, y + 10 * Math.sin((t - t0) * 3), size, k * (1 + 0.04 * Math.sin((t - t0) * 5)), pal);
}
function yourTurn(t, a, b, x, y, col) {
  const yt = seg(t, a, a + 0.4) * (1 - seg(t, b, b + 0.4));
  if (yt <= 0) return;
  X.save(); X.globalAlpha = yt; X.translate(x, y); X.scale(0.9 + 0.1 * yt, 0.9 + 0.1 * yt);
  X.fillStyle = '#ffffff'; X.beginPath(); X.roundRect(-200, -50, 400, 100, 50); X.fill(); X.strokeStyle = col; X.lineWidth = 7; X.stroke();
  X.font = '600 54px Fredoka, system-ui, sans-serif'; X.textAlign = 'center'; X.textBaseline = 'middle'; X.fillStyle = col; X.fillText('Your turn!', 0, 3);
  X.restore();
  for (let i = 0; i < 3; i++) { X.globalAlpha = yt * (Math.floor(t * 2.5) % 4 > i ? 1 : 0.2); X.fillStyle = col; ell(X, x - 40 + i * 40, y + 92, 11, 11); X.fill(); }
  X.globalAlpha = 1;
}
function label(t, t0, t1, x, y, txt, col, icon) {
  const k = elastic((t - t0) / 0.7) * (1 - seg(t, t1, t1 + 0.35));
  if (k <= 0) return;
  X.save(); X.translate(x, y); X.scale(k, k);
  X.font = '700 70px Fredoka, system-ui, sans-serif'; const w = X.measureText(txt).width + (icon ? 150 : 80);
  X.fillStyle = 'rgba(255,255,255,.93)'; X.beginPath(); X.roundRect(-w / 2, -62, w, 124, 62); X.fill(); X.strokeStyle = col; X.lineWidth = 7; X.stroke();
  X.textAlign = 'center'; X.textBaseline = 'middle'; X.fillStyle = col; X.fillText(txt, icon ? 40 : 0, 4);
  if (icon) icon(-w / 2 + 75, 0);
  X.restore();
}
function butterfly(x, y, s, t, ph, c1, c2, glow = 0, rot = 0) {
  const f = Math.abs(Math.sin(t * 15 + ph));
  X.save(); X.translate(x, y); X.rotate(rot + 0.25 * Math.sin(t * 1.3 + ph)); X.scale(s, s);
  if (glow > 0) { X.save(); X.globalCompositeOperation = 'lighter'; X.globalAlpha = glow; X.fillStyle = rgrad(X, 0, 0, 60, [[0, c2], [0.4, c1], [1, 'rgba(0,0,0,0)']], 0, 0); ell(X, 0, 0, 70, 60); X.fill(); X.restore(); }
  [-1, 1].forEach(sd => {
    X.save(); X.scale(sd * (0.25 + 0.75 * f), 1);
    const g = X.createRadialGradient(8, -8, 2, 12, -6, 26); g.addColorStop(0, c2); g.addColorStop(1, c1);
    X.fillStyle = g; ell(X, 14, -10, 18, 14, -0.4); X.fill(); ell(X, 11, 9, 11, 9, 0.5); X.fill();
    X.fillStyle = 'rgba(255,255,255,.75)'; ell(X, 16, -12, 4, 3); X.fill(); ell(X, 12, 9, 2.5, 2); X.fill();
    X.restore();
  });
  X.fillStyle = '#3b2a3f'; ell(X, 0, 0, 3, 12); X.fill();
  X.strokeStyle = '#3b2a3f'; X.lineWidth = 1.5; X.beginPath(); X.moveTo(0, -10); X.lineTo(-6, -20); X.moveTo(0, -10); X.lineTo(6, -20); X.stroke();
  X.restore();
}
const BFLY = [['#ff7aa8', '#ffd1e1'], ['#ffb43f', '#fff0b0'], ['#9b6bff', '#e3d4ff'], ['#3fb8ff', '#d4f0ff'], ['#ffe14d', '#fffbd8'], ['#ff6f5a', '#ffd6c9']];
function butterflies(t, n = 6, area = [300, 560, 260, 120], pal = BFLY) {
  applyCam(1);
  for (let i = 0; i < n; i++) {
    const [c1, c2] = pal[i % pal.length], s = 0.7 + (i % 3) * 0.2;
    const x = area[0] + i * area[2] + 160 * Math.sin(t * (0.35 + i * 0.07) + i * 2) + 20 * t * (i % 2 ? 1 : -0.4);
    const y = area[1] + area[3] * Math.sin(t * (0.5 + i * 0.05) + i) + 40 * Math.sin(t * 2.1 + i);
    butterfly(x, y, s, t, i * 1.3, c1, c2);
  }
}
function motes(t, col = '255,240,190', n = 46) {
  applyCam(1.1); X.save(); X.globalCompositeOperation = 'lighter';
  const R = rnd(3);
  for (let i = 0; i < n; i++) {
    const x = R() * 2200 - 140 + 20 * Math.sin(t * 0.5 + i), y = ((R() * 1100 - t * (6 + R() * 10)) % 1100 + 1100) % 1100, r = 2 + R() * 5;
    const a = 0.25 + 0.25 * Math.sin(t * 2 + i);
    X.fillStyle = rgrad(X, x, y, r * 3, [[0, `rgba(${col},${a})`], [1, `rgba(${col},0)`]], 0, 0); ell(X, x, y, r * 3, r * 3); X.fill();
  }
  X.restore();
}
function grade(warm = 0.55, cool = 0.25, vig = 0.4) {
  screen();
  X.save(); X.globalCompositeOperation = 'soft-light';
  X.fillStyle = lgrad(X, 0, 0, W, H, [[0, `rgba(255,210,130,${warm})`], [1, `rgba(120,170,255,${cool})`]]); X.fillRect(0, 0, W, H); X.restore();
  X.fillStyle = (() => { const g = X.createRadialGradient(W / 2, H / 2, H * 0.45, W / 2, H / 2, H * 1.05); g.addColorStop(0, 'rgba(20,30,40,0)'); g.addColorStop(1, `rgba(20,30,40,${vig})`); return g; })();
  X.fillRect(0, 0, W, H);
}
// sky with a sun; pal = [top, mid, low, horizon]
function skyGrad(pal) { screen(); X.fillStyle = lgrad(X, 0, 0, 0, H, [[0, pal[0]], [0.38, pal[1]], [0.58, pal[2]], [1, pal[3]]]); X.fillRect(0, 0, W, H); }
function sun(sx, sy, r = 62, k = 1) {
  applyCam(0.15);
  const sg = X.createRadialGradient(sx, sy, 10, sx, sy, 700 * k);
  sg.addColorStop(0, 'rgba(255,250,225,1)'); sg.addColorStop(0.08, 'rgba(255,240,180,.9)'); sg.addColorStop(0.3, 'rgba(255,215,140,.3)'); sg.addColorStop(1, 'rgba(255,200,130,0)');
  X.fillStyle = sg; X.fillRect(sx - 800, sy - 800, 1600, 1600);
  X.fillStyle = '#fffbea'; ell(X, sx, sy, r, r); X.fill();
}
function godRays(t, sx, sy, k = 1) {
  X.save(); applyCam(0.15); X.globalCompositeOperation = 'lighter';
  for (let i = 0; i < 9; i++) {
    const a = 0.35 + i * 0.3 + 0.02 * Math.sin(t * 0.4 + i), len = 2400, w = 0.035 + 0.02 * Math.sin(i * 3.1);
    const al = (0.05 + 0.03 * Math.sin(t * 0.7 + i * 1.3)) * k;
    X.fillStyle = lgrad(X, sx, sy, sx + Math.cos(a) * len, sy + Math.sin(a) * len, [[0, `rgba(255,230,160,${al})`], [1, 'rgba(255,230,160,0)']]);
    X.beginPath(); X.moveTo(sx, sy); X.lineTo(sx + Math.cos(a - w) * len, sy + Math.sin(a - w) * len); X.lineTo(sx + Math.cos(a + w) * len, sy + Math.sin(a + w) * len); X.fill();
  }
  X.restore();
}
function clouds(t, list, tint = 'rgba(255,236,230,.9)', base = 'rgba(214,228,255,.85)', f = 0.2) {
  applyCam(f);
  list.forEach(([x, y, s], i) => {
    x += t * (6 + i * 2);
    [[0, 0, 70], [60, -25, 60], [120, 0, 65], [-60, 10, 50], [180, 15, 45]].forEach(([px, py, r]) => {
      X.fillStyle = lgrad(X, 0, y + (py - r) * s, 0, y + (py + r) * s, [[0, 'rgba(255,255,255,.96)'], [0.65, tint], [1, base]]);
      ell(X, x + px * s, y + py * s, r * s, r * 0.75 * s); X.fill();
    });
  });
}
// the KiddieTour rainbow: red, orange, yellow, green, blue, purple, pink (outer -> inner)
const RB = ['#ff4f5e', '#ff9f1c', '#ffd21f', '#3ccf4e', '#2f9bff', '#9b5de5', '#ff7ab8'];
function rainbowArc(cx, cy, r0, bw, alpha, p = 1, glow = null, startA = PI * 1.02, span = PI * 0.96) {
  if (p <= 0 || alpha <= 0) return;
  X.save(); X.globalAlpha = alpha; X.lineCap = 'butt';
  const a0 = startA, a1 = a0 + span * p;
  X.shadowColor = 'rgba(255,255,255,.7)'; X.shadowBlur = bw * 1.2;
  RB.forEach((col, i) => { X.strokeStyle = col; X.lineWidth = bw + 1; X.beginPath(); X.arc(cx, cy, r0 + (6 - i) * bw, a0, a1); X.stroke(); });
  X.shadowBlur = 0;
  if (glow) glow.forEach((g, i) => { if (g <= 0) return; X.globalAlpha = alpha * g * 0.7; X.globalCompositeOperation = 'lighter'; X.strokeStyle = '#ffffff'; X.lineWidth = bw * 0.6; X.beginPath(); X.arc(cx, cy, r0 + (6 - i) * bw, a0, a1); X.stroke(); X.globalCompositeOperation = 'source-over'; });
  X.globalAlpha = alpha * 0.18; X.strokeStyle = '#ffffff'; X.lineWidth = bw * 2.5; X.beginPath(); X.arc(cx, cy, r0 - bw * 1.4, a0, a1); X.stroke();
  X.restore();
}
function logo(x, y, s, k = 1) {
  if (k <= 0.001) return;
  X.save(); X.translate(x, y); X.scale(s * k, s * k);
  rainbowArcLocal();
  const txt = 'KiddieTour', cols = ['#ff4f5e', '#ff9f1c', '#ffd21f', '#3ccf4e', '#2f9bff', '#9b5de5', '#ff7ab8', '#ff4f5e', '#ff9f1c', '#3ccf4e'];
  X.font = '700 130px Fredoka, system-ui, sans-serif'; X.textBaseline = 'middle'; X.lineJoin = 'round';
  let w = X.measureText(txt).width, cx = -w / 2;
  [...txt].forEach((ch, i) => {
    const cw = X.measureText(ch).width, yy = 8 * Math.sin(i * 0.9);
    X.lineWidth = 30; X.strokeStyle = '#1c3d8f'; X.strokeText(ch, cx, yy);
    X.lineWidth = 16; X.strokeStyle = '#ffffff'; X.strokeText(ch, cx, yy);
    X.fillStyle = lgrad(X, 0, yy - 60, 0, yy + 60, [[0, '#ffffff'], [0.25, cols[i]], [1, cols[i]]]); X.fillText(ch, cx, yy);
    cx += cw;
  });
  X.restore();
  function rainbowArcLocal() { X.save(); X.lineCap = 'round'; RB.forEach((col, i) => { X.strokeStyle = col; X.lineWidth = 13; X.beginPath(); X.arc(0, 30, 250 - i * 12, PI * 1.12, PI * 1.88); X.stroke(); }); X.restore();
    [[-200, -150], [0, -235], [200, -150]].forEach(([sx, sy], i) => { X.save(); starPath(X, sx, sy, 28, 0.1 * i); X.fillStyle = '#ffd62e'; X.fill(); X.strokeStyle = '#ffffff'; X.lineWidth = 6; X.stroke(); X.restore(); }); }
}
