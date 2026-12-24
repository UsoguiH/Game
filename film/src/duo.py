import sys,grade
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
ks=sys.argv[2:]
for k in ks: grade.save(f'/tmp/fs/hero_{k}.jpg',grade.finish(grade.load(f'/tmp/fs/hero_{k}.exr'),out=(1440,603)))
s=Image.new('RGB',(1440,603*len(ks)))
for i,k in enumerate(ks): s.paste(Image.open(f'/tmp/fs/hero_{k}.jpg'),(0,603*i))
s.save(sys.argv[1],quality=92)
