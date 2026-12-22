// The pre-rendered snapshot remains interactive if the API is unavailable.
(async () => {
  const source = document.getElementById('source');
  try {
    const response = await fetch('/api/metrics', {signal: AbortSignal.timeout(8000)});
    if (!response.ok) return;
    const rows = await response.json();
    data = rows;
    render();
    source.textContent = 'Supabase';
  } catch {
    // Keep the historical figures visible, with their original source label.
  }
})();
