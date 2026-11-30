// Run with Playwright installed and the website served on port 8000.
const { chromium } = require('playwright');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const root = path.resolve(__dirname, '..');
const pages = ['index.html', 'products.html', 'books.html', 'privacy-policy.html', 'terms-and-conditions.html', 'disclaimer.html', ...fs.readdirSync(path.join(root, 'services')).filter(f => f.endsWith('.html')).map(f => `services/${f}`)];
const base = process.env.TEST_BASE_URL || 'http://127.0.0.1:8000/';
(async () => {
  const browser = await chromium.launch({executablePath: process.env.CHROMIUM_PATH || '/usr/bin/chromium', headless: true, args: ['--no-sandbox']});
  try {
    const page = await browser.newPage({reducedMotion: 'reduce'});
    const errors = [];
    page.on('pageerror', e => errors.push(e.message));
    page.on('response', r => {if (r.status() >= 400) errors.push(`${r.status()} ${r.url()}`);});
    let layouts = 0;
    for (const file of pages) {
      await page.goto(base + file);
      await page.evaluate(() => document.fonts.ready);
      assert.equal(await page.locator('h1').count(), 1, file);
      const badLinks = await page.locator('a[href]').evaluateAll(links => links.filter(a => a.origin === location.origin && a.pathname === location.pathname && a.hash && !document.getElementById(decodeURIComponent(a.hash.slice(1)))).map(a => a.href));
      assert.deepEqual(badLinks, [], `Missing anchor: ${file}`);
      for (const width of [320,360,390,540,650,768,900,901,1024,1280,1440,1920]) {
        await page.setViewportSize({width,height:900});
        assert.equal(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), true, `Overflow: ${file} at ${width}`);
        layouts++;
      }
      assert.equal(await page.locator('a[href*="products/"], #products, #product-submenu').count(), 0);
      assert.equal(await page.locator('#navigation > .nav-group + a[href$="products.html"]').count(), 1);
      if (file === 'products.html') assert.match(await page.locator('h1').innerText(), /coming soon/i);
      if (file.startsWith('services/')) assert.notEqual(await page.locator('#service').inputValue(), '');
    }
    for (const oldPage of ['maktab-manager', 'tuition-manager']) {
      await page.goto(base+'products/'+oldPage+'.html');
      await page.waitForURL('**/index.html');
    }
    await page.goto(base);
    await page.setViewportSize({width:390,height:844});
    await page.locator('.menu-toggle').click();
    await page.locator('[aria-controls="service-submenu"]').click();
    await page.locator('#service-submenu a').first().click();
    await page.waitForURL('**/services/web-app-development.html');
    assert.equal(await page.locator('.menu-toggle').getAttribute('aria-expanded'), 'false');
    await page.evaluate(() => {window.open = url => {window.testOpenedUrl = url; return null;};});
    await page.locator('#name').fill('समीर & Team');
    await page.locator('#phone').fill('123');
    assert.equal(await page.locator('#phone').evaluate(el => el.checkValidity()), false);
    await page.locator('#phone').fill('+91 98765 43210');
    await page.locator('#message').fill('GST और website के बारे में बताइए');
    await page.locator('.form-submit').click();
    const url = new URL(await page.evaluate(() => window.testOpenedUrl));
    assert.equal(url.hostname, 'wa.me');
    assert.equal(url.pathname, '/918460193580');
    assert.match(url.searchParams.get('text'), /समीर & Team/);
    assert.match(url.searchParams.get('text'), /GST और website/);
    assert.equal(await page.locator('#form-status a').getAttribute('href'), url.href);
    // The exported copy must navigate without requesting beside-the-file assets.
    if (fs.existsSync(path.join(root, 'downloads/Alifon-Innovations.html'))) {
      await page.goto(base + 'downloads/Alifon-Innovations.html');
      const frame = page.frameLocator('#website');
      const books = frame.locator('#navigation a[href$="#/books.html"]');
      await books.waitFor({state: 'attached'});
      const booksUrl = await books.getAttribute('href');
      assert.equal(new URL(booksUrl).pathname, new URL(page.url()).pathname);
      await page.goto(booksUrl);
      await frame.getByRole('heading', {name: 'The Making of a Teacher'}).waitFor();
      assert.equal(await frame.locator('a[download][href^="blob:"]').count(), 3);
    }
    assert.deepEqual(errors, []);
    console.log(`PASS: ${pages.length} pages, ${layouts} responsive layouts, anchors, mobile navigation, product redirects, form validation and WhatsApp message preparation. No message sent.`);
    if (process.env.SCREENSHOT_DIR) {
      fs.mkdirSync(process.env.SCREENSHOT_DIR,{recursive:true});
      await page.goto(base);
      await page.setViewportSize({width:1440,height:1050});
      await page.screenshot({path:path.join(process.env.SCREENSHOT_DIR,'desktop.png')});
      await page.screenshot({path:path.join(process.env.SCREENSHOT_DIR,'homepage-full.png'),fullPage:true});
      await page.setViewportSize({width:390,height:844});
      await page.screenshot({path:path.join(process.env.SCREENSHOT_DIR,'mobile.png'),fullPage:true});
    }
  } finally {await browser.close();}
})().catch(error => {console.error(error);process.exitCode=1;});
