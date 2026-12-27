// Opens the live app like a visitor so Streamlit Community Cloud does not put it to sleep.
// Fails the run if the app does not show its title, so a broken app is noticed.
const { chromium } = require('playwright');
(async () => {
  const url = process.env.APP_URL || 'https://magbio-lca-efb.streamlit.app/';
  const browser = await chromium.launch();
  const page = await browser.newPage();
  await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 120000 });
  const wake = page.getByRole('button', { name: /get this app back up/i });
  if (await wake.isVisible({ timeout: 15000 }).catch(() => false)) {
    console.log('App was asleep: waking it.');
    await wake.click();
  }
  const frame = page.frameLocator('iframe[title="streamlitApp"]');
  await frame.getByText('MagBIO LCA Hub').first().waitFor({ timeout: 240000 });
  console.log('App is awake and shows its title.');
  await browser.close();
})().catch(e => { console.error(e); process.exit(1); });
