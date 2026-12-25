import type { Tuning } from '../tuning';
import { angleBetween, cardinal, clamp, dist, easeOut, lerp, opposite } from './math';
import { DOWN, LEFT, RIGHT, UP } from './types';
import type {
  Blow, Dir, DuelEvent, Fighter, FinisherKind, Intent, Judgement, Plate, PlateSlot, Pos, RecoverWhy, State, Swing,
} from './types';

export type Answer = 'parry' | 'brace' | 'step' | 'none';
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
  /** The enemy has turned the player's cut aside and may answer at once. */
  parriedCut(): void;
  /** The enemy is back on his feet after a stagger. */
  recovered(): void;
}

export type Phase = 'fight' | 'finisher' | 'over';

const NO_DIR: Dir = { x: 0, y: 0 };

function makeFighter(id: Fighter['id'], health: number, footing: number, z: number): Fighter {
  return {
    id, pos: { x: 0, z }, state: 'idle', t: 0, dur: Infinity, why: 'swing',
    health, maxHealth: health, footing, sinceFootingLoss: Infinity,
    swing: null, dir: NO_DIR, from: { x: 0, z }, to: { x: 0, z },
  };
}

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
  notes = 0;
  /** Cuts landed in the current stagger, and the running bonus from alternating. */
  combo = 0;
  comboBonus = 0;
  plates: Plate[];
  clash = { push: LEFT, value: 0, turned: false };
  /** Remaining blows of the enemy's current string. */
  string: Blow[] = [];
  braceHeld = false;
  /** Direction the player is holding, for the clash. */
  hold: Dir = NO_DIR;
  easy = false;
  /** Debug: the player takes no damage. */
  unhurt = false;
  judgement: Judgement = { text: '', offset: null };

  private events: DuelEvent[] = [];
  private spare: DuelEvent[] = [];
  private buffered: Intent | null = null;
  private bufferedAge = 0;
  private lastCut: Dir | null = null;
  private enemyHits = 0;
  private phaseTime = 0;

  constructor(readonly tune: Tuning, readonly brain: Brain, readonly random: () => number = Math.random) {
    const half = tune.move.distance / 2;
    this.player = makeFighter('player', tune.player.health, tune.footing.max, half);
    this.enemy = makeFighter('enemy', tune.enemy.health, tune.footing.max, -half);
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
    if (this.phase !== 'fight') return;
    this.buffered = intent;
    this.bufferedAge = 0;
    if (this.freeze <= 0) this.useBuffer();
  }

  /** Milliseconds until this fighter's blade lands, or Infinity. A feint reports the time it pretends to have. */
  timeToContact(f: Fighter): number {
    const s = f.swing;
    if (!s || s.resolved || s.kind === 'hook' || s.kind === 'ring') return Infinity;
    if (f.state === 'windup') {
      const windup = s.kind === 'feint' ? this.tune.enemy.lightWindup : s.windup;
      return windup - f.t + s.contact;
    }
    return f.state === 'strike' ? s.contact - f.t : Infinity;
  }

  /** Advance by dt milliseconds of real time. */
  tick(dt: number): void {
    dt *= this.tune.game.speed;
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

    if (this.phase === 'fight') {
      if (this.player.state === 'clash') this.tickClash(dt);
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
      this.regen(this.player, dt);
      this.regen(this.enemy, dt);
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

  private canAct(intent: Intent): boolean {
    const p = this.player;
    switch (p.state) {
      case 'idle':
      case 'brace':
        return true;
      case 'windup':
      case 'strike':
        // Drawing the circle starts as a swipe, so Ring may replace a cut that has not landed.
        return intent.type === 'ring' && this.notes >= 4 && p.swing?.kind === 'cut' && !p.swing.resolved;
      case 'recover':
        return p.why === 'swing' && p.t >= this.tune.player.cutChain;
      default:
        return false;
    }
  }

  private tryIntent(intent: Intent): boolean {
    if (!this.canAct(intent)) return false;
    const T = this.tune;
    const p = this.player;
    if (intent.type === 'swipe') {
      const e = this.enemy;
      const threat = this.timeToContact(e);
      if (threat <= T.parry.intent && angleBetween(intent.dir, opposite(e.swing!.path)) <= T.parry.angle) {
        this.set(p, 'parry', this.parryWindow);
        p.dir = intent.dir;
        this.brain.observe('parry', intent.dir);
        this.judge(`parry ${Math.round(threat)} ms before contact`, threat);
        return true;
      }
      const path = cardinal(intent.dir);
      this.startSwing(p, {
        kind: 'cut', path, windup: T.player.cutWindup, contact: T.player.cutContact,
        recover: T.player.cutRecover, resolved: false,
      });
      if (threat <= T.parry.intent) this.judge('cut into the blow (wrong way to parry)', null);
      if (e.state === 'idle' || e.state === 'brace' || (e.state === 'recover' && e.why === 'held')) {
        const answer = this.brain.answerCut(this, path);
        if (answer === 'step') {
          // Straight back from a flat cut, sideways from a vertical one: the way that really clears it.
          // Always to the player's right, the open side of the picture. To the left he would be hidden behind them.
          const W = T.warden;
          this.startStep(e, 1, path.x ? 0.2 : W.slipSide, path.x ? W.slipBack : 0.2);
        }
        else if (answer !== 'none') {
          this.set(e, answer, answer === 'parry' ? T.player.cutWindup + T.player.cutContact + 60 : 420);
          e.dir = opposite(path);
        }
      }
      this.brain.observe('cut', path);
      return true;
    }
    if (intent.type === 'step') {
      const e = this.enemy;
      this.startStep(p, intent.side);
      const threat = this.timeToContact(e);
      if (threat < 1000) this.judge(`step ${Math.round(threat)} ms before contact`, threat);
      this.brain.observe('step', p.dir);
      return true;
    }
    if (intent.type === 'hook') {
      this.startSwing(p, {
        kind: 'hook', path: DOWN, windup: T.player.hookWindup, contact: T.player.hookContact,
        recover: T.player.hookRecover, resolved: false,
      });
      this.brain.observe('hook');
      return true;
    }
    if (this.notes < 4) return true; // Nothing to ring. Use up the input quietly.
    this.startSwing(p, {
      kind: 'ring', path: UP, windup: T.player.ringWindup, contact: T.player.ringContact,
      recover: T.player.ringRecover, resolved: false,
    });
    this.brain.observe('ring');
    return true;
  }

  /** A diagonal step back. `side` is from the player's point of view, like every direction. */
  private startStep(f: Fighter, side: -1 | 1, across = this.tune.step.side, back = this.tune.step.back): void {
    const fw = this.forward(f), own = f.id === 'player' ? side : -side;
    const right = { x: -fw.z, z: fw.x };
    this.set(f, 'step', this.tune.step.duration);
    f.dir = side < 0 ? LEFT : RIGHT;
    f.to = this.inside({
      x: f.pos.x + right.x * across * own - fw.x * back,
      z: f.pos.z + right.z * across * own - fw.z * back,
    });
    this.emit({ type: 'step', who: f.id });
  }

  private tickBrace(): void {
    const p = this.player;
    if (p.state === 'idle' && this.braceHeld) {
      this.set(p, 'brace', Infinity);
    } else if (p.state === 'brace' && !this.braceHeld) this.set(p, 'idle');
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

  private nextBlow(first: boolean): void {
    const blow = this.string.shift();
    if (!blow) return;
    const E = this.tune.enemy;
    const after = this.enemy.swing?.kind;
    const heavy = blow.kind === 'heavy';
    const windup = heavy ? E.heavyWindup
      : blow.kind === 'feint' ? E.feintWindup
      : after === 'feint' ? E.afterFeintWindup
      : first ? E.lightWindup : E.followWindup;
    const late = first ? 0 : blow.late ?? 0;
    this.startSwing(this.enemy, {
      kind: blow.kind, path: blow.path, windup: windup + late,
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
          if (s!.kind === 'feint') {
            this.nextBlow(false);
          } else {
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
          this.emit({ type: 'parryMiss', who: f.id });
          if (f.id === 'player') this.brain.observe('early');
          break;
        case 'step':
          this.set(f, 'recover', this.tune.step.recover, 'step');
          break;
        case 'stagger':
          this.endStagger(f);
          break;
        case 'brace':
        case 'recover':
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
    const T = this.tune;
    const d = this.other(a);
    if (s.kind === 'ring') return this.ring();
    if (s.kind === 'hook') return this.hook();

    if (this.timeToContact(d) <= T.clash.sync && d.swing!.kind !== 'feint') return this.startClash();

    const heavy = s.kind === 'heavy';
    if (d.state === 'parry' && angleBetween(d.dir, opposite(s.path)) <= T.parry.angle) return this.parried(a, d, s);
    if (d.state === 'step' && d.t <= T.step.window && this.clears(a, d, s)) return this.whiff(a, s, true);
    if (dist(a.pos, d.pos) > T.player.reach && a.id === 'player') return this.whiff(a, s, false);

    if (d.state === 'brace' && (d.id === 'enemy' || d.t >= T.brace.raise)) {
      this.freeze = heavy ? T.freeze.heavy : T.freeze.light;
      this.emit({ type: 'blocked', who: d.id, swing: s });
      if (d.id === 'player') {
        this.judge('braced', null);
        this.brain.observe('brace');
        s.held = true;
      }
      this.push(d, 0.18);
      this.loseFooting(d, T.footing.brace);
      if (a.id === 'player') this.set(a, 'recover', T.player.blockedRecover, 'blocked');
      return;
    }
    this.hit(a, d, s, heavy);
  }

  /** The step only counts if the body has really left the blade's path. */
  private clears(a: Fighter, d: Fighter, s: Swing): boolean {
    const S = this.tune.step;
    const f = { x: d.from.x - a.pos.x, z: d.from.z - a.pos.z };
    const l = Math.hypot(f.x, f.z) || 1;
    const mx = d.pos.x - d.from.x, mz = d.pos.z - d.from.z;
    const back = (mx * f.x + mz * f.z) / l;
    const side = Math.abs(mx * f.z - mz * f.x) / l;
    // An overhead or rising blade is a narrow lane; a sweep has to be out-ranged.
    return Math.abs(s.path.y) > Math.abs(s.path.x) ? side >= S.clearSide : back >= S.clearBack;
  }

  private whiff(a: Fighter, s: Swing, stepped: boolean): void {
    this.emit({ type: 'whiff', who: a.id, swing: s, stepped });
    if (a.id === 'enemy') {
      this.judge('stepped clear', null);
      s.recover += this.tune.enemy.whiffExtra + (s.path.x ? this.tune.warden.overreach : 0);
    }
  }

  private parried(a: Fighter, d: Fighter, s: Swing): void {
    const T = this.tune;
    this.freeze = T.freeze.parry;
    if (d.id === 'player') this.notes = Math.min(4, this.notes + 1);
    this.emit({ type: 'parried', who: d.id, swing: s, notes: this.notes });
    this.set(d, 'recover', T.parry.successRecover, 'parry');
    if (a.id === 'player') {
      this.set(a, 'recover', T.player.parriedRecover, 'parried');
      this.brain.parriedCut();
    }
    else if (!this.string.length) this.set(a, 'recover', T.enemy.parriedRecover, 'parried');
    this.push(a, 0.22);
    this.loseFooting(a, T.footing.parry);
  }

  private hit(a: Fighter, d: Fighter, s: Swing, heavy: boolean): void {
    const T = this.tune;
    const wasStaggered = d.state === 'stagger';
    // Cutting into a wind-up is a glance: it marks the enemy but neither stops nor unbalances it.
    const glance = d.id === 'enemy' && (d.state === 'windup' || d.state === 'strike');
    let damage: number;
    if (a.id === 'player') {
      const slot = this.slotFor(s.path);
      const plate = this.plates.find((p) => p.slot === slot)!;
      damage = T.player.cutDamage * (plate.gone ? 1 + T.plates.exposed : 1) * (glance ? T.player.glance : 1);
      if (wasStaggered) {
        this.combo++;
        if (this.lastCut && angleBetween(this.lastCut, s.path) > 45) this.comboBonus += T.combo.alternate;
        damage *= 1 + this.comboBonus;
      }
      this.lastCut = s.path;
      if (!glance && !plate.gone && plate.integrity > 0 && --plate.integrity === 0) this.emit({ type: 'plateLoose', slot });
    } else {
      damage = heavy ? T.enemy.heavyDamage : T.enemy.lightDamage;
      if (wasStaggered) this.enemyHits++;
      this.judge(d.state === 'parry' ? 'hit: parried the wrong way'
        : d.why === 'whiff' && d.state === 'recover' ? 'hit: parried too early'
        : d.state === 'step' ? 'hit: the step did not clear the blade' : 'hit', this.judgement.offset);
      if (this.unhurt) damage = 0;
    }
    d.health = Math.max(0, d.health - damage);
    this.freeze = heavy ? T.freeze.heavy : T.freeze.light;
    this.emit({ type: 'hit', who: d.id, swing: s, damage, heavy, combo: this.combo });

    if (d.health <= 0) return this.finish(d);

    if (d.id === 'player') {
      if (!wasStaggered || this.enemyHits >= T.combo.enemyMaxHits) {
        if (wasStaggered) this.endStagger(d);
        this.set(d, 'recover', heavy ? T.player.heavyHitRecover : T.player.hitRecover, 'hit');
        d.dir = s.path;
      }
      this.push(d, heavy ? 0.5 : 0.25);
    } else if (wasStaggered && this.combo >= T.combo.maxCuts) {
      this.endStagger(d);
      this.set(d, 'recover', T.enemy.lightRecover, 'hit');
      this.push(d, 0.7);
      return;
    }
    if (!wasStaggered && !glance) this.loseFooting(d, T.footing.hit);
  }

  /** The side of the body a blade path arrives at. A cut to the right lands on the left. */
  slotFor(path: Dir): PlateSlot {
    if (Math.abs(path.y) > Math.abs(path.x)) return 'chest';
    return path.x > 0 ? 'left' : 'right';
  }

  private hook(): void {
    const e = this.enemy;
    const plate = this.plates.find((p) => !p.gone && p.integrity <= 0);
    const open = e.state === 'recover' || e.state === 'stagger';
    if (!plate || !open || dist(e.pos, this.player.pos) > this.tune.player.reach) {
      this.emit({ type: 'hookSlip' });
      return;
    }
    plate.gone = true;
    this.freeze = this.tune.freeze.heavy;
    this.emit({ type: 'plateOff', slot: plate.slot });
    this.push(e, -0.35);
    if (e.state !== 'stagger') this.loseFooting(e, this.tune.footing.hook);
  }

  private ring(): void {
    this.notes = 0;
    this.emit({ type: 'ring' });
    this.stagger(this.enemy);
    this.push(this.enemy, 0.4);
  }

  // ---------------------------------------------------------------- footing

  private loseFooting(f: Fighter, amount: number): void {
    f.footing = Math.max(0, f.footing - amount);
    f.sinceFootingLoss = 0;
    if (f.footing <= 0 && f.state !== 'stagger') this.stagger(f);
  }

  private stagger(f: Fighter): void {
    const { from, to } = f;
    this.set(f, 'stagger', this.tune.footing.stagger);
    f.from = from;
    f.to = to;
    f.footing = 0;
    if (f.id === 'enemy') {
      this.string.length = 0;
      this.combo = 0;
      this.comboBonus = 0;
      this.lastCut = null;
    } else this.enemyHits = 0;
    this.emit({ type: 'stagger', who: f.id });
  }

  private endStagger(f: Fighter): void {
    this.set(f, 'idle');
    f.footing = this.tune.footing.afterStagger;
    f.sinceFootingLoss = Infinity;
    if (f.id === 'enemy') {
      this.combo = 0;
      this.brain.recovered();
    }
  }

  private regen(f: Fighter, dt: number): void {
    f.sinceFootingLoss += dt;
    if (f.state === 'stagger' || f.state === 'clash' || f.state === 'brace') return;
    if (f.sinceFootingLoss < this.tune.footing.regenDelay) return;
    f.footing = Math.min(this.tune.footing.max, f.footing + (this.tune.footing.regen * dt) / 1000);
  }

  // ---------------------------------------------------------------- clash

  private startClash(): void {
    const push = [LEFT, RIGHT, UP, DOWN][Math.floor(this.random() * 4)];
    this.clash = { push, value: 0, turned: false };
    this.string.length = 0;
    this.buffered = null;
    this.set(this.player, 'clash');
    this.set(this.enemy, 'clash');
    const mid = { x: (this.player.pos.x + this.enemy.pos.x) / 2, z: (this.player.pos.z + this.enemy.pos.z) / 2 };
    for (const f of [this.player, this.enemy]) {
      const fw = this.forward(f);
      f.to = { x: mid.x - (fw.x * this.tune.clash.distance) / 2, z: mid.z - (fw.z * this.tune.clash.distance) / 2 };
    }
    this.freeze = this.tune.freeze.heavy;
    this.emit({ type: 'clash', push });
  }

  private tickClash(dt: number): void {
    const C = this.tune.clash;
    const c = this.clash;
    if (!c.turned && this.player.t >= C.turnAt) {
      c.turned = true;
      if (this.random() < C.turnChance) {
        c.push = opposite(c.push);
        this.emit({ type: 'clashTurn', push: c.push });
      }
    }
    const holding = Math.hypot(this.hold.x, this.hold.y) > 0.3 && angleBetween(this.hold, opposite(c.push)) <= 50;
    c.value += ((holding ? C.gain : -C.loss) * dt) / 1000;
    if (Math.abs(c.value) < 1 && this.player.t < C.duration) return;
    const won = c.value > 0;
    const loser = won ? this.enemy : this.player;
    this.set(won ? this.player : this.enemy, 'idle');
    this.set(loser, 'recover', won ? this.tune.enemy.parriedRecover : this.tune.player.heavyHitRecover, 'clash');
    loser.dir = won ? opposite(c.push) : c.push;
    this.push(loser, 0.8);
    this.emit({ type: 'clashEnd', won });
    this.loseFooting(loser, this.tune.footing.clash);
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
    if (s.kind === 'feint' || s.kind === 'ring') return;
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
      case 'step': {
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
