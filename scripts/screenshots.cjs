// Optional Playwright check. No data is submitted to the AI service.
const {chromium}=require('playwright')
const path=require('node:path')
const assert=require('node:assert/strict')
async function main(){
  const url=new URL(process.argv[2]||'http://127.0.0.1:8765')
  assert.equal(url.hostname,'127.0.0.1')
  const browser=await chromium.launch({headless:true})
  try{
    const page=await browser.newPage({viewport:{width:1360,height:900}})
    page.setDefaultTimeout(5500)
    await page.route('**/*',route=>{
      const req=route.request()
      // Simulate an unconfigured installation, never touch the user's .env.
      if(req.url()===url.origin+'/api/capabilities')return route.fulfill({json:{ai:false,reason:'missing_key'}})
      if(new URL(req.url()).origin!==url.origin || (req.method()!=='GET'&&!req.url().includes('/api/classics/')))return route.abort()
      return route.continue()
    })
    const capture=name=>page.screenshot({path:path.resolve(__dirname,'../docs/screenshots',name+'.png'),fullPage:true})
    await page.goto(url.href)
    await page.waitForSelector('#submit:enabled')
    await page.selectOption('#engine','local')
    await page.click('#demo')
    await page.mouse.move(0,0)
    await capture('bar')
    await page.click('nav a[href="#menu"]')
    await page.getByRole('button',{name:/內格羅尼/}).click()
    await page.getByRole('button',{name:'2 杯'}).click()
    await page.mouse.move(0,0)
    assert.match(await page.locator('.recipe').innerText(),/180 ml/)
    await capture('recipe')
    console.log('Screenshot checks passed')
  }finally{await browser.close()}
}
main().catch(e=>{console.error(e.message);process.exitCode=1})
