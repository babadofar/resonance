import { describe, expect, it } from 'vitest';
import { drawEncounter, reshuffle, resize, sample, toggleLock, type Encounter, type Rng } from './selection';

/** Deterministic generator (mulberry32) so failures are reproducible. */
function seeded(seed: number): Rng {
	return () => {
		seed |= 0;
		seed = (seed + 0x6d2b79f5) | 0;
		let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
		t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
		return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
	};
}

const pool = Array.from({ length: 10 }, (_, i) => `her-${String(i + 1).padStart(4, '0')}`);
const ids = (e: Encounter) => e.map((s) => s.id);
const hasNoDuplicates = (e: Encounter) => new Set(ids(e)).size === e.length;

describe('drawEncounter', () => {
	it('draws the requested number of distinct fragments from the pool', () => {
		for (let seed = 0; seed < 200; seed++) {
			const e = drawEncounter(pool, 3, seeded(seed));
			expect(e).toHaveLength(3);
			expect(hasNoDuplicates(e)).toBe(true);
			expect(e.every((s) => pool.includes(s.id) && !s.locked)).toBe(true);
		}
	});

	it('keeps the size between 2 and 3 and never exceeds the pool', () => {
		expect(drawEncounter(pool, 1, seeded(1))).toHaveLength(2);
		expect(drawEncounter(pool, 9, seeded(1))).toHaveLength(3);
		expect(drawEncounter(['a'], 3, seeded(1))).toHaveLength(1);
		expect(drawEncounter([], 3, seeded(1))).toHaveLength(0);
	});

	it('ignores duplicate ids in the pool', () => {
		const e = drawEncounter(['a', 'a', 'a', 'b'], 3, seeded(3));
		expect(ids(e).sort()).toEqual(['a', 'b']);
	});
});

describe('reshuffle', () => {
	it('keeps locked fragments unchanged and in place', () => {
		for (let seed = 0; seed < 200; seed++) {
			const rng = seeded(seed);
			const start = toggleLock(drawEncounter(pool, 3, rng), 1);
			const next = reshuffle(start, pool, rng);
			expect(next[1]).toEqual(start[1]);
			expect(next[1].locked).toBe(true);
			expect(hasNoDuplicates(next)).toBe(true);
		}
	});

	it('replaces unlocked fragments with ones not just shown, when the pool allows', () => {
		for (let seed = 0; seed < 200; seed++) {
			const rng = seeded(seed);
			const start = drawEncounter(pool, 3, rng);
			const next = reshuffle(start, pool, rng);
			expect(ids(next).some((id) => ids(start).includes(id))).toBe(false);
		}
	});

	it('falls back to redrawing shown fragments when the pool is small', () => {
		const small = ['a', 'b', 'c'];
		const start = toggleLock(drawEncounter(small, 2, seeded(5)), 0);
		const next = reshuffle(start, small, seeded(6));
		expect(next[0]).toEqual(start[0]);
		expect(hasNoDuplicates(next)).toBe(true);
		expect(next).toHaveLength(2);
	});

	it('changes nothing when everything is locked', () => {
		const start = toggleLock(toggleLock(drawEncounter(pool, 2, seeded(2)), 0), 1);
		expect(reshuffle(start, pool, seeded(3))).toBe(start);
	});

	it('draws every eligible fragment with roughly equal frequency', () => {
		const rng = seeded(42);
		const counts = new Map<string, number>();
		let e = drawEncounter(pool, 2, rng);
		const rounds = 20000;
		for (let i = 0; i < rounds; i++) {
			e = reshuffle(e, pool, rng);
			for (const id of ids(e)) counts.set(id, (counts.get(id) ?? 0) + 1);
		}
		const expected = (rounds * 2) / pool.length;
		for (const id of pool) expect(Math.abs((counts.get(id) ?? 0) - expected) / expected).toBeLessThan(0.05);
	});
});

describe('toggleLock', () => {
	it('toggles only the given slot and does not mutate the input', () => {
		const start = drawEncounter(pool, 3, seeded(9));
		const next = toggleLock(start, 2);
		expect(next.map((s) => s.locked)).toEqual([false, false, true]);
		expect(start.map((s) => s.locked)).toEqual([false, false, false]);
		expect(toggleLock(next, 2)).toEqual(start);
	});
});

describe('resize', () => {
	it('grows with fragments not already shown', () => {
		const start = drawEncounter(pool, 2, seeded(4));
		const { encounter, ok } = resize(start, 3, pool, seeded(5));
		expect(ok).toBe(true);
		expect(encounter.slice(0, 2)).toEqual(start);
		expect(encounter).toHaveLength(3);
		expect(hasNoDuplicates(encounter)).toBe(true);
	});

	it('shrinks by removing the last unlocked fragment', () => {
		const start = toggleLock(drawEncounter(pool, 3, seeded(4)), 2);
		const { encounter, ok } = resize(start, 2, pool, seeded(5));
		expect(ok).toBe(true);
		expect(encounter).toEqual([start[0], start[2]]);
	});

	it('refuses to drop a locked fragment', () => {
		let start = drawEncounter(pool, 3, seeded(4));
		start = toggleLock(toggleLock(toggleLock(start, 0), 1), 2);
		const result = resize(start, 2, pool, seeded(5));
		expect(result.ok).toBe(false);
		expect(result.encounter).toBe(start);
	});
});

describe('sample', () => {
	it('returns distinct items and does not mutate the input', () => {
		const items = ['a', 'b', 'c', 'd'];
		const s = sample(items, 3, seeded(11));
		expect(new Set(s).size).toBe(3);
		expect(items).toEqual(['a', 'b', 'c', 'd']);
	});
});
