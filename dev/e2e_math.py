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
    print('MX loaded:', await t.evaluate('typeof MX'), 'extras', await t.evaluate("[...document.querySelectorAll('#tTools [data-x]')].map(b=>b.title.slice(0,14))"))
    await t.click('#tTools use[href="#i-math"] >> xpath=../..'); await t.wait_for_timeout(300)
    print('dock tiles:', await t.locator('.mxgrid button').count()); await t.screenshot(path=SP+'dock.png')
    # formula via dialog
    await t.locator('.mxgrid button').first.click(); await t.wait_for_timeout(600)
    await t.screenshot(path=SP+'fm_dlg.png'); await t.click('#mxok'); await t.wait_for_timeout(600)
    print('after fm: strokes', await t.evaluate('[...T.tMap.values()].map(s=>s.t+":"+s.k)'), 'manip', await t.locator('.mxm').count())
    await t.screenshot(path=SP+'fm_manip.png')
    await t.click('.mxbar [data-a="done"]'); await t.wait_for_timeout(400)
    # insert graph, nl, fr, sh, ag, vo, tb, ruler, prot, sqr via API
    for k,d in [('graph',{'fns':[{'e':'y=x^2','c':'#2f5bd3'},{'e':'y=2x+1','c':'#e0242f'}],'xmin':-6,'xmax':6,'ymin':-4,'ymax':8,'grid':1,'num':1,'leg':1,'ic':1,'fill':1}),
        ('nl',{'a':0,'b':3,'st':.5,'mode':'frac','den':2,'pts':[{'v':1.5,'l':'A'}]}),('fr',{'kind':'pie','n':4,'k':3,'lbl':1}),('sh',{'s':'tri-right','v':'ABC','rt':1,'tk':1,'sd':['3','4','5'],'an':[]}),
        ('ag',{'deg':60,'v':'ABC'}),('vo',{'op':'+','a':'345','b':'678','show':1}),('tb',{'r':3,'c':2,'cells':[['x','y'],['1','2'],['2','4']],'hr':1}),('ruler',{'cm':15}),('prot',{}),('sqr',{'k':'sq45'})]:
      await t.evaluate("([k,d])=>{const o={k,d}; if(k==='vo'){o.z=56} MX.insert(o)}",[k,d]); await t.wait_for_timeout(250)
      await t.click('.mxbar [data-a="done"]'); await t.wait_for_timeout(150)
    print('strokes:', await t.evaluate('[...T.tMap.values()].map(s=>s.k).join(",")'))
    await t.wait_for_timeout(800)
    print('student sees:', await s.evaluate('[...S.tMap.values()].map(s=>s.t+":"+s.k).join(",")'))
    await t.screenshot(path=SP+'board.png'); await s.screenshot(path=SP+'student.png')
    # undo
    n=await t.evaluate('T.tMap.size'); await t.evaluate('tBoard.undo()'); await t.wait_for_timeout(300); print('undo',n,'->',await t.evaluate('T.tMap.size'))
    print('errors:',errs[:8]); await b.close()
asyncio.run(main())
