"""one self-contained page: bundles src with esbuild (three stays on the CDN, pinned) and embeds every asset. Usage: build.py ESBUILD OUT.html"""
import sys, os, re, base64, json, subprocess; R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R)
js = subprocess.run([sys.argv[1], 'src/main.js', '--bundle', '--format=esm', '--external:three', '--minify', '--charset=utf8'], capture_output=True, text=True, check=True).stdout; MT = dict(webp='image/webp', json='application/json', bin='application/octet-stream'); A = {}
for d, _, fs in os.walk('assets'):
    for f in sorted(fs): p = os.path.join(d, f); A[p] = f'data:{MT[f.rsplit(".", 1)[1]]};base64,' + base64.b64encode(open(p, 'rb').read()).decode()
used = {k: v for k, v in A.items()}; h = open('index.html').read(); h = h.replace('<script type="module" src="src/main.js"></script>', '<script>globalThis.OATH_ASSETS=' + json.dumps(used) + '</script><script type="module">' + js.replace('</script', '<\\/script') + '</script>'); open(sys.argv[2], 'w').write(h); print(len(A), 'assets', round(len(h) / 1e6, 1), 'MB')
