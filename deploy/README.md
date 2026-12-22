# Vercel and Supabase

Vercel builds the portfolio from main with `node deploy/build.mjs`. The build copies only the portfolio, reports, gallery and reviewed dashboard downloads into dist. Opening the original HTML files directly uses their embedded snapshots.

On Vercel, the homepage chart and interactive dashboard load /api/metrics. The endpoint reads the public retailpulse_months view using SUPABASE_URL and SUPABASE_PUBLISHABLE_KEY from Vercel environment settings. Use a publishable key only. The database grants anonymous readers SELECT access to aggregated figures. The dashboard retains its snapshot if the request fails.

The source is the grouped output in powerbi/refresh_preview.py. Rows contain purchase month, destination state, route and outcome segment, then 11 integer totals in script order. No row-level import is needed. The API checks the Olist snapshot size of 6,231 groups across 25 purchase months and 99,441 orders. Update these checks when replacing the snapshot.

## Run locally with Supabase

1. Use Node.js 22 or later. No package installation is needed.
2. Keep .env.local in the repository root. On a fresh checkout, create that ignored file with SUPABASE_URL and SUPABASE_PUBLISHABLE_KEY on separate lines in NAME=value format. Use a Supabase publishable key only. The [schema reference](supabase-schema.sql) describes the populated database. Do not rerun it on the existing project.
3. Double-click Start-RetailPulse.cmd on Windows or run node deploy/local.mjs from the root and open the printed loopback URL. Keep the terminal open. Press Ctrl+C to stop.
4. Check for the Supabase label above the route chart. The dashboard should show 99,441 orders and 45,101 for 2017. A SQL snapshot label means the embedded fallback is displayed.

The launcher builds the approved public files under .prep/local-site. It connects to hosted Supabase and requires internet for current database results. The database itself runs in the cloud.
