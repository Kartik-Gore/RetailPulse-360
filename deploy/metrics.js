// The pre-rendered snapshot remains interactive if the API is unavailable.
(async () => {
  const source = document.getElementById('source');
  try {
    const response = await fetch('/api/metrics', {signal: AbortSignal.timeout(8000)});
    if (!response.ok) return;
    const rows = await response.json();
    if (document.getElementById('plot')) {
      const monthly = records.map(([month]) => {
        const route = rows.filter(r => r[0] === month && r[2].startsWith('SP to RJ|'));
        return [month, route.reduce((n,r)=>n+r[5],0), route.reduce((n,r)=>n+r[7],0)];
      });
      if (monthly.some(r=>!r[1])) return;
      records.splice(0,records.length,...monthly);
      monthly.forEach(([,n,k],i)=>{
        const b=plot.children[i];
        b.title=names[i]+', '+k+' of '+n+' deliveries at least a week late';
        b.setAttribute('aria-label',b.title);
      });
      update();
    } else {
      data = rows;
      render();
    }
    source.textContent = 'Supabase';
  } catch {
    // Keep the historical figures visible, with their original source label.
  }
})();
