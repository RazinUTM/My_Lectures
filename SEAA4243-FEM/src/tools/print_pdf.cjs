#!/usr/bin/env node
// SPDX-License-Identifier: MIT
/* Print a prepared slides page to PDF (1920 x 1080 pages). Called by make_pdf.py when Python's Playwright is not
   installed: node print_pdf.cjs <page.html> <out.pdf>   (NODE_PATH must reach Node's Playwright) */
const { chromium } = require('playwright');
(async () => {
  const [src, out] = process.argv.slice(2);
  const b = await chromium.launch(); const pg = await b.newPage({viewport: {width: 1920, height: 1080}});
  await pg.goto('file://' + src); await pg.waitForTimeout(800); await pg.evaluate(() => document.fonts.ready);
  await pg.emulateMedia({media: 'print'});
  await pg.pdf({path: out, width: '1920px', height: '1080px', printBackground: true, preferCSSPageSize: true, margin: {top: '0', right: '0', bottom: '0', left: '0'}});
  await b.close();
})();
