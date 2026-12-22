// Public dashboard aggregates only. Never forward user input or database errors.
module.exports = async function metrics(req, res) {
  if (req.method !== 'GET') return res.status(405).end();
  try {
    const endpoint = new URL('/rest/v1/retailpulse_months', process.env.SUPABASE_URL);
    endpoint.search = 'select=month,metrics&order=month.asc';
    const response = await fetch(endpoint, {
      headers: { apikey: process.env.SUPABASE_PUBLISHABLE_KEY },
      signal: AbortSignal.timeout(5500)
    });
    if (!response.ok) throw Error('Unavailable');
    const months = await response.json();
    const rows = months.flatMap(m => m.metrics);
    if (months.length !== 25 || rows.length !== 6231 || !rows.every(r =>
        Array.isArray(r) && r.length === 14 && /^\d{4}-\d{2}$/.test(r[0]) &&
        /^[A-Z]{2}$/.test(r[1]) && /^(?:[A-Z]{2} to [A-Z]{2})?\|[0-3]$/.test(r[2]) &&
        r.slice(3).every(Number.isSafeInteger)) ||
        rows.reduce((sum,r) => sum + r[3],0) !== 99441) throw Error('Invalid snapshot');
    res.setHeader('Cache-Control','public, max-age=60, s-maxage=3600, stale-while-revalidate=86400');
    return res.status(200).json(rows);
  } catch {
    return res.status(503).json({error:'Dashboard snapshot unavailable'});
  }
};
