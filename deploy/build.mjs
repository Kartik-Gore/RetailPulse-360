import {readFileSync, writeFileSync, copyFileSync, mkdirSync} from 'node:fs';
import {dirname, join} from 'node:path';

const output = process.env.RETAILPULSE_OUTPUT || 'dist';
function target(file) {
  const dest = join(output,file);
  mkdirSync(dirname(dest),{recursive:true});
  return dest;
}
// A local build must never copy the whole Downloads folder.
export const publicFiles = [
  'portfolio/pbi-overview.png','portfolio/pbi-routes.png','portfolio/pbi-reviews.png',
  'sql/SQL_Report.html','python/RetailPulse_Report.html',
  'publish/downloads/RetailPulse-Excel.xlsx','publish/downloads/RetailPulse.pbix'
];
for (const file of publicFiles) copyFileSync(file,target(file));

function replace(html, from, to) {
  if (!html.includes(from)) throw Error('Missing template marker '+from);
  return html.replace(from,()=>to);
}
for (const file of ['index.html','powerbi/Dashboard.html']) {
  const dashboard = file.startsWith('powerbi/');
  let html = readFileSync(file,'utf8');
  if (dashboard) {
    html = replace(html,'const data=', 'let data=');
    html = replace(html,'OFFLINE REPORT','DELIVERY ANALYSIS');
    html = replace(html,'SQL SNAPSHOT','<span id="source">SQL SNAPSHOT</span>');
  } else {
    html = replace(html,'Orders at least 7 days late, by purchase month',
      'Orders at least 7 days late, by purchase month · <span id="source">SQL snapshot</span>');
  }
  const end = dashboard ? '</html>' : '</body>';
  html = replace(html,end, '<script src="/metrics.js" defer></script>'+end);
  writeFileSync(target(file),html);
}
copyFileSync('deploy/metrics.js',target('metrics.js'));
