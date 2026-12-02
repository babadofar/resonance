// Corpus validation (docs/adr/0003-corpus-record-format.md). Build-time only:
// imported from server code and tests, never shipped to the browser.

import Ajv2020 from 'ajv/dist/2020.js';
import schema from '../../../corpus/schema/fragment.schema.json';
import { PLACEHOLDER_PREFIX, type FragmentRecord } from './types';

export interface SourceFile {
	/** File name without directory, e.g. "her-0001.json". */
	filename: string;
	data: unknown;
}

export class CorpusError extends Error {
	constructor(readonly problems: string[]) {
		super(`Invalid corpus:\n  - ${problems.join('\n  - ')}`);
		this.name = 'CorpusError';
	}
}

const ajv = new Ajv2020({ allErrors: true, strict: true });
const checkShape = ajv.compile<FragmentRecord>(schema);

/** Rule 2 and 5 of ADR-0003: what a record needs before it may be `verified`. */
export function verificationProblems(r: FragmentRecord): string[] {
	const p: string[] = [];
	const isPlaceholder = (s: string) => s.trimStart().startsWith(PLACEHOLDER_PREFIX);
	if (isPlaceholder(r.greek.text)) p.push('Greek text is a placeholder');
	if (!r.greek.source.edition || !r.greek.source.page_or_section) p.push('Greek source is incomplete');
	if (r.greek.rights.status === 'unknown') p.push('Greek rights status is unknown');
	if (r.translations.length === 0) p.push('no translation');
	r.translations.forEach((t, i) => {
		if (isPlaceholder(t.text)) p.push(`translation ${i} is a placeholder`);
		if (t.rights.status === 'unknown') p.push(`translation ${i} rights status is unknown`);
	});
	if (!r.review.reviewed_by) p.push('reviewed_by is not set');
	if (!r.review.reviewed_on) p.push('reviewed_on is not set');
	return p;
}

/** Validate every file; throw a CorpusError listing all problems, or return the records. */
export function validateCorpus(files: SourceFile[]): FragmentRecord[] {
	const problems: string[] = [];
	const records: FragmentRecord[] = [];
	const seen = new Map<string, string>();

	for (const { filename, data } of files) {
		if (!checkShape(data)) {
			for (const e of checkShape.errors ?? []) problems.push(`${filename}: ${e.instancePath || '/'} ${e.message}`);
			continue;
		}
		const r = data;
		if (`${r.id}.json` !== filename) problems.push(`${filename}: id "${r.id}" does not match the file name`);
		const other = seen.get(r.id);
		if (other) problems.push(`${filename}: id "${r.id}" is already used by ${other}`);
		seen.set(r.id, filename);
		if (r.review.status === 'verified') {
			for (const v of verificationProblems(r)) problems.push(`${filename}: marked verified but ${v}`);
		}
		records.push(r);
	}

	if (problems.length) throw new CorpusError(problems);
	return records.sort((a, b) => a.id.localeCompare(b.id));
}

/**
 * Rule 3: only verified records are eligible for public builds and random selection.
 * Drafts may be included in development builds, where the UI marks them as drafts.
 * Withdrawn records are never eligible.
 */
export function eligibleRecords(records: FragmentRecord[], opts: { includeDrafts: boolean }): FragmentRecord[] {
	return records.filter(
		(r) => r.review.status === 'verified' || (opts.includeDrafts && r.review.status === 'draft')
	);
}
