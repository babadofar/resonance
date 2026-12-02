<script lang="ts">
	import { onMount } from 'svelte';
	import Fragment from '#lib/components/Fragment.svelte';
	import {
		clampSize,
		cryptoRng,
		drawEncounter,
		reshuffle,
		resize,
		toggleLock,
		type Encounter
	} from '#lib/encounter/selection.ts';
	import type { PageProps } from './$types';

	let { data }: PageProps = $props();

	const byId = $derived(new Map(data.fragments.map((f) => [f.id, f])));
	const pool = $derived(data.fragments.map((f) => f.id));
	// Sizes the pool can fill, and whether a new draw could show anything new.
	// With a tiny corpus (e.g. one verified fragment) these controls are hidden.
	const sizeOptions = $derived([2, 3].filter((n) => clampSize(n, pool.length) === n));
	const draftCount = $derived(data.fragments.filter((f) => f.review.status !== 'verified').length);

	let size = $state(3);
	let encounter: Encounter = $state([]);
	const canShuffle = $derived(pool.length > encounter.length);
	let showGreek = $state(false);
	let status = $state('');

	// The draw happens in the browser, so every visit is a new, genuinely random encounter.
	onMount(() => {
		encounter = drawEncounter(pool, size, cryptoRng);
		size = encounter.length || size;
	});

	function newEncounter() {
		const kept = encounter.filter((s) => s.locked).length;
		encounter = reshuffle(encounter, pool, cryptoRng);
		const drawn = encounter.length - kept;
		status =
			drawn === 0
				? 'All fragments are locked; nothing was changed.'
				: `${drawn} new ${drawn === 1 ? 'fragment' : 'fragments'}${kept ? `, ${kept} locked kept` : ''}.`;
	}

	function changeSize(event: Event) {
		const wanted = Number((event.currentTarget as HTMLSelectElement).value);
		const result = resize(encounter, wanted, pool, cryptoRng);
		if (result.ok) {
			encounter = result.encounter;
			size = encounter.length;
			status = `${size} fragments.`;
		} else {
			size = encounter.length;
			(event.currentTarget as HTMLSelectElement).value = String(size);
			status = 'Unlock a fragment first.';
		}
	}

	function lock(index: number) {
		encounter = toggleLock(encounter, index);
		status = '';
	}
</script>

<svelte:head>
	<title>Resonance — Heraclitus</title>
	<meta name="description" content="Fragments of Heraclitus, drawn at random, for quiet reading." />
</svelte:head>

<main>
	<header>
		<p class="kicker" lang="grc">ΗΡΑΚΛΕΙΤΟΣ · ΕΦΕΣΟΣ</p>
		<h1>Resonance</h1>
		<p class="muted">Fragments of Heraclitus, drawn at random</p>
	</header>

	{#if data.includeDrafts && draftCount > 0}
		<p class="drafts-notice">
			<strong>Development build.</strong> Includes {draftCount} unverified draft {draftCount === 1 ? 'record' : 'records'},
			marked “Draft”. Public builds show verified records only.
		</p>
	{/if}

	{#if pool.length === 0}
		<p class="empty">
			No verified fragments are available yet. Fragments appear here once they have been checked against their printed
			sources.
		</p>
	{:else}
		<div class="controls">
			{#if sizeOptions.length > 1}
				<label for="count" class="muted">Fragments</label>
				<select id="count" value={String(size)} onchange={changeSize}>
					{#each sizeOptions as n (n)}
						<option value={String(n)}>{n}</option>
					{/each}
				</select>
			{/if}
			<button type="button" aria-pressed={showGreek} onclick={() => (showGreek = !showGreek)}>Greek</button>
			{#if canShuffle}
				<button type="button" class="primary" onclick={newEncounter}>New encounter <span aria-hidden="true">↻</span></button>
			{/if}
		</div>

		<p class="status" role="status">{status}</p>

		<section aria-label="Encounter">
			{#each encounter as slot, i (slot.id)}
				{@const record = byId.get(slot.id)}
				{#if record}
					<Fragment
						{record}
						locked={slot.locked}
						{showGreek}
						onToggleLock={canShuffle ? () => lock(i) : undefined}
					/>
				{/if}
			{/each}
		</section>
	{/if}

	<footer class="muted">
		<p>
			Fragments are drawn with equal chance; nothing is ranked or recommended. Each fragment names its translator and
			the edition of its Greek text; open “Sources and notes” for page references.
		</p>
		<p>This page makes no network requests of its own and stores nothing about you.</p>
	</footer>
</main>

<style>
	main {
		max-width: 42.5rem;
		margin: 0 auto;
		padding: 1.75rem 1.125rem 4rem;
	}

	header {
		text-align: center;
		margin-bottom: 1.75rem;
	}

	.kicker {
		margin: 0;
		font: 0.8125rem/1.4 var(--serif);
		letter-spacing: 0.12em;
		color: var(--muted);
	}

	h1 {
		font-size: 2.875rem;
		font-weight: 400;
		letter-spacing: 0.05em;
		margin: 0.25rem 0;
	}

	.muted {
		color: var(--muted);
		font: 0.8125rem/1.5 var(--sans);
		letter-spacing: 0.04em;
	}

	header .muted {
		margin: 0;
	}

	.drafts-notice {
		font: 0.8125rem/1.5 var(--sans);
		border: 1px dashed var(--muted);
		border-radius: 8px;
		padding: 0.75rem 1rem;
		color: var(--muted);
	}

	.drafts-notice strong {
		color: var(--text);
	}

	.controls {
		display: flex;
		flex-wrap: wrap;
		gap: 0.5rem;
		align-items: center;
		margin: 1rem 0 0.25rem;
	}

	.primary {
		flex: 1;
		background: var(--accent);
		color: var(--on-accent);
		border-color: var(--accent);
		font-weight: 600;
	}

	.status {
		min-height: 1.5rem;
		margin: 0.25rem 0 0.5rem;
		font: 0.875rem/1.5 var(--sans);
		color: var(--accent);
	}

	.empty {
		text-align: center;
		color: var(--muted);
		margin: 3rem 0;
	}

	footer {
		margin-top: 2.5rem;
		border-top: 1px solid var(--rule);
		padding-top: 0.5rem;
	}
</style>
