// Loads textures, scanned props and characters; everything is fetched relative to index.html.
import * as THREE from 'three';
import { GLTFLoader } from '../vendor/loaders/GLTFLoader.js';
import { mergeGeometries } from '../vendor/utils/BufferGeometryUtils.js';
import { patch, Q } from './engine.js';
import { Rig } from './chars.js';

export const TEX = {}, PROPS = {}, RIGS = {};
const TN = 'hangar_concrete_floor concrete_floor_worn_001 concrete_floor_damaged_01 concrete_wall_006 concrete_wall_004 factory_wall worn_corrugated_iron rusty_metal_02 rusty_metal_sheet metal_plate green_metal_rust brown_mud_dry brown_mud sandy_gravel_02 dirt_floor weathered_planks old_planks_02 hessian_230 rusty_painted_metal rubble plastered_wall_04 damp_sand fabric_leather_01 rough_linen'.split(' ');
const TALL = ['hangar_concrete_floor', 'concrete_floor_worn_001', 'concrete_floor_damaged_01', 'brown_mud_dry', 'brown_mud', 'dirt_floor', 'damp_sand'];
const PN = 'Barrel_01 barrel_03 old_tyre wooden_crate_01 wooden_crate_02 old_military_crate cement_bag overhead_crane modular_industrial_pipes_01 caged_hanging_light industrial_wall_lamp tool_cart portable_generator barrel_stove treasure_chest old_military_compressor covered_car concrete_road_barrier propane_tank street_lamp_01 metal_jerrycan WoodenTable_01 vintage_oil_lamp hand_truck utility_box_01 trashbag machete wooden_handle_saber antique_estoc antique_katana_01 ornate_medieval_mace ornate_medieval_dagger ornate_war_hammer wooden_axe sledgehammer_01 kite_shield old_gas_mask metal_tool_chest shrub_02 weed_plant_02 brass_goblets pocket_watch brass_pot_01 pipe_wrench namaqualand_boulder_02 ocean_buoy old_drill_press'.split(' ');
export const RN = ['player', 'scrapper', 'tinker', 'brute', 'civ'];
let done = 0, total = 1, cb = () => { };
const tick = p => p.then(r => { done++; cb(done / total); return r; });
// A published copy can carry its assets in a few packs (tools/pack.py writes them and sets window.PACK).
const packs = {}, packed = async (u, k) => { const [f, o, n] = PACK.at[u], b = await (packs[f] ||= raw(f, 'arrayBuffer')), a = b.slice(o, o + n); return k === 'arrayBuffer' ? a : k === 'json' ? JSON.parse(new TextDecoder().decode(a)) : new Blob([a], { type: 'image/webp' }); }, PACK = window.PACK;
const get = (u, k) => PACK?.at[u] ? packed(u, k) : raw(u, k);
const raw = async (u, k) => { for (let i = 0; ; i++) try { const r = await fetch(u); if (!r.ok) throw Error(u + ' ' + r.status); return await r[k](); } catch (e) { if (i > 1) throw e; } };
async function tex(u, srgb, rep = true) {
  const b = await get(u, 'blob'); const im = await createImageBitmap(b, { colorSpaceConversion: 'none', premultiplyAlpha: 'none' }); const t = new THREE.Texture(im); t.flipY = false; if (srgb) t.colorSpace = THREE.SRGBColorSpace; if (rep) t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = Q.level ? 8 : 2; t.needsUpdate = true; return t;
}
export async function loadAll(onp, only) {
  cb = onp || cb; const j = [], gl = new GLTFLoader(); const rn = only?.rigs || RN, tn = only?.tex || TN, pn = only?.props || PN;
  for (const n of tn) j.push((async () => { const [d, m, h] = await Promise.all([tex(`assets/tex/${n}_d.webp`, 1), tex(`assets/tex/${n}_n.webp`), TALL.includes(n) ? tex(`assets/tex/${n}_h.webp`) : null]); TEX[n] = { d, n: m, h }; })());
  for (const n of pn) j.push((async () => { const g = await gl.parseAsync(await get(`assets/props/${n}.glb`, 'arrayBuffer'), ''); PROPS[n] = prep(n, g.scene); })());
  for (const n of rn) j.push((async () => { const p = `assets/chars/${n}`, [h, b, a, c, m, o] = await Promise.all([get(p + '.json', 'json'), get(p + '.bin', 'arrayBuffer'), get(p + '_anim.bin', 'arrayBuffer'), tex(p + '_c.webp', 1, 0), tex(p + '_n.webp', 0, 0), tex(p + '_o.webp', 0, 0)]); RIGS[n] = new Rig(h, b, a, { c, n: m, o }); })());
  total = j.length; await Promise.all(j.map(tick));
}
const GLOW = /light|bulb|lamp|glass|emis/i;
function prep(n, s) { // flatten to [geometry, material] pairs, base at y=0
  s.updateMatrixWorld(true); const by = new Map(); s.traverse(o => { if (!o.isMesh) return; const g = o.geometry.clone().applyMatrix4(o.matrixWorld); for (const k of Object.keys(g.attributes)) if (!['position', 'normal', 'uv'].includes(k)) g.deleteAttribute(k); (by.get(o.material) || by.set(o.material, []).get(o.material)).push(g); });
  const parts = [], bb = new THREE.Box3(); for (const [m, gs] of by) { const g = gs.length > 1 ? mergeGeometries(gs.map(x => x.index ? x : x)) : gs[0]; g.computeBoundingBox(); bb.union(g.boundingBox); parts.push({ g, m }); }
  const WEAP = /machete|saber|estoc|katana|mace|hammer|axe|sledge|shield|mask|watch|goblet/.test(n); if (!WEAP) { const c = bb.getCenter(new THREE.Vector3()); parts.forEach(p => p.g.translate(-c.x, -bb.min.y, -c.z)); bb.translate(new THREE.Vector3(-c.x, -bb.min.y, -c.z)); }
  for (const p of parts) { const m = p.m; m.envMapIntensity = 1; if (m.transparent && !/shrub|weed/.test(n)) { m.transparent = false; m.opacity = 1; } if (/shrub|weed/.test(n)) { m.transparent = false; m.alphaTest = .4; m.side = THREE.DoubleSide; } if (m.emissiveMap || (GLOW.test(m.name) && /glass|bulb|light$/i.test(m.name))) m.emissive.setRGB(1, 1, 1); patch(m, WEAP ? { rim: .25 } : { sat: /cement/.test(n) ? .3 : .82, dust: /lamp|light|shrub/.test(n) ? 0 : .8, macro: .25, rim: .12 }); }
  return { parts, bb, size: bb.getSize(new THREE.Vector3()) };
}
/** single mesh/group for hand-held or attached props */
export function propMesh(n) { const g = new THREE.Group(); for (const p of PROPS[n].parts) { const m = new THREE.Mesh(p.g, p.m); m.castShadow = true; m.receiveShadow = true; g.add(m); } return g; }
