"""Copy the game to a folder with its 3D assets joined into a few packs: python3 tools/pack.py OUT_DIR [extension]"""
import glob, json, os, shutil, sys
out, ext = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else 'bin'
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); os.chdir(root)
os.makedirs(out + '/assets', exist_ok=True)
files = sorted(f for d in ('chars', 'props', 'tex') for f in glob.glob(f'assets/{d}/*') if 'wooden_barrels_01' not in f)
HEAD = b'TALLOWROWPACK\0\0\0'  # so a host never mistakes a pack for the first image in it
at, n, buf = {}, 0, HEAD
def flush():
    global n, buf
    if len(buf) > len(HEAD): open(f'{out}/assets/pack{n}.{ext}', 'wb').write(buf); n += 1; buf = HEAD
for f in files:
    b = open(f, 'rb').read(); at[f] = [f'assets/pack{n}.{ext}', len(buf), len(b)]; buf += b + b'\0' * (-len(b) % 4)
    if len(buf) > 4 << 20: flush()
flush()
for d in ('js', 'css', 'vendor', 'assets/fonts', 'assets/icons'): shutil.copytree(d, f'{out}/{d}', dirs_exist_ok=True)
open(out + '/js/pack.js', 'w').write('window.PACK=' + json.dumps({'at': at}, separators=(',', ':')))
h = open('index.html').read(); m = '<script type="importmap">'; assert m in h
open(out + '/index.html', 'w').write(h.replace(m, '<script src="js/pack.js"></script>\n' + m, 1))
