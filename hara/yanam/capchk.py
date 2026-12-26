# python3 ../capchk.py : words that must never be read on the screen, and when they would be
import sys;src=open('shoot.py').read().split("if A[1]=='part'")[0];sys.argv=['x','none'];exec(src)
s=web()
with sync_playwright() as p:
    b,g=page(p);print(g.evaluate("window.caps.filter(c=>c[1].includes('تيت')).map(c=>{const n=window.caps.find(q=>q[0]>c[0]);return [c,n]})"));b.close()
s.terminate()
