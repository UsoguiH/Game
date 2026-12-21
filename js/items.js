// Items, loot rolls, prices and the player's sheet.
export const RAR = [{ n: 'WORN', c: '#cfc4ae', m: 1 }, { n: 'SOUND', c: '#86b7ab', m: 1.25 }, { n: 'FINE', c: '#f2b544', m: 1.55 }, { n: 'MASTERWORK', c: '#e9604a', m: 2 }];
// slot blade: d damage, sp speed, r reach (m), st stagger, L model length in hand, g grip fraction
export const DEF = {
  machete: { slot: 'blade', n: 'Row Machete', model: 'machete', d: 14, sp: 1.12, r: 1.75, st: 1, L: .86, g: .13, v: 16, t: 1 },
  sabre: { slot: 'blade', n: "Scrapper's Sabre", model: 'wooden_handle_saber', d: 17, sp: 1.08, r: 1.9, st: 1, L: .98, g: .12, v: 26, t: 1 },
  wrench: { slot: 'blade', n: "Fitter's Wrench", model: 'pipe_wrench', d: 20, sp: .95, r: 1.65, st: 1.6, L: .72, g: .15, v: 22, t: 1 },
  axe: { slot: 'blade', n: 'Bulkhead Axe', model: 'wooden_axe', d: 24, sp: .92, r: 1.75, st: 1.5, L: .86, g: .16, v: 38, t: 1 },
  longcut: { slot: 'blade', n: 'The Long Cut', model: 'antique_katana_01', d: 25, sp: 1.18, r: 2.05, st: 1, L: 1.08, g: .13, v: 64, t: 2 },
  mace: { slot: 'blade', n: 'Governor Mace', model: 'ornate_medieval_mace', d: 30, sp: .9, r: 1.75, st: 2, L: .84, g: .14, v: 72, t: 2 },
  hammer: { slot: 'blade', n: 'Tappet Hammer', model: 'ornate_war_hammer', d: 32, sp: .92, r: 1.8, st: 1.9, L: .92, g: .14, v: 78, t: 2 },
  estoc: { slot: 'blade', n: 'Estoc of the Crest', model: 'antique_estoc', d: 34, sp: 1.12, r: 2.3, st: 1.1, L: 1.28, g: .12, v: 120, t: 3 },
  maul: { slot: 'blade', n: 'Sluice Maul', model: 'sledgehammer_01', d: 46, sp: .76, r: 2.0, st: 3, L: 1.1, g: .2, v: 110, t: 3 },
  shield: { slot: 'guard', n: 'Gate Shield', model: 'kite_shield', a: 5, v: 34, t: 1 },
  mask: { slot: 'charm', n: 'Dust Mask', model: 'old_gas_mask', w: 14, v: 30, t: 1 },
  watch: { slot: 'charm', n: 'Stopped Watch', model: 'pocket_watch', cr: 5, v: 46, t: 1 },
  lamp: { slot: 'charm', n: 'Spare Chimney', model: 'vintage_oil_lamp', gl: 14, v: 40, t: 1 },
  cups: { slot: 'salvage', n: 'Brass Cups', model: 'brass_goblets', v: 24, t: 1 }, pot: { slot: 'salvage', n: 'Lidded Pot', model: 'brass_pot_01', v: 15, t: 1 }, can: { slot: 'salvage', n: 'Fuel Can', model: 'metal_jerrycan', v: 18, t: 1 },
  chest: { slot: 'salvage', n: 'Tool Chest', model: 'metal_tool_chest', v: 32, t: 1 }, knife: { slot: 'salvage', n: 'Ceremonial Knife', model: 'ornate_medieval_dagger', v: 48, t: 2 },
};
const AFX = [['cr', 'CRITICAL', '%', 3, 4], ['le', 'GLASS PER KILL', '', 2, 3], ['wi', 'STAMINA', '', 6, 8], ['ar', 'ARMOUR', '', 1, 2], ['lu', 'LUCK', '', 5, 8], ['dm', 'DAMAGE', '%', 5, 7]];
export const AFXN = Object.fromEntries(AFX.map(a => [a[0], a]));
let uid = Date.now() % 1e6;
export function make(id, lvl = 1, rar = 0, plus = 0) { const i = { u: ++uid, id, lvl, rar, plus, ax: {} }; if (DEF[id].slot !== 'salvage') { const p = [...AFX]; for (let k = 0; k < rar; k++) { const a = p.splice(Math.random() * p.length | 0, 1)[0]; i.ax[a[0]] = Math.round((a[3] + Math.random() * a[4]) * (1 + lvl * .12)); } } return i; }
export const isNew = i => !i.seen;
const lv = i => 1 + (i.lvl - 1) * .16, pl = i => 1 + i.plus * .14, rm = i => RAR[i.rar].m;
export function stat(i) { const d = DEF[i.id], k = lv(i) * pl(i) * (1 + (rm(i) - 1) * .6); const o = { ...i.ax }; const add = (a, v) => v && (o[a] = Math.round((o[a] || 0) + v)); add('dmg', d.d && d.d * k); add('ar', d.a && d.a * k); add('wi', d.w && d.w * k); add('cr', d.cr && d.cr * (1 + (k - 1) * .5)); add('gl', d.gl && d.gl * k); return o; }
export const price = i => Math.round(DEF[i.id].v * lv(i) * rm(i) * (1 + i.plus * .45));
export const forgeCost = i => Math.round((30 + DEF[i.id].v * .5) * Math.pow(1.48, i.plus) * rm(i) * (1 + (i.lvl - 1) * .1));
export const power = i => { const s = stat(i); return (s.dmg || 0) * DEF[i.id].sp + (s.ar || 0) * 4 + (s.cr || 0) * 2 + (s.wi || 0) + (s.gl || 0) + (s.le || 0) * 2 + (s.lu || 0) * .5 + (s.dm || 0) * 1.5; };
export function roll(lvl, luck = 0, bias = 0) {
  const r = Math.random() * 100 - luck * .35 - bias; const rar = r < 4 + lvl ? 3 : r < 17 + lvl * 1.5 ? 2 : r < 46 ? 1 : 0; const tier = Math.min(3, 1 + (lvl + (rar > 1 ? 1 : 0)) / 2 | 0);
  const q = Math.random(), slot = q < .42 ? 'salvage' : q < .74 ? 'blade' : q < .86 ? 'guard' : 'charm'; const pool = Object.keys(DEF).filter(k => DEF[k].slot === slot && DEF[k].t <= tier && k !== 'machete'); const w = pool.map(k => DEF[k].t === tier ? 2 : 1); let x = Math.random() * w.reduce((a, b) => a + b); const id = pool[w.findIndex(v => (x -= v) < 0)] || pool[0]; return make(id, lvl, rar);
}
export const STATS = [['glass', 'GLASS', 'Thicker chimney. +12 maximum glass', 12], ['edge', 'EDGE', 'Harder hits. +6% damage', 6], ['wind', 'STAMINA', 'Longer breath. +9 stamina', 9], ['luck', 'LUCK', 'Better finds. +6 luck, +1% critical', 6]];
export const trainCost = l => Math.round(36 * Math.pow(1.38, l));
export function fresh() { const b = make('machete'); b.seen = 1; return { v: 1, scrip: 40, depth: 1, best: 1, st: { glass: 0, edge: 0, wind: 0, luck: 0 }, bag: [b], eq: { blade: b.u, guard: null, charm: null }, kills: 0, oil: 3 }; }
export function sheet(S) {
  const E = Object.values(S.eq).map(u => S.bag.find(i => i.u === u)).filter(Boolean), t = {}; for (const i of E) { const s = stat(i); for (const k in s) t[k] = (t[k] || 0) + s[k]; }
  return { glass: 100 + S.st.glass * 12 + (t.gl || 0), dmg: (t.dmg || 6) * (1 + S.st.edge * .06) * (1 + (t.dm || 0) / 100), wind: 100 + S.st.wind * 9 + (t.wi || 0), luck: S.st.luck * 6 + (t.lu || 0), crit: 5 + S.st.luck + (t.cr || 0), ar: t.ar || 0, leech: t.le || 0, gear: 1 + E.reduce((a, i) => a + i.plus + i.rar + i.lvl - 1, 0), blade: E.find(i => DEF[i.id].slot === 'blade'), guard: E.find(i => DEF[i.id].slot === 'guard') };
}
const KEY = 'under-tallow-row';
export const save = S => { try { localStorage.setItem(KEY, JSON.stringify(S)); } catch { } }, load = () => { try { const s = JSON.parse(localStorage.getItem(KEY)); if (s?.v === 1) { uid = Math.max(uid, ...s.bag.map(i => i.u)); return s; } } catch { } return null; };
