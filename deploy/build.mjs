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
  'publish/downloads/RetailPulse-Excel.xlsx','publish/downloads/RetailPulse.pbix'
];
for (const file of publicFiles) copyFileSync(file,target(file));

function replace(html, from, to) {
  if (!html.includes(from)) throw Error('Missing template marker '+from);
  return html.replace(from,()=>to);
}
let html = readFileSync('powerbi/Dashboard.html','utf8');
html = replace(html,'const data=', 'let data=');
html = replace(html,'OFFLINE REPORT','DELIVERY ANALYSIS');
html = replace(html,'SQL SNAPSHOT','<span id="source">SQL SNAPSHOT</span>');
html = replace(html,'</html>', '<script src="/metrics.js" defer></script></html>');
// Keep existing bookmarks working alongside the site root.
for (const file of ['index.html','powerbi/Dashboard.html']) writeFileSync(target(file),html);
copyFileSync('deploy/metrics.js',target('metrics.js'));
