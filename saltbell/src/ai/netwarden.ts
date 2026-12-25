import { DOWN, LEFT, RIGHT, UP } from '../combat/types';
import type { Blow, Dir } from '../combat/types';
import type { Profile } from './warden';

const light = (path: Dir, late = 0): Blow => ({ kind: 'light', path, late });
const heavy = (path: Dir): Blow => ({ kind: 'heavy', path });
const feint = (path: Dir): Blow => ({ kind: 'feint', path });

/**
 * The Netwarden. Thin, very tall, a long gaff pole. Slow, wide sweeps from further out than you can answer,
 * so the lesson is to step: a sweep that finds nobody drags him round with it.
 */
export const netwarden: Profile = {
  name: 'The Netwarden',
  /** The first strings of every duel: the lesson before the test. */
  opening: ['wide haul', 'short back haul', 'short haul'],
  attacks: [
    { id: 'wide haul', weight: 2.4, range: 'far', blows: [heavy(LEFT)] },
    { id: 'back haul', weight: 2.0, range: 'far', blows: [heavy(RIGHT)] },
    { id: 'gaff drop', weight: 1.1, blows: [heavy(DOWN)] },
    { id: 'short haul', weight: 1.8, range: 'near', blows: [light(LEFT)] },
    { id: 'short back haul', weight: 1.8, range: 'near', blows: [light(RIGHT)] },
    { id: 'draw up', weight: 1.4, range: 'near', blows: [light(UP)] },
    { id: 'out and in', weight: 1.6, blows: [light(RIGHT), light(LEFT)] },
    { id: 'drag and lift', weight: 1.3, blows: [light(LEFT), light(UP)] },
    { id: 'slack line', weight: 2, phase: 2, blows: [light(LEFT), light(RIGHT, 190)] },
    { id: 'false cast', weight: 1.5, phase: 2, blows: [feint(RIGHT), light(DOWN)] },
    { id: 'false drop', weight: 1.5, phase: 2, blows: [feint(DOWN), light(LEFT)] },
    { id: 'haul and drop', weight: 1.8, phase: 2, range: 'far', blows: [light(RIGHT), heavy(DOWN)] },
    { id: 'three hauls', weight: 2.2, phase: 3, blows: [light(LEFT), light(RIGHT), light(LEFT, 150)] },
    { id: 'long line', weight: 1.8, phase: 3, range: 'far', blows: [heavy(LEFT), heavy(RIGHT)] },
    { id: 'false haul, lift', weight: 1.4, phase: 3, blows: [feint(LEFT), light(UP), light(DOWN, 120)] },
  ],
};
