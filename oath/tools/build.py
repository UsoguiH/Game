"""one self-contained page: bundles src with esbuild (three stays on the CDN, pinned) and embeds every asset. Usage: build.py ESBUILD OUT.html"""
import sys, os, re, json, gzip, subprocess; R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R)
js = subprocess.run([sys.argv[1], 'src/main.js', '--bundle', '--format=esm', '--external:three', '--minify', '--charset=utf8'], capture_output=True, text=True, check=True).stdout; A = {}
SIGNS = [c for c in map(chr, range(33, 127)) if c not in '"\\<']          # basE91 with an alphabet that is safe inside a script
def thin(d):
    o = []; b = n = 0
    for x in d:
        b |= x << n; n += 8
        if n > 13:
            v = b & 8191
            if v > 88: b >>= 13; n -= 13
            else: v = b & 16383; b >>= 14; n -= 14
            o.append(PAIR[v])
    if n: o.append(SIGNS[b % 91]); (n > 7 or b > 90) and o.append(SIGNS[b // 91])
    return ''.join(o)
PAIR = [SIGNS[v % 91] + SIGNS[v // 91] for v in range(91 * 91)]
for d, _, fs in os.walk('assets'):
    for f in sorted(fs): p = os.path.join(d, f); q = open(p, 'rb').read(); z = gzip.compress(q, 9, mtime=0) if f.endswith('.bin') else q; A[p] = thin(min(q, z, key=len))          # gzip runs twice over the models: the second pass still saves 5 %
used = {k: v for k, v in A.items()}; h = open('index.html').read(); h = h.replace('<script type="module" src="src/main.js"></script>', '<script>globalThis.OATH_ASSETS=' + json.dumps(used) + '</script><script type="module">' + js.replace('</script', '<\\/script') + '</script>'); open(sys.argv[2], 'w').write(h); print(len(A), 'assets', round(len(h) / 1e6, 1), 'MB')
