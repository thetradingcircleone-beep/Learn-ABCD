// KiddieTour Ep 02 - scenes 6-10 + the frame loop (scene switching, rainbow iris transitions).
'use strict';

// =================================================================== 6. ORANGE
const OTREE = (() => { const R = rnd(61), blobs = [], fruit = [];
  for (let i = 0; i < 30; i++) { const a = R() * TAU, d = Math.sqrt(R()); blobs.push([1290 + Math.cos(a) * d * 230, 430 + Math.sin(a) * d * 120, 60 + R() * 50]); }
  blobs.sort((p, q) => p[1] - q[1]);
  for (let i = 0; i < 12; i++) { const a = R() * PI * 1.2 - 0.1, d = 0.35 + 0.6 * R(); fruit.push([1290 + Math.cos(a) * d * 230, 450 + Math.sin(a) * d * 110, 20 + R() * 5, R() * 6]); }
  return { blobs, fruit }; })();
const ORANGE_AT = [1110, 600];
SCN.orange = {
  cam: [[0, 900, 560, 1.1], [2.0, 1060, 620, 1.28], [4.2, 1010, 660, 1.35], [8.3, 1000, 640, 1.25], [13, 990, 650, 1.32]],
  build() { const R = rnd(16);
    return { hills: paintHills(R, [[560, '#c4dcae', 26], [600, '#a6cc8e', 34], [640, '#8cc072', 44]], 'rgba(255,245,220,.4)'), mid: paintJungle(R, [900, 1500]),
      ground: paintGround(R, { flowers: ['#ff9f4a', '#ffd23f', '#ffffff', '#ff7aa8'], clear: [1000, 300, 880], path: [[-300, 900], [200, 920], [600, 960], [1000, 975], [1400, 990], [1800, 960], [2200, 940]] }), fg: paintFg({}) }; },
  draw(t, L, T) {
    skyGrad(['#56a8ee', '#9bd2ff', '#d6efff', '#fff0d0']); sun(380, 220); clouds(t, DAY_CLOUDS);
    drawLayer(L.hills, 0.4); drawLayer(L.mid, 0.7); godRays(t, 380, 220, 0.6); drawLayer(L.ground, 1);
    // little orange tree
    applyCam(1); const c = X;
    c.fillStyle = 'rgba(30,60,20,.3)'; ell(c, 1290, 742, 200, 30); c.fill();
    c.fillStyle = lgrad(c, 1260, 0, 1320, 0, [[0, '#a8744a'], [0.5, '#7e5130'], [1, '#4b2e19']]); c.beginPath(); c.moveTo(1240, 745); c.quadraticCurveTo(1270, 640, 1272, 470); c.lineTo(1308, 470); c.quadraticCurveTo(1310, 640, 1340, 745); c.fill();
    c.strokeStyle = '#7e5130'; c.lineWidth = 16; c.lineCap = 'round'; c.beginPath(); c.moveTo(1285, 560); c.quadraticCurveTo(1200, 540, ORANGE_AT[0] + 10, ORANGE_AT[1] - 60); c.stroke();
    OTREE.blobs.forEach(([bx, by, r]) => { c.fillStyle = '#21522c'; ell(c, bx, by + r * 0.25, r, r * 0.82); c.fill(); });
    OTREE.blobs.forEach(([bx, by, r]) => { const dx = 3 * Math.sin(t * 0.8 + by * 0.02); c.fillStyle = rgrad(c, bx + dx, by, r, [[0, '#d9f58a'], [0.35, '#6dbb4a'], [0.8, '#2f7a36'], [1, '#1f5528']]); ell(c, bx + dx, by, r, r * 0.8); c.fill(); });
    OTREE.fruit.forEach(([ax, ay, r, ph]) => drawOrange(c, ax, ay + 2 * Math.sin(t * 1.5 + ph), r, 0.1 * Math.sin(t * 1.4 + ph)));
    const GRAB = 3.4, P = newPose(t); P.x = 1000; P.y = 965; P.hold = t >= GRAB ? 'orange' : null;
    if (t < 2.2) { const u = seg(t, 0.1, 2.0); P.x = lerp(480, 1000, u); P.y = lerp(925, 965, u); P.s = lerp(0.85, 1, u); P.lookX = 0.8; walkCycle(P, (t - 0.1) * PI / 0.36, bell(t, 0, 2.1, 0.06)); }
    const look = bell(t, 1.9, 3.8, 0.2); P.lookX = lerp(P.lookX, 0.7, look); P.lookY = lerp(P.lookY, -0.6, look); P.eyeWide = Math.max(P.eyeWide, look * 0.6);
    P.reach = seg(t, 2.3, 3.2) * (1 - seg(t, GRAB + 0.05, 4.1)); P.jumpH += 22 * bell(t, 2.6, 3.6, 0.4); P.squash += 0.05 * bell(t, 2.6, 3.6);
    const show = seg(t, 3.5, 4.4) * (1 - seg(t, 8.6, 9.2)); P.trunkRaise += 0.6 * show; P.trunkCurl += 0.05 * show; P.trunkSide += 0.5 * show;
    P.lookX = lerp(P.lookX, -0.2, seg(t, 3.6, 4.2)); P.lookY = lerp(P.lookY, -0.5 * show, seg(t, 3.6, 4.2));
    P.happy = Math.max(P.happy, bell(t, 4.3, 5.0) > 0.5 ? 1 : 0); P.eyeWide = Math.max(P.eyeWide, bell(t, 4.4, 6.4) * 0.8); P.jumpH += 20 * hop(t, 4.4, 0.35);
    P.headTilt += 0.08 * bell(t, 6.8, 8.4); P.lookY = lerp(P.lookY, 0.2, seg(t, 6.6, 7));
    jump(P, t, 9.2, 60); P.happy = Math.max(P.happy, bell(t, 9.1, 10.4) > 0.4 ? 1 : 0);
    const sway = seg(t, 10, 10.5); P.lean += 0.06 * Math.sin((t - 10) * 2.4) * sway; P.headTilt += 0.06 * Math.sin((t - 10) * 2.4 + 1) * sway;
    finishPose(P, T); P.reachT = worldToHead(P, ORANGE_AT[0], ORANGE_AT[1]);
    applyCam(1); drawElly(P, t);
    if (t < GRAB) { applyCam(1); c.strokeStyle = '#5b3a1c'; c.lineWidth = 3; c.beginPath(); c.moveTo(ORANGE_AT[0], ORANGE_AT[1] - 50); c.lineTo(ORANGE_AT[0], ORANGE_AT[1] - 28); c.stroke(); drawOrange(c, ORANGE_AT[0], ORANGE_AT[1], 30, 0.1 * Math.sin(t * 2)); sparkleAt(t, ORANGE_AT[0], ORANGE_AT[1], 50); }
    else if (P.tipScreen && t < 9) { screen(); sparkleAt(t, P.tipScreen[0], P.tipScreen[1], 60 * CAM.z, 4, 14); }
    butterflies(t, 4, [200, 520, 420, 110], [BFLY[1], BFLY[5], BFLY[4], BFLY[0]]); motes(t); drawFg(L.fg, t); grade(0.5, 0.22);
    screen();
    label(t, 4.6, 6.7, 520, 250, 'ORANGE', '#cc5a00', (x, y) => drawOrange(X, x, y + 4, 42));
    colourWord('ORANGE', t, 8.5, 560, 300, 230);
    burst(8.55, t, 560, 300, 50, ['#ff8a00', '#ffffff', '#ffc070', '#ffd23f']);
  },
};

// =================================================================== 7. PURPLE (lavender field)
function lavender(c, x, y, h, s, rot, R) {
  const n = 7;
  for (let k = 0; k < n; k++) {
    const a = rot + (k - (n - 1) / 2) * 0.12, len = h * (0.75 + 0.25 * Math.sin(k * 1.7 + x));
    const ex = x + Math.sin(a) * len, ey = y - Math.cos(a) * len;
    c.strokeStyle = '#5f8f4a'; c.lineWidth = 3 * s; c.beginPath(); c.moveTo(x, y); c.lineTo(ex, ey); c.stroke();
    for (let j = 0; j < 7; j++) { const u = 0.55 + j * 0.065, px = lerp(x, ex, u), py = lerp(y, ey, u), r = (7 - j * 0.5) * s;
      c.fillStyle = j % 2 ? '#a874e8' : '#8a4fd6'; ell(c, px - 3 * s, py, r, r * 1.2); c.fill(); ell(c, px + 3 * s, py - 3 * s, r, r * 1.2); c.fill();
      c.fillStyle = 'rgba(230,210,255,.6)'; ell(c, px - 4 * s, py - 2 * s, r * 0.35, r * 0.4); c.fill(); }
  }
}
const LAVF = (() => { const R = rnd(71), f = []; [[1050, 1.25], [1150, 1.4]].forEach(([y, s]) => { for (let x = -100; x < 2100; x += 150 + R() * 40) { if (Math.abs(x - 960) < 200 && y < 1100) continue; f.push([x, y + R() * 30, 170 * s, s, R() * 6]); } }); return f; })();
SCN.purple = {
  cam: [[0, 960, 520, 1.1], [1.0, 1050, 760, 1.5], [3.6, 990, 700, 1.3], [12, 990, 690, 1.35]],
  build() { const R = rnd(17);
    const hills = paintHills(R, [[560, '#c7b8e6', 26], [596, '#a99cd8', 34], [630, '#9ab88a', 40]], 'rgba(255,230,250,.5)');
    const field = layer(); { const c = field.c;
      c.fillStyle = lgrad(c, 0, 620, 0, H + 300, [[0, '#9fc07a'], [0.3, '#7aa85e'], [1, '#4f7d3c']]); c.fillRect(-300, 630, W + 600, H);
      const vx = 960, vy = 560;
      for (let row = 0; row < 26; row++) { const ang = (row / 25 - 0.5) * 2.9; const dx = Math.tan(ang * 0.55);
        for (let d = 0; d < 1; d += 0.018) { const y = vy + Math.pow(d, 1.6) * 900 + 70; if (y < 640) continue; const x = vx + dx * (y - vy) * 1.9; if (x < -320 || x > W + 320) continue;
          const s = 0.15 + Math.pow(d, 1.6) * 1.2; if (Math.abs(x - 960) < 250 && y > 880) continue; lavender(c, x, y, 120 * s, s, (R() - 0.5) * 0.2, R); } } }
    return { hills, field, fg: paintFg({ vines: false }) }; },
  draw(t, L, T) {
    skyGrad(['#7b9cf0', '#c4b8ff', '#ffd2ec', '#ffe7cf']); sun(1520, 260, 60, 0.8); clouds(t, DAY_CLOUDS, 'rgba(240,220,255,.9)', 'rgba(220,190,255,.85)');
    drawLayer(L.hills, 0.4); godRays(t, 1520, 260, 0.6); drawLayer(L.field, 1);
    const P = newPose(t); P.x = 960; P.y = 975;
    const sniff = bell(t, 1.1, 3.3, 0.3); P.reach = 0.85 * sniff; P.happy = Math.max(P.happy, bell(t, 1.4, 3.3) > 0.4 ? 1 : 0); P.squash += 0.06 * bell(t, 1.6, 2.6); P.headBob += 14 * sniff; P.earFlap += 0.15 * bell(t, 2.4, 3.2);
    P.lookY = lerp(P.lookY, 0.6, sniff); P.lookX = lerp(P.lookX, 0.4, sniff);
    const tk = bell(t, 3.8, 6.3, 0.15); P.trunkRaise += 0.55 * tk; P.trunkSide += 0.5 * Math.sin((t - 3.8) * 1.4) * tk; P.lookX = lerp(P.lookX, 0.5 * Math.sin((t - 3.8) * 1.4), tk); P.eyeWide = Math.max(P.eyeWide, 0.5 * tk);
    jump(P, t, 7.0, 45);
    const sway = seg(t, 7.6, 8.2); P.lean += 0.07 * Math.sin((t - 7.6) * 2.2) * sway; P.headTilt += 0.07 * Math.sin((t - 7.6) * 2.2 + 1) * sway; P.happy = Math.max(P.happy, Math.sin((t - 7.6) * 1.1) > 0.6 && sway > 0.5 ? 1 : 0);
    finishPose(P, T); P.reachT = worldToHead(P, 1190, 905);
    applyCam(1); drawElly(P, t);
    applyCam(1); const Rf = rnd(4); LAVF.forEach(([x, y, h, s, ph]) => lavender(X, x, y, h, s, 0.08 * Math.sin(t * 1.3 + ph), Rf));
    // floating lavender petals
    applyCam(1.05); const Rp = rnd(6);
    for (let i = 0; i < 26; i++) { const x = ((Rp() * 2300 + t * (30 + Rp() * 30)) % 2300) - 200, y = 200 + Rp() * 800 + 40 * Math.sin(t + i); X.save(); X.translate(x, y); X.rotate(t * 2 + i); X.fillStyle = i % 2 ? 'rgba(170,110,240,.85)' : 'rgba(210,170,255,.85)'; ell(X, 0, 0, 7, 4); X.fill(); X.restore(); }
    motes(t, '240,220,255', 36); drawFg(L.fg, t); grade(0.35, 0.3, 0.38);
    screen(); colourWord('PURPLE', t, 7.0, 1440, 320, 230);
    burst(7.05, t, 1440, 320, 50, ['#9b4dea', '#ffffff', '#d3a8ff', '#ffd23f']);
  },
};

// =================================================================== 8. PINK (pink butterflies)
const PINKB = [['#ff5fa2', '#ffd6e8'], ['#ff8cc0', '#fff0f6'], ['#ff3f8e', '#ffc2dc'], ['#ffa6cf', '#ffffff']];
SCN.pink = {
  cam: [[0, 960, 560, 1.15], [2.5, 960, 640, 1.3], [11, 960, 640, 1.38]],
  build() { const R = rnd(18);
    const mid = layer(); { const c = mid.c;
      for (let x = -300; x < W + 300; x += 38) { const r = 40 + R() * 40, y = 650 + R() * 20; c.fillStyle = rgrad(c, x, y, r, [[0, '#a6dc78'], [0.5, '#5aa64c'], [1, '#337a3a']]); ell(c, x, y, r, r * 0.8); c.fill(); }
      [[150, 700, 300, 1.0], [520, 690, 240, 0.75], [1400, 690, 260, 0.8], [1780, 700, 320, 1.05]].forEach(a => roundTree(c, R, ...a, [[0, '#fff0f6'], [0.35, '#ffb3d1'], [0.8, '#f07ab0'], [1, '#c44d88']])); }
    return { hills: paintHills(R, [[560, '#bfd8c8', 26], [600, '#a3cba8', 34], [640, '#8cc08a', 44]], 'rgba(255,240,250,.45)'), mid: blurLayer(mid, 1.2),
      ground: paintGround(R, { flowers: ['#ff7ab8', '#ffb3d1', '#ffffff', '#ff5fa2'], nFlowers: 120, clear: [960, 260, 880] }), fg: paintFg({}) }; },
  draw(t, L, T) {
    skyGrad(['#5aa9ee', '#a8d6ff', '#ffe0ee', '#fff1e0']); sun(420, 220); clouds(t, DAY_CLOUDS, 'rgba(255,230,240,.9)', 'rgba(255,200,225,.85)');
    drawLayer(L.hills, 0.4); drawLayer(L.mid, 0.7); godRays(t, 420, 220, 0.5); drawLayer(L.ground, 1);
    // falling blossom petals behind
    applyCam(0.9); const Rb = rnd(9);
    for (let i = 0; i < 20; i++) { const x = ((Rb() * 2300 + t * 25) % 2300) - 200, y = ((Rb() * 1100 + t * (40 + Rb() * 30)) % 1100); X.save(); X.translate(x, y); X.rotate(t + i); X.fillStyle = 'rgba(255,170,205,.8)'; ell(X, 0, 0, 8, 5); X.fill(); X.restore(); }
    const P = newPose(t); P.x = 960; P.y = 965;
    P.lookX = 0.7 * Math.sin(t * 1.6) * (1 - seg(t, 2.4, 2.8)); P.lookY = -0.3 * (1 - seg(t, 2.4, 2.8)); P.eyeWide = Math.max(P.eyeWide, bell(t, 0.3, 2.8) * 0.8); P.brow = bell(t, 0.3, 3);
    P.clap = seg(t, 2.45, 2.75) * (1 - seg(t, 5.5, 5.9)); P.clapPh = (t - 2.6) / (BEAT / 1.5) * TAU + PI; P.jumpH += 8 * Math.abs(Math.sin((t - 2.6) / (BEAT / 1.5) * PI)) * P.clap;
    P.happy = Math.max(P.happy, bell(t, 5.2, 6.2) > 0.4 ? 1 : 0); jump(P, t, 5.6, 50);
    const bnc = seg(t, 6.2, 6.6); P.jumpH += 12 * Math.abs(Math.sin((T / BEAT) * PI)) * bnc; P.lean += 0.06 * Math.sin(T / BEAT * PI / 2) * bnc; P.earFlap += 0.2 * Math.sin(T / BEAT * PI) * bnc; P.trunkWave += 0.25 * bnc;
    finishPose(P, T);
    const pinkB = front => { applyCam(1); const Rn = rnd(19);
    for (let i = 0; i < 11; i++) {
      const sx = Rn() < 0.5 ? -200 : W + 200, sy = 100 + Rn() * 800, ph = i / 11 * TAU, rr = 1 + 0.18 * Math.sin(i * 2.3);
      const ox = 960 + 430 * rr * Math.cos(t * 0.8 + ph), oy = 690 + 255 * rr * Math.sin(t * 0.8 + ph) + 30 * Math.sin(t * 2 + i);
      const u = seg(t, 0.1 + i * 0.12, 2.0 + i * 0.12);
      if ((Math.sin(t * 0.8 + ph) > 0) !== front) continue;
      const [c1, c2] = PINKB[i % 4]; butterfly(lerp(sx, ox, u), lerp(sy, oy, u), 0.95 + (i % 3) * 0.2, t, i * 1.3, c1, c2, 0.25);
    } };
    pinkB(false); applyCam(1); drawElly(P, t); pinkB(true);
    motes(t, '255,220,235', 40); drawFg(L.fg, t); grade(0.4, 0.22, 0.36);
    screen(); colourWord('PINK', t, 5.4, 1450, 300, 270);
    burst(5.45, t, 1450, 300, 50, ['#ff5fa2', '#ffffff', '#ffc2dc', '#ffd23f']);
  },
};

// =================================================================== 9. RAINBOW FINALE
const COLS = ['RED', 'ORANGE', 'YELLOW', 'GREEN', 'BLUE', 'PURPLE', 'PINK'];
const CALL = [9.6, 11.3, 13.0, 14.7, 16.4, 18.1, 19.8];
const RBC = [960, 900], RBR = 470, RBW = 42;
SCN.rainbow = {
  cam: [[0, 960, 420, 1.0], [3, 960, 520, 1.05], [6.2, 960, 620, 1.18], [9.0, 960, 560, 1.06], [21.3, 960, 560, 1.06], [22.2, 960, 650, 1.25], [24.6, 960, 600, 1.08], [31, 960, 580, 1.05]],
  build() { const R = rnd(19);
    const hill = layer(); { const c = hill.c;
      c.fillStyle = lgrad(c, 0, 720, 0, H + 300, [[0, '#a8e27a'], [0.3, '#7fcb5a'], [1, '#3f8f3c']]);
      c.beginPath(); c.moveTo(-300, H + 300); c.lineTo(-300, 820); c.bezierCurveTo(300, 760, 600, 700, 960, 700); c.bezierCurveTo(1320, 700, 1620, 760, W + 300, 820); c.lineTo(W + 300, H + 300); c.fill();
      for (let i = 0; i < 700; i++) { const x = -300 + R() * (W + 600), y = 730 + Math.pow(R(), 0.8) * 600, s = 0.4 + (y - 700) / 500; if (y < 700 + 0.00012 * (x - 960) ** 2) continue;
        c.strokeStyle = R() < 0.5 ? '#4f9e3e' : '#7fd35a'; c.lineWidth = 3 * s; c.beginPath(); c.moveTo(x, y); c.quadraticCurveTo(x + 4 * s, y - 12 * s, x + 8 * s, y - 22 * s); c.stroke(); }
      for (let i = 0; i < 110; i++) { const x = -300 + R() * (W + 600), y = 760 + Math.pow(R(), 0.9) * 560, s = 0.6 + (y - 700) / 450; if (Math.abs(x - 960) < 230 && y > 880) continue; const col = RB[i % 7];
        for (let p = 0; p < 5; p++) { const a = p / 5 * TAU; c.fillStyle = col; ell(c, x + Math.cos(a) * 6 * s, y - 16 * s + Math.sin(a) * 6 * s, 5 * s, 5 * s); c.fill(); } c.fillStyle = '#fff6c0'; ell(c, x, y - 16 * s, 3 * s, 3 * s); c.fill(); } }
    return { hills: paintHills(R, [[640, '#b8a8e8', 30], [690, '#9fb6e0', 38]], 'rgba(255,230,250,.6)'), hill }; },
  draw(t, L, T) {
    skyGrad(['#3a4fb8', '#8a7ae0', '#ffb3d9', '#ffe6c4']);
    // twinkling stars + light rays from behind the rainbow
    screen(); const Rs = rnd(91); for (let i = 0; i < 40; i++) star(Rs() * W, Rs() * 420, 6 * Math.max(0, Math.sin(t * 2 + i * 1.7)), 'rgba(255,255,240,.9)');
    godRays(t, 960, 900, 1.3);
    const grow = seg(t, 0.2, 2.6);
    clouds(t * 0.4, [[150, 760, 1.4], [1650, 760, 1.4], [500, 180, 0.8], [1350, 150, 0.9]], 'rgba(255,230,245,.92)', 'rgba(220,200,255,.9)', 0.3);
    applyCam(0.35);
    const glow = COLS.map((_, i) => Math.max(bell(t, CALL[i] - 0.1, CALL[i] + 1.6, 0.2), seg(t, 21.3, 21.8) * 0.6 * (1 - seg(t, 29, 30))));
    X.save(); X.globalCompositeOperation = 'lighter'; X.globalAlpha = 0.25 * grow; X.fillStyle = rgrad(X, RBC[0], RBC[1], 900, [[0, 'rgba(255,255,255,.8)'], [1, 'rgba(255,255,255,0)']], 0, 0); ell(X, RBC[0], RBC[1], 900, 700); X.fill(); X.restore();
    rainbowArc(RBC[0], RBC[1], RBR, RBW, 0.85, grow, glow, PI, PI);
    // sparkles along each band when it is called
    COLS.forEach((_, i) => { const g = glow[i]; if (g <= 0) return; const r = RBR + (6 - i) * RBW;
      for (let k = 0; k < 10; k++) { const a = PI + PI * ((k + 0.5) / 10) + 0.05 * Math.sin(t * 3 + k); star(RBC[0] + Math.cos(a) * r, RBC[1] + Math.sin(a) * r, 14 * g * Math.max(0, Math.sin(t * 7 + k * 1.3)), '#ffffff'); } });
    drawLayer(L.hills, 0.5); drawLayer(L.hill, 1);
    // magic sparkles falling
    applyCam(1); X.save(); X.globalCompositeOperation = 'lighter'; const Rm = rnd(29);
    for (let i = 0; i < 50; i++) { const x = Rm() * 2100 - 90, sp = 50 + Rm() * 60, y = ((Rm() * 1200 + t * sp) % 1200) - 100; star(x + 20 * Math.sin(t + i), y, (5 + Rm() * 8) * (0.5 + 0.5 * Math.sin(t * 4 + i)), RB[i % 7]); }
    X.restore();
    const P = newPose(t); P.x = 960; P.y = 940; P.s = 0.95;
    const awe = 1 - seg(t, 3.0, 3.4); P.lookY = lerp(P.lookY, -0.85, awe); P.eyeWide = Math.max(P.eyeWide, bell(t, 0.3, 3.4)); P.brow = bell(t, 0.3, 3.6); P.mouthO = Math.max(P.mouthO, bell(t, 0.8, 1.8) * 0.8);
    jump(P, t, 3.2, 90);
    const lean = bell(t, 6.3, 9.0, 0.2); P.s *= 1 + 0.1 * lean; P.y += 30 * lean; P.trunkRaise += 0.6 * lean; P.brow = Math.max(P.brow, lean * 0.7);
    // point at each colour along the arc, left to right
    COLS.forEach((_, i) => { const k = bell(t, CALL[i] - 0.25, CALL[i] + 1.55, 0.18); if (k <= 0) return;
      const side = -0.75 + 1.5 * i / 6; P.trunkRaise += 0.5 * k; P.trunkCurl += 0.3 * k; P.trunkSide += (0.4 + 0.25 * side) * k; P.headTilt += 0.12 * side * k; P.lookX += 0.85 * side * k; P.lookY = lerp(P.lookY, -0.75, k); P.jumpH += 12 * hop(t, CALL[i], 0.3); P.earFlap += 0.12 * hop(t, CALL[i], 0.3); });
    P.clap = seg(t, 21.4, 21.7) * (1 - seg(t, 24.6, 24.9)); P.clapPh = (t - 21.6) / (BEAT / 1.5) * TAU + PI;
    jump(P, t, 25.0, 90); jump(P, t, 26.3, 70); jump(P, t, 27.6, 60);
    P.happy = Math.max(P.happy, bell(t, 24.6, 29.5) > 0.2 ? 1 : 0);
    finishPose(P, T); applyCam(1); drawElly(P, t);
    motes(t, '255,240,250', 50); grade(0.35, 0.3, 0.35);
    // colour words: pop above Elly, then line up as badges along the bottom
    screen();
    X.font = '700 57px Fredoka, system-ui, sans-serif'; const bw = COLS.map(w => X.measureText(w).width + 20), gap = (W - 120 - bw.reduce((a, b) => a + b, 0)) / 6;
    const bxs = bw.map((w, i) => 60 + bw.slice(0, i).reduce((a, b) => a + b, 0) + gap * i + w / 2);
    COLS.forEach((w, i) => { const t0 = CALL[i]; if (t < t0) return;
      const fly = seg(t, t0 + 1.2, t0 + 1.7), out = seg(t, 24.3, 24.8);
      const kk = elastic((t - t0) / 0.7) * lerp(1, 0.32, fly) * (1 - out);
      bigText(w, lerp(960, bxs[i], fly), lerp(250, 1005 + 6 * Math.sin(t * 4 + i), fly), 190, kk * lerp(1, 0.3 / 0.32, fly), WORD[w]); });
    const sk = elastic((t - 24.9) / 0.9) * (1 - seg(t, 30.0, 30.6));
    if (sk > 0) { const pal = ['#fff59a', '#ffd400', '#f0a800', '#7a2e8f']; bigText('SUPERSTARS!', 960, 230, 170, sk * (1 + 0.04 * Math.sin(t * 6)), pal);
      for (let i = 0; i < 6; i++) { const a = t * 0.8 + i * TAU / 6; X.save(); starPath(X, 960 + Math.cos(a) * 640, 240 + Math.sin(a) * 120, 34 * sk, t + i); X.fillStyle = RB[i]; X.fill(); X.strokeStyle = '#fff'; X.lineWidth = 5; X.stroke(); X.restore(); } }
    burst(24.95, t, 960, 260, 70); burst(26.3, t, 520, 400, 50); burst(27.6, t, 1400, 400, 50);
    // falling star shower
    if (t > 24.9) { const Rq = rnd(55); for (let i = 0; i < 30; i++) { const x = Rq() * W, d = (t - 24.9) * (200 + Rq() * 200) - Rq() * 500; if (d < 0 || d > 1200) continue; X.save(); starPath(X, x, d, 14 + Rq() * 10, t * 2 + i); X.fillStyle = RB[i % 7]; X.fill(); X.restore(); } }
  },
};

// =================================================================== 10. BYE-BYE
SCN.bye = {
  cam: [[0, 960, 640, 1.3], [9, 980, 660, 1.35], [14, 970, 650, 1.4], [20, 960, 560, 0.95], [24, 960, 560, 0.93]],
  build() { const R = rnd(20);
    return { hills: paintHills(R, [[560, '#b6d8bd', 26], [600, '#98c99b', 34], [640, '#7cbb78', 44]], 'rgba(255,250,230,.4)'),
      ground: paintGround(R, { nFlowers: 170, flowers: [...RB, '#ffffff'], clear: [960, 240, 880] }), fg: paintFg({}) }; },
  draw(t, L, T) {
    skyGrad(DAY_SKY); sun(1560, 200); clouds(t, DAY_CLOUDS);
    applyCam(0.25); rainbowArc(960, 760, 420, 28, 0.55, 1, null, PI, PI);
    drawLayer(L.hills, 0.4); godRays(t, 1560, 200, 0.6); drawLayer(L.ground, 1);
    const P = newPose(t); P.x = 960; P.y = 965;
    danceMove(P, T, bell(t, 0, 9.0, 0.04), BEAT);
    P.happy = Math.max(P.happy, bell(t, 4.0, 4.6) > 0.5 || bell(t, 7.2, 7.9) > 0.5 ? 1 : 0);
    P.wave = seg(t, 9.0, 9.4) * (1 - seg(t, 21.5, 22)); P.waveAng = 2.2 + 0.38 * Math.sin(t * 9); P.trunkWave += 0.3 * P.wave; P.trunkRaise += 0.35 * P.wave * (0.5 + 0.5 * Math.sin(t * 3));
    P.headTilt += 0.08 * P.wave * Math.sin(t * 2.2); P.lookY = lerp(P.lookY, 0.2, P.wave); P.happy = Math.max(P.happy, bell(t, 14.2, 15) > 0.5 ? 1 : 0);
    jump(P, t, 16.2, 50);
    finishPose(P, T); applyCam(1); drawElly(P, t);
    // butterflies circling her
    applyCam(1); for (let i = 0; i < 7; i++) { const ph = i / 7 * TAU, [c1, c2] = BFLY[i % 6]; butterfly(960 + 380 * Math.cos(t * 0.7 + ph), 640 + 200 * Math.sin(t * 0.7 + ph) + 30 * Math.sin(t * 2 + i), 0.95, t, i * 1.3, c1, c2); }
    motes(t); drawFg(L.fg, t); grade(0.45, 0.22, 0.36);
    // end card
    screen(); const e = seg(t, 18.3, 19.0);
    if (e > 0) { X.fillStyle = `rgba(255,255,255,${0.3 * e})`; X.fillRect(0, 0, W, 560);
      logo(960, 210, 1.15, elastic((t - 18.5) / 1.0));
      const k2 = elastic((t - 19.3) / 0.8); if (k2 > 0) { X.save(); X.translate(960, 420); X.scale(k2, k2); X.font = '700 88px Fredoka, system-ui, sans-serif'; X.textAlign = 'center'; X.textBaseline = 'middle'; X.lineJoin = 'round';
        X.lineWidth = 22; X.strokeStyle = '#1c3d8f'; X.strokeText('See you next time!', 0, 0); X.lineWidth = 12; X.strokeStyle = '#fff'; X.strokeText('See you next time!', 0, 0); X.fillStyle = '#ff5fa2'; X.fillText('See you next time!', 0, 0); X.restore(); } }
    const f = seg(t, 23.0, 24.0); if (f > 0) { X.fillStyle = `rgba(255,255,255,${f})`; X.fillRect(0, 0, W, H); }
  },
};

// =================================================================== frame loop
const TR = 0.9;
const CACHE = new Map();
function layersFor(id) {
  if (!CACHE.has(id)) { if (CACHE.size >= 2) CACHE.delete(CACHE.keys().next().value); CACHE.set(id, SCN[id].build()); }
  return CACHE.get(id);
}
function drawScene(i, lt, T) {
  const s = TL.scenes[i], sc = SCN[s.id];
  const [cx, cy, cz] = keys(lt, sc.cam); CAM = { x: cx + 4 * Math.sin(T * 0.6), y: cy + 3 * Math.sin(T * 0.47 + 1), z: cz };
  X.setTransform(1, 0, 0, 1, 0, 0); X.globalAlpha = 1; X.globalCompositeOperation = 'source-over';
  sc.draw(lt, layersFor(s.id), T);
  X.setTransform(1, 0, 0, 1, 0, 0); X.globalAlpha = 1; X.globalCompositeOperation = 'source-over';
}
let OFF = null;
function render(T) {
  const main = document.getElementById('c').getContext('2d');
  let i = 0; while (i < TL.scenes.length - 1 && T >= TL.scenes[i + 1].start) i++;
  const lt = T - TL.scenes[i].start;
  if (i > 0 && lt < TR) {
    if (!OFF) { OFF = document.createElement('canvas'); OFF.width = W; OFF.height = H; }
    X = main; drawScene(i - 1, T - TL.scenes[i - 1].start, T);
    X = OFF.getContext('2d'); drawScene(i, lt, T);
    X = main; screen();
    const u = sm(lt / TR), r = u * 1200;
    X.save(); X.beginPath(); X.arc(960, 540, r, 0, TAU); X.clip(); X.drawImage(OFF, 0, 0); X.restore();
    X.lineWidth = 16; RB.forEach((col, k) => { X.strokeStyle = col; X.beginPath(); X.arc(960, 540, Math.max(1, r + (3 - k) * 15), 0, TAU); X.stroke(); });
    for (let k = 0; k < 12; k++) { const a = k / 12 * TAU + T * 2; star(960 + Math.cos(a) * (r + 70), 540 + Math.sin(a) * (r + 70), 18, '#fffbe0'); }
  } else { X = main; drawScene(i, lt, T); }
  if (T < 0.8) { screen(); X.fillStyle = `rgba(0,0,0,${1 - sm(T / 0.8)})`; X.fillRect(0, 0, W, H); }
}
window.render = render;
