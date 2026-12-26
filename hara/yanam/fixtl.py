# two lines that touch each other: end the first a hair earlier, or the time warp of the score cannot be built
import json,sys
for f in('audio/tl.json','audio/tl_ref.json'):
    j=json.load(open(f));n=0
    for a,b in zip(j['L'],j['L'][1:]):
        if a[1]>=b[0]-.005:a[1]=round(b[0]-.03,3);n+=1
    json.dump(j,open(f,'w'),ensure_ascii=False);print(f,n)
