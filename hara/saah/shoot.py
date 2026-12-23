"""python3 shoot.py stills sheet.jpg 0 1.5 3 ...   |   python3 shoot.py film [workers]   |   python3 shoot.py page sheet.html out.png"""
import subprocess,time,sys,base64,os
from playwright.sync_api import sync_playwright
A=sys.argv;PORT=8100+os.getpid()%800
def web():s=subprocess.Popen(['python3','-m','http.server',str(PORT),'--bind','127.0.0.1'],stdout=-3,stderr=-3);time.sleep(.8);return s
def page(p,url='film.html',vp=(1700,1560)):
    import os;ex={'executable_path':'/usr/bin/google-chrome'} if os.path.exists('/usr/bin/google-chrome') else {};b=p.chromium.launch(**ex,args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);g=b.new_page(viewport={'width':vp[0],'height':vp[1]});g.on('pageerror',lambda e:(print('ERR',e,flush=True),os._exit(3)));g.goto(f'http://127.0.0.1:{PORT}/{url}');g.wait_for_function('window.ready',timeout=90000);return b,g
def part(a,b,name):
    s=web()
    try:
        with sync_playwright() as p:
            br,g=page(p);f=subprocess.Popen(f'ffmpeg -y -v error -f image2pipe -c:v mjpeg -framerate 30 -i - -c:v libx264 -crf 18 -preset veryfast -pix_fmt yuv420p -r 30 -colorspace bt709 -color_primaries bt709 -color_trc bt709 out/tmp_{name}.mp4'.split(),stdin=subprocess.PIPE);t=time.time()
            for n in range(a,b):
                f.stdin.write(base64.b64decode(g.evaluate(f'shot({n})')))
                if n%60==0:print(name,n,round(time.time()-t),flush=True)
            f.stdin.close();assert f.wait()==0;os.rename(f'out/tmp_{name}.mp4',f'out/{name}.mp4')
    finally:s.terminate()
if A[1]=='part':part(int(A[2]),int(A[3]),A[4])
elif A[1]=='page':
    s=web()
    with sync_playwright() as p:b,g=page(p,A[2]);g.screenshot(path=A[3]);b.close()
    s.terminate()
elif A[1]=='stills':
    s=web();T=[float(x) for x in A[3:]]
    with sync_playwright() as p:
        b,g=page(p)
        for i,t in enumerate(T):open(f'/tmp/s{PORT}_{i:02d}.jpg','wb').write(base64.b64decode(g.evaluate(f'shot({round(t*30)})')))
        b.close()
    s.terminate();n=len(T);subprocess.run(['ffmpeg','-y','-v','error','-start_number','0','-i',f'/tmp/s{PORT}_%02d.jpg','-frames:v','1','-vf',f'trim=end_frame={n},scale=432:-1,tile=4x{-(-n//4)}',A[2]])
else:
    s=web()
    with sync_playwright() as p:b,g=page(p);N=g.evaluate('window.TOTAL');b.close()
    s.terminate();k=4;c=[round(N*i/k) for i in range(k+1)];jobs=[subprocess.Popen(['bash','-c',f'python3 shoot.py part {c[i]} {c[i+1]} p{i} && python3 shoot.py part {c[i+1]} {c[i+2]} p{i+1}']) for i in(0,2)];assert all(j.wait()==0 for j in jobs)
    open('out/l.txt','w').write(''.join(f"file 'p{i}.mp4'\n" for i in range(k)));subprocess.run('ffmpeg -y -v error -f concat -safe 0 -i out/l.txt -c copy out/picture.mp4',shell=True,check=True);subprocess.run('ffmpeg -y -v error -i out/picture.mp4 -i audio/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart out/tmp_f.mp4',shell=True,check=True);os.rename('out/tmp_f.mp4','out/final.mp4');print('out/final.mp4')
