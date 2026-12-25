"""The duel as key poses. Frame numbers are film frames (24 a second).
Local terms: r = to the fighter's own right, f = forward, z = up, angles + = to their own left.
g grip, A/E blade direction, S/SA/SE shield, h released left fist, tw/ln/sd chest twist, lean, tilt. Feet stay planted until a key moves them."""
import os,sys; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HERE+'/../../film/src',HERE]
import numpy as np
from util import *; from rig import wmat,smat,adir
from scipy.interpolate import PchipInterpolator as PC
NF=548
SHOTS=[('leap',0,58),('ignite',58,104),('eyes',104,142),('combo',142,258),('lock',258,308),('parry',308,354),('dodge',354,424),('smash',424,478),('end',478,NF)]
FL=lambda r=-.15,f=.34,a=6: (r,f,a)
H0=dict(x=-.45,y=-.80,z=.88,yaw=-24,tw=-12,ln=8,sd=0,hd=6,hp=0,g=(.14,.34,1.04),A=-62,E=14,rl=0.,h=(-.15,.5,1.2),L=(-.17,.34,8),R=(.21,-.36,-48))
K0=dict(x=.35,y=1.05,z=.93,yaw=-24,tw=-10,ln=8,sd=0,hd=4,hp=2,g=(.44,.12,1.36),A=20,E=58,S=(-.26,.46,1.24),SA=4,SE=4,L=(-.19,.34,8),R=(.24,-.34,-48))
HK=[ # ---- the hero
 (0,dict(z=.90,ln=6,hp=-10,tw=-6,g=(.20,.30,.98),A=-50,E=-32)),(30,dict(hp=-6)),(36,dict(z=.84,ln=10,hp=0)),(46,dict(z=.86,g=(.18,.32,1.02),A=-58,E=-10)),(58,dict(x=-1.10,y=-1.05,z=.88,g=(.16,.38,1.00),A=-40,E=-34)),
 (104,dict(x=-.45,y=-.80,z=.89,ln=4,tw=-4,hp=16,hd=4,g=(.10,.34,.98),A=-70,E=-25)),(116,dict(hp=10)),(128,dict(hp=-3,ln=8,g=(.16,.34,1.10),A=-70,E=14)),(142,dict(z=.86,ln=10,tw=-14,g=(.18,.32,1.12),A=-72,E=20)),
 # coil and burst: left fist forward, the sword held back
 (143,dict(z=.86,tw=-16,ln=10,g=(.24,.24,1.10),A=-80,E=14)),(154,dict(z=.77,tw=-50,ln=20,hd=44,g=(.44,-.10,1.12),A=-150,E=8,rl=.0)),(161,dict(z=.74,tw=-56,ln=24,hd=50,g=(.46,-.14,1.12),A=-156,E=6,rl=1.,h=(.00,.34,1.20))),(166,dict(x=-.36,y=-.60,z=.80,tw=-34,ln=17,hd=30,g=(.46,-.16,1.08),A=-158,E=-6,h=(-.08,.66,1.36),L=(-.16,.48,4))),(172,dict(tw=-32,g=(.46,-.12,1.12),A=-150,E=6,h=(-.08,.64,1.36))),
 # five cuts and a block
 (178,dict(z=.90,tw=-34,ln=2,hd=26,rl=0.,g=(.26,.12,1.62),A=-125,E=64,h=(.10,.3,1.5))),(184,dict(x=-.20,y=-.22,z=.84,tw=6,ln=15,hd=0,g=(.02,.48,1.24),A=-6,E=10,R=(.24,-.40,-46))),(188,dict(z=.80,tw=44,ln=18,hd=-34,g=(-.22,.36,1.02),A=78,E=-20)),
 (192,dict(z=.82,tw=46,ln=10,hd=-38,g=(-.22,.38,1.16),A=86,E=8)),(197,dict(x=-.15,y=-.08,z=.84,tw=0,ln=14,hd=0,g=(.02,.50,1.24),A=2,E=6,L=(-.17,.36,8))),(203,dict(z=.86,tw=-36,ln=8,hd=26,g=(.34,.32,1.30),A=-86,E=14)),
 (208,dict(z=.93,tw=-14,ln=-6,hd=10,g=(.10,.16,1.80),A=-10,E=122)),(213,dict(x=-.08,y=.06,z=.82,tw=0,ln=20,hd=0,hp=4,g=(.03,.52,1.36),A=0,E=26,R=(.22,-.38,-46))),(217,dict(z=.76,ln=24,hp=-4,g=(-.02,.36,.94),A=34,E=-24)),
 (223,dict(z=.86,tw=36,ln=2,hd=-28,hp=0,g=(-.14,.32,1.56),A=84,E=62)),(228,dict(x=.00,y=.24,z=.84,tw=-2,ln=16,hd=0,g=(.03,.50,1.24),A=0,E=8,L=(-.17,.36,8))),(234,dict(z=.80,tw=-34,ln=14,hd=26,g=(.34,.38,1.10),A=-84,E=-6)),
 (239,dict(z=.86,tw=-40,ln=2,hd=30,g=(.30,.16,1.54),A=-110,E=62)),(244,dict(x=.03,y=.32,L=(-.17,.34,8),z=.84,tw=-6,ln=14,hd=4,g=(.08,.56,1.22),A=-24,E=56)),(248,dict(z=.86,tw=-26,ln=6,hd=16,g=(.20,.32,1.36),A=-52,E=34)),(257,dict(z=.87,tw=-18,g=(.18,.34,1.20),A=-60,E=24)),
 # the lock
 (258,dict(x=-.22,y=-.22,z=.86,tw=-16,ln=8,hd=12,g=(.07,.38,1.36),A=8,E=52,L=(-.17,.36,8),R=(.22,-.40,-46))),(264,dict(x=-.16,y=-.12,z=.84,tw=-4,ln=14,hd=0,g=(.03,.44,1.40),A=26,E=52)),(272,dict(x=-.13,y=-.07,z=.82,ln=17,g=(.03,.42,1.42))),(284,dict(x=-.18,y=-.16,z=.81,ln=13,g=(.03,.40,1.42))),(296,dict(x=-.12,y=-.05,z=.80,ln=20,g=(.03,.46,1.44))),(302,dict(x=-.10,y=-.02,z=.82,ln=17,tw=10,g=(.00,.50,1.40),A=40,E=46)),(307,dict(z=.86,ln=6,tw=18,g=(-.06,.42,1.28),A=58,E=34)),
 # parries
 (308,dict(x=-.42,y=-.72,z=.86,tw=18,ln=8,hd=-10,g=(-.04,.42,1.08),A=48,E=-4,L=(-.17,.36,8),R=(.22,-.36,-46))),(316,dict(z=.82,tw=24,ln=12,g=(-.04,.44,1.04),A=50,E=-8)),(322,dict(z=.87,tw=-2,ln=5,hd=2,g=(.02,.42,1.50),A=48,E=30)),(329,dict(z=.86,tw=-12,g=(.10,.40,1.30),A=16,E=14)),(334,dict(z=.84,tw=-22,ln=9,hd=14,g=(.18,.34,1.20),A=-34,E=16)),(341,dict(z=.84,tw=-10,ln=10,hd=6,g=(.12,.44,1.16),A=-46,E=40)),(345,dict(z=.85,tw=2,g=(.06,.42,1.20),A=-30,E=52)),(353,dict(z=.86,tw=-8,ln=8,g=(.12,.36,1.14),A=-50,E=26)),
 # the dodge: down and out to his right, under the arm; then across to the left
 (354,dict(x=-.42,y=-.60,z=.86,tw=-10,ln=8,hd=6,hp=0,g=(.14,.34,1.10),A=-54,E=20,L=(-.17,.36,8),R=(.22,-.36,-46))),(360,dict(z=.80,ln=16,tw=-16,g=(.18,.32,1.00),A=-64,E=8)),(368,dict(x=-.12,y=-.66,z=.56,tw=-26,ln=42,sd=-8,hd=20,hp=-20,g=(.30,.30,.66),A=-84,E=-2,R=(.40,-.22,-40))),(376,dict(x=-.10,y=-.64,z=.55,ln=40,g=(.30,.30,.66),A=-84,E=0)),(384,dict(z=.78,ln=20,sd=0,hp=-4,tw=-14,g=(.18,.34,.98),A=-62,E=10)),(389,dict(z=.78,ln=16,tw=4,hd=-4,g=(.02,.42,1.04),A=46,E=52)),
 (396,dict(x=-1.02,y=-.46,z=.68,yaw=-44,tw=8,ln=24,sd=6,hd=-16,hp=-8,g=(.00,.44,.96),A=36,E=66,L=(-.34,.26,14))),(406,dict(x=-1.02,y=-.44,z=.66,tw=8,ln=24,g=(.00,.44,.94),A=34,E=66,R=(.20,-.36,-46))),(414,dict(x=-.88,y=-.30,z=.80,yaw=-44,tw=0,ln=12,hd=2,hp=0,g=(.02,.46,1.18),A=14,E=16,L=(-.17,.38,8))),(418,dict(z=.88,tw=-28,ln=4,hd=20,g=(.26,.30,1.46),A=-46,E=62)),(423,dict(z=.90,tw=-34,ln=-2,hd=26,g=(.28,.20,1.56),A=-80,E=70)),
 # leap and the great overhead blow
 (424,dict(x=-.46,y=-.92,z=.84,yaw=-24,tw=-14,ln=16,hd=6,hp=-4,g=(.22,.22,1.10),A=-92,E=10,L=(-.17,.36,8),R=(.22,-.36,-46))),(431,dict(z=.70,ln=30,tw=-24,g=(.32,.06,1.00),A=-130,E=8)),(438,dict(x=-.36,y=-.62,z=1.34,tw=-10,ln=-6,hp=-10,g=(.10,.18,2.24),A=-10,E=112,fz=.55,L=(-.16,.10,4),R=(.18,-.42,-30))),(445,dict(x=-.22,y=-.18,z=1.52,tw=-4,ln=-12,hp=-16,g=(.05,.12,2.48),A=-4,E=136,fz=.70,L=(-.17,.16,4),R=(.19,-.44,-30))),(450,dict(x=-.10,y=.04,z=.92,tw=0,ln=26,hp=-8,g=(.03,.52,1.56),A=0,E=38,fz=0.,L=(-.19,.40,8),R=(.24,-.38,-46))),(454,dict(z=.70,ln=38,hp=-14,g=(.03,.46,.84),A=22,E=-14)),(477,dict(z=.70,ln=35,hp=-12,g=(.03,.44,.84),A=22,E=-15)),
 # stillness
 (478,dict(x=-.52,y=-.86,z=.90,yaw=-20,tw=-6,ln=10,hd=4,hp=6,rl=1.,h=(-.36,.10,.93),g=(.34,.20,.98),A=-34,E=-44,L=(-.16,.26,8),R=(.19,-.28,-46))),(500,dict(z=.93,ln=5,hp=2,g=(.34,.19,.99),A=-34,E=-45)),(547,dict(z=.935,ln=4,hp=1,g=(.34,.19,.99),A=-34,E=-45))]
KK=[ # ---- the king: stands high on the steps, leaps
 (0,dict(x=.55,y=5.2,z=2.68,yaw=-14,ln=6,hp=8,tw=0,g=(.46,.10,1.04),A=-10,E=-38,S=(-.42,.30,1.16),SA=30,fz=1.70,L=(-.17,.16,8),R=(.19,-.14,-20))),(9,dict(z=2.62,ln=10)),(15,dict(z=2.36,ln=30,hp=-10)),(21,dict(x=.52,y=4.0,z=3.62,ln=8,hp=16,g=(.52,-.06,1.56),A=-30,E=40,S=(-.50,.16,1.34),SA=50,fz=2.62,L=(-.18,.24,4),R=(.20,-.36,-20))),(27,dict(x=.45,y=2.6,z=3.10,ln=12,g=(.52,-.06,1.70),A=-30,E=52,fz=2.10,L=(-.20,.26,4),R=(.22,-.30,-20))),
 (33,dict(x=.38,y=1.55,z=.86,ln=26,hp=0,g=(.50,.16,1.10),A=-20,E=6,S=(-.40,.38,1.02),SA=16,fz=0.,L=(-.24,.34,14),R=(.27,-.30,-52))),(37,dict(z=.62,ln=46,hp=-4,g=(.50,.20,.72),A=-26,E=-6,S=(-.40,.40,.74))),(46,dict(z=.66,ln=40,hp=-18,g=(.50,.20,.78),A=-26,E=-4)),(57,dict(z=.86,ln=16,hp=-2,g=(.48,.18,1.10),A=-10,E=16,S=(-.32,.42,1.16),SA=10)),
 # the sword wakes
 (58,dict(x=.35,y=1.05,yaw=-24,z=.92,tw=-8,ln=10,hd=2,hp=10,g=(.46,.26,1.02),A=12,E=8,S=(-.40,.34,1.02),SA=24,L=(-.21,.32,10),R=(.25,-.32,-48))),(74,dict(ln=6,hp=4,g=(.44,.28,1.14),A=10,E=34,S=(-.38,.36,1.08))),(90,dict(z=.94,ln=2,hp=-3,g=(.42,.24,1.30),A=8,E=62,S=(-.34,.40,1.14),SA=12)),(103,dict(z=.94,ln=3,hp=-3,g=(.42,.22,1.32),A=8,E=65)),
 (104,dict(tw=-10,ln=8,g=(.44,.12,1.36),A=20,E=58,S=(-.26,.46,1.24),SA=4,L=(-.19,.34,8),R=(.24,-.34,-48))),(142,dict()),(160,dict(z=.90,ln=12,S=(-.22,.48,1.26))),
 # burst throws him, five cuts drive him back
 (165,dict()),(169,dict(x=.52,y=1.42,z=.88,tw=-16,ln=-14,hp=-10,hd=0,g=(.62,-.06,1.40),A=-60,E=30,S=(-.56,.22,1.36),SA=60,SE=20,R=(.26,-.40,-50))),(177,dict(x=.52,y=1.42,z=.84,ln=10,hp=6,tw=0,g=(.56,.06,1.12),A=-30,E=10,S=(-.44,.34,1.10),SA=36,SE=0,L=(-.20,.28,8))),
 (183,dict()),(187,dict(x=.55,y=1.46,z=.82,tw=26,ln=4,sd=-10,hd=16,hp=8,g=(.54,.10,1.10),A=-34,E=2,S=(-.50,.20,1.02),SA=64)),(196,dict(tw=4,ln=12,sd=0,g=(.56,.04,1.14),A=-36,E=12)),(200,dict(x=.59,y=1.56,z=.82,tw=-30,ln=0,sd=9,hd=-16,hp=6,g=(.52,-.16,1.12),A=-70,E=0,S=(-.38,.32,1.06),SA=30,R=(.25,-.38,-50))),
 (212,dict(tw=-4,ln=10,sd=0,hd=0,g=(.56,.04,1.16),A=-40,E=14,S=(-.46,.26,1.08),SA=54)),(218,dict(x=.65,y=1.80,z=.76,tw=0,ln=16,hp=16,g=(.54,.12,.92),A=-34,E=-6,S=(-.48,.24,.92),L=(-.22,.30,10))),(227,dict(z=.84,ln=8,hp=2,g=(.56,.02,1.12),A=-42,E=8)),(231,dict(x=.67,y=1.76,z=.82,tw=28,ln=2,sd=-9,hd=16,g=(.54,.08,1.08),A=-36,E=0,S=(-.50,.18,1.04),SA=66,R=(.25,-.38,-50))),
 (239,dict(z=.86,tw=-6,ln=12,sd=0,hd=0,hp=4,g=(.50,-.02,1.26),A=-20,E=36,S=(-.12,.52,1.30),SA=-6,SE=6)),(244,dict(z=.85,ln=16,S=(-.06,.54,1.32),SA=-10,SE=8)),(247,dict(z=.83,ln=12,S=(-.08,.48,1.28))),(257,dict(z=.88,ln=9,g=(.46,.06,1.36),A=6,E=52,S=(-.22,.48,1.26),SA=0)),
 # the lock
 (258,dict(x=.36,y=1.12,z=.93,tw=-20,ln=6,hd=10,hp=6,g=(.40,.20,1.62),A=20,E=62,S=(-.42,.30,1.10),SA=34,SE=0,L=(-.19,.36,8),R=(.24,-.36,-48))),(264,dict(x=.33,y=1.06,z=.89,tw=8,ln=17,hd=-4,hp=10,g=(.12,.50,1.52),A=26,E=50)),(272,dict(x=.36,y=1.12,ln=14)),(284,dict(x=.31,y=1.02,z=.87,ln=21,hp=8)),(296,dict(x=.37,y=1.14,ln=12)),(301,dict(x=.42,y=1.24,z=.89,tw=-6,ln=2,g=(.24,.40,1.58),A=0,E=62)),(307,dict(x=.48,y=1.38,z=.86,tw=-26,ln=-6,g=(.44,.12,1.56),A=-40,E=60,R=(.24,-.40,-50))),
 # his three attacks
 (308,dict(x=.30,y=.98,z=.93,tw=-24,ln=2,hd=18,hp=4,g=(.46,-.02,1.62),A=-40,E=76,S=(-.36,.36,1.14),SA=24,L=(-.19,.34,8),R=(.24,-.36,-48))),(316,dict(z=.95,tw=-34,ln=-2,g=(.48,-.12,1.78),A=-50,E=92)),(322,dict(x=.24,y=.84,z=.90,tw=10,ln=17,hd=0,g=(.18,.50,1.56),A=16,E=26,L=(-.19,.42,8))),(330,dict(z=.93,tw=0,ln=2,g=(.34,.24,1.80),A=20,E=84)),(335,dict(z=.90,tw=34,ln=8,hd=-26,g=(-.10,.42,1.34),A=112,E=26,S=(-.48,.10,1.10),SA=70)),(341,dict(x=.20,y=.74,z=.88,tw=0,ln=14,hd=0,g=(.18,.52,1.22),A=22,E=20,S=(-.44,.22,1.08),SA=46)),(347,dict(tw=-20,g=(.44,.32,1.26),A=-30,E=30)),(353,dict(z=.90,tw=-32,ln=8,g=(.52,.06,1.34),A=-64,E=24,S=(-.40,.32,1.12),SA=30)),
 # the wide sweep over the hero, then the overreaching stab
 (354,dict(x=.20,y=.80,z=.90,tw=-36,ln=6,hd=28,hp=2,g=(.54,-.02,1.46),A=-86,E=16,S=(-.38,.34,1.12),SA=26,L=(-.19,.40,8),R=(.24,-.36,-48))),(362,dict(z=.90,tw=-46,ln=4,hd=38,g=(.54,-.10,1.52),A=-104,E=14)),(369,dict(x=.14,y=.66,z=.86,tw=4,ln=20,hd=-2,hp=4,g=(.18,.56,1.46),A=8,E=0)),(374,dict(z=.83,tw=46,ln=24,hd=-24,g=(-.20,.44,1.30),A=88,E=-6,S=(-.52,.02,1.06),SA=86)),(383,dict(z=.90,tw=0,ln=6,hd=0,g=(.42,.10,1.56),A=-20,E=60,S=(-.44,.24,1.10),SA=46)),(389,dict(tw=-22,ln=2,hd=16,g=(.42,-.04,1.72),A=14,E=70)),
 (396,dict(x=.14,y=.46,z=.74,tw=16,ln=38,hd=-6,hp=-4,g=(.16,.62,1.04),A=13,E=-20,S=(-.50,.02,1.10),SA=70,L=(-.19,.54,8))),(403,dict(x=.13,y=.44,z=.73,tw=18,ln=41,hp=-8,g=(.16,.62,1.00),A=12,E=-22)),(408,dict(g=(.50,.24,.96),A=30,E=-20,ln=22,z=.79)),(418,dict(x=.22,y=.62,z=.82,tw=-10,ln=-4,sd=10,hd=-20,hp=-12,g=(.54,.12,1.02),A=0,E=-24,S=(-.54,.10,1.24),SA=84,SE=20,R=(.26,-.42,-50))),(423,dict(z=.82,ln=-10,g=(.56,.08,1.04),A=-6,E=-20)),
 # beaten to his knees
 (424,dict(x=.36,y=1.12,z=.84,yaw=-24,tw=0,ln=10,sd=0,hd=0,hp=2,g=(.54,.10,1.06),A=-34,E=0,S=(-.44,.30,1.08),SA=36,SE=0,L=(-.21,.30,10),R=(.25,-.34,-48))),(436,dict(z=.86,ln=6,hp=-10)),(444,dict(z=.86,ln=8,hp=-14,g=(.50,.14,1.34),A=10,E=30,S=(-.16,.46,1.62),SA=0,SE=42)),(450,dict(z=.82,ln=12,hp=-10,S=(-.10,.42,1.68),SE=52)),(452,dict(x=.50,y=1.52,z=.66,ln=22,S=(-.24,.40,1.12),SA=20,SE=56)),(456,dict(x=.58,y=1.78,z=.56,ln=34,hp=14,g=(.56,.24,.66),A=-20,E=-10,S=(-.56,.16,.80),SA=76,SE=0,L=(-.22,.34,10),R=(.24,-.46,-30))),(466,dict(z=.50,ln=34,hp=22,g=(.54,.28,.60),A=-20,E=-14)),(477,dict(z=.50,ln=36,hp=24)),
 (478,dict(x=.52,y=1.50,z=.50,ln=36,hp=20,tw=0,g=(.42,.42,.98),A=0,E=-80,S=(-.54,.22,.62),SA=66)),(500,dict(ln=40,hp=28)),(547,dict(ln=42,hp=32))]
# frame: (kind, name, point along the blade allowed, push share of the hero)
CONTACT={184:('cut','cut1'),197:('cut','cut2'),213:('cut','cut3'),228:('cut','cut4'),244:('shield','block'),264:('clash','lock'),322:('clash','parry1'),341:('clash','parry2'),414:('cut','cut5'),450:('shield','smash')}
LOCK=(264,299); BURST=166; LAND=34; IGNITE=(62,92); EYES=118; SMASH=451; DODGE=369; STAB=396
CUTS=[a for _,a,_ in SHOTS]
def expand(K,base,king):
    """fill in, turn local terms into world terms, keep planted feet where they are"""
    s=dict(base); s.setdefault('fz',0.); s.setdefault('rl',0.); out=[]; F={}
    for t,d in K:
        s=dict(s); s.update(d); a=np.radians(s['yaw']+(0 if king else 180)); fw=V(np.sin(a),-np.cos(a),0); rt=V(-np.cos(a),-np.sin(a),0); 
        for S in 'LR':
            if S in d or S not in F or (t in CUTS and t>0): r,f,an=s[S]; p=V(s['x'],s['y'],0)+rt*r+fw*f; F[S]=(p[0],p[1],s['yaw']+an)
        q=dict(px=s['x'],py=s['y'],pz=s['z'],yaw=s['yaw'],cyaw=s['tw'],cpitch=s['ln']*.72,pitch=s['ln']*.28,croll=s['sd'],hy=s['yaw']+s['hd']*0.,hp=s['hp']+s['ln']*0.,wr=s['g'][0],wf=s['g'][1],wz=s['g'][2],A=s['A'],E=s['E'],rl=s['rl'],fz=s['fz'])
        q['hy']=s['yaw']
        for S in 'LR': q[f'f{S}x'],q[f'f{S}y'],q[f'f{S}a']=F[S]
        if king: q.update(sr=s['S'][0],sf=s['S'][1],sz=s['S'][2],SA=s['SA'],SE=s['SE'])
        else: q.update(hr=s['h'][0],hf=s['h'][1],hz=s['h'][2])
        out.append((t,q))
    return out
LEAD=dict(px=1.2,py=1.2,pz=1.,yaw=1.5,cyaw=1.3,pitch=1.,cpitch=1.,croll=1.,wr=0,wf=0,wz=0,A=0,E=0,hy=-.5,hp=-1.2)
STOPT=('wr','wf','wz','A','E'); HOLD=2.
def curve(t,y,stops):
    """smooth through the keys; at a hit the blade arrives at full speed, stands for a moment in what it struck, then goes on"""
    if not stops: return PC(t,y)
    P=[]; i0=0; t0=t[0]
    for h in stops+[None]:
        i1=int(np.flatnonzero(t==h)[0]) if h is not None else len(t)-1; tt=np.r_[t0,t[i0+1:i1+1]]; P.append((t0,PC(tt,y[i0:i1+1]))) if i1>i0 else None
        if h is not None: P.append((h,lambda f,v=y[i1]: np.full(np.shape(f),v)+0.)); i0=i1; t0=h+HOLD
    def ev(f):
        for a,p in reversed(P):
            if f>=a: return p(f)
        return P[0][1](f)
    return ev
class Track2:
    """one smooth curve per term inside each shot; body leads, blade follows"""
    def __init__(s,K,base,king):
        s.king=king; s.seg=[]; E=expand(K,base,king); s.ph=0. if king else 1.9
        for n,a,b in SHOTS:
            k=[(t,q) for t,q in E if a<=t<b]; prev=[q for t,q in E if t<a]
            if not k or k[0][0]>a: k=[(a,prev[-1])]+k if prev else k
            if k[-1][0]<b: k=k+[(b,k[-1][1])]
            t=np.array([x for x,_ in k],float); C={n_:curve(t,np.array([q[n_] for _,q in k]),[] if n_ not in STOPT else [h for h,(kd,nm_) in CONTACT.items() if (kd=='clash' or not king) and nm_!='lock' and a<=h<b]) for n_ in k[0][1]}; st=[]
            for S in 'LR':
                for i in range(len(k)-1):
                    p,q=k[i][1],k[i+1][1]; d=np.hypot(p[f'f{S}x']-q[f'f{S}x'],p[f'f{S}y']-q[f'f{S}y'])
                    if d>.015: st.append((S,t[i],t[i+1],d))
            s.seg.append((a,b,t,C,k,st))
    def __call__(s,f):
        i=[j for j,(a,b,*_) in enumerate(s.seg) if a<=f<b]; i=i[0] if i else len(s.seg)-1; return s.at(i,f)
    def at(s,i,f):
        a,b,t,C,k,st=s.seg[i]; f=np.clip(f,a-1,b+1); q={n:float(c(np.clip(f+LEAD.get(n,0),t[0],t[-1]))) for n,c in C.items()}
        for S in 'LR':       # feet: still, step quickly in the middle of the interval, still again
            j=min(max(int(np.searchsorted(t,f,'right'))-1,0),len(t)-2); lin=(f-t[j])/(t[j+1]-t[j]); u=smooth(.24,.78,lin); w_=np.clip((lin-.06)/.88,0,1); p,n=k[j][1],k[j+1][1]
            for c in 'xya': q[f'f{S}{c}']=p[f'f{S}{c}']*(1-u)+n[f'f{S}{c}']*u
            d=np.hypot(p[f'f{S}x']-n[f'f{S}x'],p[f'f{S}y']-n[f'f{S}y']); q[f'f{S}z']=q['fz']+(min(.11,.035+.15*d)*np.sin(np.pi*w_)**1.3 if d>.015 else 0.); q[f'f{S}h']=(-18*np.sin(np.pi*w_)**2 if d>.03 else 0.)+(-22. if q['fz']>.12 else 0.)*min(1,q['fz']/.4)
        T=f/24; ph=s.ph; w=lambda h,p: np.sin(2*np.pi*h*T+p); q['pz']+=.005*w(.42,ph); q['px']+=.006*w(.19,ph*1.7); q['cpitch']+=1.0*w(.42,ph+.5); q['cyaw']+=1.2*w(.23,ph); q['hy']+=1.6*w(.21,ph+2); q['hp']+=1.0*w(.37,ph+1)
        a_=np.radians(q['yaw']+(0 if s.king else 180)); fw=V(np.sin(a_),-np.cos(a_),0); rt=V(-np.cos(a_),-np.sin(a_),0); R0=V(q['px'],q['py'],0); lift=q['fz']*0
        q['G']=R0+rt*q['wr']+fw*q['wf']+V(0,0,q['wz']+(q['fz'] if s.king else 0.)); q['az']=np.degrees(a_)+q['A']; q['el']=q['E']+0.
        if s.king: q['SG']=R0+rt*q['sr']+fw*q['sf']+V(0,0,q['sz']+q['fz']); q['saz']=np.degrees(a_)+q['SA']
        else: q['hL']=R0+rt*q['hr']+fw*q['hf']+V(0,0,q['hz']); q['frL']=np.clip(q['rl'],0,1)
        return q
