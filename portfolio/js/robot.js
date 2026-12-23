// The little robot hanging from its cables.
import { Part, THREE } from './stage.js';
import { C, roundPoly, rr, plate, box, flat, cyl, cylZ, ball, tube, bend, paint, hazard, stripes, panel, sticker, stamp, Led } from './kit.js';
import { signTexture, floppy } from './bits.js';

const D2 = Math.PI / 180;
export function robot(scene, data) {
  const root = new THREE.Group(); scene.add(root); const hang = new THREE.Group(); root.add(hang);
  const P = (n, g = hang) => new Part(n, g), body = P('body'), chest = P('chest'), head = P('head'), card = P('card'), parts = { body, chest, head, card };
  const HY = .92;

  // cables
  const cab = []; for (const [x, z, c, r] of [[-.52, -.1, '#fff', .035], [.52, -.1, '#fff', .035]]) { body.add(cyl(r, 3.6, 10), { color: c, p: [x, HY + .55 + 1.8, z], wire: C.wire }); body.add(cyl(.09, .10, 14), { p: [x, HY + .60, z], wire: C.wire }); body.add(new THREE.TorusGeometry(.07, .024, 8, 16), { p: [x, HY + .70, z], wire: C.wire }); }
  body.add(tube([[.52, HY + 3.9, -.3], [.66, HY + 1.6, -.42], [.98, HY + .5, -.5], [1.02, -.1, -.45], [.66, -.42, -.42]], .032, 60, 8, .5), { color: C.cable, wire: C.wire });

  // head
  const hd = head.group; hd.position.y = HY; const hs = rr(1.84, 1.14, .30);
  head.add(plate(hs, .96, 8), { color: '#fff', p: [0, 0, 0], wire: '#bfe8f3', angle: 20 }); head.add(plate(rr(1.86, 1.16, .31), .30, 8), { color: C.purple, p: [0, 0, .02], angle: 20 });
  head.add(flat(rr(1.74, 1.04, .25)), { map: paint(1044, 624, (g, w, h) => panel(g, w, h, 112, 30)), p: [0, 0, .483], wire: 0 });
  const eyes = new Led(66, 33, 11); head.add(flat(rr(1.38, .69, .25)), { map: eyes.t, p: [0, -.01, .489], wire: '#a9dff0' });
  { const f = (x, y, r) => { const a = []; for (let i = 0; i <= 8; i++) { const t = Math.PI - i / 16 * Math.PI; a.push(new THREE.Vector2(-x + r + Math.cos(t) * r, y - r + Math.sin(t) * r)); } for (let i = 0; i <= 8; i++) { const t = Math.PI / 2 - i / 16 * Math.PI; a.push(new THREE.Vector2(x - r + Math.cos(t) * r, y - r + Math.sin(t) * r)); } return a; };
    const g = plate(new THREE.Shape([new THREE.Vector2(-.755, -.10), ...f(.755, .41, .31), new THREE.Vector2(.755, -.10), new THREE.Vector2(.71, -.10), ...f(.71, .365, .27).reverse(), new THREE.Vector2(-.71, -.10)]), .22, 6), p = g.attributes.position; for (let i = 0; i < p.count; i++) if (p.getZ(i) > 0) p.setZ(i, .11 - .2 * Math.max(0, Math.min(1, (.34 - p.getY(i)) / .44))); g.computeVertexNormals(); head.add(g, { p: [0, -.01, .59], angle: 24 }); }
  for (const s of [-1, 1]) { const e = new THREE.Group(); e.position.set(s * .95, -.02, 0); e.rotation.z = Math.PI / 2; hd.add(e); head.add(cyl(.27, .12, 24), {}, e); const e2 = new THREE.Group(); e2.position.x = s * .085; e2.rotation.z = Math.PI / 2; const eg = new THREE.Group(); eg.position.set(s * .95, -.02, 0); hd.add(eg); eg.add(e2); head.add(cyl(.18, .09, 20), { color: C.yellow, wire: C.wire }, e2); }
  head.add(flat(rr(.38, .38, .01)), { map: sticker('tag'), p: [-.66, -.40, .494], r: [0, 0, .06], wire: 0 }); head.add(flat(rr(.34, .34, .01)), { map: sticker('star'), p: [.70, -.40, .494], wire: 0 });

  // back of the head: vents and stickers
  const hb = new THREE.Group(); hb.rotation.y = Math.PI; hb.position.z = -.483; hd.add(hb); for (let i = 0; i < 4; i++) head.add(flat(rr(.62, .06, .03)), { color: C.greyD, p: [-.38, .22 - i * .13, 0], wire: 0 }, hb); for (const [n, x, y, s, a] of [['flame', .42, .02, .56, .1], ['bolt', -.62, -.36, .3, 0], ['cube', .72, .36, .3, .1]]) head.add(flat(rr(s, s, .01)), { map: sticker(n), p: [x, y, .004], r: [0, 0, a], wire: 0 }, hb);

  // antenna
  const ant = new Part('antenna', hd); parts.antenna = ant; const ag = ant.group; ag.position.set(0, .57, 0); ant.add(cyl(.15, .1, 20, .11), { p: [0, .03, 0] }); ant.add(cyl(.028, .5, 10), { p: [0, .3, 0], wire: C.wire }); const tip = ant.add(ball(.115, 16, 10), { color: C.red, p: [0, .6, 0], wire: C.wire, angle: 8 }); ant.add(ball(.024, 8, 6), { color: '#fff', p: [-.045, .65, .10], wire: 0, pick: false });
  const waves = []; for (const s of [-1, 1]) for (let i = 0; i < 2; i++) { const r = .22 + i * .12, a = .62, g = new THREE.TorusGeometry(r, .026, 8, 14, a * 2); g.rotateZ((s > 0 ? 0 : Math.PI) - a); const m = ant.add(g, { color: C.yellow, p: [0, .6, 0], wire: C.wire, angle: 20 }); waves.push([m, i]); }
  ant.meshes.push(ant.add(box(.95, .72, .05, .1, 0), { p: [0, .48, -.02], wire: 0, cast: false })); ant.meshes.at(-1).visible = false; ant.hit = ant.meshes.at(-1);

  // neck
  for (let i = 0; i < 3; i++) body.add(cyl(.17 - i % 2 * .03, .07, 18), { p: [0, HY - .60 - i * .065, 0], color: i % 2 ? C.greyD : '#fff' });

  // torso: striped hexagon with the project screen
  const ch = chest.group; ch.position.y = -.43; const hex = (k) => roundPoly([[-.86, 0], [-.52, .66], [.52, .66], [.86, 0], [.52, -.66], [-.52, -.66]].map(([x, y]) => [x * k - Math.sign(x) * (k < 1 ? .0 : 0), y * k]), .1);
  chest.add(plate(hex(1), .62, 5), { angle: 20, wire: '#bfe8f3' }); chest.add(flat(hex(.925)), { map: paint(900, 690, (g, w, h) => stripes(g, w, h, C.yellow, C.yellowD, 46)), p: [0, 0, .313], wire: 0 });
  const led = new Led(74, 52, 9); chest.add(plate(rr(1.0, .73, .12), .06), { p: [0, .02, .33] }); chest.add(flat(rr(.91, .64, .09)), { map: led.t, p: [0, .02, .363], wire: '#a9dff0' });
  chest.add(flat(rr(.30, .30, .01)), { map: sticker('chat'), p: [-.60, .32, .372], r: [0, 0, .1], wire: 0 }); chest.add(flat(rr(.30, .30, .01)), { map: sticker('note'), p: [.60, -.27, .372], r: [0, 0, -.1], wire: 0 });
  chest.add(plate(rr(1.20, .25, .05), .06), { p: [0, -.80, .27], wire: '#bfe8f3' }); const belt = signTexture(900, 156, 'MY PROJECTS', { bg: C.yellow, fg: C.ink, font: '700 118px Overpass', plain: 1 }); chest.add(flat(rr(1.11, .175, .03)), { map: belt.t, p: [0, -.802, .302], wire: 0 });
  // back pack
  body.add(box(.9, .8, .22, .1), { p: [0, -.43, -.42], angle: 20 });

  const bb = new THREE.Group(); bb.rotation.y = Math.PI; bb.position.set(0, -.43, -.534); body.group.add(bb); body.add(flat(rr(.78, .2, .03)), { map: paint(780, 200, (g, w, h) => hazard(g, w, h, C.yellow, C.ink, 32, .3)), p: [0, .22, 0], wire: 0 }, bb); body.add(flat(rr(.4, .4, .01)), { map: sticker('sun'), p: [.2, -.12, .003], wire: 0 }, bb); body.add(flat(rr(.36, .36, .01)), { map: sticker('tag'), p: [-.2, -.12, .003], wire: 0 }, bb);

  // arms
  const arm = (s, pts, r = .055) => { body.add(cyl(.17, .16, 20), { color: C.purple, p: [s * .74, -.02, 0], r: [0, 0, Math.PI / 2], wire: C.wire }); return body.add(bend(pts, .13, r), { wire: C.wire, angle: 20 }); };
  arm(-1, [[-.84, -.02, 0], [-1.12, -.02, .02], [-1.36, .06, .30]]); 
  const lift = new THREE.Group(); card.group.position.set(-1.40, .10, .34); card.group.rotation.y = 16 * D2; card.group.add(lift);
  card.add(box(.20, .15, .15, .05, .02), { p: [0, -.02, 0], wire: C.wire }, lift); for (const x of [-.075, .075]) card.add(box(.055, .19, .055, .02, .008), { p: [x, -.13, .05], wire: C.wire }, lift);
  const cg = new THREE.Group(); cg.position.set(-.04, -.08, .02); lift.add(cg); card.add(plate(rr(1.20, .68, .10), .05), { p: [0, -.38, 0], wire: '#bfe8f3' }, cg); const cv = signTexture(1000, 540, 'CV', { font: '600 330px Inter,sans-serif' }); card.add(flat(rr(1.11, .59, .06)), { map: cv.t, p: [0, -.38, .028], wire: 0 }, cg); card.add(flat(rr(.30, .30, .01)), { map: sticker('star'), p: [-.45, -.58, .034], wire: 0 }, cg);
  arm(1, [[.84, -.02, 0], [1.12, -.02, .02], [1.20, -.46, .06], [1.14, -.92, .24]]); body.add(box(.21, .16, .17, .05, .02), { p: [1.14, -.96, .25], wire: C.wire }); for (const x of [-.08, .08]) body.add(tube([[1.14 + x * .8, -1.02, .25], [1.14 + x * 1.7, -1.12, .27], [1.14 + x * .7, -1.22, .28]], .028, 14, 8), { wire: C.wire });

  // legs with hazard shins and purple boots
  const legs = [-1, 1].map(s => { const l = new THREE.Group(); l.position.set(s * .30, -1.10, 0); body.group.add(l); body.add(cyl(.12, .14, 18), { p: [0, 0, 0], r: [0, 0, Math.PI / 2], wire: C.wire }, l); body.add(cyl(.07, .5, 12), { p: [0, -.22, 0], wire: C.wire }, l); const shin = cyl(.125, .36, 24); body.add(shin, { map: paint(512, 200, (g, w, h) => hazard(g, w, h, C.yellow, C.ink, 24, .2)), p: [0, -.52, 0], wire: C.wire }, l); body.add(box(.36, .22, .5, .08), { color: s > 0 ? C.purple : C.purple, p: [0, -.79, .07], angle: 20 }, l); body.add(box(.37, .06, .52, .03, .01), { p: [0, -.90, .07] }, l); return l; });
  body.add(tube([[.55, -1.05, .1], [.86, -1.35, .15], [.74, -1.75, .2], [.40, -1.55, .15]], .028, 40, 8, .5), { color: C.cable, wire: C.wire });

  card.anchor = [card.meshes[3]]; ant.anchor = [tip]; head.anchor = [head.meshes[0]];
  const prop = floppy(scene); let ex = 0, ey = 0, bl = 3, sw = 0, sv = 0, happy = 0;
  const M = {
    id: 'robot', root, parts, led, sign: cv, slides: led, prop, order: ['antenna', 'head', 'chest', 'card'], buttons: [], belt, pose: { yaw: -20 * D2, pitch: 3 * D2, roll: -3 * D2, s: 1, dx: .02, dy: -.06 }, poseP: { s: .82, dx: .17, dy: -.14 }, side: { head: 'left' },
    pops: [['chest', 268], ['card', 273], ['head', 277], ['antenna', 280], ['body', 282]], frames: [[head.meshes[0], tip], [card.meshes[3], card.meshes[4]], [body.meshes.at(-2), chest.meshes[6]]],
    act: { chest: 'work', head: 'about', card: 'cv', antenna: 'socials' }, look: [0, 0], stickV: [0, 0], coin() { },
    drawEyes(t) {
      const key = [ex * 11 | 0, ey * 5 | 0, Math.round(Math.min(1, Math.abs(bl - .07) / .07) * 15) * (bl < .14), bl < .14, happy].join(); if (key === this.key) return; this.key = key; const L = eyes.clear(), blink = bl < .14 ? Math.abs(bl - .07) / .07 : 1, h = Math.max(1, Math.round(15 * blink)), ox = ex * 11, oy = -ey * 5; for (const s of [-1, 1]) { const cx = 33 + s * 13 + ox, cy = 17 + oy; for (let y = -8; y <= 8; y++) for (let x = -6; x <= 6; x++) { let on; if (happy) { const r = Math.hypot(x, (y - 4) * 1.0); on = r < 7.2 && r > 4 && y < 3; } else { const q = Math.abs(x) / 5.2, w = Math.abs(y) / (h / 2 + .01); on = q ** 4 + w ** 4 < 1.05 && !(x > 0 && x < 4 && y < -2 && y > -6 && h > 9); } if (on) L.set(Math.round(cx + x), Math.round(cy + y)); } } if (happy) for (const [x, y] of [[-2, 0], [-1, 1], [0, 1], [1, 1], [2, 0]]) L.set(Math.round(33 + ox + x), Math.round(25 + oy + y)); L.flush();
    },
    update(t, dt, ui) {
      const k = Math.min(1, dt * 11); ex += (this.look[0] - ex) * k; ey += (this.look[1] - ey) * k; bl -= dt; if (bl < 0) bl = 2 + Math.random() * 3.5; happy = ui.hot === 'head' ? 1 : 0; this.drawEyes(t);
      hd.rotation.y = ex * .30; hd.rotation.x = -ey * .16; const a = (Math.sin(t * 1.15) * .018 - this.stickV[0] * .05) * ui.live, f = (a - sw) * 26 - sv * 2.6; sv += f * dt; sw += sv * dt; hang.position.y = 0; hang.rotation.z = 0; const R = 3.6, ang = sw; hang.rotation.z = ang; hang.position.set(Math.sin(ang) * R, R - Math.cos(ang) * R, 0);
      legs.forEach((l, i) => { l.rotation.x = Math.sin(t * 1.5 + i * 2.2) * .10 * ui.live; l.rotation.z = -sw * 1.6; }); lift.rotation.z = Math.sin(t * 1.3) * .025 * ui.live + (ui.hot === 'card' ? .06 : 0); ag.rotation.z = -sw * 2.2 + Math.sin(t * 2.1) * .03 * ui.live;
      waves.forEach(([m, i]) => { const on = ui.hot === 'antenna' ? .5 + .5 * Math.sin(t * 9 - i * 1.6) : 1; m.scale.setScalar(ui.hot === 'antenna' ? .9 + on * .2 : 1); }); prop.update(t, dt);
    }, nudge(v) { sv += v; },
  };
  return M;
}
