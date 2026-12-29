// One film frame is one frame of the reference recording. Its first second is a paused player: the film opens on the video's true first frame (one letter, two dots) and joins the recording at 102.
export const START = 77, LAST = 3095, FRAMES = LAST - START;
export const warp = n => n + START;
