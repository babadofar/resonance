// Random selection and locking for an encounter. Pure functions, no framework.
//
// Invariants (docs/DOMAIN_MODEL.md):
//  - no fragment id appears twice in an encounter;
//  - locked fragments survive shuffling unchanged and in place;
//  - selection is uniform random over the eligible pool, never ranked by relevance.
//
// The one deliberate departure from a plain uniform draw: when the pool is large
// enough, a reshuffle does not redraw a fragment that was just on screen, so that
// "New encounter" always shows something new. The draw is still uniform over the
// remaining fragments.

/** Returns a number in [0, 1). */
export type Rng = () => number;

export interface Slot {
	readonly id: string;
	readonly locked: boolean;
}

export type Encounter = readonly Slot[];

export const MIN_SIZE = 2;
export const MAX_SIZE = 3;

/** Uniform random number generator backed by the Web Crypto API. */
export const cryptoRng: Rng = () => {
	const buf = new Uint32Array(1);
	crypto.getRandomValues(buf);
	return buf[0] / 2 ** 32;
};

/** k distinct items drawn uniformly from `items` (partial Fisher–Yates). */
export function sample<T>(items: readonly T[], k: number, rng: Rng): T[] {
	const a = [...items];
	const n = Math.min(k, a.length);
	for (let i = 0; i < n; i++) {
		const j = i + Math.floor(rng() * (a.length - i));
		[a[i], a[j]] = [a[j], a[i]];
	}
	return a.slice(0, n);
}

export function clampSize(size: number, poolSize: number): number {
	return Math.max(0, Math.min(Math.max(MIN_SIZE, Math.min(MAX_SIZE, size)), poolSize));
}

/** A fresh encounter of `size` distinct, unlocked fragments. */
export function drawEncounter(pool: readonly string[], size: number, rng: Rng): Encounter {
	return sample(unique(pool), clampSize(size, unique(pool).length), rng).map((id) => ({ id, locked: false }));
}

/**
 * Replace every unlocked slot with a newly drawn fragment; locked slots stay in place.
 * New fragments are drawn from those not currently shown, if there are enough of them;
 * otherwise from everything that is not locked.
 */
export function reshuffle(encounter: Encounter, pool: readonly string[], rng: Rng): Encounter {
	const ids = unique(pool);
	const lockedIds = new Set(encounter.filter((s) => s.locked).map((s) => s.id));
	const shownIds = new Set(encounter.map((s) => s.id));
	const needed = encounter.length - lockedIds.size;
	if (needed === 0) return encounter;

	const fresh = ids.filter((id) => !shownIds.has(id));
	const candidates = fresh.length >= needed ? fresh : ids.filter((id) => !lockedIds.has(id));
	const drawn = sample(candidates, needed, rng);

	let next = 0;
	return encounter.map((s) => (s.locked ? s : { id: drawn[next++], locked: false }));
}

export function toggleLock(encounter: Encounter, index: number): Encounter {
	return encounter.map((s, i) => (i === index ? { ...s, locked: !s.locked } : s));
}

/**
 * Change the number of fragments. Growing adds fragments not already shown.
 * Shrinking removes unlocked fragments from the end; if there are not enough
 * unlocked fragments, the encounter is returned unchanged with `ok: false`.
 */
export function resize(
	encounter: Encounter,
	size: number,
	pool: readonly string[],
	rng: Rng
): { encounter: Encounter; ok: boolean } {
	const ids = unique(pool);
	const target = clampSize(size, ids.length);
	if (target === encounter.length) return { encounter, ok: true };

	if (target > encounter.length) {
		const shown = new Set(encounter.map((s) => s.id));
		const added = sample(
			ids.filter((id) => !shown.has(id)),
			target - encounter.length,
			rng
		).map((id) => ({ id, locked: false }));
		return { encounter: [...encounter, ...added], ok: true };
	}

	let toRemove = encounter.length - target;
	const kept: Slot[] = [];
	for (let i = encounter.length - 1; i >= 0; i--) {
		if (toRemove > 0 && !encounter[i].locked) toRemove--;
		else kept.unshift(encounter[i]);
	}
	return toRemove > 0 ? { encounter, ok: false } : { encounter: kept, ok: true };
}

function unique(ids: readonly string[]): string[] {
	return [...new Set(ids)];
}
