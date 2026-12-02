// TypeScript shape of a corpus record. Must match corpus/schema/fragment.schema.json
// (schema_version 1); see docs/adr/0003-corpus-record-format.md.

export type RightsStatus = 'public_domain' | 'licensed' | 'permission_granted' | 'project_original' | 'unknown';

export interface Rights {
	status: RightsStatus;
	statement: string;
	licence: string | null;
}

export interface Translation {
	lang: string;
	text: string;
	translator: string;
	publication: string;
	year: number | null;
	source_url: string | null;
	rights: Rights;
	is_paraphrase: boolean;
}

export interface TextualNote {
	kind: 'variant' | 'attribution' | 'uncertainty';
	text: string;
	source: string;
}

export type ReviewStatus = 'draft' | 'verified' | 'withdrawn';

export interface FragmentRecord {
	schema_version: 1;
	id: string;
	author: string;
	references: {
		dk: string | null;
		kahn: string | null;
		other: { system: string; ref: string }[];
	};
	greek: {
		text: string;
		source: { edition: string; page_or_section: string; url: string | null };
		rights: Rights;
	};
	translations: Translation[];
	textual_notes: TextualNote[];
	review: {
		status: ReviewStatus;
		reviewed_by: string | null;
		reviewed_on: string | null;
		notes: string;
	};
	history: { date: string; change: string }[];
}

export const PLACEHOLDER_PREFIX = '[PLACEHOLDER]';
