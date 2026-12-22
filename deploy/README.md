# Vercel and Supabase

Vercel builds the portfolio from main with `node deploy/build.mjs`. The build copies only the portfolio, reports, gallery and reviewed dashboard downloads into dist. Local files and GitHub Pages keep their embedded snapshots.

On Vercel, the homepage chart and interactive dashboard load /api/metrics. The endpoint reads the public retailpulse_months view using SUPABASE_URL and SUPABASE_PUBLISHABLE_KEY from Vercel environment settings. Use a publishable key only. The database grants anonymous readers SELECT access to aggregated figures. The dashboard retains its snapshot if the request fails.

The source is the grouped output in powerbi/refresh_preview.py. Rows contain purchase month, destination state, route and outcome segment, then 11 integer totals in script order. No row-level import is needed. The API checks the Olist snapshot size of 6,231 groups across 25 purchase months and 99,441 orders. Update these checks when replacing the snapshot.
