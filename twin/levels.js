// One new thing per level. `do` is a worked solution that tools/check.mjs plays through the real physics.
const room = (w, h, o = {}) => [[-3, -4, w + 3, 0, o.floor], [-3, 0, 0, h, o.left], [-3, h, w + 3, h + 4, o.top], [w, 0, w + 3, h, o.right]];
export const LEVELS = [
  { name: 'ظلين، باب واحد', tip: 'ارمِ نورين حول التمثال. ادخل في ظل، تطلع من الثاني', size: [20, 10], rects: [...room(20, 10), [13, 0, 20, 4.5]], idols: [{ x: 8, y: 5 }], start: [2, 0], goal: [17.5, 4.5],
    do: async a => { a.shoot(0, 8, 10); a.shoot(1, 0, 4.6); await a.walk(8, 3); await a.walk(17.5, 6); } },
  { name: 'الطيحة سرعة', tip: 'السرعة اللي تدخل فيها هي السرعة اللي تطلع فيها. النحاس الأخضر ما يصير باب', size: [20, 14], rects: [...room(20, 14, { right: 'brass', top: 'brass' }), [0, 0, 3, 7], [11.3, 0, 20, 4, 'brass']], idols: [{ x: 7, y: 8 }], start: [1.6, 7], goal: [17, 4],
    do: async a => { a.shoot(0, 7, 14); a.shoot(1, 20, 5.2); await a.jumpTo(7, 3); await a.walk(17, 5); } },
  { name: 'قرّب النور يكبر الظل', tip: 'الصندوق ما يدخل في ظل صغير', size: [24, 9], rects: [...room(24, 9), [6.2, 5.6, 7.6, 5.9], [9, 0, 12.4, 3.5], [17, 0, 17.8, 9, 'gate', 'g']], idols: [{ x: 7, y: 4.2, r: .25 }], crates: [[4.6, 0]], plates: [[10.7, 3.5, 'g']], start: [2, 0], goal: [21, 0],
    do: async a => { await a.walk(3.6, 2); a.shoot(1, 3.9, 0); await a.wait(.1); a.shoot(0, 6.9, 5.6); await a.until(w => w.crates[0].y > 3, 4, { x: 1 }); await a.wait(.8); await a.walk(6.9, 3); await a.until(w => w.p.y > 3, 2); await a.walk(14, 3); await a.walk(21, 5); } },
  { name: 'البندول', tip: 'التمثال يتحرك، والباب يتحرك معه', size: [20, 12], rects: [[-3, -4, 23, 0], [-3, 0, 0, 12, 'brass'], [-3, 12, 23, 16, 'brass'], [20, 0, 23, 6.2, 'brass'], [20, 6.2, 23, 9], [20, 9, 23, 12, 'brass'], [15, 0, 20, 5.5, 'brass']], idols: [{ px: 9, py: 11.6, x: 9, y: 6, swing: [5.4, .75], r: .55 }], start: [2, 0], goal: [18, 5.5],
    do: async a => { a.shoot(0, 9, 12); await a.wait(.2); a.shoot(1, 0, 6.2); await a.walk(10.5, 3); await a.until(w => w.p.y > 5, 12); await a.walk(18, 3); } },
  { name: 'كرة النار', tip: 'الباب ما يفرق بينك وبين النار', size: [22, 10], rects: [...room(22, 10, { right: 'brass' }), [16, 0, 22, 4], [18.4, 4, 19, 10, 'gate', 'f']], idols: [{ x: 9, y: 5 }], guns: [[.5, 2.5, 1, 0, 2.4]], cups: [[12, 9.3, .95, 'f']], start: [2, 0], goal: [20.6, 4],
    do: async a => { a.shoot(0, 0, 8.2); a.shoot(1, 6, 10); await a.until(w => w.cups[0].lit, 9); await a.walk(9, 3); a.shoot(0, 1.6, 0); await a.wait(.1); a.shoot(1, 9, 10); await a.walk(9, 2); await a.until(w => w.p.y > 4, 3); await a.walk(20.6, 5); } },
  { name: 'اكسر الجدار', tip: 'طيحة بدون نهاية، ثم حوّل اتجاهها. اضغط مطوّل وأنت بالهواء يبطى الوقت', size: [22, 11], rects: [...room(22, 11, { right: 'brass' }), [14, 0, 14.8, 11, 'crack']], idols: [{ x: 6, y: 5 }], start: [2, 0], goal: [19, 0],
    do: async a => { a.shoot(0, 6, 11); await a.walk(4.3, 2); a.shoot(1, 6, 0); await a.walk(6, 2); await a.until(w => w.p.vy < -26, 6); a.shoot(1, 14, 3); await a.until(w => !w.rects.at(-1).on, 4); await a.walk(19, 5); } },
  { name: 'عين الشمس', tip: 'هي ترمي عليك. رجّع لها نارها', size: [24, 12], rects: [...room(24, 12), [0, 0, 2.2, 2]], idols: [{ x: 10, y: 6 }], eye: [[21, 8], [17.5, 7.4], [14, 5.6]], start: [1.2, 2], goal: [21, 0],
    do: async a => { a.shoot(0, 24, 10.6); for (const [x, y] of [[0, 11.4], [2.5, 12], [6, 12]]) { a.shoot(1, x, y); const hp = a.w.eye.hp; await a.dodge(w => w.eye.hp < hp, 30); } await a.walk(21, 9); } },
];
