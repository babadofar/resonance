// Loads and validates the corpus at build time. Server-only (#lib/server).

import { validateCorpus, type SourceFile } from '#lib/corpus/validate.ts';
import type { FragmentRecord } from '#lib/corpus/types.ts';

const modules = import.meta.glob('../../../corpus/heraclitus/*.json', { eager: true, import: 'default' });

export function corpusFiles(): SourceFile[] {
	return Object.entries(modules).map(([path, data]) => ({
		filename: path.slice(path.lastIndexOf('/') + 1),
		data
	}));
}

/** All records, validated. Throws (and so fails the build) on any invalid record. */
export function loadCorpus(): FragmentRecord[] {
	return validateCorpus(corpusFiles());
}
