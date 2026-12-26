// key poses, hand set. Fighter space: x to his left, y up, z towards the opponent, metres. The name of a cut is the way the blade travels on the screen.
// coil: hilt drawn back   follow: hilt after the cut   th0 / th1: how far the blade swings before and after the target, degrees   lift: raises the point at either end
// cross: a backhand, drawn from the left shoulder or hip   lean: side bend   shc / shf: shoulder blade   elc / elf: where the elbow would like to be
const CUTS = {
  R:  { coil: [.16, 1.42, .26], hit: [-.30, 1.25, .46], follow: [-.60, 1.24, .02], th0: 128, th1: 98, liftc: .42, liftf: .06, cross: 1, lean: -.02, shc: [0, .50, .10], shf: [0, -.22, 0], elc: [.1, -.35, 1], elh: [.9, -.5, .1], elf: [-.5, -.6, .7] },
  UR: { coil: [.12, 1.04, .34], hit: [-.26, 1.24, .47], follow: [-.50, 1.62, .06], th0: 104, th1: 100, liftc: .05, liftf: .10, cross: 1, lean: .10, shc: [0, .46, -.06], shf: [0, -.16, .22], elc: [.1, -.35, 1], elh: [.9, -.5, .1], elf: [-.7, -.3, .7] },
  U:  { coil: [-.44, .98, -.04], follow: [-.20, 1.68, .24], th0: 112, th1: 88, lean: .04, shc: [0, -.12, -.06], shf: [0, .12, .26], elc: [-.6, .1, -.9], elf: [-.9, .2, .5] },
  UL: { coil: [-.46, .92, -.06], follow: [.12, 1.52, .24], th0: 124, th1: 96, liftf: .12, lean: -.09, shc: [0, -.18, -.06], shf: [0, .34, .22], elc: [-.7, .1, -.8], elf: [-.3, .1, 1] },
  L:  { coil: [-.50, 1.36, -.02], hit: [-.02, 1.24, .50], follow: [.17, 1.27, .20], th0: 134, th1: 98, liftc: .22, liftf: .08, lean: .02, shc: [0, -.30, .06], shf: [0, .42, 0], elc: [-1, .1, -.6], elf: [-.3, -.2, 1] },
  DL: { coil: [-.42, 1.62, .02], follow: [.15, 1.06, .32], th0: 136, th1: 86, lean: .10, liftf: .32, shc: [0, -.24, .26], shf: [0, .38, -.08], elc: [-1, .2, -.2], elf: [-.5, -.2, .9] },
  D:  { coil: [-.24, 1.80, .16], hit: [-.10, 1.24, .50], aim: [-.02, .16, 1], follow: [-.06, .94, .46], th0: 128, th1: 58, lean: .03, shc: [0, -.02, .36], shf: [0, .26, -.10], elc: [-.8, .1, .6], elf: [-.8, -.5, .1] },
  DR: { coil: [.13, 1.56, .28], hit: [-.30, 1.22, .46], follow: [-.54, 1.00, .04], th0: 132, th1: 82, cross: 1, lean: -.10, liftf: .12, shc: [0, .44, .22], shf: [0, -.16, -.08], elc: [.1, -.35, 1], elh: [.9, -.5, .1], elf: [-.6, -.5, .6] },
};
// the blade stands across the line it has to stop, and moves with the swipe
const PARRIES = {
  R:  { grip: [-.22, 1.10, .44], dir: [-.10, .95, .30] }, L: { grip: [.08, 1.12, .44], dir: [.16, .95, .28] }, U: { grip: [-.02, 1.58, .42], dir: [-.92, .12, .36] }, D: { grip: [-.02, 1.10, .46], dir: [-.92, -.12, .38] },
  UR: { grip: [-.28, 1.34, .42], dir: [.50, .74, .42] }, UL: { grip: [.04, 1.36, .42], dir: [-.56, .72, .38] }, DL: { grip: [.06, 1.10, .46], dir: [.50, .72, .46] }, DR: { grip: [-.30, 1.06, .42], dir: [-.62, .66, .40] },
};
// buckler arm. free: given as he stands in guard; otherwise relative to the chest
const L = (lpos, lfwd, lpalm, lelb, lshr) => ({ lpos, lfwd, lpalm, lelb, lshr });
const POSES = {
  left: { point: L([.10, 1.30, .44], [-.70, .45, .55], [-.35, -.10, -1], [1, -.6, .1], [0, -.20, .04]), tuck: L([.06, 1.17, .29], [-.86, .28, .30], [-.10, -.20, -1], [1, -.7, -.35], [0, .06, 0]), under: L([.05, 1.02, .30], [-.90, -.12, .30], [-.10, -.35, -1], [1, -.35, -.55], [0, .02, -.10]) },
  guard: { body: { pel: [.0, .835, .035], hip: [.12, -.46, 0], spine: [.20, .06, .02], head: [.10, .02, -.02], shr: [0, .02, 0], }, grip: [-.42, 1.00, -.04], dir: [-.70, -.10, -.55], edge: [-.1, -.9, .3], hold: [.10, .10], left: L([-.02, 1.440, .420], [-.62, .72, .12], [-.02, -.05, -1], [1, -.75, .35], [0, -.18, .10]), foot: [0, .10, 0, .06] },
  charge: { body: { pel: [-.03, .835, -.085], hip: [.10, -.92, .02], spine: [.02, -.34, .05], head: [.04, .02, -.02], shr: [0, -.24, .24] }, grip: [-.42, 1.54, -.08], dir: [-.22, .74, -.60], edge: [-.10, .62, .74], hold: [.10, .10], foot: [0, -.05, 0, .02] },
  low: { grip: [-.34, .92, .14], dir: [-.45, -.62, .55], edge: [-.1, -.7, -.7] },
  open: { grip: [-.30, .86, .26], dir: [-.28, -.80, .50], edge: [-.2, -.5, -.8], body: { pel: [0, .80, -.03], hip: [.16, -.50, 0], spine: [.42, .16, .02], head: [.10, 0, 0] } },
  kneel: { grip: [-.34, .74, .30], dir: [-.10, -.80, .58], edge: [-.2, -.5, -.8], body: { pel: [-.02, .47, -.04], hip: [.10, -.30, .03], spine: [.44, .06, .04], head: [.30, 0, .04] } },
};
export const HERO = { CUTS, PARRIES, POSES };
// Noon: both hands on a long straight blade. Names are his own left and right
export const NOON = { two: true,
  CUTS: {
    R:  { coil: [.27, 1.42, .14], hit: [-.06, 1.20, .50], follow: [-.34, 1.24, .26], th0: 122, th1: 76, liftc: .34, liftf: .04, cross: 1, lean: -.02, shc: [0, .42, .10], shf: [0, -.20, 0], elc: [-.5, -.5, .8], elh: [-.6, -.6, .3], elf: [-.8, -.5, .2] },
    UR: { coil: [.24, 1.02, .22], hit: [-.06, 1.22, .50], follow: [-.30, 1.62, .14], th0: 112, th1: 90, cross: 1, lean: .08, shc: [0, .40, -.06], shf: [0, -.14, .22], elc: [-.6, -.3, .8], elf: [-.9, -.2, .4] },
    U:  { coil: [-.30, .98, .06], follow: [-.08, 1.70, .26], th0: 112, th1: 84, lean: .04, shc: [0, -.12, -.06], shf: [0, .10, .26], elc: [-.8, -.2, -.6], elf: [-.9, .1, .4] },
    UL: { coil: [-.36, .96, .02], follow: [.16, 1.54, .30], th0: 118, th1: 88, liftf: .10, lean: -.08, shc: [0, -.20, -.06], shf: [0, .30, .20], elc: [-.8, -.2, -.6], elf: [-.6, -.1, .8] },
    L:  { coil: [-.34, 1.42, .04], hit: [-.02, 1.20, .50], follow: [.28, 1.22, .18], th0: 126, th1: 92, liftc: .26, liftf: .06, lean: .02, shc: [0, -.28, .08], shf: [0, .36, 0], elc: [-1, .1, -.5], elf: [-.6, -.4, .8] },
    DL: { coil: [-.28, 1.64, .08], follow: [.24, 1.02, .30], th0: 130, th1: 82, lean: .08, liftf: .24, shc: [0, -.22, .26], shf: [0, .32, -.08], elc: [-1, .2, -.1], elf: [-.7, -.4, .7] },
    D:  { coil: [-.06, 1.82, .22], hit: [-.04, 1.20, .52], aim: [-.01, .10, 1], follow: [-.02, .92, .44], th0: 122, th1: 60, lean: .02, shc: [0, -.04, .36], shf: [0, .16, -.10], elc: [-.9, .1, .5], elf: [-.8, -.6, .1] },
    DR: { coil: [.24, 1.62, .16], hit: [-.06, 1.20, .50], follow: [-.32, 1.00, .20], th0: 128, th1: 80, cross: 1, lean: -.08, liftf: .12, shc: [0, .36, .22], shf: [0, -.14, -.08], elc: [-.6, -.3, .8], elf: [-.8, -.6, .3] },
  },
  THRUST: { coil: [-.32, 1.18, -.04], dirc: [.20, .05, 1], hit: [-.03, 1.25, .66], dir: [.03, .02, 1], edge: [1, -.1, 0] },
  PARRIES: {
    R:  { grip: [-.20, 1.16, .42], dir: [-.10, .95, .28] }, L: { grip: [.16, 1.18, .42], dir: [.14, .95, .26] }, U: { grip: [.10, 1.52, .40], dir: [-.66, .58, .42] }, D: { grip: [.10, 1.22, .42], dir: [-.62, -.46, .60] },
    UR: { grip: [-.12, 1.40, .42], dir: [.52, .76, .38] }, UL: { grip: [.12, 1.42, .42], dir: [-.56, .74, .36] }, DL: { grip: [.10, 1.14, .44], dir: [.46, .76, .44] }, DR: { grip: [-.14, 1.12, .42], dir: [-.58, .70, .40] },
  },
  POSES: {
    low: { grip: [-.18, 1.00, .34], dir: [-.30, -.35, .88], edge: [.1, -.9, -.4] },
    open: { grip: [-.10, .90, .42], dir: [-.10, -.86, .46], edge: [.9, -.2, -.1], body: { pel: [0, .84, -.05], hip: [.20, -.40, 0], spine: [.46, .14, .02], head: [.06, 0, 0] } },
    kneel: { grip: [-.02, 1.02, .52], dir: [.02, -.86, .50], edge: [.9, .05, .1], body: { pel: [-.02, .52, -.02], hip: [.10, -.22, .02], spine: [.30, .06, .03], head: [.25, 0, .05] } },
    lie: { grip: [-.10, .16, 1.02], dir: [.62, -.02, .78], edge: [.78, .06, -.62], body: { pel: [.0, .19, .30], hip: [1.36, -.10, .0], spine: [.04, .06, .0], head: [.0, 0, .0] } },
  },
};
