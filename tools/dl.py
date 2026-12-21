import json,os,sys,urllib.request,concurrent.futures as cf
UA={'User-Agent':'asset-fetch/1.0'}
def get(u):
    for i in range(3):
        try: return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=40).read()
        except Exception as e: err=e
    raise err
M="Barrel_01 barrel_03 old_tyre wooden_crate_01 wooden_crate_02 old_military_crate cement_bag overhead_crane modular_industrial_pipes_01 caged_hanging_light industrial_wall_lamp tool_cart steel_frame_shelves_01 portable_generator barrel_stove treasure_chest old_military_compressor covered_car concrete_road_barrier propane_tank street_lamp_01 metal_jerrycan wooden_barrels_01 WoodenTable_01 vintage_oil_lamp hand_truck modular_electricity_poles utility_box_01 rusted_wheel_rim_01 trashbag machete wooden_handle_saber antique_estoc ornate_medieval_mace ornate_war_hammer wooden_axe sledgehammer_01 kite_shield antique_katana_01 ornate_medieval_dagger old_gas_mask metal_tool_chest shrub_02 weed_plant_02 brass_goblets pocket_watch brass_pot_01 pipe_wrench lantern_chandelier_01 namaqualand_boulder_02 ocean_buoy street_lamp_02 rusted_spade_01 old_drill_press Lantern_01".split()
T="hangar_concrete_floor concrete_floor_worn_001 concrete_floor_damaged_01 concrete_wall_006 concrete_wall_004 factory_wall worn_corrugated_iron rusty_metal_02 rusty_metal_sheet metal_plate green_metal_rust brown_mud_dry brown_mud sandy_gravel_02 dirt_floor weathered_planks old_planks_02 hessian_230 brown_leather fabric_leather_01 fabric_leather_02 rough_linen rusty_painted_metal rubble plastered_wall_04 damp_sand".split()
jobs=[]
def model(m):
    d=json.loads(get(f'https://api.polyhaven.com/files/{m}'))['gltf']['1k']['gltf']
    base=f'assets/m/{m}'; out=[(d['url'],f'{base}/{m}.gltf')]
    out+=[(v['url'],f'{base}/{k}') for k,v in d['include'].items()]; return out
def tex(t):
    d=json.loads(get(f'https://api.polyhaven.com/files/{t}')); o=[]
    for k,n in (('Diffuse','d'),('nor_gl','n'),('Rough','r'),('Displacement','h')):
        if k in d: o.append((d[k]['1k']['jpg']['url'],f'assets/t/{t}_{n}.jpg'))
    return o
def fetch(j):
    u,p=j
    if os.path.exists(p): return
    os.makedirs(os.path.dirname(p),exist_ok=True); open(p,'wb').write(get(u))
with cf.ThreadPoolExecutor(24) as ex:
    fs={ex.submit(model,m):m for m in M}; fs.update({ex.submit(tex,t):t for t in T})
    for f in cf.as_completed(fs):
        try: jobs+=f.result()
        except Exception as e: print('ERR',fs[f],e)
    for r in ex.map(lambda j:(lambda:fetch(j))(),jobs): pass
print(len(jobs))
