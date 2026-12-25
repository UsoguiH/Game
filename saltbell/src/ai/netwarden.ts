import { DOWN, LEFT, RIGHT, UP } from '../combat/types';
import type { Blow, Dir } from '../combat/types';
import type { Profile } from './warden';

const light = (path: Dir, late = 0): Blow => ({ kind: 'light', path, late });
const heavy = (path: Dir): Blow => ({ kind: 'heavy', path });
const feint = (path: Dir): Blow => ({ kind: 'feint', path });
/** Comes down on your blade and stays there. */
const lock: Blow = { kind: 'lock', path: DOWN };

/**
 * The Netwarden. Thin, very tall, a long gaff pole. He fights in strings of two to four wide blows,
 * and every blow you answer costs him his footing.
 */
export const netwarden: Profile = {
  name: 'The Netwarden',
  line: 'Give the bell back to the water.',
  /** The first strings of every duel: the lesson before the test. */
  opening: ['short haul', 'out and in', 'wide haul'],
  attacks: [
    { id: 'short haul', weight: 0.8, only: 1, blows: [light(LEFT)] },
    { id: 'wide haul', weight: 1.2, range: 'far', blows: [light(RIGHT), heavy(LEFT)] },
    { id: 'back haul', weight: 1.2, range: 'far', blows: [light(LEFT), heavy(RIGHT)] },
    { id: 'gaff drop', weight: 1.2, blows: [light(LEFT), light(RIGHT), heavy(DOWN)] },
    { id: 'out and in', weight: 1.7, blows: [light(RIGHT), light(LEFT)] },
    { id: 'drag and lift', weight: 1.5, blows: [light(LEFT), light(UP), light(DOWN)] },
    { id: 'three hauls', weight: 1.7, blows: [light(LEFT), light(RIGHT), light(LEFT)] },
    { id: 'lean in', weight: 1.1, blows: [lock] },
    { id: 'slack line', weight: 1.7, phase: 2, blows: [light(LEFT), light(RIGHT, 210), light(UP)] },
    { id: 'haul and lean', weight: 1.1, phase: 2, blows: [light(RIGHT), light(LEFT), lock] },
    { id: 'haul and drop', weight: 1.7, phase: 2, range: 'far', blows: [light(RIGHT), light(UP), heavy(DOWN)] },
    { id: 'four hauls', weight: 1.9, phase: 2, blows: [light(LEFT), light(RIGHT), light(DOWN), light(UP)] },
    { id: 'false cast', weight: 1.0, phase: 3, blows: [feint(RIGHT), light(DOWN), light(LEFT)] },
    { id: 'long line', weight: 1.8, phase: 3, range: 'far', blows: [heavy(LEFT), light(RIGHT), heavy(DOWN)] },
    { id: 'last tide', weight: 1.8, phase: 3, blows: [light(RIGHT), light(LEFT, 160), light(RIGHT), light(DOWN, 180)] },
  ],
};
