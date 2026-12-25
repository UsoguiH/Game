import type { Tuning } from '../tuning';
import { angleBetween, cardinal, clamp, dist, easeOut, lerp, opposite } from './math';
import { DOWN, LEFT, RIGHT, UP } from './types';
import type {
  Blow, Dir, DuelEvent, Fighter, FinisherKind, Intent, Judgement, Opening, Plate, PlateSlot, Pos, RecoverWhy, State, Swing,
} from './types';

/** How a ready enemy meets a cut. 'none' is only for a practice dummy. */
export type Answer = 'brace' | 'none';
/** Where the enemy would like to stand: metres from the player, and off the line between them. */
export interface Place { gap: number; x: number }

/** The mind that drives the enemy. Lives in ai/, so combat stays free of behaviour. */
export interface Brain {
  /** Called each step while the enemy is idle or braced. Return a string of blows to start it, or 'rouse' to gather himself for a new phase. */
  think(duel: Duel, dt: number): Blow[] | 'rouse' | null;
  /** Where to stand while ready. Null keeps to the default spot. */
  place(duel: Duel, dt: number): Place | null;
  /** The player has started a cut at a ready enemy. */
  answerCut(duel: Duel, dir: Dir): Answer;
  /** The player did something. Feeds the habit memory. */
  observe(action: string, dir?: Dir): void;
  /** The enemy is back on his feet after being open. */
  recovered(): void;
}

export type Phase = 'fight' | 'finisher' | 'over';

/** Combinations: these cuts in a row while he is open end in one great blow. */
export const COMBOS: { name: string; path: Dir[]; toll: boolean }[] = [
  { name: 'Cross', path: [LEFT, RIGHT, DOWN], toll: false },
  { name: 'Cross', path: [RIGHT, LEFT, DOWN], toll: false },
  { name: 'Toll', path: [LEFT, RIGHT, UP, DOWN], toll: true },
  { name: 'Toll', path: [RIGHT, LEFT, UP, DOWN], toll: true },
];

const NO_DIR: Dir = { x: 0, y: 0 };

function makeFighter(id: Fighter['id'], health: number, poise: number, z: number): Fighter {
  return {
    id, pos: { x: 0, z }, state: 'idle', t: 0, dur: Infinity, why: 'swing',
    health, maxHealth: health, poise,
    swing: null, dir: NO_DIR, struck: Infinity, from: { x: 0, z }, to: { x: 0, z },
  };
}

/**
 * The rules. The enemy attacks in strings; the player turns each blow aside, goes under it or takes it on the guard.
 * Enough of that and he is open for a few seconds, which is the only time cuts really hurt him.
 */
export class Duel {
  player: Fighter;
  enemy: Fighter;
  phase: Phase = 'fight';
  winner: Fighter['id'] | null = null;
  finisher: FinisherKind = 'centre';
  /** Hit-stop left. Both fighters hold; camera and particles do not. */
  freeze = 0;
  /** Fight time, without hit-stop. */
  time = 0;
  /** The great blow: ready at 1. */
  meter: number;
  /** The drawn spell: ready at 1. */
  magic = 1;
  /** What the guard can still take. */
  guard: number;
  /** Milliseconds the enemy goes on burning. */
  burning = 0;
  /** Cuts landed in the current opening. */
  combo = 0;
  plates: Plate[];
  /** Crossed blades: -1 is lost, 1 is won. */
  clash = { value: 0 };
  /** Remaining blows of the enemy's current string. */
  string: Blow[] = [];
  braceHeld = false;
  /** The player is drawing the spell; the fight all but stops. */
  drawing = false;
  /** His finger is still on the mark, so he is given longer to finish it. */
  tracing = false;
  easy = false;
  /** Debug: the player takes no damage. */
  unhurt = false;
  judgement: Judgement = { text: '', offset: null };

  private events: DuelEvent[] = [];
  private spare: DuelEvent[] = [];
  private buffered: Intent | null = null;
  private bufferedAge = 0;
  /** Cuts of the combination so far. */
  private readonly chain: Dir[] = [];
  private toll = false;
  private burnIn = 0;
  private drawnFor = 0;
  private phaseTime = 0;

  constructor(readonly tune: Tuning, readonly brain: Brain, readonly random: () => number = Math.random) {
    const half = tune.move.distance / 2;
    this.player = makeFighter('player', tune.player.health, tune.poise.max, half);
    this.enemy = makeFighter('enemy', tune.enemy.health, tune.poise.max, -half);
    this.meter = tune.super.start;
    this.guard = tune.guard.points;
    this.plates = (['left', 'right', 'chest'] as PlateSlot[]).map((slot) => ({
      slot, integrity: tune.plates.integrity, gone: false,
    }));
  }

  /** Events since the last call. The returned array is reused, so read it at once. */
  drain(): DuelEvent[] {
    const out = this.events;
    this.spare.length = 0;
    this.events = this.spare;
    this.spare = out;
    return out;
  }

  get parryWindow(): number {
    return this.easy ? this.tune.parry.windowEasy : this.tune.parry.window;
  }

  input(intent: Intent): void {
    if (this.phase !== 'fight' || this.drawing) return;
    if (this.player.state === 'clash') return this.tapClash();
    if (intent.type === 'tap') return;
    this.buffered = intent;
    this.bufferedAge = 0;
    if (this.freeze <= 0) this.useBuffer();
  }

  /** Milliseconds until this fighter's blade lands, or Infinity. A feint reports the time it pretends to have. */
  timeToContact(f: Fighter): number {
    const s = f.swing;
    if (!s || s.resolved || s.kind === 'super' || s.kind === 'cast') return Infinity;
    if (f.state === 'windup') {
      const windup = s.kind === 'feint' ? this.tune.enemy.lightWindup : s.windup;
      return windup - f.t + s.contact;
    }
    return f.state === 'strike' ? s.contact - f.t : Infinity;
  }

  /** Advance by dt milliseconds of real time. */
  tick(dt: number): void {
    dt *= this.tune.game.speed;
    if (this.drawing) {
      this.drawnFor += dt;
      if (this.drawnFor > this.tune.spell.time * (this.tracing ? 3 : 1)) this.endDraw(false);
      else dt *= this.tune.spell.slow;
    }
    if (this.phase !== 'fight') this.phaseTime += dt;
    if (this.freeze > 0) {
      this.freeze -= dt;
      if (this.freeze > 0) return;
      dt = -this.freeze;
      this.freeze = 0;
    }
    if (this.phase === 'finisher' && this.phaseTime < this.tune.finisher.slowTime) dt *= this.tune.finisher.slow;
    this.time += dt;

    this.player.t += dt;
    this.enemy.t += dt;
    this.enemy.struck += dt;

    if (this.phase === 'fight') {
      if (this.player.state === 'clash') this.tickClash(dt);
      this.magic = Math.min(1, this.magic + dt / this.tune.spell.recharge);
      this.tickBurn(dt);
      this.bufferedAge += dt;
      if (this.bufferedAge > this.tune.input.buffer) this.buffered = null;
      this.useBuffer();
      this.tickBrace();

      // Whoever is due to land first is resolved first, so neither side has priority.
      const first = this.timeToContact(this.player) <= this.timeToContact(this.enemy) ? this.player : this.enemy;
      this.tickFighter(first);
      this.tickFighter(this.other(first));

      if (this.enemy.state === 'idle' || this.enemy.state === 'brace') {
        const blows = this.brain.think(this, dt);
        if (blows === 'rouse') {
          this.set(this.enemy, 'recover', this.tune.enemy.rouse, 'rouse');
          this.emit({ type: 'rouse' });
        } else if (blows?.length) this.startString(blows);
      }
    } else if (this.phase === 'finisher' && this.phaseTime >= this.tune.finisher.length) {
      this.phase = 'over';
      this.emit({ type: 'over', winner: this.winner! });
    }

    this.move(this.player, dt);
    this.move(this.enemy, dt);
    this.separate();
  }

  /** Start an enemy string now. Also used by the debug panel. */
  startString(blows: Blow[]): void {
    this.string = blows.slice();
    this.nextBlow(true);
  }

  // ---------------------------------------------------------------- player

  private useBuffer(): void {
    if (this.buffered && this.tryIntent(this.buffered)) this.buffered = null;
  }

  private get free(): boolean {
    const p = this.player;
    return p.state === 'idle' || p.state === 'brace' || (p.state === 'recover' && (p.why === 'swing' || p.why === 'parry') && p.t >= (this.toll ? this.tune.player.hugeChain : this.tune.player.cutChain));
  }

  private canAct(intent: Intent): boolean {
    const p = this.player;
    if (this.free) return true;
    // He may always break off a cut that has not been thrown yet to get out of the way, or roll out of one that has.
    if (intent.type === 'dodge') return (p.state === 'windup' && p.swing!.kind === 'cut') || (p.state === 'recover' && (p.why === 'swing' || p.why === 'parry' || p.why === 'whiff'));
    return false;
  }

  private tryIntent(intent: Intent): boolean {
    if (!this.canAct(intent)) return false;
    const T = this.tune, p = this.player, e = this.enemy;
    if (intent.type === 'swipe') {
      const threat = this.timeToContact(e);
      if (threat <= T.parry.intent && angleBetween(intent.dir, opposite(e.swing!.path)) <= T.parry.angle) {
        this.set(p, 'parry', this.parryWindow);
        p.dir = cardinal(intent.dir);
        this.brain.observe('parry', p.dir);
        this.judge(`parry ${Math.round(threat)} ms before contact`, threat);
        return true;
      }
      this.cut(intent.dir);
      if (threat <= T.parry.intent) this.judge('cut into the blow (wrong way to parry)', null);
      if (e.state === 'idle' && this.brain.answerCut(this, p.dir) === 'brace') this.set(e, 'brace', 460);
      else if (e.state === 'brace') this.set(e, 'brace', 460);
      this.brain.observe('cut', p.dir);
      return true;
    }
    if (intent.type === 'dodge') {
      const D = T.dodge, fw = this.forward(p);
      this.set(p, 'dodge', D.duration);
      p.dir = intent.side < 0 ? LEFT : RIGHT;
      p.to = this.inside({ x: p.pos.x - fw.z * D.side * intent.side - fw.x * D.back, z: p.pos.z + fw.x * D.side * intent.side - fw.z * D.back });
      this.emit({ type: 'dodge', side: intent.side });
      const threat = this.timeToContact(e);
      if (threat < 1000) this.judge(`dodge ${Math.round(threat)} ms before contact`, threat);
      this.brain.observe('dodge', p.dir);
      return true;
    }
    if (intent.type === 'super' && this.meter >= 1) {
      this.meter = 0;
      this.startSwing(p, { kind: 'super', path: UP, aim: UP, windup: T.player.superWindup, contact: T.player.superContact, recover: T.player.superRecover, resolved: false });
      this.brain.observe('super');
    }
    return true;
  }

  /** One cut, or the great blow if this swipe completes a combination. */
  private cut(aim: Dir): void {
    const T = this.tune.player, path = cardinal(aim);
    if (this.enemy.state !== 'stagger') this.chain.length = 0;
    this.chain.push(path);
    if (this.chain.length > 4) this.chain.shift();
    // The longer one first: every great toll is also the start of a shorter one.
    const done = this.enemy.state === 'stagger' ? COMBOS.filter((c) => {
      const from = this.chain.length - c.path.length;
      return from >= 0 && c.path.every((d, i) => d === this.chain[from + i] || (d.x === this.chain[from + i].x && d.y === this.chain[from + i].y));
    }).sort((a, b) => b.path.length - a.path.length)[0] : undefined;
    this.toll = Boolean(done);
    this.great = done?.toll ?? false;
    if (done) this.chain.length = 0;
    this.startSwing(this.player, {
      kind: done ? 'huge' : 'cut', path, aim, windup: done ? T.hugeWindup : T.cutWindup, contact: done ? T.hugeContact : T.cutContact,
      recover: done ? T.hugeRecover : T.cutRecover, resolved: false,
    });
  }
  private great = false;

  private tickBrace(): void {
    const p = this.player;
    if (p.state === 'idle' && this.braceHeld && this.guard > 0) this.set(p, 'brace', Infinity);
    else if (p.state === 'brace' && (!this.braceHeld || this.guard <= 0)) this.set(p, 'idle');
  }

  // ---------------------------------------------------------------- the drawn spell

  /** Holds the fight still for the glyph. False if the spell is not ready or he is busy. */
  startDraw(): boolean {
    if (this.phase !== 'fight' || this.drawing || this.magic < 1 || !this.free) return false;
    this.drawing = true;
    this.drawnFor = 0;
    this.buffered = null;
    this.emit({ type: 'draw' });
    return true;
  }

  /** The glyph is finished, or given up. A failed one costs nothing. */
  endDraw(cast: boolean): void {
    if (!this.drawing) return;
    this.drawing = false;
    this.emit({ type: 'drawEnd', cast });
    if (!cast || this.player.state === 'clash') return;
    this.magic = 0;
    const T = this.tune.player;
    this.startSwing(this.player, { kind: 'cast', path: DOWN, aim: DOWN, windup: T.castWindup, contact: T.castContact, recover: T.castRecover, resolved: false });
    this.brain.observe('spell');
  }

  private tickBurn(dt: number): void {
    const B = this.tune.burn, e = this.enemy;
    if (this.burning <= 0) return;
    this.burning -= dt;
    this.burnIn -= dt;
    if (this.burnIn > 0) return;
    this.burnIn += B.every;
    // The fire never takes the last of him: that is for the blade.
    const damage = Math.min(B.damage, e.health - 1);
    if (damage <= 0) return;
    e.health -= damage;
    this.emit({ type: 'burn', damage });
  }

  // ---------------------------------------------------------------- shared state machine

  private other(f: Fighter): Fighter {
    return f === this.player ? this.enemy : this.player;
  }

  private emit(e: DuelEvent): void {
    this.events.push(e);
  }

  private judge(text: string, offset: number | null): void {
    this.judgement = { text, offset };
  }

  private set(f: Fighter, state: State, dur = Infinity, why: RecoverWhy = 'swing'): void {
    f.state = state;
    f.t = 0;
    f.dur = dur;
    f.why = why;
    if (state !== 'windup' && state !== 'strike') f.swing = null;
    f.from = { ...f.pos };
    f.to = { ...f.pos };
  }

  private startSwing(f: Fighter, swing: Swing): void {
    this.set(f, 'windup', swing.windup);
    f.swing = swing;
    f.dir = swing.path;
    this.emit({ type: 'windup', who: f.id, swing });
  }

  private lastKind: Swing['kind'] = 'light';
  private nextBlow(first: boolean): void {
    const blow = this.string.shift();
    if (!blow) return;
    const E = this.tune.enemy;
    const heavy = blow.kind === 'heavy' || blow.kind === 'lock';
    const windup = blow.kind === 'lock' ? E.lockWindup : heavy ? E.heavyWindup
      : blow.kind === 'feint' ? E.feintWindup
      : !first && this.lastKind === 'feint' ? E.afterFeintWindup
      : first ? E.lightWindup : E.followWindup;
    this.lastKind = blow.kind;
    this.startSwing(this.enemy, {
      kind: blow.kind, path: blow.path, aim: blow.path, windup: windup + (first ? 0 : blow.late ?? 0),
      contact: heavy ? E.heavyContact : E.lightContact,
      recover: heavy ? E.heavyRecover : E.lightRecover, resolved: false,
    });
  }

  private tickFighter(f: Fighter): void {
    // A long step may cross several states, so carry the remainder over.
    for (let guard = 0; guard < 4; guard++) {
      const s = f.swing;
      if (f.state === 'strike' && s && !s.resolved && f.t >= s.contact) {
        s.resolved = true;
        this.contact(f, s);
        if (f.state !== 'strike' || f.swing !== s) return;
      }
      if (f.t < f.dur) return;
      const over = f.t - f.dur;
      switch (f.state) {
        case 'windup':
          if (s!.kind === 'feint') this.nextBlow(false);
          else {
            const { from } = f;
            f.state = 'strike';
            f.t = 0;
            f.dur = s!.contact + 30;
            f.from = from;
            this.emit({ type: 'strike', who: f.id, swing: s! });
          }
          break;
        case 'strike':
          if (f.id === 'enemy' && this.string.length) this.nextBlow(false);
          else if (s!.held) this.set(f, 'recover', this.tune.enemy.heldRecover, 'held');
          else this.set(f, 'recover', s!.recover, 'swing');
          break;
        case 'parry':
          this.set(f, 'recover', this.tune.parry.whiffRecover, 'whiff');
          this.emit({ type: 'parryMiss' });
          this.brain.observe('early');
          break;
        case 'dodge':
          this.set(f, 'recover', this.tune.dodge.recover, 'dodge');
          break;
        case 'stagger':
          this.close();
          break;
        case 'recover':
          // Thrown back by a parry in the middle of a string: he comes again.
          if (f.id === 'enemy' && f.why === 'parried' && this.string.length) this.nextBlow(false);
          else this.set(f, 'idle');
          break;
        case 'brace':
          this.set(f, 'idle');
          break;
        default:
          return;
      }
      f.t = over;
    }
  }

  // ---------------------------------------------------------------- contact

  private contact(a: Fighter, s: Swing): void {
    if (s.kind === 'super') return this.superBlow();
    if (s.kind === 'cast') return this.spell();
    const d = this.other(a);
    if (a.id === 'enemy' && s.kind === 'lock') {
      // Only getting out of the way avoids it. Anything else brings the blades together.
      return this.evades(s) ? this.dodged(s) : this.startClash();
    }
    if (this.time - this.lastClash > this.tune.clash.apart && this.timeToContact(d) <= this.tune.clash.sync && d.swing!.kind !== 'feint') return this.startClash();
    if (a.id === 'player') this.strikeEnemy(s); else this.strikePlayer(s);
  }

  /** Is he under the blade by now, and on the right side of it? */
  private evades(s: Swing): boolean {
    const p = this.player, D = this.tune.dodge;
    if (p.state !== 'dodge' || p.t < D.safe || p.t > D.until) return false;
    // A sweep is left on the side it is not coming from. A blow from above or below may be left on either.
    return s.path.x === 0 || s.path.x === p.dir.x;
  }

  private dodged(s: Swing): void {
    this.meter = Math.min(1, this.meter + this.tune.super.dodge);
    this.judge('dodged', this.judgement.offset);
    this.emit({ type: 'dodged', swing: s });
    this.shake(this.tune.poise.dodge, 'dodge');
  }

  private strikePlayer(s: Swing): void {
    const T = this.tune, p = this.player, e = this.enemy, heavy = s.kind === 'heavy';
    if (p.state === 'parry' && angleBetween(p.dir, opposite(s.path)) <= T.parry.angle) {
      this.freeze = T.freeze.parry;
      this.meter = Math.min(1, this.meter + T.super.parry);
      this.emit({ type: 'parried', who: 'player', swing: s });
      this.set(p, 'recover', T.parry.successRecover, 'parry');
      this.set(e, 'recover', this.string.length ? T.enemy.recoil : T.enemy.parriedRecover, 'parried');
      this.push(e, 0.4);
      return this.shake(T.poise.parry, 'parry');
    }
    if (this.evades(s)) return this.dodged(s);
    let share = 1;
    if (p.state === 'brace' && p.t >= T.guard.raise) {
      const cost = heavy ? T.guard.heavy : T.guard.light;
      this.freeze = heavy ? T.freeze.heavy : T.freeze.light;
      s.held = true;
      this.brain.observe('brace');
      if (this.guard >= cost) {
        this.guard -= cost;
        this.judge('blocked', null);
        this.emit({ type: 'blocked', who: 'player', swing: s, damage: 0, cost });
        this.push(p, 0.2);
        return this.shake(T.poise.block, 'block');
      }
      // Not enough left to stop it: half of it comes through and the guard is gone for this duel.
      this.guard = 0;
      this.emit({ type: 'guardBreak' });
      share = T.guard.broken;
    }
    if (p.state === 'dodge') this.emit({ type: 'dodgeFail' });
    this.judge(p.state === 'parry' ? 'hit: parried the wrong way'
      : p.why === 'whiff' && p.state === 'recover' ? 'hit: parried too early'
      : p.state === 'dodge' ? (s.path.x && s.path.x !== p.dir.x ? 'hit: dodged into the blade' : p.t < T.dodge.safe ? 'hit: dodged too late' : 'hit: dodged too early') : 'hit', this.judgement.offset);
    const damage = this.unhurt ? 0 : Math.round((heavy ? T.enemy.heavyDamage : T.enemy.lightDamage) * share);
    p.health = Math.max(0, p.health - damage);
    this.meter = Math.min(1, this.meter + T.super.taken * (heavy ? 1.6 : 1));
    this.freeze = heavy ? T.freeze.heavy : T.freeze.light;
    this.emit({ type: 'hit', who: 'player', swing: s, damage, heavy, combo: 0, scratch: false });
    if (this.drawing) this.endDraw(false);
    if (p.health <= 0) return this.finish(p);
    // Nothing stops the great blow or the spell once he has begun it.
    if (p.swing && !p.swing.resolved && (p.swing.kind === 'super' || p.swing.kind === 'cast')) return;
    this.set(p, 'recover', heavy ? T.player.heavyHitRecover : T.player.hitRecover, 'hit');
    p.dir = s.path;
    this.push(p, heavy ? 0.5 : 0.25);
  }

  private strikeEnemy(s: Swing): void {
    const T = this.tune, P = T.player, e = this.enemy, p = this.player;
    if (dist(p.pos, e.pos) > P.reach) return;
    if (e.state === 'brace') {
      const damage = Math.min(P.blocked, e.health - 1);
      e.health -= damage;
      this.freeze = T.freeze.light;
      this.emit({ type: 'blocked', who: 'enemy', swing: s, damage, cost: 0 });
      this.push(e, 0.12);
      this.set(p, 'recover', P.blockedRecover, 'blocked');
      return;
    }
    const open = e.state === 'stagger', scratch = !open && e.state !== 'idle', huge = s.kind === 'huge' && open;
    let damage: number;
    if (scratch) damage = Math.min(P.scratch, e.health - 1);
    else {
      const slot = this.slotFor(s.path), plate = this.plates.find((x) => x.slot === slot)!;
      if (open) this.combo++;
      damage = (huge ? (this.great ? P.tollDamage : P.crossDamage) : P.cutDamage) * (1 + Math.min(P.rampMost, P.ramp * Math.max(0, this.combo - 1))) * (plate.gone ? 1 + T.plates.exposed : 1);
      damage = Math.round(damage);
      this.burning = T.burn.time;
      if (this.burnIn <= 0) this.burnIn = T.burn.every;
      this.meter = Math.min(1, this.meter + T.super.dealt * (huge ? 3 : 1));
      if (!plate.gone && plate.integrity > 0 && --plate.integrity === 0) this.emit({ type: 'plateLoose', slot });
      // The great blow tears away whatever has worked loose.
      const loose = huge && this.plates.find((x) => !x.gone && x.integrity <= 0);
      if (loose) { loose.gone = true; this.emit({ type: 'plateOff', slot: loose.slot }); }
    }
    e.health = Math.max(0, e.health - damage);
    this.freeze = huge ? T.freeze.huge : T.freeze.cut;
    this.emit({ type: 'hit', who: 'enemy', swing: s, damage, heavy: huge, combo: this.combo, scratch });
    if (e.health <= 0) return this.finish(e);
    if (scratch) return;
    e.dir = s.path;
    e.struck = 0;
    if (huge) this.push(e, 0.25);
  }

  /** The side of the body a blade path arrives at. A cut to the right lands on the left. */
  slotFor(path: Dir): PlateSlot {
    if (Math.abs(path.y) > Math.abs(path.x)) return 'chest';
    return path.x > 0 ? 'left' : 'right';
  }

  private superBlow(): void {
    const T = this.tune, e = this.enemy;
    this.freeze = T.freeze.huge;
    this.emit({ type: 'super' });
    e.health = Math.max(1, e.health - T.player.superDamage);
    this.emit({ type: 'hit', who: 'enemy', swing: this.player.swing!, damage: T.player.superDamage, heavy: true, combo: 0, scratch: false });
    this.open(T.opening.super, 'super');
    this.push(e, 0.4);
  }

  private spell(): void {
    const T = this.tune, e = this.enemy, damage = T.spell.damage;
    this.freeze = T.freeze.huge;
    this.emit({ type: 'spell', damage });
    e.health = Math.max(1, e.health - damage);
    if (e.state === 'stagger') { e.dur = Math.max(e.dur, e.t + T.opening.spell); e.struck = 0; }
    else this.open(T.opening.spell, 'spell');
    this.push(e, 0.2);
  }

  // ---------------------------------------------------------------- opening him up

  private shake(amount: number, by: Opening): void {
    const e = this.enemy;
    e.poise = Math.max(0, e.poise - amount);
    if (e.poise <= 0) this.open(this.tune.opening.broken, by);
  }

  private open(ms: number, by: Opening): void {
    const e = this.enemy, { from, to } = e;
    this.set(e, 'stagger', ms);
    e.from = from;
    e.to = to;
    e.poise = 0;
    e.struck = Infinity;
    this.string.length = 0;
    this.combo = 0;
    this.chain.length = 0;
    this.emit({ type: 'open', by });
  }

  /** He has his feet again, and his guard up. */
  private close(): void {
    this.set(this.enemy, 'brace', 380);
    this.enemy.poise = this.tune.poise.max;
    this.combo = 0;
    this.chain.length = 0;
    this.emit({ type: 'closed' });
    this.brain.recovered();
  }

  // ---------------------------------------------------------------- crossed blades

  private lastClash = -Infinity;
  startClash(): void {
    this.lastClash = this.time;
    this.clash = { value: 0 };
    this.string.length = 0;
    this.buffered = null;
    if (this.drawing) this.endDraw(false);
    this.set(this.player, 'clash');
    this.set(this.enemy, 'clash');
    const mid = { x: (this.player.pos.x + this.enemy.pos.x) / 2, z: (this.player.pos.z + this.enemy.pos.z) / 2 };
    for (const f of [this.player, this.enemy]) {
      const fw = this.forward(f);
      f.to = { x: mid.x - (fw.x * this.tune.clash.distance) / 2, z: mid.z - (fw.z * this.tune.clash.distance) / 2 };
    }
    this.freeze = this.tune.freeze.heavy;
    this.emit({ type: 'clash' });
  }

  private tapClash(): void {
    const C = this.tune.clash;
    this.clash.value += this.easy ? C.tapEasy : C.tap;
    this.emit({ type: 'clashTap' });
  }

  private tickClash(dt: number): void {
    const C = this.tune.clash, c = this.clash;
    c.value = Math.max(-0.5, c.value - (C.back * dt) / 1000);
    if (c.value < 1 && this.player.t < C.duration) return;
    const won = c.value >= C.enough, p = this.player, e = this.enemy;
    this.emit({ type: 'clashEnd', won });
    if (won) {
      this.set(p, 'idle');
      this.set(e, 'recover', 1, 'clash');
      this.push(e, 0.6);
      this.open(this.tune.opening.lock, 'lock');
      return;
    }
    this.set(e, 'recover', this.tune.enemy.lightRecover, 'held');
    const damage = this.unhurt ? 0 : this.tune.enemy.lightDamage;
    p.health = Math.max(0, p.health - damage);
    this.meter = Math.min(1, this.meter + this.tune.super.taken);
    this.emit({ type: 'hit', who: 'player', swing: { kind: 'light', path: DOWN, aim: DOWN, windup: 0, contact: 0, recover: 0, resolved: true }, damage, heavy: false, combo: 0, scratch: false });
    if (p.health <= 0) return this.finish(p);
    this.set(p, 'recover', this.tune.player.heavyHitRecover, 'clash');
    p.dir = UP;
    this.push(p, 0.8);
  }

  // ---------------------------------------------------------------- end of the duel

  private finish(loser: Fighter): void {
    this.phase = 'finisher';
    this.phaseTime = 0;
    this.winner = this.other(loser).id;
    const x = loser.pos.x;
    this.finisher = x < -0.35 ? 'left' : x > 0.35 ? 'right' : 'centre';
    this.string.length = 0;
    this.set(this.player, 'finisher');
    this.set(this.enemy, 'finisher');
    this.emit({ type: 'finisher', loser: loser.id, kind: this.finisher });
  }

  // ---------------------------------------------------------------- footwork

  /** Unit vector from a fighter to its opponent. */
  forward(f: Fighter): Pos {
    const o = this.other(f).pos;
    const l = dist(f.pos, o);
    if (l < 1e-4) return { x: 0, z: f.id === 'player' ? -1 : 1 };
    return { x: (o.x - f.pos.x) / l, z: (o.z - f.pos.z) / l };
  }

  private inside(p: Pos): Pos {
    const r = Math.hypot(p.x, p.z), max = this.tune.move.arena - 0.6;
    return r > max ? { x: (p.x * max) / r, z: (p.z * max) / r } : p;
  }

  /** Slide away from the opponent. Negative pulls closer. */
  private push(f: Fighter, amount: number): void {
    const fw = this.forward(f);
    f.from = { ...f.pos };
    f.to = this.inside({ x: f.pos.x - fw.x * amount, z: f.pos.z - fw.z * amount });
  }

  private lunge(f: Fighter): void {
    const s = f.swing!;
    const T = this.tune;
    if (s.kind === 'feint' || s.kind === 'super' || s.kind === 'cast') return;
    const reach = f.id === 'enemy' ? T.enemy.contactDistance : T.player.contactDistance;
    const total = s.windup + s.contact;
    const now = f.state === 'windup' ? f.t : s.windup + f.t;
    const o = this.other(f);
    // Follow the target until the lock, so an early step is chased and a late one is not.
    if (now <= total - (f.id === 'enemy' ? T.enemy.trackLock : 0)) {
      const fw = this.forward(f);
      const gap = dist(f.pos, o.pos);
      const go = Math.max(0, dist(f.from, o.pos) - reach);
      f.to = gap > reach || go > 0 ? { x: o.pos.x - fw.x * reach, z: o.pos.z - fw.z * reach } : { ...f.from };
    }
    const start = f.id === 'enemy' ? total * 0.45 : 0;
    const k = clamp((now - start) / (total - start), 0, 1);
    const e = f.id === 'enemy' ? k * k * (3 - 2 * k) : easeOut(k);
    f.pos.x = lerp(f.from.x, f.to.x, e);
    f.pos.z = lerp(f.from.z, f.to.z, e);
  }

  private move(f: Fighter, dt: number): void {
    const T = this.tune;
    switch (f.state) {
      case 'windup':
      case 'strike':
        if (!f.swing!.resolved) this.lunge(f);
        return;
      case 'dodge': {
        const k = easeOut(clamp(f.t / f.dur, 0, 1));
        f.pos.x = lerp(f.from.x, f.to.x, k);
        f.pos.z = lerp(f.from.z, f.to.z, k);
        return;
      }
      case 'idle':
      case 'brace': {
        // Settle back to the duel line at fighting distance.
        const side = f.id === 'player' ? 1 : -1;
        const speed = (f.id === 'player' ? T.move.playerWalk : T.move.enemyWalk) * (f.state === 'brace' ? 0.4 : 1);
        const place = f.id === 'enemy' && this.phase === 'fight' ? this.brain.place(this, dt) : null;
        const tz = place ? Math.max(this.player.pos.z - place.gap, -2.6) : (side * T.move.distance) / 2;
        const dx = (place?.x ?? 0) - f.pos.x, dz = tz - f.pos.z;
        const l = Math.hypot(dx, dz);
        if (l < 0.02) return;
        const m = Math.min(l, (speed * clamp(l / 0.35, 0.25, 1) * dt) / 1000);
        f.pos.x += (dx / l) * m;
        f.pos.z += (dz / l) * m;
        return;
      }
      default: {
        // Knock-back slides and settles.
        const k = 1 - Math.exp(-dt / 70);
        f.pos.x += (f.to.x - f.pos.x) * k;
        f.pos.z += (f.to.z - f.pos.z) * k;
      }
    }
  }

  private separate(): void {
    const gap = dist(this.player.pos, this.enemy.pos);
    const min = this.tune.move.minGap;
    if (gap >= min) return;
    const fw = this.forward(this.player);
    const m = (min - gap) / 2;
    this.player.pos.x -= fw.x * m;
    this.player.pos.z -= fw.z * m;
    this.enemy.pos.x += fw.x * m;
    this.enemy.pos.z += fw.z * m;
  }
}
