const {chromium}=require('/Users/xiaoyuzhao/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const fs=require('fs');
const assert=require('assert');
(async()=>{
  const browser=await chromium.launch({headless:true,executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'});
  const page=await browser.newPage({viewport:{width:1440,height:1100},acceptDownloads:true});
  const errors=[];page.on('pageerror',e=>{errors.push(e.message);console.error('Page error:',e.message)});
  const url='http://127.0.0.1:4187/McDonald/mcdonald_financial_analysis.html';
  await page.goto(url);await page.waitForSelector('#panel table');
  assert.equal(await page.locator('#tabs button').count(),8);
  assert.equal(await page.locator('#panel svg rect').count(),8);
  assert.equal(await page.locator('#panel svg circle').count(),8);
  assert((await page.locator('#kpis').innerText()).includes('70.99'));
  await page.screenshot({animations:'disabled',path:'/tmp/mcd-desktop.png',fullPage:true});
  for(const id of ['income','ratios','balance','shares','cash','drivers']){
    await page.locator(`[data-tab="${id}"]`).click();
    assert(await page.locator('#panel tbody tr').count()>0);
    assert.equal(await page.locator('#panel thead th').count(),8);
  }
  await page.locator('[data-tab="balance"]').click();
  assert((await page.locator('#panel').innerText()).includes('N/M'));
  await page.screenshot({animations:'disabled',path:'/tmp/mcd-balance-desktop.png',fullPage:true});
  await page.locator('#period-select').selectOption('12');
  assert.equal(await page.locator('#panel thead th').count(),16);
  await page.locator('[data-tab="overview"]').click();
  assert.equal(await page.locator('#panel svg rect').count(),24);
  assert.equal(await page.locator('#panel svg circle').count(),24);
  const downloadPromise=page.waitForEvent('download');
  await page.locator('#csv-button').click();
  const download=await downloadPromise;
  const downloadPath=await download.path();
  const csv=fs.readFileSync(downloadPath,'utf8');
  assert(csv.includes('2023-Q3')&&csv.includes('2026-Q2'));
  const visible=await page.locator('#panel tbody tr').evaluateAll(rs=>rs.filter(r=>r.children.length>1).length);
  assert.equal(csv.trim().split('\r\n').length,visible+1);
  await page.locator('[data-tab="sources"]').click();
  assert.equal(await page.locator('.source-card').count(),12);
  const local=await page.locator('.source-card a').evaluateAll(as=>as.map(a=>a.getAttribute('href')).filter(h=>h.startsWith('reports/')));
  assert.equal(local.length,36);
  for(const href of local){const response=await page.request.get(new URL(href,url).href);assert.equal(response.status(),200,href)}
  await page.screenshot({animations:'disabled',path:'/tmp/mcd-sources-desktop.png',fullPage:true});
  await page.locator('[data-tab="overview"]').click();
  await page.locator('#period-select').selectOption('4');
  await page.locator('#theme-button').click();
  assert.equal(await page.locator('body').getAttribute('data-theme'),'light');
  await page.screenshot({animations:'disabled',path:'/tmp/mcd-light-desktop.png',fullPage:true});
  await page.setViewportSize({width:390,height:844});
  await page.screenshot({animations:'disabled',path:'/tmp/mcd-mobile.png',fullPage:true});
  assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
  await page.locator('[data-tab="cash"]').click();
  await page.screenshot({animations:'disabled',path:'/tmp/mcd-cash-mobile.png',fullPage:true});
  await page.goto('http://127.0.0.1:4187/index.html');
  await page.locator('a[href="McDonald/mcdonald_financial_analysis.html"]').click();
  assert((await page.title()).includes('麦当劳'));
  assert.deepEqual(errors,[]);
  fs.writeFileSync(__dirname+'/browser_validation_results.json',JSON.stringify({status:'passed',
    tabs:8,quarter_views:[4,12],local_report_links:36,csv_scope:'matches visible rows and selected quarters',
    chart_marks:'verified at both ranges',themes:['dark','light'],viewports:[1440,390],
    page_errors:errors,screenshots:'Reviewed separately from /tmp/mcd-*.png'},null,2));
  console.log('Browser checks passed: 8 tabs, 4/12 quarters, charts, 36 source links, CSV, themes, mobile overflow, index navigation.');
  await browser.close();
})().catch(e=>{console.error(e);process.exit(1)});
