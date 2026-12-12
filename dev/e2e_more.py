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
    await t.click('#tTools use[href="#i-math"] >> xpath=../..'); await t.wait_for_timeout(300)
    print('tiles', await t.locator('.mxgrid button').count()); await t.screenshot(path=SP+'dock2.png')
    await t.keyboard.press('Escape'); await t.evaluate("document.querySelector('.mxdock [data-x]')&&document.querySelector('.mxdock [data-x]').click()")
    CASES=[('chart',{'type':'bar','title':'عدد الكتب المقروءة','rows':[['السبت',4],['الأحد',7],['الإثنين',5],['الثلاثاء',9]],'yt':'عدد','vals':1}),
     ('chart',{'type':'pie','title':'الألوان المفضلة','rows':[['أحمر',5],['أزرق',8],['أخضر',3]],'pct':1}),
     ('chart',{'type':'line','rows':[['١',2],['٢',5],['٣',4],['٤',8]],'vals':1}),
     ('chart',{'type':'hist','nums':[3,5,5,6,7,7,7,8,9,12,13,15],'bw':3}),
     ('chart',{'type':'box','nums':[3,5,5,6,7,7,7,8,9,12,13,15]}),
     ('chart',{'type':'dot','nums':[3,5,5,6,7,7,7,8,9]}),
     ('chart',{'type':'pict','rows':[['كتب',4],['أقلام',6.5]],'unit':1,'sym':'★'}),
     ('clock',{'h':4,'m':25,'digital':1}),('venn',{'n':2,'labels':['A','B','C'],'reg':{'a':'1, 2, 3','b':'5, 6','ab':'4','out':'7'}}),
     ('venn',{'n':3,'labels':['A','B','C'],'reg':{'a':'1','b':'2','c':'3','ab':'4','ac':'5','bc':'6','abc':'7','out':'8'}}),
     ('prob',{'kind':'dice','vals':['3','5','6']}),('prob',{'kind':'coin','vals':['H','T']}),('prob',{'kind':'spin','vals':['1','2','3','4','5'],'at':80}),
     ('pv',{'num':'4503217.86','exp':1,'dec':1}),('hund',{'kind':'h100','n':3,'from':1}),('hund',{'kind':'mul','n':10,'hl':7}),('area',{'a':23,'b':14,'split':1,'fill':1,'total':1}),
     ('ft',{'n':60}),('bal',{'l':'x + 3','r':'7','t':'eq'}),('uc',{'deg':30,'special':1,'coords':1,'vals':1}),('seg',{'kind':'seg','a':'A','b':'B','len':'5 cm'}),('seg',{'kind':'par'}),('seg',{'kind':'perp'})]
    for i,(k,d) in enumerate(CASES):
      await t.evaluate("([k,d])=>MX.insert({k,d})",[k,d]); await t.wait_for_timeout(300)
      await t.click('.mxbar [data-a="done"]'); await t.wait_for_timeout(200)
      await (await t.query_selector('.board')).screenshot(path=SP+f'm_{i:02d}_{k}.png')
      await t.evaluate('tBoard.undo()'); await t.wait_for_timeout(120)
    # all together + student
    for k,d in CASES[:12]:
      await t.evaluate("([k,d])=>MX.insert({k,d})",[k,d]); await t.wait_for_timeout(120); await t.click('.mxbar [data-a="done"]'); await t.wait_for_timeout(80)
    await t.wait_for_timeout(900); print('student sees', await s.evaluate('S.tMap.size'),'teacher',await t.evaluate('T.tMap.size'))
    # dialogs
    for k in ['chart','venn','prob','pv','hund','area','ft','bal','uc','seg','clock','lib']:
      await t.evaluate("(k)=>MX.run(k)",k); await t.wait_for_timeout(500); await t.screenshot(path=SP+f'dlg_{k}.png')
      has=await t.locator('#mxok').count(); err=await t.evaluate("(document.querySelector('.mxerr')||{}).textContent||''")
      if has: await t.click('#mxok'); await t.wait_for_timeout(300)
      if await t.locator('.mxbar [data-a="done"]').count(): await t.click('.mxbar [data-a="done"]')
      print('dlg',k,has,repr(err))
    print('errors:',errs[:10]); await b.close()
asyncio.run(main())
