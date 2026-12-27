// GlowUpTemplates reel 1 (9:16, 60 s). Pure function of time: window.seek(t) paints frame t.
// Timing in beats (u) on the measured grid (96 bpm). docs/shotlist.md is the plan.
// Real template pictures only: every template shot is a crop/pan of the shop's own images.
import * as M from './lib/motion.js';

const { W, H, FORMAT, E, prog, lerp, clamp, springU, SPRING, wobble, font, layout, fitSize, text, fill, rrect } = M;

const C = { ink: '#16303B', red: '#D6381B', butter: '#FFDF6B', cream: '#FFF8EC', soft: '#4D636C', white: '#FFFFFF' };
const D = 'Display', UI = 'UI';
const S = FORMAT.safe;
const CARD = { x: 48, y: 560, w: 984, h: 940, r: 34 };

const HITS = [
  [0, 'hook line 1', 'thud', { pitch: 'F2' }],
  [1.5, 'grey tick 1', 'tick'],
  [2.5, 'grey tick 2', 'tick'],
  [6, 'hook line 2', 'pop', { pitch: 'C5' }],
  [11.6, 'into capy', 'whoosh', { len: 0.5, from: 500, to: 3000 }],
  [12, 'capy lands (drop)', 'impact'],
  [20, 'to the grid', 'click'],
  [26, 'day 17 ring', 'blip', { pitch: 'A5' }],
  [28, 'sleep box ticked', 'tick'],
  [28.25, 'orange earned', 'bell', { pitch: 'C6' }],
  [32, 'stats', 'click'],
  [40, 'my month', 'click'],
  [48, 'whip to Pretty Rich', 'whoosh', { len: 0.45 }],
  [56, 'whip to Stitch', 'whoosh', { len: 0.45, pan: 0.2 }],
  [64, 'whip to Sweat Club', 'whoosh', { len: 0.45 }],
  [64, 'old vs new', 'thud'],
  [72, 'whip to Study Desk', 'whoosh', { len: 0.45, pan: -0.2 }],
  [78, 'into the grid', 'whoosh', { len: 0.45 }],
  ...Array.from({ length: 6 }, (_, i) => [78.5 + i * 0.5, `tile ${i}`, 'pop', { pitch: ['C5', 'D5', 'F5', 'G5', 'A5', 'C6'][i] }]),
  [86, 'end card', 'impact'],
  [85.75, 'logo', 'bell', { pitch: 'F5' }],
  [87.5, 'url pill', 'pop', { pitch: 'C6' }],
];

// ------------------------------------------------------------------ captions
// [u0, u1, lines, accent words]
const CAPS = [
  [-2, 6, ['Your planner', 'is boring.'], ['boring.']],
  [6, 11.75, ["That's why", 'you quit.'], ['quit.']],
  [12, 20, ['So make one', 'you want to open.'], ['want']],
  [20, 26, ['Finish all six.'], []],
  [26, 32, ['Earn an orange.'], ['orange.']],
  [32, 40, ['Small wins.', 'Every day.'], ['Every', 'day.']],
  [40, 48, ['Watch your month', 'fill in.'], ['fill', 'in.']],
  [48, 56, ["See what's left", 'before you spend it.'], ['left']],
  [56, 64, ['Every save,', 'one more stitch.'], ['stitch.']],
  [64, 72, ['Old you', 'vs new you.'], ['new', 'you.']],
  [72, 78, ['Know how ready', 'you are.'], ['ready']],
  [78, 86, ['Formulas done.', 'You just tick.'], ['tick.']],
];

function caption(ctx, u, [u0, u1, lines, accent], ink = C.ink) {
  if (u < u0 - 0.3 || u > u1) return;
  const size = Math.min(112, ...lines.map((l) => fitSize(ctx, l, 800, D, S.w - 10, 112, -0.03)));
  const f = font(size, 800, D);
  const lh = size * 1.06;
  const top = 250 + size;
  const out = E.inCubic(prog(u, u1 - 0.4, u1));
  let wi = 0;
  lines.forEach((line, li) => {
    const base = top + li * lh;
    const words = line.split(' ');
    ctx.font = f; ctx.letterSpacing = `${-0.03 * size}px`;
    const space = ctx.measureText(' ').width;
    let x = S.x + 4;
    words.forEach((w) => {
      const ww = ctx.measureText(w).width;
      const k = springU(u, u0 - 0.3 + wi * 0.09, SPRING.snappy);
      const isA = accent.includes(w);
      ctx.save();
      ctx.beginPath(); ctx.rect(0, base - size * 1.0, W, size * 1.28); ctx.clip();
      const dy = (1 - k) * size * 1.15 - out * size * 1.3;
      if (isA) {
        const bp = E.outCubic(prog(u, u0 + 0.5 + wi * 0.09, u0 + 1.1 + wi * 0.09));
        ctx.fillStyle = C.butter;
        ctx.fillRect(x - 6, base + dy - size * 0.36, (ww + 12) * bp, size * 0.44);
      }
      ctx.fillStyle = isA ? C.red : ink;
      ctx.textAlign = 'left';
      ctx.fillText(w, x, base + dy);
      ctx.restore();
      x += ww + space; wi++;
    });
    ctx.letterSpacing = '0px';
  });
}

// ------------------------------------------------------------------ camera on a real picture
// keys: [u, cx, cy, sw] in the picture's own pixels; zoom runs in log space.
function camAt(u, keys) {
  if (u <= keys[0][0]) return keys[0].slice(1);
  for (let i = 1; i < keys.length; i++) {
    if (u <= keys[i][0]) {
      const a = keys[i - 1], b = keys[i];
      const p = E.inOutCubic((u - a[0]) / (b[0] - a[0]));
      return [lerp(a[1], b[1], p), lerp(a[2], b[2], p), a[3] * (b[3] / a[3]) ** p];
    }
  }
  return keys[keys.length - 1].slice(1);
}

function card(ctx, box, bg, paint, shadow = true) {
  ctx.save();
  if (shadow) {
    ctx.shadowColor = 'rgba(22,48,59,0.18)'; ctx.shadowBlur = 50; ctx.shadowOffsetY = 18;
    rrect(ctx, box.x, box.y, box.w, box.h, box.r); ctx.fillStyle = bg; ctx.fill();
    ctx.shadowColor = 'transparent';
  }
  rrect(ctx, box.x, box.y, box.w, box.h, box.r); ctx.clip();
  ctx.fillStyle = bg; ctx.fillRect(box.x, box.y, box.w, box.h);
  paint();
  ctx.restore();
}

function picture(ctx, img, cam, box, bg, overlay) {
  card(ctx, box, bg, () => {
    const [cx, cy, sw] = cam;
    const sh = sw * box.h / box.w, s = box.w / sw;
    ctx.translate(box.x, box.y); ctx.scale(s, s); ctx.translate(-(cx - sw / 2), -(cy - sh / 2));
    ctx.drawImage(img, 0, 0);
    if (overlay) overlay(ctx, s);
  });
}

function chip(ctx, label, x, y, u, u0) {
  const k = springU(u, u0 + 0.3, SPRING.snappy);
  if (k <= 0) return;
  const f = font(34, 600, UI);
  ctx.font = f;
  const w = ctx.measureText(label).width + 44;
  ctx.save(); ctx.globalAlpha = clamp(k); ctx.translate(x, y + (1 - k) * 24);
  rrect(ctx, 0, -30, w, 60, 30); ctx.fillStyle = C.ink; ctx.fill();
  text(ctx, label, 22, 12, f, C.butter);
  ctx.restore();
}

// ------------------------------------------------------------------ S0 the boring grey sheet (u 0..12)
const GREY = { bg: '#E4E4E2', card: '#F1F1EF', line: '#D3D3D0', txt: '#9B9B97' };
const HABITS = ['Wake up early', 'Workout', 'Read 20 pages', 'Drink water', 'No phone at night', 'Sleep by 11'];
function greySheet(ctx, u) {
  card(ctx, CARD, GREY.card, () => {
    // slow push toward the empty days (log zoom about day 3)
    const z = 1 * (1.55 / 1) ** E.inOutSine(prog(u, 5.5, 11.5));
    const fx = CARD.x + 470, fy = CARD.y + 420;
    ctx.translate(fx, fy); ctx.scale(z, z); ctx.translate(-fx, -fy);
    const x0 = CARD.x + 40, y0 = CARD.y + 50;
    text(ctx, 'Habit tracker', x0, y0 + 40, font(44, 600, UI), GREY.txt);
    text(ctx, 'Week 1', x0, y0 + 92, font(30, 400, UI), GREY.txt);
    const gx = x0, gy = y0 + 140, lw = 330, cw = 76, rh = 96;
    ctx.strokeStyle = GREY.line; ctx.lineWidth = 2;
    for (let r = 0; r <= HABITS.length; r++) { ctx.beginPath(); ctx.moveTo(gx, gy + r * rh); ctx.lineTo(gx + lw + cw * 7, gy + r * rh); ctx.stroke(); }
    for (let c = 0; c <= 7; c++) { ctx.beginPath(); ctx.moveTo(gx + lw + c * cw, gy - 50); ctx.lineTo(gx + lw + c * cw, gy + HABITS.length * rh); ctx.stroke(); }
    for (let c = 0; c < 7; c++) text(ctx, String(c + 1), gx + lw + c * cw + cw / 2, gy - 14, font(28, 500, UI), GREY.txt, 'center');
    HABITS.forEach((h, r) => {
      text(ctx, h, gx + 6, gy + r * rh + rh / 2 + 10, font(30, 400, UI), GREY.txt);
      for (let c = 0; c < 7; c++) {
        const bx = gx + lw + c * cw + cw / 2 - 18, by = gy + r * rh + rh / 2 - 18;
        rrect(ctx, bx, by, 36, 36, 6); ctx.strokeStyle = '#C4C4C0'; ctx.lineWidth = 2.5; ctx.stroke();
        const tickAt = c === 0 ? 1.5 : c === 1 ? 2.5 : null;
        if (tickAt !== null && !(c === 1 && r === 4)) {
          const p = E.outCubic(prog(u, tickAt + r * 0.06, tickAt + r * 0.06 + 0.35));
          if (p > 0) {
            ctx.save(); ctx.strokeStyle = '#A9A9A5'; ctx.lineWidth = 4.5; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
            ctx.beginPath(); ctx.moveTo(bx + 8, by + 19);
            const pts = [[bx + 15, by + 27], [bx + 29, by + 10]];
            const seg = p * 2;
            ctx.lineTo(lerp(bx + 8, pts[0][0], Math.min(1, seg)), lerp(by + 19, pts[0][1], Math.min(1, seg)));
            if (seg > 1) ctx.lineTo(lerp(pts[0][0], pts[1][0], seg - 1), lerp(pts[0][1], pts[1][1], seg - 1));
            ctx.stroke(); ctx.restore();
          }
        }
      }
    });
    // blinking cursor in the first empty box of day 3
    if (u > 4 && Math.floor(u * 2) % 2 === 0) {
      ctx.fillStyle = '#8E8E8A';
      ctx.fillRect(gx + lw + 2 * cw + cw / 2 - 1.5, gy + rh / 2 - 16, 3, 32);
    }
  });
}

// ------------------------------------------------------------------ template shots
const SHOTS = [
  { img: 'capy', u0: 12, u1: 48, bg: '#E2EDD3', label: 'Capy Club daily planner', keys: [
    [12, 600, 600, 1290], [19.5, 600, 423, 900],
    [20.5, 420, 420, 560], [25.5, 600, 425, 430], [26.5, 640, 440, 380], [31.5, 640, 440, 360],
    [32.5, 330, 236, 540], [39.5, 930, 236, 540],
    [40.5, 640, 690, 820], [47.5, 820, 690, 700] ] },
  { img: 'rich', u0: 48, u1: 56, bg: '#FBE1E8', label: 'Pretty Rich budget planner', keys: [[48, 470, 300, 720], [51, 470, 300, 720], [55.5, 990, 520, 520]] },
  { img: 'stitch', u0: 56, u1: 64, bg: '#FFF3DC', label: 'Stitch by Stitch savings tracker', keys: [[56, 600, 430, 720], [64, 600, 450, 560]] },
  { img: 'sweat', u0: 64, u1: 72, bg: '#FBE7C2', label: 'Sweat Club workout tracker', keys: [[64, 600, 300, 1180], [67, 600, 285, 1180], [71.5, 600, 285, 760]] },
  { img: 'desk', u0: 72, u1: 78, bg: '#EFE5D2', label: 'Study Desk student planner', keys: [[72, 450, 270, 760], [78, 560, 470, 900]] },
];
const WHIP = 0.75;   // beats; both shots on screen during a whip

function capyOverlay(u) {
  return (ctx, s) => {
    // Day 17 column ring
    const rp = E.outBack(prog(u, 26, 26.5), 1.6), rout = 1 - prog(u, 31, 31.6);
    if (rp > 0 && rout > 0) {
      ctx.save(); ctx.globalAlpha = rout;
      const cx = 665, cy = 410, w = 34 * rp, h = 214 * rp;
      rrect(ctx, cx - w / 2, cy - h / 2, w, h, 10); ctx.strokeStyle = C.red; ctx.lineWidth = 3.2; ctx.stroke();
      ctx.restore();
    }
    // the empty Sleep box on Day 17 gets the template's own ticked cell (copied from the row above)
    if (u >= 28) {
      const k = springU(u, 28, SPRING.bouncy);
      const sc = 0.6 + 0.4 * k;
      ctx.save(); ctx.translate(665, 497); ctx.scale(sc, sc);
      ctx.drawImage(IMGS.capy, 651, 454, 28, 28, -14, -14, 28, 28);
      ctx.restore();
    }
    // the orange that the planner gives you, popping out of the box
    const op = prog(u, 28.25, 31.5);
    if (op > 0 && op < 1) {
      const k = springU(u, 28.25, SPRING.bouncy);
      const y = 497 - 70 * E.outCubic(prog(u, 28.25, 29.5));
      const a = 1 - prog(u, 30.8, 31.5);
      const sz = 54 * k;
      ctx.save(); ctx.globalAlpha = a; ctx.translate(665, y);
      ctx.drawImage(IMGS.capy, 16, 506, 32, 34, -sz / 2, -sz / 2, sz, sz * 34 / 32);
      ctx.restore();
    }
  };
}
let IMGS = {};

function drawShot(ctx, sh, u, dx) {
  const box = { ...CARD, x: CARD.x + dx };
  const cam = camAt(u, sh.keys);
  picture(ctx, IMGS[sh.img], cam, box, sh.bg, sh.img === 'capy' ? capyOverlay(u) : null);
  chip(ctx, sh.label, box.x + 28, box.y, u, sh.u0 === 12 ? 12.5 : sh.u0);
}

// ------------------------------------------------------------------ S grid of real templates (u 78..86)
const TILES = ['capy', 'rich', 'sweat', 'jelly', 'stitch', 'desk', 'lemon', 'bead', 'dates', 'lighter', 'water', 'reading'];
function grid(ctx, u, dx) {
  const gap = 22, tw = (S.w - 2 * gap) / 3, th = tw * 582 / 640;
  const scroll = 260 * E.inOutSine(prog(u, 78, 86));
  ctx.save();
  ctx.beginPath(); ctx.rect(0, CARD.y - 30, W, CARD.h + 60); ctx.clip();
  TILES.forEach((n, i) => {
    const c = i % 3, r = Math.floor(i / 3);
    const k = springU(u, 77.4 + i * 0.12, SPRING.bouncy);
    if (k <= 0) return;
    const x = S.x + c * (tw + gap) + dx, y = CARD.y + r * (th + gap) - scroll + (1 - k) * 80;
    const sc = 0.7 + 0.3 * k;
    ctx.save(); ctx.translate(x + tw / 2, y + th / 2); ctx.scale(sc, sc); ctx.translate(-(x + tw / 2), -(y + th / 2));
    ctx.globalAlpha = clamp(k * 1.4);
    card(ctx, { x, y, w: tw, h: th, r: 18 }, '#fff', () => ctx.drawImage(IMGS[n + 'H'], x, y, tw, th));
    ctx.restore();
  });
  ctx.restore();
}

// ------------------------------------------------------------------ end card (u 86..96)
function logo(ctx, x, y, s) {
  ctx.save(); ctx.translate(x, y); ctx.scale(s / 32, s / 32);
  rrect(ctx, 0, 0, 32, 32, 9); ctx.fillStyle = '#d6391b'; ctx.fill();
  ctx.fillStyle = '#fff';
  rrect(ctx, 6.2, 19, 5.2, 6.8, 2.6); ctx.fill();
  rrect(ctx, 13.4, 15.6, 5.2, 10.2, 2.6); ctx.fill();
  rrect(ctx, 20.6, 12.6, 5.2, 13.2, 2.6); ctx.fill();
  ctx.beginPath(); ctx.arc(23.2, 7.6, 2.9, 0, Math.PI * 2); ctx.fillStyle = '#ffd23f'; ctx.fill();
  ctx.restore();
}
function endCard(ctx, u) {
  fill(ctx, C.butter);
  caption(ctx, u, [86.3, 97, ['Your first tick', 'is waiting.'], ['first', 'tick']]);
  // logo with a settle
  const k = springU(u, 85.75, SPRING.bouncy);
  const q = 0.08 * wobble((u - 85.75) * 0.625, 2.2, 5);
  const ls = 300 * k;
  ctx.save(); ctx.translate(W / 2, 880); ctx.scale(1 + q, 1 - q);
  if (ls > 1) logo(ctx, -ls / 2, -ls / 2, ls);
  ctx.restore();
  // wordmark
  const f1 = font(116, 800, D), f2 = font(116, 400, D);
  const wa = layout(ctx, 'GlowUp', f1, -2).width, wb = layout(ctx, 'Templates', f2, -2).width;
  const wx = W / 2 - (wa + wb) / 2, wy = 1180;
  const wp = E.outQuint(prog(u, 86.2, 86.9));
  ctx.save(); ctx.beginPath(); ctx.rect(0, wy - 120, W, 160); ctx.clip();
  const dy = (1 - wp) * 120;
  ctx.letterSpacing = '-2px';
  text(ctx, 'GlowUp', wx, wy + dy, f1, C.ink, 'left', -2);
  text(ctx, 'Templates', wx + wa, wy + dy, f2, C.ink, 'left', -2);
  ctx.restore();
  // url pill
  const pk = springU(u, 87.5, SPRING.bouncy);
  if (pk > 0) {
    const f = font(64, 700, UI); ctx.font = f;
    const tw = ctx.measureText('glowuptemplates.in').width + 90;
    ctx.save(); ctx.translate(W / 2, 1330 + (1 - pk) * 60); ctx.scale(0.8 + 0.2 * pk, 0.8 + 0.2 * pk);
    ctx.globalAlpha = clamp(pk * 1.5);
    rrect(ctx, -tw / 2, -58, tw, 116, 58); ctx.fillStyle = C.red; ctx.fill();
    text(ctx, 'glowuptemplates.in', 0, 22, f, C.white, 'center');
    ctx.restore();
  }
  const lp = E.outCubic(prog(u, 88.5, 89.3));
  if (lp > 0) {
    ctx.save(); ctx.globalAlpha = lp;
    text(ctx, 'Link in bio', W / 2, 1470 + (1 - lp) * 20, font(52, 600, UI), C.ink, 'center');
    ctx.restore();
  }
}

// ------------------------------------------------------------------ the film
function draw(ctx, u) {
  if (u >= 86) { endCard(ctx, u); return; }
  const warm = u >= 12;
  fill(ctx, warm ? C.cream : GREY.bg);
  if (u < 12) {
    greySheet(ctx, u);
    // Capy Club rises over the grey sheet on the drop
    const p = E.inOutCubic(prog(u, 11.25, 12));
    if (p > 0) {
      fill(ctx, `rgba(255,248,236,${p})`);
    }
  }
  if (u >= 11.25) {
    // template shots with whips: A slides out left while B slides in from the right
    const slide = W + 40;
    SHOTS.forEach((sh, i) => {
      const next = SHOTS[i + 1];
      const outU = next ? next.u0 : 78;
      if (u < sh.u0 - WHIP || u > outU) return;
      let dx = 0;
      if (u < sh.u0 && i > 0) dx = (1 - E.inOutCubic(prog(u, sh.u0 - WHIP, sh.u0))) * slide;
      if (u > outU - WHIP) dx = -E.inOutCubic(prog(u, outU - WHIP, outU)) * slide;
      if (i === 0 && u < 12) {
        const p = E.outCubic(prog(u, 11.25, 12));
        ctx.save(); ctx.translate(0, (1 - p) * (H - CARD.y + 80)); drawShot(ctx, sh, 12, 0); ctx.restore();
        return;
      }
      drawShot(ctx, sh, Math.max(u, sh.u0), dx);
    });
    if (u >= 78 - WHIP) grid(ctx, u, u < 78 ? (1 - E.inOutCubic(prog(u, 78 - WHIP, 78))) * (W + 40) : 0);
  }
  CAPS.forEach((c) => caption(ctx, u, c, u < 12 ? '#3A3A38' : C.ink));
}

M.film({
  fonts: [font(100, 800, D), font(100, 400, D), font(40, 600, UI), font(40, 400, UI)],
  images: {
    capy: 'assets/tpl/capy-l.webp', rich: 'assets/tpl/rich-l.webp', stitch: 'assets/tpl/stitch-l.webp',
    sweat: 'assets/tpl/sweat-l.webp', desk: 'assets/tpl/desk-l.webp',
    ...Object.fromEntries(TILES.map((n) => [n + 'H', `assets/tpl/${n}-h.webp`])),
  },
  hits: HITS,
  init(ctx, IMG) { IMGS = IMG; },
  draw(ctx, u, t, IMG) { IMGS = IMG; draw(ctx, u); },
  post(ctx, u) {
    // light film grain, seeded per frame
    const n = 900, seed = Math.floor(u * 40);
    ctx.fillStyle = 'rgba(22,48,59,0.035)';
    for (let i = 0; i < n; i++) {
      const x = M.hash01(i, seed) * W, y = M.hash01(i + 7919, seed) * H;
      ctx.fillRect(x, y, 2, 2);
    }
  },
});
