# speech.temp() on a slice of the lines, so slices can run side by side: python3 temp_part.py 0 2
import sys,re,speech as S
a,n=int(sys.argv[1]),int(sys.argv[2]);src=open('speech.py').read()
body=src[src.index('def temp():'):src.index('def cut(')].replace('for i,(v,x) in enumerate(L):',f'for i,(v,x) in list(enumerate(L))[{a}:{a+1}]:')
exec(body,S.__dict__);S.temp()
