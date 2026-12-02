// Short human-readable labels for fragments and their sources.

import type { FragmentRecord, Translation } from '#lib/corpus/types.ts';

/** e.g. "DK 22 B 50 · Bywater 1". DK first when known; never inferred. */
export function referenceLabel(r: FragmentRecord): string {
	const parts: string[] = [];
	if (r.references.dk) parts.push(`DK ${r.references.dk}`);
	const bywater = r.references.other.find((o) => o.system.startsWith('Bywater'));
	const fairbanks = r.references.other.find((o) => o.system.startsWith('Fairbanks'));
	if (bywater) parts.push(`Bywater ${bywater.ref}`);
	else if (fairbanks) parts.push(`Fairbanks ${fairbanks.ref}`);
	if (r.references.kahn) parts.push(`Kahn ${r.references.kahn}`);
	return parts.length ? parts.join(' · ') : r.id;
}

/** e.g. "Tr. John Burnet, 1920". */
export function translationCredit(t: Translation): string {
	return `Tr. ${t.translator}${t.year ? `, ${t.year}` : ''}${t.is_paraphrase ? ' (paraphrase)' : ''}`;
}

/** e.g. "Greek: Arthur Fairbanks, 1898, p. 24, fr. 1". */
export function greekCredit(r: FragmentRecord): string {
	const editor = r.greek.source.edition.split(',')[0];
	const year = r.greek.source.edition.match(/\b(1[5-9]\d\d|20\d\d)\b/)?.[0];
	return `Greek: ${editor}${year ? `, ${year}` : ''}, ${r.greek.source.page_or_section}`;
}

export const NOTE_KIND_LABEL: Record<FragmentRecord['textual_notes'][number]['kind'], string> = {
	attribution: 'Source',
	variant: 'Textual variant',
	uncertainty: 'Uncertainty'
};
