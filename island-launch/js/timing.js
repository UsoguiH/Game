// One film frame is one frame of the reference recording. Its first second is a paused player, so the film starts later in it.
export const START = 60, LAST = 3095, FRAMES = LAST - START;
export const warp = n => n + START;
