<script lang="ts">
	// Self-hosted font (SIL Open Font License); no remote font requests.
	import '@fontsource/gentium-plus/400.css';
	import '@fontsource/gentium-plus/400-italic.css';
	import '@fontsource/gentium-plus/700.css';
	import '../app.css';
	import type { LayoutProps } from './$types';

	let { children }: LayoutProps = $props();
</script>

{@render children()}
