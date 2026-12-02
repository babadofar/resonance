<script lang="ts">
	import type { FragmentRecord } from '#lib/corpus/types.ts';
	import { greekCredit, NOTE_KIND_LABEL, referenceLabel, translationCredit } from '#lib/presentation/labels.ts';

	interface Props {
		record: FragmentRecord;
		locked: boolean;
		showGreek: boolean;
		/** Omitted when locking would have no effect (nothing else to draw). */
		onToggleLock?: () => void;
	}

	let { record, locked, showGreek, onToggleLock }: Props = $props();

	// Which of the record's translations is shown; the first is the default.
	let translationIndex = $state(0);
	const translation = $derived(record.translations[translationIndex] ?? record.translations[0]);
	const otherTranslation = $derived(
		record.translations.length > 1 ? record.translations[(translationIndex + 1) % record.translations.length] : null
	);
	const label = $derived(referenceLabel(record));
	const isDraft = $derived(record.review.status !== 'verified');
</script>

<article class:locked aria-labelledby="ref-{record.id}">
	<div class="top">
		<p class="ref" id="ref-{record.id}">
			{label}
			{#if isDraft}<span class="draft">Draft · unverified</span>{/if}
		</p>
		{#if onToggleLock}
			<button type="button" class="lock" aria-pressed={locked} onclick={onToggleLock}>
				<span aria-hidden="true">{locked ? '●' : '○'}</span>
				{locked ? 'Locked' : 'Lock'}<span class="visually-hidden">: {label}</span>
			</button>
		{/if}
	</div>

	{#if translation}
		<p class="translation" lang={translation.lang}>{translation.text}</p>
	{/if}
	{#if showGreek}
		<p class="greek" lang="grc">{record.greek.text}</p>
	{/if}

	<p class="credit">
		{#if translation}{translationCredit(translation)}{/if}
		{#if showGreek}<span class="sep" aria-hidden="true">{' · '}</span>{greekCredit(record)}{/if}
		{#if otherTranslation}
			<button type="button" class="link" onclick={() => (translationIndex = (translationIndex + 1) % record.translations.length)}>
				Show translation by {otherTranslation.translator}
			</button>
		{/if}
	</p>

	<details>
		<summary>Sources and notes</summary>
		<dl>
			<dt>Record</dt>
			<dd>
				{record.id}{#each record.references.other as o (o.system)}; {o.system} {o.ref}{/each}
			</dd>
			<dt>Greek text</dt>
			<dd>
				{record.greek.source.edition}, {record.greek.source.page_or_section}.
				{#if record.greek.source.url}<a href={record.greek.source.url} rel="noopener noreferrer external">Page image</a>{/if}
			</dd>
			{#each record.translations as t (t.translator + t.year)}
				<dt>Translation</dt>
				<dd>
					{t.translator}, {t.publication}.
					{#if t.source_url}<a href={t.source_url} rel="noopener noreferrer external">Page image</a>{/if}
				</dd>
			{/each}
			{#each record.textual_notes as n, i (i)}
				<dt>{NOTE_KIND_LABEL[n.kind]}</dt>
				<dd><span lang={/[Ͱ-Ͽἀ-῿]/.test(n.text) ? undefined : 'en'}>{n.text}</span> <cite>({n.source})</cite></dd>
			{/each}
			{#if isDraft}
				<dt>Status</dt>
				<dd>Draft: not yet checked against the printed page.</dd>
			{/if}
		</dl>
	</details>
</article>

<style>
	article {
		padding: 1.5rem 0.25rem 1.25rem;
		border-top: 1px solid var(--rule);
		text-align: center;
	}

	article.locked {
		border-top: 3px double var(--accent);
	}

	.top {
		display: flex;
		justify-content: space-between;
		align-items: center;
		gap: 0.75rem;
		text-align: left;
	}

	.ref {
		margin: 0;
		font: 0.8125rem/1.4 var(--sans);
		letter-spacing: 0.06em;
		color: var(--muted);
	}

	.draft {
		display: inline-block;
		margin-left: 0.5em;
		padding: 0 0.4em;
		border: 1px dashed var(--muted);
		border-radius: 4px;
		font-size: 0.75rem;
		letter-spacing: 0.04em;
		white-space: nowrap;
	}

	.lock {
		flex: none;
		min-width: 6.5rem;
	}

	.translation {
		font-size: 1.4375rem;
		line-height: 1.5;
		margin: 1.25rem auto 0.75rem;
		max-width: var(--measure);
		text-wrap: pretty;
		overflow-wrap: break-word;
	}

	.greek {
		font-size: 1.3125rem;
		line-height: 1.65;
		color: var(--text-greek);
		margin: 0.75rem auto;
		max-width: var(--measure);
		text-wrap: pretty;
		overflow-wrap: break-word;
	}

	.credit {
		margin: 0.5rem 0 0;
		font: 0.8125rem/1.5 var(--sans);
		color: var(--muted);
	}

	.link {
		display: block;
		margin: 0.25rem auto 0;
		min-height: 44px;
		background: none;
		border: none;
		color: var(--accent);
		text-decoration: underline;
		text-underline-offset: 0.15em;
		font: inherit;
	}

	details {
		margin-top: 0.5rem;
		text-align: left;
		font: 0.875rem/1.5 var(--sans);
		color: var(--muted);
	}

	summary {
		cursor: pointer;
		min-height: 44px;
		display: flex;
		align-items: center;
		justify-content: center;
		color: var(--muted);
	}

	dl {
		margin: 0.5rem 0 0;
	}

	dt {
		margin-top: 0.75rem;
		color: var(--text);
		font-size: 0.75rem;
		letter-spacing: 0.06em;
		text-transform: uppercase;
	}

	dd {
		margin: 0.15rem 0 0;
		overflow-wrap: anywhere;
	}

	dd :global([lang='grc']),
	dd span {
		font-family: var(--serif);
		font-size: 1rem;
	}

	cite {
		font-style: normal;
		color: var(--muted);
	}
</style>
