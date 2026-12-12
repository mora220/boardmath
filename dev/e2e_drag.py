import asyncio
from playwright.async_api import async_playwright
import os; SP='/tmp/'; U='http://localhost:8787/'
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(args=['--disable-features=LocalNetworkAccessChecks,PrivateNetworkAccessChecks,BlockInsecurePrivateNetworkRequests']); errs=[]
    async def ctx():
      c=await b.new_context(viewport={'width':1366,'height':860}); await c.route('**/www.gstatic.com/**',lambda r:r.abort())
      async def fix(r):
        resp=await r.fetch(); body=(await resp.text()).replace('apiKey: "AIzaSyCNBATKcMAjup5Nf5BPKiqK5ly55ZKOI3o"','apiKey: ""'); await r.fulfill(response=resp,body=body)
      await c.route('http://localhost:8787/',fix); return c
    t=await (await ctx()).new_page(); t.on('pageerror',lambda e:errs.append('T:'+str(e))); t.on('console',lambda m: errs.append('Tc:'+m.text) if m.type=='error' and 'favicon' not in m.text else None)
    await t.goto(U); await t.wait_for_timeout(500); await t.evaluate("document.querySelector('#toTeacher').click()"); await t.click('#gSign'); await t.wait_for_timeout(300)
    await t.fill('#atxt','admin@test.dev'); await t.click('#atOk'); await t.wait_for_timeout(1500); code=(await t.inner_text('#tCode')).strip()
    s=await (await ctx()).new_page(); s.on('pageerror',lambda e:errs.append('S:'+str(e)))
    await s.goto(U); await s.wait_for_timeout(600); await s.evaluate("document.querySelector('#toStudent').click()"); await s.wait_for_timeout(600); await s.fill('#jCode',code); await s.wait_for_timeout(500); await s.fill('#jName','Omar'); await s.click('#jGo'); await s.wait_for_timeout(1200)
    await t.evaluate("MX.insert({k:'graph',d:{eqs:[{s:'x^2'}]}})"); await t.wait_for_timeout(600)
    for mode in ['.mxbox .mx-se','.mxbox']:
      r=await t.evaluate("""async (sel)=>{const el=document.querySelector(sel),ov=document.querySelector('.mxm'),b=el.getBoundingClientRect();let x=b.x+b.width/2,y=b.y+b.height/2;
        const ev=(type,dx,dy)=>new PointerEvent(type,{clientX:x+dx,clientY:y+dy,pointerId:1,bubbles:true,button:0,pointerType:'mouse',isPrimary:true});
        el.dispatchEvent(ev('pointerdown',0,0)); const ts=[]; for(let i=1;i<=60;i++){const t0=performance.now(); ov.dispatchEvent(ev('pointermove',i*4,i*2)); await new Promise(r=>requestAnimationFrame(r)); ts.push(performance.now()-t0)} ov.dispatchEvent(ev('pointerup',240,120)); ts.sort((a,b)=>a-b); return {med:ts[30],p90:ts[54],max:ts[59]}}""",mode)
      print(mode,r); await t.wait_for_timeout(400)
    print('errors:',errs[:10]); await b.close()
asyncio.run(main())
