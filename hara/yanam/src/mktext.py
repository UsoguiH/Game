# one source for the words: src/text{1,2,3}.txt -> script{1,2,3}.json (plain, for the captions) and the voice text with harakat
import re,json,difflib,sys
H=re.compile('[\u064b-\u0652\u0670]');pl=lambda x:H.sub('',x)
ST={1:"The first two lines are calm, curious storytelling, a little quick from the very first word, not whispered and not excited. Then light and warm, and it slowly turns to fear: her voice tightens as the man gets closer. The last three lines are her little brother speaking: quiet, flat and calm, which makes it frightening.",
2:"The first two lines are calm, curious storytelling, a little quick from the very first word, not whispered and not excited. Then breathless fear, running and hiding, voice tight and low. When the mother speaks on the phone she is crying and pleading. In front of the mirror and the notebook she slows down, stunned. The very last line is soft and broken.",
3:"The first two lines are calm, curious storytelling, a little quick from the very first word, not whispered and not excited. Then she slowly understands, sad and shaken. When she lets her brother go she is tender and brave, holding back tears. The hospital is warm and happy, until the mother's last words: slow, low and trembling."}
T={1:'الجزء الأول',2:'الجزء الثاني',3:'الجزء الأخير'}
for p in(1,2,3):
    R=[l.rstrip('\n').split('|') for l in open(f'src/text{p}.txt') if l.strip()]
    json.dump({'title':f'أخوي ما ينام — {T[p]}','lines':[[r[0],pl(r[2])] for r in R]},open(f'script{p}.json','w'),ensure_ascii=False,indent=1)
    V=[f'[{r[1]}] '+re.sub('[«»]','',r[3] if len(r)>3 else r[2]) for r in R if r[0] in'nhf']
    out="Style:\nA Saudi girl telling a true story to a friend at night, Saudi dialect, quick lively natural pace, short pauses only. "+ST[p]+'\n\n'+'\n'.join(V)+'\n'
    open(f'نص_الصوت_{p}.txt','w').write(f'«أخوي ما ينام» — {T[p]} — صوت Lama\n\n'+out)
    w=sum(len(re.findall(r'[\u0621-\u064a]+',pl(v))) for v in V);n=len(V);g=sum(r[0]=='g' for r in R);s=sum(r[0]=='s' for r in R)
    print(p,'lines',n,'words',w,'chars',len('\n'.join(V)),'speech',round(w/2.25),'s  total ~',round(w/2.25+.38*n+6*g+1.6*s+2),'s')
if len(sys.argv)>1:
    b=open(sys.argv[1]).read();b=b[b.index('--- الجزء الأول ---'):b.index('=== ملاحظات للفيديو')]
    P=re.split(r'--- الجزء \S+ ---',b)[1:];hk=P[2][P[2].index('=== هوكات'):];P[2]=P[2][:P[2].index('=== هوكات')]
    h2,h3=hk.split('هوك الجزء الأخير:');P[1]=h2.split('هوك الجزء الثاني:')[1]+P[1];P[2]=h3+P[2]
    N=lambda x:re.findall(r'[\u0621-\u064a]+|[٠-٩]+|[!؟:«»]',pl(x.replace('[الأغنية]','')))
    for p in(1,2,3):
        a=N(P[p-1]);c=N('\n'.join(l[1] for l in json.load(open(f'script{p}.json'))['lines']))
        d=[(a[i1:i2],c[j1:j2]) for t,i1,i2,j1,j2 in difflib.SequenceMatcher(None,a,c,autojunk=False).get_opcodes() if t!='equal'];print('part',p,len(a),len(c),'differences:',d)
