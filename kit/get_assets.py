"""Download the free Poly Haven furniture, textures and sky used by scene/build_template.py.
usage: ASSETS=/path/to/assets python3 get_assets.py      (needs api.polyhaven.com + dl.polyhaven.org reachable)"""
import json, urllib.request, os
A = os.environ.get('ASSETS', 'assets'); os.makedirs(A, exist_ok=True); os.chdir(A)
op = urllib.request.build_opener(); op.addheaders = [('User-Agent', 'house-tour-builder/1.0')]; urllib.request.install_opener(op)
get = lambda u: json.load(urllib.request.urlopen(u))
def dl(u, p):
    os.makedirs(os.path.dirname(p) or '.', exist_ok=True)
    if not os.path.exists(p): urllib.request.urlretrieve(u, p)
MODELS = ['sofa_02', 'sofa_03', 'modern_coffee_table_01', 'mid_century_lounge_chair', 'dining_table', 'dining_chair_02', 'gallinera_chair',
          'side_table_01', 'modern_wooden_cabinet', 'anthurium_botany_01', 'ceramic_vase_01', 'ceramic_vase_02', 'brass_vase_01',
          'hanging_picture_frame_02', 'modern_ceiling_lamp_01', 'painted_wooden_nightstand', 'Ottoman_01', 'modern_arm_chair_01',
          'planter_pot_clay', 'potted_plant_01', 'potted_plant_02', 'potted_plant_04', 'throw_pillows_01', 'wicker_basket_01', 'wooden_bowl_01']
TEX = ['laminate_floor_02', 'wood_floor_deck', 'white_plaster_02', 'painted_plaster_wall', 'marble_01', 'interior_tiles', 'long_white_tiles',
       'rough_linen', 'curly_teddy_natural', 'hessian_230', 'poly_wool_herringbone']
for m in MODELS:
    try:
        f = get(f'https://api.polyhaven.com/files/{m}')['gltf']['1k']['gltf']
        dl(f['url'], f'{m}/{m}.gltf')
        for k, v in f['include'].items(): dl(v['url'], f'{m}/{k}')
        print('ok', m)
    except Exception as e: print('fail', m, e)
for t in TEX:
    try:
        f = get(f'https://api.polyhaven.com/files/{t}')
        for mp in ['Diffuse', 'nor_gl', 'Rough']: dl(f[mp]['1k']['jpg']['url'], f'tex/{t}_{mp}.jpg')
        print('ok', t)
    except Exception as e: print('fail', t, e)
for name, hdri in [('sky', 'kloofendal_48d_partly_cloudy_puresky'), ('sky_ground', 'kloofendal_48d_partly_cloudy')]:
    try: dl(get(f'https://api.polyhaven.com/files/{hdri}')['hdri']['2k']['hdr']['url'], f'tex/{name}.hdr'); print('ok', name)
    except Exception as e: print('fail', name, e)
