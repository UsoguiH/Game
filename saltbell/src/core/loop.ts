/** Fixed 60 Hz logic with free-running rendering. */
export const STEP = 1000 / 60;

export class Loop {
  private last = 0;
  private acc = 0;
  private id = 0;

  constructor(
    private readonly tick: (dt: number) => void,
    /** `alpha` is how far we are into the next logic step; `dt` is real milliseconds. */
    private readonly frame: (alpha: number, dt: number, now: number) => void,
  ) {}

  start(): void {
    cancelAnimationFrame(this.id);
    this.last = performance.now();
    this.acc = 0;
    this.id = requestAnimationFrame(this.run);
  }

  stop(): void {
    cancelAnimationFrame(this.id);
  }

  private readonly run = (now: number) => {
    this.id = requestAnimationFrame(this.run);
    // A long stall slows the game down rather than skipping the player past a blow.
    const dt = Math.min(100, Math.max(0, now - this.last));
    this.last = now;
    this.acc += dt;
    while (this.acc >= STEP) {
      this.tick(STEP);
      this.acc -= STEP;
    }
    this.frame(this.acc / STEP, dt, now);
  };
}
