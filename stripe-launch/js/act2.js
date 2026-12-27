// Search panel → checkout editor → claims → CTA → sign-off  (frames 524–1222)
import { el, css, key, ramp, clamp, lerp, smooth, outCubic, rect, mixHex } from './util.js';
import { paint, PAL } from './gradient.js';
import { Txt, canvas, fit } from './kit.js';
import { word, ico } from './tiles.js';
import { mv } from './motion.js';

const POINT = (w) => `<svg viewBox="0 0 64 68" width="${w}" style="display:block;overflow:visible"><path d="M14 4c3.600-1 6.800 1 7.800 4.600l4.700 17.200c1-1.700 2.700-2.900 4.800-3.200 2.900-.4 5.400 1 6.600 3.300 1.200-1.500 2.800-2.300 4.800-2.400 2.900-.1 5 1.400 6 3.800 1.100-1 2.400-1.600 4-1.600 3.500 0 6 2.600 6.400 6l1.300 12.300c1 9.800-3.600 17.800-13.100 20.200l-7.600 1.900c-6.300 1.600-11.200.4-16-3.700L9.300 50.300c-2.700-2.300-3.100-5.900-.9-8.400 2.100-2.400 5.500-2.600 8.300-.6l3 2.200L9.700 12.300C8.700 8.600 10.500 5 14 4z" fill="#fff" stroke="#0d0b1a" stroke-width="3.400" stroke-linejoin="round"/><path d="M32 41l2.200 12M40.500 40l1.800 12M49 39.500l1.200 11" stroke="#0d0b1a" stroke-width="3.200" stroke-linecap="round"/></svg>`;
const GRAB = (w) => `<svg viewBox="0 0 64 60" width="${w}" style="display:block;overflow:visible"><path d="M12 14c.6-3.600 3.700-6 7.300-5.600 1.600-3.200 5.200-4.700 8.500-3.600 1.200.4 2.200 1.100 2.900 2.100 1.700-1.700 4.200-2.400 6.600-1.700 2 .6 3.500 2 4.300 3.900 1.500-.9 3.400-1.200 5.200-.7 3.500 1 5.400 4.300 5.100 8l-1.400 17.500c-.9 11.300-8.500 19.900-19.600 19.900h-5.200c-6.800 0-11.700-2.700-15.300-8.500L3.800 34.400c-2-3.200-1.300-7 1.700-8.900 2.200-1.400 4.700-1.200 6.900.4z" fill="#fff" stroke="#0d0b1a" stroke-width="3.400" stroke-linejoin="round"/><path d="M21.500 25v11.500M30.500 24v12.500M39.500 24.500v12" stroke="#0d0b1a" stroke-width="3.200" stroke-linecap="round"/></svg>`;
const MAG = '<svg viewBox="0 0 24 24" style="position:absolute;inset:0;width:100%;height:100%"><circle cx="10" cy="10" r="7.500" fill="none" stroke="#7a768e" stroke-width="1.700"/><path d="M15.600 15.600L22 22" stroke="#7a768e" stroke-width="1.700" stroke-linecap="round"/></svg>';
// Dragged thumbnail: neon outline around a dark tile, held by a closed hand that swings as it moves.
const chip = (line, glow, tile) => `<div style="left:-31px;top:-31px;width:62px;height:62px;border-radius:15px;box-sizing:border-box;border:3px solid ${line};background:${tile};overflow:hidden"><div style="left:-6px;top:13px;width:68px;height:28px;background:#fff;font:500 14px/27px Inter;letter-spacing:-.03em;text-align:center;color:#17142a">Pay</div></div><div style="left:-31px;top:-31px;width:62px;height:62px;border-radius:15px;box-shadow:0 0 8px ${line},0 0 22px ${glow},0 0 60px ${glow}"></div>`;
PAL.glow = { pos: PAL.brand.pos, col: new Float32Array([['e0','5a','ff'],['8a','4a','ff'],['5b','45','ff'],['5c','74','ff'],['8f','86','ff'],['b9','b2','ff'],['ff','ee','f6'],['ff','b8','63'],['ff','e9','da']].flat().map(h => parseInt(h, 16) / 255)) };

/* ---------- 6. dashboard panel + hero search bar ---------- */
const QUERY = 'payment link', KEYS = [596, 599, 602, 605, 608, 611, 612, 614.5, 617.5, 620.5, 623.5, 626.5];
const ICON = d => `<svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="#a5a2b6" stroke-width="1.700" stroke-linejoin="round" stroke-linecap="round">${d}</svg>`;
const HEART = 'M12 20s-7.500-4.700-7.500-10A4.200 4.200 0 0112 7.300 4.200 4.200 0 0119.500 10c0 5.300-7.500 10-7.500 10z';
export function scenePanel(root) {
  const bg = el('<div style="inset:0"></div>'); root.append(bg);
  const grid = el('<div style="inset:-400px;transform-origin:980.500px 645px"></div>'); bg.append(grid);
  css(grid, { backgroundImage: 'radial-gradient(circle,#b9b3dd 1.1px,#0000 1.5px),radial-gradient(circle,#b9b3dd 1.1px,#0000 1.5px)', backgroundSize: '63.700px 64px', backgroundPosition: '20px 3px,51.800px 35px' });
  for (const s of ['left:678px;top:0;bottom:0;width:1px', 'left:1283px;top:0;bottom:0;width:1px', 'top:520px;left:0;right:0;height:1px']) grid.append(el(`<div style="${s};background:#c6c1e6"></div>`));
  const chips = [[90,137,148,'<i style="font-style:normal;color:#ff9c5a">◆</i> Test mode','','fr'],[246,137,139,'All links','391','on'],[393,137,142,'One-time','159',''],[90,184,135,'SaaS &amp; UI'.replace(' &amp; UI', ' plans'),'165',''],[234,184,126,'Invoices','48',''],[368,184,138,'Marketplace','',''],[90,231,174,'Usage-based','5',''],[273,231,152,'Subscriptions','',''],[434,231,128,'Donations','18','']];
  const pn = el(`<div class="panel" style="width:620px;height:760px"><div class="hd">Stripe &nbsp;☰</div><div style="left:14px;top:57px;width:55px;height:55px;border-radius:50%;background:#0d0a26;border:1.500px solid #7f70ff"><div style="left:7px;top:19px">${word(17)}</div></div>
   <div class="ch" style="inset:0">${chips.map(([l, t, w, a, b, c]) => `<div class="chip ${c}" style="left:${l}px;top:${t}px;width:${w - 3}px">${a}${b ? `<span>${b}</span>` : ''}</div>`).join('')}</div>
   <div style="left:17px;top:281px;width:52px;height:52px;border-radius:14px;background:#ffffff10"></div>
   ${[['<path d="M4.500 10.500L12 4l7.500 6.500V20h-15z"/>', 295], ['<rect x="4" y="4" width="6.500" height="6.500" rx="1.500"/><rect x="13.500" y="4" width="6.500" height="6.500" rx="1.500"/><rect x="4" y="13.500" width="6.500" height="6.500" rx="1.500"/><rect x="13.500" y="13.500" width="6.500" height="6.500" rx="1.500"/>', 359], [`<path d="${HEART}"/>`, 424], ['<circle cx="11" cy="11" r="6.500"/><path d="M16 16l4 4"/>', 487]].map(([d, y]) => `<div style="left:31px;top:${y}px">${ICON(d)}</div>`).join('')}
   <div class="cnt" style="left:90px;top:293px;font:500 18px Inter;letter-spacing:-.02em;color:#aba8bb;white-space:nowrap"><b style="color:#fff;font-weight:600">391</b> links</div>
   <div class="cards" style="inset:0"><div style="left:90px;top:329px;width:243px;height:330px;border-radius:22px;background:linear-gradient(140deg,#fbfaff,#dedaf0)"><div style="left:0;right:0;top:60px;text-align:center;font:900 21px/21px Inter;letter-spacing:.02em;color:#3f2fd0;transform:scaleX(1.12)">ONE LITTLE<br>PAY LINK</div><svg style="position:absolute;left:55px;top:135px" width="134" height="120">${(() => { let x = 0, s = '', r = 7; while (x < 132) { r = (r * 73 + 41) % 97; const w = 1 + r % 4; s += `<rect x="${x}" width="${w}" height="120" fill="#17142a"/>`; x += w + 1.5 + (r >> 3) % 3; } return s; })()}</svg></div>
     <div style="left:343px;top:329px;width:242px;height:330px;border-radius:22px;overflow:hidden;background:url(assets/img/bfcm.jpg) 60% 0/auto 330px"><div style="left:0;right:0;top:150px;text-align:center;font:900 38px Inter;letter-spacing:-.02em;color:#fff;text-shadow:0 2px 14px #0009">BFCM</div></div>
     ${[[286, 339, '#0005'], [537, 339, '#0003']].map(([x, y, c]) => `<div style="left:${x}px;top:${y}px;width:38px;height:38px;border-radius:50%;background:${c}"><svg style="position:absolute;left:10px;top:10px" viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="#fff" stroke-width="2"><path d="${HEART}"/></svg></div>`).join('')}</div>
   <div class="res" style="inset:0"></div></div>`);
  bg.append(pn); const cards = pn.querySelector('.cards'), chs = [...pn.querySelectorAll('.chip')], res = pn.querySelector('.res'), cnt = pn.querySelector('.cnt');
  const flash = el('<div style="left:80px;top:285px;width:505px;height:300px"></div>'); res.append(flash);
  const pbtn = `<div style="left:0;top:0;width:151px;height:45px;border-radius:8px;background:linear-gradient(#fff,#e9e6ff);box-shadow:0 0 10px #c9c2ff,0 0 26px #8b7dff,0 0 60px #6a59ff;text-align:center;font:500 20px/45px Inter;letter-spacing:-.03em;color:#17142a">Pay</div>`;
  const btn = el(`<div style="left:141px;top:368px">${pbtn}<div style="left:94px;top:22px">${POINT(46)}</div></div>`); res.append(btn);
  const vid = el('<div style="left:346px;top:323px;width:240px;height:136px;overflow:hidden"></div>'), vc = canvas(vid); vid.append(el('<div style="left:98px;top:62px;width:43px;height:12px;border-radius:2px;background:#fff;font:500 6px/12px Inter;color:#17142a;text-align:center">Pay</div>')); vid.append(el(`<div style="left:130px;top:69px">${POINT(11)}</div>`)); res.append(vid); vc.width = 420; vc.height = 238; css(vc, { left: 0, top: 0, width: '240px', height: '136px' });
  // glow, ring, bar
  const glow = canvas(root), glow2 = canvas(root), ring = canvas(root), bar = el('<div class="bar"></div>'); root.append(bar);
  const mag = el(`<div>${MAG}</div>`); bar.append(mag); const btnC = el('<div style="overflow:hidden;border-radius:50%"></div>'), bc = canvas(btnC), arr = el('<div style="inset:0"><svg viewBox="0 0 24 24" style="position:absolute;inset:0;width:100%;height:100%"><path d="M6.500 12h11M12.800 7l5 5-5 5" fill="none" stroke="#1b1830" stroke-width="1.700"/></svg></div>'); btnC.append(arr); bar.append(btnC);
  const ph = new Txt(bar, 'Search links', { size: 21.5, ls: -.05, weight: 300, color: '#cfccdc' }), tq = new Txt(bar, [...QUERY].map(c => `<span>${c}</span>`).join(''), { size: 21.5, ls: -.04, weight: 300, color: '#cbc8d8' }), ty = [...tq.e.children];
  // drag chip and hands
  const drag = el(`<div>${chip('#a99fff', '#6a59ff', '#2a2270')}</div>`), hg = el(`<div style="left:-32px;top:-30px;transform-origin:32px 30px">${GRAB(64)}</div>`), hp = el(`<div style="left:-31px;top:-32px;transform-origin:32px 34px">${POINT(64)}</div>`), hand = el('<div style="left:0;top:0"></div>'); hand.append(drag, hp, hg); root.append(hand);
  return f => {
    const g = mv('grid', f); grid.style.transform = `scale(${g})`;
    const [top, pl, pr] = mv('pan', f), ps = (pr - pl) / 620; pn.style.transform = `translate(${pl}px,${top}px) scale(${ps})`;
    const blur = key(f, [[590,0],[612,1.1],[640,3],[655,3],[665,2.3],[680,1.1],[690,0]]); bg.style.filter = blur > .05 ? `blur(${blur}px)` : 'none';
    const L = mv('barL', f), R = mv('barR', f), [T, B] = mv('barY', f), H = B - T;
    chs.forEach((c, i) => { const row = i / 3 | 0; c.style.opacity = f < 640 ? 1 - ramp(f, [556, 562, 566][row], [566, 572, 584][row]) : ramp(f, [716, 710, 690][row], [726, 718, 712][row]); });
    cards.style.display = cnt.style.display = f < 669 ? '' : 'none'; res.style.display = f < 669 ? 'none' : '';
    if (f >= 669) { // results: a bright sweep crosses left to right, then the matching links
      const p = key(f, [[669,-8],[672,28],[674,56],[678,84],[684,106],[692,124],[705,150]]); flash.style.background = `linear-gradient(105deg,#17151f ${p - 60}%,#6b57ff ${p}%,#7a68ff ${p + 22}%,#3b25c8 ${p + 50}%,#17151f ${p + 88}%)`; flash.style.opacity = 1 - ramp(f, 684, 705);
      btn.style.display = f >= 681 ? '' : 'none'; vid.style.display = f >= 687 ? '' : 'none';
      paint(vc, [120, 40, 1100, 600], ctaState(1030 + (f - 700) * .3), PAL.coral);
      const dim = f >= 706 && f < 758; btn.firstElementChild.style.background = dim ? 'linear-gradient(#dcd8ff,#a99fff)' : 'linear-gradient(#fff,#e9e6ff)';
    }
    // bar
    rect(bar, L, T, R, B); bar.style.borderRadius = H / 2 + 'px'; const u = H / 63;
    css(mag, { left: 24 * u + 'px', top: 20.5 * u + 'px', width: 24 * u + 'px', height: 24 * u + 'px' });
    ph.at(67 * u, 39 * u, u).op(f < 593 ? 1 : 0); tq.at(67 * u, 39 * u, u); ty.forEach((t, i) => { t.style.opacity = f < 640 ? ramp(f, KEYS[i] - 1, KEYS[i] + 2.5) : 1; });
    const br = 21.7 * u, bx = R - L - 32.500 * u; rect(btnC, bx - br, H / 2 - br, bx + br, H / 2 + br); bc.width = bc.height = 160; css(bc, { left: 0, top: 0, width: '100%', height: '100%' });
    btnC.style.opacity = f < 600 ? ramp(f, 545, 558) * .55 : lerp(.55, 1, ramp(f, 600, 612));
    paint(bc, [0, 0, 100, 100], { cx: 50, S: 400, ph: .5, a: 0, k: lerp(-6, 4, ramp(f, 560, 640)), L: 4, streak: 0, blob: .25, t: f / 40, off: Array(7).fill(0), g: key(f, [[545,.62],[560,.60],[572,.25],[590,.02],[600,-.06],[612,-.30],[620,-.40],[630,-.52],[650,-.62],[665,-.70],[680,-.90],[692,-1.0],[700,-.86],[708,-.62],[716,-.34],[726,-.26],[768,-.24]]) });
    const an = f < 652 ? 1.15 * smooth(ramp(f, 628, 652)) : -1.15 * (1 - outCubic(ramp(f, 652, 668))); arr.style.transform = `translateX(${an * 80}%)`; arr.style.opacity = ramp(f, 602, 616) * (f < 620 ? lerp(.4, 1, ramp(f, 612, 620)) : 1);
    // glow
    const rt = key(f, [[568,0],[584,3],[600,13],[610,17],[640,17.5],[656,16],[670,9],[690,3],[704,0]]), go = key(f, [[540,0],[556,.35],[570,.8],[580,.95],[700,.95],[716,.55],[734,.22],[758,0]]);
    const gp = { cx: 578, S: 270, ph: .5, a: .12, b: .4, k: .15, L: 10, blob: .25, streak: 0, t: f / 45, off: [0, .02, .06, key(f, [[600,0],[620,-.30],[650,-.20],[680,.02]]), key(f, [[590,.02],[616,.06],[640,.02],[660,0]]), key(f, [[600,0],[624,-.26],[650,-.42],[680,-.02]]), key(f, [[600,.05],[640,.12],[660,-.2],[690,0]])], g: key(f, [[540,.38],[576,.26],[592,.10],[606,-.03],[624,-.17],[642,-.33],[656,-.48],[668,-.60],[686,-.68],[700,-.80],[708,-.94],[718,-1.05],[740,-1.12],[768,-1.16]]) };
    for (const [c, e, bl, o] of [[glow, 62, 58, go * .62], [glow2, 8 + rt * .8, 20, go * .85]]) { fit(c, L - e, T - e, R + e, B + e, .25); c.style.display = o > .01 ? '' : 'none'; css(c, { borderRadius: H / 2 + e + 'px', filter: `blur(${bl}px)`, opacity: o }); if (o > .01) paint(c, [L - e, T - e - 150, R + e, B + e - 150], gp, PAL.glow); }
    ring.style.display = rt > .1 ? '' : 'none'; if (rt > .1) { fit(ring, L - rt, T - rt, R + rt, B + rt, .75); css(ring, { borderRadius: H / 2 + rt + 'px' }); paint(ring, [L - rt, T - rt - 150, R + rt, B + rt - 150], gp, PAL.glow); }
    // hand
    const on = f >= 679 && f < 765; hand.style.display = on ? '' : 'none'; if (!on) return; const closed = f >= 705.5;
    const [hx, hy] = mv(closed ? 'hClosed' : 'hOpen', f);
    hand.style.transform = `translate(${hx + (closed ? 16 : 0)}px,${hy + (closed ? 5 : 0)}px)`; hp.style.transform = `rotate(${key(f, [[680,38],[684,30],[690,20],[696,13],[706,6]])}deg)`;
    const [ox, oy, tilt] = key(f, [[706,[-6,-20,6]],[712,[-9,-20,2]],[730,[-10,-19,0]],[745,[-14,-18,-5]],[757,[-17,-17,-10]],[767,[-24,-12,-22]]]); drag.style.transform = `translate(${ox}px,${oy}px) rotate(${tilt}deg)`; hg.style.transform = `rotate(${tilt}deg)`;
    hp.style.display = closed ? 'none' : ''; hg.style.display = drag.style.display = closed ? '' : 'none';
  };
}

/* ---------- 7. checkout editor ---------- */
export function sceneEditor(root) {
  const M = ['stripe', 'visa', 'mastercard', 'applepay', 'googlepay', 'klarna', 'paypal', 'americanexpress', 'ideal', 'cashapp', 'shopify', 'figma'];
  const tx = (l, t, s, x = '') => `<div class="tx" style="left:${l}px;top:${t}px;${x}">${s}</div>`, sq = (l, t, w, h, c, x = '') => `<div style="left:${l}px;top:${t}px;width:${w}px;height:${h}px;background:${c};${x}"></div>`;
  const w = el(`<div class="win"><div style="left:0;right:0;top:0;height:18px;background:#4c4687;color:#fff;font-size:9px;line-height:18px;text-indent:19px">Stripe Dashboard 2026 - dashboard.stripe.com/payment-links/create *</div>${sq(3, 3, 11, 11, '#533afd', 'border-radius:2px;color:#fff;font:700 9px/11px Inter;text-align:center')}<div style="left:3px;top:3px;width:11px;height:11px">${ico('stripe', 9, '#fff')}</div>
   <div style="left:0;right:0;top:18px;height:15px;background:#fff"></div>${['Home', 'Balances', 'Transactions', 'Customers', 'Products', 'Billing', 'Reports', 'Help'].map((m, i) => tx([7, 39, 82, 143, 195, 240, 276, 316][i], 19, m, 'color:#2a2638;font-size:8.500px')).join('')}
   <div style="left:0;right:0;top:33px;height:32px;background:#1f1d28"></div>${sq(33, 40, 17, 17, '#533afd', 'border-radius:3px')}${['⌂', '▶', '✋', '⌕', '⟳', '＋', '↓', '↶', '⛶', '▭', '◇', '✎', 'T', '／', '⎍', '◆', '⬒', '✦'].map((g, i) => tx(13 + i * 20.6, 42, g, 'font-size:11px;color:#c4c1d3')).join('')}${tx(440, 43, '▢ &nbsp;Snapping &nbsp;&nbsp; ⤢ &nbsp; ⛶')}${tx(853, 43, 'Default')}${tx(913, 43, 'Review')}${tx(963, 43, 'Learn')}
   <div class="pn" style="left:0;top:66px;width:180px;height:120px">${tx(9, 3, 'Methods &nbsp;☰')}${tx(5, 27, 'Accept with:', 'color:#a5a2b5')}<div class="btn" style="left:68px;top:25px;width:78px;height:16px;line-height:16px;color:#6e6a80">Automatic ⌄</div>${M.slice(0, 6).map((m, i) => `<div style="left:${7 + i * 26}px;top:49px">${ico(m, 14, '#b9b6c8')}</div>`).join('')}${tx(5, 80, 'Express checkout:', 'color:#a5a2b5')}${M.slice(6).map((m, i) => `<div style="left:${7 + i * 26}px;top:99px">${ico(m, 14, '#b9b6c8')}</div>`).join('')}</div>
   <div class="pn" style="left:0;top:188px;width:180px;height:157px">${tx(9, 3, 'CheckoutOptions &nbsp;☰')}<div class="btn" style="left:146px;top:26px;width:14px;height:13px;line-height:13px">?</div>${tx(5, 49, 'Charge as:', 'color:#a5a2b5')}<div class="btn" style="left:78px;top:47px;width:83px;height:16px;line-height:16px;text-align:left;text-indent:7px">Subscription &nbsp;⌄</div>${tx(5, 73, '◉ &nbsp;Collect tax automatically')}${tx(5, 96, '○ &nbsp;Confirm on your own site')}<div class="btn" style="left:102px;top:120px;width:58px;height:17px;line-height:17px">Create</div></div>
   <div class="pn" style="left:0;top:347px;width:180px;height:109px">${tx(9, 3, 'Button Anchor Mover &nbsp;☰')}<div style="left:10px;top:29px;width:54px;height:54px;border:1px solid #6b667e"></div>${['↖', '↑', '↗', '←', '◇', '→', '↙', '↓', '↘'].map((a, i) => tx(14 + (i % 3) * 18, 32 + (i / 3 | 0) * 18, a, 'font:700 13px/14px Inter;color:#fff')).join('')}${tx(9, 99, 'If embedded:')}${sq(173, 22, 5, 54, '#5a5668', 'border-radius:3px')}</div>
   <div class="pn" style="left:184px;top:66px;width:523px;height:390px">${tx(9, 7, '×')}${sq(23, 10, 8, 8, '#ff9c3f')}${tx(48, 8, 'Payment link &nbsp;Pay &nbsp;☰')}<div style="left:14px;top:34px;width:50px;height:18px;border-radius:3px;background:#56526a;text-align:center;line-height:18px;color:#fff">Link 2</div><div style="left:10px;right:0;top:57px;height:13px;border-bottom:1px solid #57536a;font:500 5.500px/9px Inter;background:repeating-linear-gradient(90deg,#8883 0 1px,#0000 1px 5.050px)">${Array.from({ length: 20 }, (_, i) => `<span class="a" style="left:${20 + i * 25.3}px;top:0">${i * 100}</span>`).join('')}</div>
     <div style="left:24px;top:83px;width:484px;height:273px;background:#000;overflow:hidden" class="cv"><div class="big" style="inset:0"><div style="left:112px;top:90px;width:262px;height:76px;border-radius:11px;background:#fff;box-shadow:0 0 12px #b3a9ff,0 0 34px #6a59ff,0 0 80px #533afd,0 0 130px #533afd88;text-align:center;font:400 38px/75px Inter;letter-spacing:-.045em;color:#17142a">Pay</div><div style="left:266px;top:131px">${POINT(88)}</div></div></div>
     <div style="left:0;right:0;bottom:0;height:16px;background:#24222c">${tx(20, 2, '33.3 % ⌄', 'color:#8b7dff')}${tx(96, 2, 'Full')}${tx(140, 2, '⌄')}${tx(172, 2, '⛶ &nbsp; ▨ &nbsp; ▦ &nbsp; ▣ &nbsp; ⊞', 'letter-spacing:.08em')}${tx(276, 2, '● &nbsp; ⚙ &nbsp; <span style="color:#8b7dff">+0.0</span> &nbsp;&nbsp;&nbsp; ◎ &nbsp; ⟲ &nbsp;&nbsp;&nbsp; $49.00')}</div></div>
   <div class="pn" style="left:710px;top:66px;width:440px;height:390px;background:#121019"><div style="left:0;right:0;top:0;height:17px;background:#2b2934;text-indent:9px;line-height:17px">Stripe &nbsp;☰</div><div style="left:4px;right:0;top:20px;height:44px;border-radius:12px 12px 0 0;background:linear-gradient(100deg,#171329,#241b5c)"></div><div style="left:15px;top:29px">${word(26)}</div>${tx(228, 36, '⚙ &nbsp; ◐', 'font-size:12px')}${tx(15, 85, 'Library', 'font:600 18px/18px Inter;color:#fff')}
     ${[[15, 86, 'Explore', 1], [105, 85, 'Favorites'], [196, 85, 'Collections'], [287, 60, 'Drafts']].map(([l, ww, s, on]) => `<div style="left:${l}px;top:112px;width:${ww}px;height:25px;border-radius:14px;${on ? 'background:#fff;color:#111' : 'border:1px solid #3a3748;box-sizing:border-box;color:#fff'};text-align:center;line-height:25px;font-size:10px">${s}</div>`).join('')}
     <div style="left:15px;top:149px;width:158px;height:24px;border-radius:13px;border:1px solid #3a3748;color:#6b677e;line-height:24px;text-indent:11px;font-size:9.500px;white-space:nowrap">⌕ &nbsp;Search links, plans, or tags</div><div style="left:181px;top:149px;width:68px;height:24px;border-radius:13px;border:1px solid #3a3748;color:#fff;line-height:24px;text-align:center">Newest ⌄</div>
     ${[[15, 57, 'All links', 1], [78, 75, '<span style="color:#ff9c5a">◆</span> Test links'], [158, 78, 'Usage-based'], [242, 70, 'Mobile']].map(([l, ww, s, on]) => `<div style="left:${l}px;top:185px;width:${ww}px;height:22px;border-radius:12px;${on ? 'background:#fff;color:#111' : 'border:1px solid #3a3748;box-sizing:border-box'};text-align:center;line-height:22px;white-space:nowrap">${s}</div>`).join('')}${sq(8, 212, 118, 2, '#5a5668')}${tx(15, 216, '268 curated links')}${tx(203, 216, 'Hover to preview')}
     <div style="left:15px;top:235px;width:128px;height:160px;border-radius:12px;background:url(assets/img/retailers.jpg) 60% 30%/cover"></div><div style="left:151px;top:235px;width:128px;height:160px;border-radius:12px;background:url(assets/img/sessions.jpg) 75% 50%/auto 190px"></div><div style="left:287px;top:235px;width:128px;height:160px;border-radius:12px;background:url(assets/img/coffee.jpg) center/cover"></div>${tx(118, 241, '♡', 'color:#fff;font-size:14px')}${tx(254, 241, '♡', 'color:#fff;font-size:14px')}</div>
   <div class="pn" style="left:0;top:459px;width:1150px;height:181px;background:#24222c"><div class="lit" style="left:420px;right:0;top:0;bottom:0"></div>${tx(21, 3, 'Payouts queue')}${sq(120, 5, 8, 8, '#ff9c3f')}${tx(136, 3, 'Schedule 1')}${tx(194, 3, '×')}${sq(207, 5, 8, 8, '#ff9c3f')}${tx(223, 3, 'Schedule 2 &nbsp;☰', 'color:#fff')}${tx(10, 20, '0:00:00:00', 'font:500 12px/13px Inter;color:#8b7dff')}<div style="left:78px;top:22px;width:213px;height:14px;background:#1b1923;border-radius:3px;text-indent:6px;line-height:14px">⌕⌄</div>${tx(307, 25, '⚡ &nbsp;↳ &nbsp;⌂ &nbsp;▣ &nbsp;⊘ &nbsp;⊡', 'letter-spacing:.1em')}${tx(8, 46, '● ◂ ● ⬒ &nbsp; ⬖ &nbsp; #', 'font-size:8px')}${tx(105, 46, 'Phase Name', 'font-size:8px')}${tx(208, 46, '⎍ ✦ ＼ fx ▣ ◍ ◐', 'font-size:8px')}${tx(310, 46, 'Next phase', 'font-size:8px')}
     <div style="left:422px;right:0;top:20px;height:6px;background:#6a667c"></div><div style="left:423px;right:0;top:48px;height:2px;background:#3f8f6a"></div>${Array.from({ length: 12 }, (_, i) => tx(419 + i * 63.8, 31, i ? `${String(i * 5).padStart(2, '0')}d` : ':00d', 'font-size:8px;color:#a5a2b5')).join('')}${sq(422, 18, 1.5, 170, '#7f70ff')}${sq(419, 17, 7, 12, '#8b7dff', 'border-radius:2px 2px 5px 5px')}<div class="rows" style="inset:0"></div></div></div>`);
  root.append(w); const rows = w.querySelector('.rows'), lit = w.querySelector('.lit'), big = w.querySelector('.big');
  const D = [['Free trial', '#8b7dff', '2. Checkout', 441, 489, '#3fd6a0', 813, 'g'], ['Checkout session', '#8b7dff', 'None', 471, 858, '#ff74c0', 807, 'p'], ['Starter plan', '#ff9c3f', '4. Growth plan', 424, 659, '#ff5a6e', 807, 'p'], ['Growth plan', '#ff9c3f', '2. Checkout', 651, 768, '#2fdca5', 817, 'g'], ['Renewals', '#3fd6a0', 'None', 542, 852, '#5b7bff', 801, 'w']];
  const br = D.map(([n, c, pl, a, b, col, at], i) => { const y = 62 + i * 13; const r = el(`<div style="left:0;right:0;top:${y}px;height:13px"><div style="left:0;width:421px;top:0;height:12.500px;background:#2d2b37"></div><div style="left:424px;right:0;top:0;height:12.500px;background:#494653"></div>${tx(5, 0, '●', 'font-size:7px')}${tx(56, 0, '›')}${sq(66, 2, 8, 8, c)}${tx(82, 0, i + 1)}${sq(105, 2, 8, 8, '#8f8ba3', 'border-radius:1px')}${tx(118, 0, n, 'font-size:8.500px')}${tx(204, 0, '⎍ &nbsp;／', 'font-size:8px')}${tx(312, 0, '◎')}${tx(330, 0, pl, 'font-size:8.500px')}${tx(392, 0, '⌄')}<div class="b" style="left:${a}px;width:${b - a}px;top:.500px;height:11.500px;background:${col}"></div></div>`); rows.append(r); return { r, b: r.querySelector('.b'), at, col }; });
  const hand = el('<div style="left:0;top:0"></div>'), drag = el(`<div>${chip('#ffc48a', '#ff9c3f', '#8b7dff')}</div>`), hg = el(`<div style="left:-32px;top:-30px;transform-origin:32px 30px">${GRAB(64)}</div>`); hand.append(drag, hg); root.append(hand);
  return f => {
    css(w, { left: mv('win', f) + 'px', top: '32px' });
    big.style.display = f >= 787 ? '' : 'none'; const hOn = f < 797; hand.style.display = hOn ? '' : 'none';
    if (hOn) { const [x, y] = mv('hEd', f); const [ox, oy, tilt] = key(f, [[768,[-28,-6,-31]],[776,[-25,-11,-23]],[784,[-21,-17,-15]],[792,[-19,-18,-8]],[798,[-18,-18,-5]]]); hand.style.transform = `translate(${x}px,${y}px)`; drag.style.transform = `translate(${ox}px,${oy}px) rotate(${tilt}deg)`; hg.style.transform = `rotate(${tilt}deg)`; }
    lit.style.background = f < 800 ? `radial-gradient(260px 150px at ${key(f, [[769,370],[778,310],[790,302],[800,300]])}px 95px,rgba(255,156,63,${.42 * (1 - ramp(f, 794, 801))}),#0000)` : 'none';
    rows.style.display = f >= 801 ? '' : 'none';
    for (const { r, b, at, col } of br) { b.style.display = f >= at ? '' : 'none'; const h = 1 - ramp(f, at + 1.5, at + 6); b.style.background = mixHex(col, '#ffffff', h * .6); b.style.boxShadow = h > 0 ? `0 0 ${20 * h}px ${col},0 0 ${46 * h}px ${6 * h}px ${col},0 0 ${120 * h}px ${26 * h}px ${col}` : 'none'; r.style.zIndex = h > 0 ? 3 : 1; }
    if (f >= 801 && f < 807) lit.style.background = `linear-gradient(rgba(222,219,255,${.8 * (1 - ramp(f, 802, 806.5))}),rgba(160,150,255,${.8 * (1 - ramp(f, 802, 806.5))}))`;
  };
}

/* ---------- 8. claims over blurple light ---------- */
// the light's path is one continuous curve fitted to the reference's luminance, so it glides and never stalls
const claimState = f => { let [g, L, ph, ...o] = mv('claim', f); g -= .32 * ramp(f, 962, 1006) ** 2.2; /* the closing rush */ return { cx: 640.7, S: 245.0, ph, a: 1.168, b: 0.086, k: 0.217, L, g, tw: 0, soft: .45, streak: key(f, [[856,.03],[960,.04],[985,.10],[1005,.18]]), blob: .10, t: f / 70, off: [0, ...o, 0] }; };
export function sceneClaims(root) {
  const c = canvas(root); fit(c, 0, 0, 1156, 650.25);
  const S = [['Cards. Wallets.', 303.5, 272, 491, 871, 935, 959], ['/', 303.5, 503, 0, 859], ['Global checkout. Pure speed.', 303.5, 525, 885, 855, 879, 901], ['Instant. Tax-ready.', 336.5, 126, 385, 861], ['/', 336.5, 396, 0, 863], ['Billing, when you need it.', 336.5, 419, 760, 857, 909, 933], ['/', 336.5, 769, 0, 855], ['recurring revenue', 336.5, 788, 979, 881], ['Payouts &amp; Invoicing', 369.5, 376, 594, 859, 959, 989], ['/', 369.5, 607, 0, 855], ['everywhere', 369.5, 628, 799, 875]];
  const T = S.map(([s, y, a, b, on, h0, h1]) => { const t = new Txt(root, s, { size: 30, ls: -.055, weight: 300, color: '#fff' }); return { t, y, a, b, on, h0, h1 }; });
  // re-flow each line around the reference's centre so the slashes keep an even rhythm
  const by = {}; T.forEach(t => (by[t.y] ??= []).push(t)); const X = new Map();
  for (const l of Object.values(by)) { const g = 13, W = l.reduce((s, t) => s + t.t.w + g, -g); const c0 = (l[0].a + (l.at(-1).b || l.at(-1).a)) / 2; let x = c0 - W / 2; for (const t of l) { X.set(t, x); x += t.t.w + g; } }
  return f => { paint(c, [0, 0, 1156, 650.25], claimState(f), PAL.iris); const z = 1 + .02 * smooth(ramp(f, 990, 1005));
    for (const t of T) { const h = t.h0 ? (f >= t.h0 ? 1 - ramp(f, t.h1, t.h1 + 3) : 0) : 0; t.t.e.style.fontWeight = 300 + 120 * h; t.t.at(578 + (X.get(t) - 578) * z, t.y, 1); t.t.op(f < t.on ? 0 : lerp(.74, 1, h)); } };
}

/* ---------- 9. call to action ---------- */
export const ctaState = f => ({ cx: 600, S: key(f, [[1006,420],[1050,440],[1076,440]]), ph: key(f, [[1006,.62],[1024,.50],[1076,.44]]), a: .7, b: .6, k: .22, L: key(f, [[1006,16],[1030,15],[1076,14.5]]), tw: 0, soft: .34, streak: .13, blob: .10, t: 3 + f / 160, off: [0, .02, -.03, .02, .40, .38, .3], g: key(f, [[1006,.02],[1016,-.03],[1030,-.055],[1050,-.075],[1076,-.085]]) });
export function sceneCTA(root) {
  const card = el('<div style="overflow:hidden"></div>'); root.append(card); const c = canvas(card);
  const b = el('<div style="background:#fff;border-radius:8px"></div>'); root.append(b); const t = new Txt(root, 'Start now', { size: 23.5, ls: -.05, weight: 360, color: '#17142a' });
  return f => {
    let v = [0, 0, 1156, 650.25, 0];
    if (f >= 1055) { const [a, b, e] = mv('ctaB', f), c = 325.5; v = [a, 2 * c - e, b, e, 22]; } else if (f >= 1049) { const [a, b] = mv('ctaA', f); v = [a, 0, b, 650.25, 0]; }
    const [x0, y0, x1, y1, r] = v;
    rect(card, x0, y0, x1, y1); card.style.borderRadius = r + 'px'; fit(c, 0, 0, x1 - x0, y1 - y0); paint(c, [x0, y0, x1, y1], ctaState(f), PAL.coral);
    const [a, d, h] = mv('btn', f); rect(b, a, 326.5 - h / 2, d, 326.5 + h / 2); t.mid(578.500, 334.500);
  };
}

/* ---------- 10. sign-off ---------- */
export function sceneEnd(root) {
  const wrap = [0, 1].map(() => { const o = el(`<div style="overflow:hidden;top:276px;height:90px"></div>`), i = el(`<div>${word(82)}</div>`); o.append(i); root.append(o); return { o, i, m: i.firstElementChild }; });
  const bd = canvas(root); css(bd, { borderRadius: '13px' }); const bt = new Txt(root, 'Payments', { size: 28, ls: -.045, weight: 300, color: '#fff' });
  const tag = ['For', 'every', 'business'].map(s => new Txt(root, s, { size: 25.500, ls: -.05 })); const cut = 82 * 2.4 * (26.6 / 60);
  return f => {
    const br = mv('bdg', f), bl = br - mv('bdgW', f), W0 = (br - bl) * 1.27, c = 577.5 + ((bl + br) / 2 - 577.5) * .775, h = key(f, [[1076,70],[1080,63],[1086,61],[1100,60],[1222,58]]); fit(bd, c - W0 / 2, 326 - h / 2, c + W0 / 2, 326 + h / 2);
    paint(bd, [0, 0, 160, 60], { cx: 80, S: 60, ph: .3, a: 0, k: 1.8, L: 1.5, soft: .4, streak: .3, blob: .15, t: f / 60, off: [0, .05, -.04, .03, 0, .04, 0], g: key(f, [[1076,.42],[1090,.34],[1110,.36],[1130,.44],[1145,.38],[1160,.18],[1170,.05],[1180,.0],[1200,-.10],[1222,-.22]]) }, PAL.badge);
    bt.mid(c, 334.500, key(f, [[1076,1.12],[1086,1],[1222,.985]]));
    const s = key(f, [[1103,1],[1128,1],[1222,.968]]), lx = 401 + (mv('eX', f) - 380.6) * .85;
    const whole = f >= 1124;
    wrap.forEach(({ o, i, m }, k) => { const a = [1103, 1115][k]; o.style.display = f >= a && !(whole && k) ? '' : 'none'; css(o, { left: lx + (k ? cut * s : 0) + 'px', width: (whole ? 200 : k ? 82 * 2.4 - cut + 4 : cut) + 'px', transform: `scale(${s})`, transformOrigin: '0 50%' }); css(i, { left: k ? -cut + 'px' : 0, top: '4px', whiteSpace: 'nowrap' }); m.style.background = mixHex('#8b7bff', '#1b1830', smooth(ramp(f, a + 1, a + 8))); });
    const tw = tag.reduce((w, t) => w + t.w + 6, -6); let x = 577.5 - tw / 2; tag.forEach((t, i) => { t.e.style.display = f >= [1101, 1111, 1119][i] ? '' : 'none'; t.at(x, 553.5); x += t.w + 6; });
  };
}
