// =====================================================================
// 9y. THE ROAD OF SHADOWS: every pillar the courier can slip through, in order.
//     The page and the zone worker read the same list, so stone and play always agree.
//     a = heading in degrees (0 = +z, 90 = +x), d = metres, b = beats of the leap that ends here
// =====================================================================
const BEAT = .6;                                                              // 100 beats a minute
const ROAD = (() => {
  const L = []; let x = -2.75, z = .95; const put = (o, a = 0, d = 0, b = 2) => { x += Math.sin(a * Math.PI / 180) * d; z += Math.cos(a * Math.PI / 180) * d; const e = { i: L.length, x: +x.toFixed(2), z: +z.toFixed(2), y: .30, r: .40, h: 2.9, b, pr: 1.55, up: 1.5, k: 'col', sec: 0, ...o }; L.push(e); return e; };
  put({ k: 'stair', y: -.36, h: 3.3, pr: 0 });
  // 0 learning: three quiet leaps
  put({}, -30, 6.0); put({ h: 3.3 }, -50, 6.2); put({ pr: 2.5, k: 'rest', h: 3.6 }, -76, 6.4);
  // 1 the pulse: a winding row
  const S1 = { sec: 1 }; put({ ...S1, side: 1 }, -58, 6.2); put({ ...S1, side: -1, h: 2.5 }, -36, 6.2); put({ ...S1, side: 1 }, -78, 6.4); put({ ...S1, side: -1, h: 3.4 }, -112, 6.4); put({ ...S1, side: 1 }, -64, 6.6);
  // 2 the pillars that cannot hold you: they fall as you leave
  const S2 = { sec: 2, k: 'fall' }; put({ ...S2, h: 3.8 }, -40, 6.8); put({ ...S2, h: 4.2, side: -1 }, -72, 6.8); put({ ...S2, h: 3.7, side: 1 }, -100, 6.8); put({ ...S2, h: 4.4 }, -62, 6.8);
  // 3 lamps on rafts, never where they were
  const S3 = { sec: 3, k: 'raft', y: .34, h: 2.5, pr: 1.25 }; put({ ...S3, sw: 1.5 }, -24, 7.2); put({ ...S3, sw: -1.6, side: 1 }, -80, 7.2); put({ ...S3, sw: 1.7, side: -1 }, -112, 7.2);
  // 4 the great column: hold on, climb round it, let go
  put({ sec: 4, k: 'spin', r: 1.0, h: 12.4, top: 8.6, pr: 2.7 }, -150, 8.2);
  // 5 night. The longest leap so far, then a chain that lights the dark
  const S5 = { sec: 5 }; put({ ...S5, b: 4, up: 3.4, pr: 1.9, h: 3.4 }, 180, 25); put({ ...S5, side: 1 }, 160, 8.0); put({ ...S5, side: -1, h: 3.4 }, 118, 8.4); put({ ...S5, side: 1 }, 84, 8.6); put({ ...S5, side: -1, h: 3.3 }, 108, 8.6);
  for (let i = 0; i < 4; i++) put({ ...S5, up: .75, r: .34, h: 2.2 + .25 * i, pr: 1.15 }, [70, 48, 30, 48][i], 4.7, 1);
  // 6 a round island that is not an island
  put({ sec: 6, k: 'isle', y: 1.62, h: 1.7, r: .30, pr: 1.5, up: 2.6, b: 4 }, -20, 12);
  // 7 the crown: a ring of pillars that climbs like a stair
  { const cx = -30.5, cz = 3.4, R = 6.2, n = 9; for (let j = 0; j < n; j++) { const a = (262 + j * 40.5) * Math.PI / 180, e = put({ sec: 7, up: j ? .8 : 4.2, b: j ? 1 : 4, r: .36, pr: 1.1, y: .35 + j * .62, h: 2.1 }); e.x = +(cx + Math.sin(a) * R).toFixed(2); e.z = +(cz + Math.cos(a) * R).toFixed(2); } L.crown = { x: cx, z: cz, R }; x = L[L.length - 1].x; z = L[L.length - 1].z; }
  // 8 the leap over the edge of the world
  put({ sec: 8, k: 'sky', h: 0, y: 9, b: 6, up: 6 }, 190, 17);
  return L;
})();
const WHALE_AT = { x: ROAD.find(q => q.k === 'isle').x, z: ROAD.find(q => q.k === 'isle').z };
