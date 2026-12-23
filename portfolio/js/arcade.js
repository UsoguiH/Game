// The old arcade cabinet.
import { Part, THREE } from './stage.js';
import { C, roundPoly, rr, plate, box, flat, cyl, cylZ, ball, tube, bend, paint, hazard, stripes, panel, chevron, sticker, stamp, Led } from './kit.js';
import { signTexture, cartridge } from './bits.js';

const W = 2.06, D2 = Math.PI / 180;
export function arcade(scene, data) {
  const root = new THREE.Group(); scene.add(root);
  const P = n => new Part(n, root), body = P('body'), marquee = P('marquee'), screen = P('screen'), deck = P('deck'), coin = P('coin');
  const parts = { body, marquee, screen, deck, coin };

  // cabinet core and the two side panels (profile in z,y)
  const prof = [[-.86, -3.2, .02], [-.86, 2.02, .16], [.46, 2.02, .08], [.46, 1.42, .06], [.10, 1.25, .06], [.38, .04, .05], [.90, -.40, .06], [.90, -.60, .05], [.56, -.80, .1], [.56, -3.2, .02]];
  const side = [[-.93, -3.2, .02], [-.93, 2.14, .26], [.62, 2.14, .16], [.62, 1.36, .12], [.33, 1.18, .16], [.55, .12, .16], [1.04, -.34, .12], [1.04, -.66, .10], [.70, -.86, .16], [.70, -3.2, .02]];
  const core = plate(roundPoly(prof, .05), W - .1, 4); core.rotateY(-Math.PI / 2); body.add(core, { angle: 20 });
  const art = flip => paint(700, 1900, (g, w, h) => {      // z -.93…1.04 → x, y -3.2…2.14 → y
    const X = z => (z + .93) / 1.97 * w, Y = y => (2.14 - y) / 5.34 * h, poly = (c, ...p) => { g.fillStyle = c; g.beginPath(); p.forEach(([z, y], i) => g[i ? 'lineTo' : 'moveTo'](X(z), Y(y))); g.fill(); };
    g.fillStyle = '#fff'; g.fillRect(0, 0, w, h); poly(C.purple, [-1, -.2], [1.1, -1.35], [1.1, -3.3], [-1, -3.3]); poly(C.blue, [-1, .55], [1.1, -.6], [1.1, -1.0], [-1, .15]); g.save(); g.beginPath(); [[-1, .08], [1.1, -1.07], [1.1, -1.28], [-1, -.13]].forEach(([z, y], i) => g[i ? 'lineTo' : 'moveTo'](X(z), Y(y))); g.clip(); hazard(g, w, h, C.yellow, C.ink, 30, -.9); g.restore();
    g.strokeStyle = '#dcdce0'; g.lineWidth = 5; g.beginPath(); g.roundRect(X(-.72), Y(1.93), X(.26) - X(-.72), Y(.72) - Y(1.93), 40); g.stroke();
    const st = (n, z, y, s, a = 0) => { g.save(); g.translate(X(z), Y(y)); if (flip) g.scale(-1, 1); stamp(g, n, 0, 0, s, a); g.restore(); }; st('cube', -.28, 1.38, 250, -.1); st('tag', -.2, -1.35, 240, -.16); st('flame', .25, -1.95, 210, .1); st('sun', -.45, -2.15, 190); st('bolt', .02, .82, 150, .2);
  }), sideArt = { '-1': art(false), 1: art(true) };
  for (const s of [-1, 1]) {
    const g = plate(roundPoly(side, .1), .11, 5); g.rotateY(-Math.PI / 2); body.add(g, { p: [s * W / 2, 0, 0], angle: 20, wire: '#bfe8f3' });
    const f = flat(roundPoly(side.map(([z, y, r]) => [z * .93 + .003, y - (y > 0 ? .06 : -.06) * (y > -3 ? 1 : 0), r]), .1), 6); if (s > 0) f.rotateY(-Math.PI / 2); else { f.rotateY(-Math.PI / 2); } body.add(f, { map: sideArt[s], p: [s * (W / 2 + .058), 0, 0], wire: 0 });
  }

  // back: service hatch, vents, a strip of hazard tape
  body.add(plate(rr(1.5, 1.9, .1), .05), { p: [0, .35, -.885], wire: '#bfe8f3' }); body.add(plate(rr(1.1, .5, .06), .05), { p: [0, -1.45, -.885], wire: '#bfe8f3' }); const bk = new THREE.Group(); bk.rotation.y = Math.PI; bk.position.set(0, 0, -.913); body.group.add(bk); for (let i = 0; i < 6; i++) body.add(flat(rr(.86, .07, .035)), { color: C.greyD, p: [0, 1.0 - i * .13, 0], wire: 0 }, bk);
  body.add(flat(rr(1.9, .34, .01)), { map: paint(1120, 200, (g, w, h) => hazard(g, w, h, C.yellow, C.ink, 30, .2)), p: [0, -.92, -.03 + .008], wire: 0 }, bk); for (const [n, x, y, s, a] of [['flame', .42, -.12, .62, -.1], ['chat', -.42, .05, .5, .1], ['tag', -.2, -1.45, .6, 0], ['cube', .3, -1.5, .42, .1]]) body.add(flat(rr(s, s, .01)), { map: sticker(n), p: [x, y, .006], r: [0, 0, a], wire: 0 }, bk);

  // marquee
  const mq = marquee.group; mq.position.set(0, 1.735, .5); marquee.add(plate(rr(1.98, .62, .09), .12), { wire: '#bfe8f3' });
  const sign = signTexture(1024, 268, data.name); marquee.add(flat(rr(1.86, .5, .05)), { map: sign.t, p: [0, 0, .063], wire: 0 });
  marquee.add(flat(rr(.36, .36, .01)), { map: sticker('tag'), p: [.86, -.23, .068], r: [0, 0, -.1], wire: 0 });
  marquee.add(flat(rr(.32, .32, .01)), { map: sticker('star'), p: [-.86, -.24, .068], wire: 0 });
  // speaker grille under it
  const sp = new THREE.Group(); sp.position.set(0, 1.33, .30); sp.rotation.x = -65 * D2 + Math.PI / 2 * 0; body.group.add(sp); for (let i = -4; i <= 4; i++) body.add(cylZ(.032, .03, 10), { color: C.greyD, p: [i * .13, 0, .02], wire: 0 }, sp);

  // screen
  const sc = screen.group; sc.position.set(0, .645, .245); sc.rotation.x = -13 * D2; screen.add(plate(rr(1.84, 1.24, .12), .1), { wire: '#bfe8f3' });
  screen.add(flat(rr(1.74, 1.14, .09)), { color: C.grey, p: [0, 0, .052], wire: 0 });
  const led = new Led(92, 60, 8); const glass = screen.add(flat(rr(1.46, .95, .13)), { map: led.t, p: [0, .015, .058], wire: '#a9dff0' });
  { // white hood, like the visors on the traffic light
    const o = roundPoly([[-.80, -.30], [-.80, .56], [.80, .56], [.80, -.30]], .17), hood = new THREE.Shape(o.getPoints(8)); const inn = roundPoly([[-.75, -.34], [-.75, .51], [.75, .51], [.75, -.34]], .14); const pts = [...o.getPoints(8)]; const out = new THREE.Shape([new THREE.Vector2(-.8, -.3), ...arch(.8, .56, .19), new THREE.Vector2(.8, -.3), new THREE.Vector2(.755, -.3), ...arch(.755, .515, .15).reverse(), new THREE.Vector2(-.755, -.3)]); const g = plate(out, .2, 6); const p = g.attributes.position; for (let i = 0; i < p.count; i++) if (p.getZ(i) > 0) p.setZ(i, .1 - .17 * Math.max(0, Math.min(1, (.45 - p.getY(i)) / .75))); g.computeVertexNormals(); screen.add(g, { p: [0, .015, .15], angle: 24 }); }
  function arch(x, y, r, n = 8) { const a = []; for (let i = 0; i <= n; i++) { const t = Math.PI - i / n * Math.PI / 2; a.push(new THREE.Vector2(-x + r + Math.cos(t) * r, y - r + Math.sin(t) * r)); } for (let i = 0; i <= n; i++) { const t = Math.PI / 2 - i / n * Math.PI / 2; a.push(new THREE.Vector2(x - r + Math.cos(t) * r, y - r + Math.sin(t) * r)); } return a; }
  screen.add(flat(rr(.34, .34, .01)), { map: sticker('note'), p: [.76, -.47, .066], r: [0, 0, .1], wire: 0 });

  // control deck: striped yellow plate, joystick, six section buttons
  const dk = new THREE.Group(); deck.group.add(dk); dk.position.set(0, -.165, .665); dk.rotation.x = -49.8 * D2; deck.add(plate(rr(1.93, .72, .09), .09), { wire: '#bfe8f3' }, dk);
  deck.add(flat(rr(1.82, .61, .06)), { map: paint(1092, 366, (g, w, h) => stripes(g, w, h)), p: [0, 0, .048], wire: 0 }, dk);
  deck.add(plate(rr(1.93, .17, .05), .05), { p: [0, -.5, .93], wire: '#bfe8f3' }); deck.add(flat(rr(1.84, .1, .03)), { map: paint(1024, 60, (g, w, h) => { g.fillStyle = C.yellow; g.fillRect(0, 0, w, h); g.fillStyle = C.ink; for (let x = -60; x < w; x += 72) { g.beginPath(); g.moveTo(x + 40, 0); g.lineTo(x + 76, 0); g.lineTo(x + 36, h); g.lineTo(x, h); g.fill(); } }), p: [0, -.5, .957], wire: 0 });
  deck.add(flat(rr(.32, .32, .01)), { map: sticker('chat'), p: [-.80, .20, .056], r: [0, 0, .05], wire: 0 }, dk);
  deck.add(cylZ(.205, .035, 28), { p: [-.52, -.03, .06] }, dk); deck.add(cylZ(.15, .03, 24), { color: C.ink, p: [-.52, -.03, .08], wire: C.wire }, dk);
  const stick = new THREE.Group(); stick.position.set(-.52, -.03, .08); dk.add(stick); deck.add(cylZ(.034, .34, 12), { color: '#d3d3d6', p: [0, 0, .17], wire: C.wire }, stick); deck.add(cylZ(.075, .05, 16, .05), { p: [0, 0, .035] }, stick); const knob = deck.add(ball(.135, 18, 12), { color: C.red, p: [0, 0, .40], wire: C.wire, angle: 8 }, stick); deck.add(ball(.028, 8, 6), { color: '#fff', p: [-.06, .07, .505], wire: 0, pick: false }, stick);
  knob.userData.stick = 1;
  const cols = [C.blue, C.purple, C.red, C.lime, C.cyan, '#ff8a1c'], buttons = data.sections.map((s, i) => { const p = new Part('btn:' + s.id, root); p.group.position.copy(dk.position); p.group.rotation.copy(dk.rotation); const g = new THREE.Group(); g.position.set(-.06 + (i % 3) * .315 + (i > 2 ? .05 : 0), i > 2 ? -.155 : .135, .05); p.group.add(g); p.add(cylZ(.118, .04, 24), { p: [0, 0, .015] }, g); const cap = p.add(cylZ(.088, .09, 24, .08), { color: cols[i], p: [0, 0, .06], wire: C.wire }, g); p.add(flat(rr(.05, .022, .011)), { color: '#fff', p: [-.025, .035, .1065], r: [0, 0, .5], wire: 0, pick: false }, g); p.cap = cap; p.meshes.push(p.add(cylZ(.15, .02, 12), { p: [0, 0, 0], wire: 0 }, g)); parts[p.name] = p; return p; });

  // lower front: purple housing with the coin door, yellow INSERT COIN plate
  body.add(plate(rr(1.86, 2.5, .16), .07), { p: [0, -2.12, .60], wire: '#bfe8f3' }); body.add(flat(rr(1.76, 2.4, .12)), { map: paint(704, 960, (g, w, h) => { panel(g, w, h, 40, 24); g.save(); g.beginPath(); g.rect(0, h * .60, w, h * .13); g.clip(); hazard(g, w, h, C.yellow, C.ink, 30, -.45); g.restore(); stamp(g, 'sun', w * .86, h * .53, 120, .2); }), p: [0, -2.12, .637], wire: 0 });
  coin.add(plate(rr(1.18, .27, .05), .05), { p: [0, -1.115, .70], wire: '#bfe8f3' }); const ins = signTexture(900, 172, 'INSERT COIN', { bg: C.yellow, fg: C.ink, font: '700 128px Overpass', plain: 1 }); coin.add(flat(rr(1.09, .19, .03)), { map: ins.t, p: [0, -1.117, .727], wire: 0 });
  coin.add(plate(rr(.98, .78, .1), .06), { p: [0, -1.70, .665], wire: '#bfe8f3' }); coin.add(flat(rr(.88, .68, .06)), { color: C.grey, p: [0, -1.70, .697], wire: 0 });
  const slots = [-.215, .215].map(x => { const g = new THREE.Group(); g.position.set(x, -1.62, .70); coin.group.add(g); coin.add(plate(rr(.32, .42, .06), .04), { p: [0, 0, 0] }, g); const l = coin.add(flat(rr(.25, .35, .04)), { map: paint(200, 280, (c, w, h) => { c.fillStyle = C.lens; c.fillRect(0, 0, w, h); c.fillStyle = '#fff'; c.beginPath(); c.roundRect(w / 2 - 9, 44, 18, 112, 9); c.fill(); c.fillStyle = C.red; c.beginPath(); c.roundRect(34, 186, w - 68, 60, 12); c.fill(); c.fillStyle = '#fff'; c.font = '700 40px Inter'; c.textAlign = 'center'; c.fillText('25¢', w / 2, 231); }), p: [0, 0, .023], wire: '#a9dff0' }, g); return l; });
  coin.add(plate(rr(.62, .1, .04), .05), { p: [0, -1.96, .705] }); const token = coin.add(cylZ(.11, .025, 24), { color: C.yellow, p: [-.215, -1.4, .8], wire: 0, pick: false }); token.visible = false;

  // conduit on the right side with the purple cable
  body.add(bend([[W / 2 - .05, 1.02, -.45], [W / 2 + .36, 1.02, -.45], [W / 2 + .36, -1.62, -.45], [W / 2 - .05, -1.62, -.45]], .16, .042), { wire: C.wire, angle: 20 }); for (const y of [1.02, -1.62]) body.add(cyl(.075, .07, 14), { p: [W / 2 + .1, y, -.45], r: [0, 0, Math.PI / 2], wire: C.wire }); body.add(box(.2, .42, .2, .04), { p: [W / 2 + .36, -.42, -.45], wire: C.wire });
  body.add(tube([[W / 2 + .36, -1.4, -.45], [W / 2 + .40, -1.95, -.35], [W / 2 + .30, -2.25, -.1], [W / 2 + .05, -2.0, .18]], .03, 40, 8, .5), { color: C.cable, wire: C.wire });

  const prop = cartridge(scene, data.name);
  const order = ['marquee', 'screen', ...buttons.map(b => b.name), 'coin'];
  let sx = 0, sy = 0, coinT = -1;
  return {
    id: 'arcade', root, parts, led, sign, slides: led, prop, order, buttons, glass, coinPlate: ins, pose: { yaw: -31 * D2, pitch: 9 * D2, roll: -2.4 * D2, s: .93, dx: -.06, dy: .14 }, poseP: { s: .80, dx: 0, dy: .0 },
    pops: [['screen', 268], ['marquee', 273], ['deck', 276], ['btn', 279], ['coin', 281], ['body', 283]],
    frames: [[marquee.meshes[0]], [deck.meshes[0], deck.meshes[2]], [coin.meshes[2], coin.meshes[0]]], stickAt: () => stick.getWorldPosition(new THREE.Vector3()),
    act: { 'screen': 'work', 'marquee': 'about', 'coin': 'contact' }, stickV: [0, 0], press: null, coin() { coinT = 0; },
    update(t, dt, ui) {
      const [tx, ty] = this.stickV; sx += (tx - sx) * Math.min(1, dt * 16); sy += (ty - sy) * Math.min(1, dt * 16); stick.rotation.set(-sy * .5, sx * .5, 0);
      for (const b of buttons) { const d = b.name === this.press ? .03 : b.name === ui.hot ? .018 : 0; b.cap.position.z += (.06 - d - b.cap.position.z) * Math.min(1, dt * 24); }
      if (coinT >= 0) { coinT += dt; token.visible = coinT < .75; const k = Math.min(1, coinT / .5); token.position.set(-.215, -1.0 - .53 * k * k, 1.0 - .22 * k - Math.max(0, coinT - .5) * .9); token.rotation.set(0, coinT < .5 ? coinT * 14 : Math.PI / 2, 0); if (coinT > .75) coinT = -1; }
      prop.update(t, dt);
    },
  };
}
