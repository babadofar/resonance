import { describe, expect, it } from 'vitest';
import { CorpusError, eligibleRecords, validateCorpus, verificationProblems } from './validate';
import { corpusFiles } from '#lib/server/corpus.ts';
import type { FragmentRecord } from './types';

function record(overrides: Partial<FragmentRecord> = {}): FragmentRecord {
	const rights = { status: 'public_domain' as const, statement: 'Published 1898.', licence: null };
	return {
		schema_version: 1,
		id: 'her-0001',
		author: 'Heraclitus',
		references: { dk: '22 B 50', kahn: null, other: [] },
		greek: {
			text: 'φύσις κρύπτεσθαι φιλεῖ.',
			source: { edition: 'Fairbanks 1898', page_or_section: 'p. 24', url: null },
			rights
		},
		translations: [
			{
				lang: 'en',
				text: 'Nature loves to hide.',
				translator: 'T',
				publication: 'P',
				year: 1898,
				source_url: null,
				rights,
				is_paraphrase: false
			}
		],
		textual_notes: [],
		review: { status: 'draft', reviewed_by: null, reviewed_on: null, notes: '' },
		history: [{ date: '2026-12-01', change: 'Created.' }],
		...overrides
	};
}

const file = (r: unknown, filename = 'her-0001.json') => ({ filename, data: r });
const verified = { status: 'verified' as const, reviewed_by: 'A Reviewer', reviewed_on: '2026-12-01', notes: '' };

function problemsOf(fn: () => unknown): string[] {
	try {
		fn();
	} catch (e) {
		if (e instanceof CorpusError) return e.problems;
		throw e;
	}
	return [];
}

describe('validateCorpus', () => {
	it('accepts a well-formed draft and a complete verified record', () => {
		expect(validateCorpus([file(record())])).toHaveLength(1);
		expect(validateCorpus([file(record({ review: verified }))])).toHaveLength(1);
	});

	it('rejects records that do not match the schema', () => {
		const bad = { ...record(), greek: { text: 'x' } };
		expect(problemsOf(() => validateCorpus([file(bad)])).join()).toMatch(/greek/);
		expect(problemsOf(() => validateCorpus([file({ ...record(), extra: 1 })])).join()).toMatch(/additional/);
	});

	it('requires the id to match the file name and be unique', () => {
		expect(problemsOf(() => validateCorpus([file(record(), 'her-0002.json')])).join()).toMatch(/does not match/);
		expect(problemsOf(() => validateCorpus([file(record()), file(record())])).join()).toMatch(/already used/);
	});

	it('rejects a verified record with placeholder Greek, unknown rights or no reviewer', () => {
		const r = record({ review: { ...verified, reviewed_by: null } });
		r.greek = { ...r.greek, text: '[PLACEHOLDER] to do', rights: { ...r.greek.rights, status: 'unknown' } };
		const problems = problemsOf(() => validateCorpus([file(r)])).join('\n');
		expect(problems).toMatch(/placeholder/);
		expect(problems).toMatch(/rights status is unknown/);
		expect(problems).toMatch(/reviewed_by/);
	});

	it('allows placeholders in drafts', () => {
		const r = record();
		r.greek = { ...r.greek, text: '[PLACEHOLDER] to do' };
		expect(validateCorpus([file(r)])).toHaveLength(1);
		expect(verificationProblems(r)).toContain('Greek text is a placeholder');
	});
});

describe('eligibleRecords', () => {
	const draft = record({ id: 'her-0001' });
	const ver = record({ id: 'her-0002', review: verified });
	const withdrawn = record({ id: 'her-0003', review: { ...verified, status: 'withdrawn' } });

	it('includes only verified records in public builds', () => {
		expect(eligibleRecords([draft, ver, withdrawn], { includeDrafts: false }).map((r) => r.id)).toEqual(['her-0002']);
	});

	it('includes drafts but never withdrawn records in development builds', () => {
		expect(eligibleRecords([draft, ver, withdrawn], { includeDrafts: true }).map((r) => r.id)).toEqual([
			'her-0001',
			'her-0002'
		]);
	});
});

describe('the real corpus', () => {
	it('is valid', () => {
		const records = validateCorpus(corpusFiles());
		expect(records.length).toBeGreaterThan(0);
	});
});
