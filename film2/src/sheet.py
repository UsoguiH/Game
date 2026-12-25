import sys,cv2,numpy as np
fs=[int(x) for x in sys.argv[2].split(',')]; n=int(sys.argv[3]); w=int(sys.argv[4]) if len(sys.argv)>4 else 1280
I=[cv2.resize(cv2.imread(f'../out/cg/{f:04d}.png'),(w,int(w*804/1920)),interpolation=3) for f in fs]
while len(I)%n: I.append(I[0]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(I[i:i+n]) for i in range(0,len(I),n)]))
