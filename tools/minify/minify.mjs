// Minifies the JavaScript and CSS in the published copy (dist/), file by file, in place (19 Dec 2026).
// Run by tools/cloudflare/assemble.sh after it has gathered dist/. The files in the repository stay
// readable; only the copy that visitors download is shrunk. Nothing is bundled or renamed: each file keeps
// its address and its imports (with their ?v= stamps), so pages and caching work exactly as before.
//
//   node tools/minify/minify.mjs dist
import { readdir, readFile, writeFile } from 'node:fs/promises';
import { join, extname } from 'node:path';
import { transform } from 'esbuild';

const root = process.argv[2];
if (!root) { console.error('usage: node minify.mjs <dir>'); process.exit(1); }

// Browsers the site supports; anything newer than these is written out in older syntax if needed.
const target = ['chrome100', 'edge100', 'firefox100', 'safari15'];

async function* walk(dir) {
  for (const e of await readdir(dir, { withFileTypes: true })) {
    const p = join(dir, e.name);
    if (e.isDirectory()) yield* walk(p);
    else yield p;
  }
}

let before = 0, after = 0, n = 0;
for await (const file of walk(root)) {
  const ext = extname(file);
  if (ext !== '.js' && ext !== '.css') continue;
  if (file.endsWith('.min.js') || file.endsWith('.min.css')) continue;
  // the map libraries are already minified and must keep their licence comments
  if (file.split(/[\\/]/).includes('vendor')) continue;
  const src = await readFile(file, 'utf8');
  const out = await transform(src, {
    loader: ext === '.js' ? 'js' : 'css',
    minify: true,
    target,
    legalComments: 'none',
    charset: 'utf8',
  });
  if (out.code.length < src.length) {
    await writeFile(file, out.code);
    before += Buffer.byteLength(src); after += Buffer.byteLength(out.code); n++;
  }
}
console.log(`minified ${n} files: ${(before / 1024).toFixed(0)} KB -> ${(after / 1024).toFixed(0)} KB`);
