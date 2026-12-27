// GlowUpTemplates reel 2: ONE template (Capy Club), filled in live. 9:16, 20 s, 96 bpm.
// Pure function of time. The only picture is the shop's own Capy Club image. The empty
// grid at the start is the same sheet with its ticked cells covered by its own empty
// cells (copied from day 18); the ticks then come back day by day.
import * as M from './lib/motion.js';

const { W, H, E, prog, lerp, clamp, springU, SPRING, font, text, fill, rrect, noise1 } = M;

const C = { ink: '#16303B', red: '#D6381B', butter: '#FFDF6B', white: '#FFFFFF', bg: '#E2EDD3' };
const D = 'Display', UI = 'UI';

// the habit grid in the picture's own pixels
const COL = (d) => 211.7 + (d - 1) * 27.45, ROW = (r) => 336 + r * 29.28, CW = 27.45, RH = 29.28;
const DAY_U = (d) => 1 + (d - 1) * 0.75;          // day 1 at beat 1 ... day 17 at beat 13
const TICK_U = 24;                                 // the last empty box (day 17, sleep)

const HITS = [
  ...Array.from({ length: 17 }, (_, i) => [DAY_U(i + 1), `day ${i + 1}`, 'tick']),
  [13, 'day 17 lands', 'pop', { pitch: 'C6' }],
  [17.5, 'pull back', 'whoosh', { len: 0.6, from: 2400, to: 500 }],
  [20.5, 'to the message', 'click'],
  [23.5, 'to the last box', 'whoosh', { len: 0.4 }],
  [23.6, 'ring', 'blip', { pitch: 'A5' }],
  [TICK_U, 'last tick', 'tick'],
  [TICK_U + 0.25, 'orange', 'bell', { pitch: 'C6' }],
  [TICK_U + 0.35, 'orange sparkle', 'coins'],
  [27.5, 'pull back', 'whoosh', { len: 0.5, from: 600, to: 2000 }],
  [28, 'url', 'pop', { pitch: 'F5' }],
];

// camera keys [u, cx, cy, sw] in picture pixels; zoom in log space
const CAM = [
  [0, 290, 424, 330], [1, 290, 424, 330], [13.5, 600, 424, 360], [15, 600, 424, 360],
  [17.5, 560, 520, 960], [19.5, 600, 520, 960], [20.5, 1037, 240, 420], [23, 1037, 240, 420],
  [23.6, 665, 480, 300], [26.5, 665, 480, 300], [27.8, 600, 560, 980],
];
function camAt(u) {
  if (u <= CAM[0][0]) return CAM[0].slice(1);
  for (let i = 1; i < CAM.length; i++) {
    if (u <= CAM[i][0]) {
      const a = CAM[i - 1], b = CAM[i];
      const p = (i === 2 ? E.inOutSine : E.inOutCubic)((u - a[0]) / (b[0] - a[0]));
      return [lerp(a[1], b[1], p), lerp(a[2], b[2], p), a[3] * (b[3] / a[3]) ** p];
    }
  }
  return CAM[CAM.length - 1].slice(1);
}

let IMG = null;
function cell(ctx, sx, sy, dx, dy, s = 1) {
  ctx.save();
  ctx.beginPath(); ctx.rect(dx, dy, CW, RH); ctx.clip();
  const cx = dx + CW / 2, cy = dy + RH / 2;
  ctx.drawImage(IMG, sx, sy, CW, RH, cx - (CW / 2) * s, cy - (RH / 2) * s, CW * s, RH * s);
  ctx.restore();
}

function sheet(ctx, u) {
  for (let d = 1; d <= 17; d++) {
    const ud = DAY_U(d);
    if (u >= ud + 1.5) continue;
    for (let r = 0; r < 6; r++) {
      cell(ctx, COL(18), ROW(r), COL(d), ROW(r));            // the sheet's own empty cell
      const k = springU(u, ud + r * 0.04, SPRING.bouncy);
      if (k > 0) cell(ctx, COL(d), ROW(r), COL(d), ROW(r), 0.55 + 0.45 * k);   // the real cell comes back
    }
  }
  // ring on the last empty box, then it gets the tick from the cell above it
  const rp = E.outBack(prog(u, 23.6, 24), 1.6), rout = 1 - prog(u, 26.4, 27);
  if (rp > 0 && rout > 0) {
    ctx.save(); ctx.globalAlpha = rout;
    const cx = COL(17) + CW / 2, cy = ROW(5) + RH / 2, w = (CW + 10) * rp, h = (RH + 10) * rp;
    rrect(ctx, cx - w / 2, cy - h / 2, w, h, 7); ctx.strokeStyle = C.red; ctx.lineWidth = 3; ctx.stroke();
    ctx.restore();
  }
  if (u >= TICK_U) {
    const k = springU(u, TICK_U, SPRING.bouncy);
    cell(ctx, COL(17), ROW(4), COL(17), ROW(5), 0.5 + 0.5 * k);
  }
  const op = prog(u, TICK_U + 0.25, 27.3);
  if (op > 0 && op < 1) {
    const k = springU(u, TICK_U + 0.25, SPRING.bouncy);
    const y = ROW(5) + RH / 2 - 62 * E.outCubic(prog(u, TICK_U + 0.25, TICK_U + 1.4));
    const sz = 50 * k;
    ctx.save(); ctx.globalAlpha = 1 - prog(u, 26.6, 27.3);
    ctx.drawImage(IMG, 16, 506, 32, 34, COL(17) + CW / 2 - sz / 2, y - sz / 2, sz, sz * 34 / 32);
    ctx.restore();
  }
}

// one line of text for the whole reel, in the native "white with outline" style
const LINES = ['I quit every habit tracker', 'by day 3. Except this one.'];
function topText(ctx) {
  const f = font(72, 800, D);
  ctx.save();
  ctx.font = f; ctx.textAlign = 'center'; ctx.lineJoin = 'round'; ctx.letterSpacing = '-1.5px';
  LINES.forEach((l, i) => {
    const y = 330 + i * 84;
    ctx.strokeStyle = 'rgba(22,48,59,0.92)'; ctx.lineWidth = 14; ctx.strokeText(l, W / 2, y);
    ctx.fillStyle = C.white; ctx.fillText(l, W / 2, y);
  });
  ctx.restore();
}

function endPill(ctx, u) {
  const k = springU(u, 28, SPRING.bouncy);
  if (k <= 0) return;
  const f = font(62, 700, UI); ctx.font = f;
  const tw = ctx.measureText('glowuptemplates.in').width + 96;
  ctx.save(); ctx.translate(W / 2, 1380 + (1 - k) * 70); ctx.scale(0.8 + 0.2 * k, 0.8 + 0.2 * k);
  ctx.globalAlpha = clamp(k * 1.5);
  ctx.shadowColor = 'rgba(22,48,59,0.25)'; ctx.shadowBlur = 30; ctx.shadowOffsetY = 10;
  rrect(ctx, -tw / 2, -56, tw, 112, 56); ctx.fillStyle = C.red; ctx.fill();
  ctx.shadowColor = 'transparent';
  text(ctx, 'glowuptemplates.in', 0, 22, f, C.white, 'center');
  ctx.restore();
}

function draw(ctx, u) {
  fill(ctx, C.bg);
  const [cx, cy, sw] = camAt(u);
  const s = W / sw;
  // a hand-held phone: a little drift and roll, seeded
  const rot = 0.012 * noise1(u * 0.35, 4) - 0.02;
  const jx = 7 * noise1(u * 0.5, 9), jy = 7 * noise1(u * 0.5, 13);
  ctx.save();
  ctx.translate(W / 2 + jx, H / 2 + jy); ctx.rotate(rot); ctx.scale(s * 1.04, s * 1.04); ctx.translate(-cx, -cy);
  ctx.drawImage(IMG, 0, 0);
  sheet(ctx, u);
  ctx.restore();
  topText(ctx);
  endPill(ctx, u);
}

M.film({
  fonts: [font(100, 800, D), font(40, 700, UI)],
  images: { capy: 'assets/tpl/capy-l.webp' },
  hits: HITS,
  init(ctx, I) { IMG = I.capy; },
  draw(ctx, u, t, I) { IMG = I.capy; draw(ctx, u); },
  post(ctx, u) {
    const seed = Math.floor(u * 40);
    ctx.fillStyle = 'rgba(22,48,59,0.035)';
    for (let i = 0; i < 900; i++) ctx.fillRect(M.hash01(i, seed) * W, M.hash01(i + 7919, seed) * H, 2, 2);
  },
});
