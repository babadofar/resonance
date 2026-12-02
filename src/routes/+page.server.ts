import { dev } from '$app/env';
import { eligibleRecords } from '#lib/corpus/validate.ts';
import { loadCorpus } from '#lib/server/corpus.ts';
import type { PageServerLoad } from './$types';

// The page is built once, at build time, into static HTML + JSON.
export const prerender = true;

export const load: PageServerLoad = () => {
	// Drafts appear only in the dev server, or in a build made with
	// RESONANCE_INCLUDE_DRAFTS=1 (for checking on a phone). Public builds
	// contain verified records only (ADR-0003, rule 3).
	const includeDrafts = dev || process.env.RESONANCE_INCLUDE_DRAFTS === '1';
	const records = loadCorpus(); // throws, failing the build, if any record is invalid
	return {
		fragments: eligibleRecords(records, { includeDrafts }),
		includeDrafts
	};
};
