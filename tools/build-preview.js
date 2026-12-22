#!/usr/bin/env node
/* Packs the whole site into one HTML file: node tools/build-preview.js */
const fs = require('fs'), path = require('path'), root = path.join(__dirname, '..');
const read = p => fs.readFileSync(path.join(root, p), 'utf8');
const data = (p, m) => `data:${m};base64,${fs.readFileSync(path.join(root, p)).toString('base64')}`;
const css = read('css/styles.css').replace(/url\("\.\.\/(assets\/fonts\/[^"]+)"\)/g, (_, f) => `url("${data(f, 'font/woff2')}")`);
const imgs = Object.fromEntries(fs.readdirSync(path.join(root, 'assets/img')).filter(f => f.endsWith('.webp')).map(f => [f.slice(0, -5), data('assets/img/' + f, 'image/webp')]));
let html = read('index.html');
const swap = (a, b) => { if (!html.includes(a)) throw new Error('Not found: ' + a); html = html.split(a).join(b); };
html = html.replace(/<link rel="preload"[^>]+>\n/g, '').replace(/<link rel="apple-touch-icon"[^>]+>\n/, '');
swap('<link rel="stylesheet" href="css/styles.css">', `<style>\n${css}\n</style>`);
swap('assets/favicon.svg', data('assets/favicon.svg', 'image/svg+xml'));
swap('<script src="js/config.js"></script>', `<script>\n${read('js/config.js')}\nwindow.IMG=${JSON.stringify(imgs)};\n</script>`);
swap('<script src="js/main.js"></script>', `<script>\n${read('js/main.js')}\n</script>`);
html = html.replace(/assets\/img\/([\w-]+)\.webp/g, (_, n) => imgs[n]);
fs.mkdirSync(path.join(root, 'preview'), { recursive: true });
fs.writeFileSync(path.join(root, 'preview/nm-heating-preview.html'), html);
console.log('preview/nm-heating-preview.html', Math.round(html.length / 1024) + ' KB');
