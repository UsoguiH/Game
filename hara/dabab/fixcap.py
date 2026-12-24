import json,base64,subprocess,sys;sys.argv=['x','none']
src=open('shoot.py').read().split("if A[1]=='part'")[0];exec(src)
d=json.load(open('audio/tl.json'));X={9:.35,20:.3,22:.25};J=[]
for i in range(23):
    e=d['L'][i][1]+X.get(i,.25)
    if d['L'][i+1][0]-d['L'][i][1]<=.32:J.append((d['L'][i+1][0]-.02,e,i))
s=web();T=[]
with sync_playwright() as p:
    b,g=page(p);caps=g.evaluate('window.caps');new=[c for c in caps]
    old=sorted(caps+[[d['L'][i][1]+X.get(i,.25),''] for i in range(23) if d['L'][i+1][0]-d['L'][i][1]<=.32],key=lambda c:c[0])
    def at(c,t):
        r=''
        for a,x in c:
            if t>=a-.02:r=x
        return r
    run=[]
    for n in range(1994):
        a,b_=at(old,n/30),at(new,n/30)
        if a!=b_:
            if a:print('OLD HAS OTHER',n,a,b_)
            if run and run[-1][2]==b_ and run[-1][1]==n:run[-1][1]=n+1
            else:run.append([n,n+1,b_])
    for k,(a,z,x) in enumerate(run):open(f'/tmp/cap{k}.png','wb').write(base64.b64decode(g.evaluate(f'capPNG({a/30+.001})')));print(a,z,x)
    b.close()
s.terminate()
inp=[];fc='';last='0:v'
for k,(a,z,x) in enumerate(run):inp+=['-i',f'/tmp/cap{k}.png'];fc+=f"[{last}][{k+1}:v]overlay=0:0:enable='between(n,{a},{z-1})'[v{k}];";last=f'v{k}'
subprocess.run(['ffmpeg','-y','-v','error','-i','out/saudi_hara_baqala_final.mp4',*inp,'-filter_complex',fc[:-1],'-map',f'[{last}]','-map','0:a','-c:v','libx264','-crf','17','-preset','veryfast','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','copy','-movflags','+faststart','out/saudi_hara_baqala_final_v2.mp4'],check=True)
