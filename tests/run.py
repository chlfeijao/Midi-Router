import asyncio, json
import pathlib, os
os.chdir(pathlib.Path(__file__).parent)
PAGE = (pathlib.Path(__file__).parent.parent / 'index.html').resolve().as_uri()
from playwright.async_api import async_playwright
MOCK = """
(() => {
 window.__log=[];
 const mk=(id,name,out)=>({id,name,state:'connected',onmidimessage:null,
   send(d,ts){ window.__log.push({o:name,b:Array.from(d).slice(0,3),len:d.length,t:(ts||performance.now())}); },close(){}});
 const ins=new Map([['i1',mk('i1','Arturia KeyLab 61')]]);
 const outs=new Map([['o1',mk('o1','UM-ONE (JV-1080)')],['o2',mk('o2','Moog Voyager')]]);
 window.__ins=ins;
 navigator.requestMIDIAccess=async()=>({inputs:ins,outputs:outs,onstatechange:null});
 localStorage.setItem('midirouter.v2', JSON.stringify({
  'Arturia KeyLab 61␟Moog Voyager':{ch:0,tr:0,blk:{}},
  'Envio SysEx␟UM-ONE (JV-1080)':{ch:0,tr:0,blk:{}},
  'Player MIDI␟UM-ONE (JV-1080)':{ch:0,tr:0,blk:{}},
  'Player MIDI␟Moog Voyager':{ch:2,tr:0,blk:{sx:true}}}));
})();
"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={'width':1060,'height':1050})
        errs=[]; pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: m.type=='error' and errs.append(m.text))
        await pg.add_init_script(MOCK)
        await pg.goto(''+PAGE+''); await pg.wait_for_timeout(400)
        print('prof chips', await pg.locator('.prof').all_text_contents())
        await pg.set_input_files('#sxFile','bank.syx'); await pg.wait_for_timeout(200)
        print('sxInfo', await pg.locator('#sxInfo').inner_text()); print('dests', await pg.locator('#sxDests').inner_text())
        await pg.evaluate('__log.length=0'); await pg.click('#sxSend'); await pg.wait_for_timeout(1500)
        L=await pg.evaluate('__log'); sx=[x for x in L if x['b'][0]==0xF0]
        gaps=[round(sx[i+1]['t']-sx[i]['t'],1) for i in range(len(sx)-1)]
        print('sysex sent',len(sx),'gaps ms',gaps, '| status', await pg.locator('#sxSt').inner_text())
        # player with pre-roll
        await pg.set_input_files('#plFile','song.mid'); await pg.wait_for_timeout(200)
        print('plInfo', await pg.locator('#plInfo').inner_text())
        await pg.check('#plPre'); await pg.evaluate('__log.length=0')
        t0=await pg.evaluate('performance.now()')
        await pg.click('#plPlay'); await pg.wait_for_timeout(700)
        await pg.screenshot(path='a.png')
        await pg.wait_for_timeout(2600)
        L=await pg.evaluate('__log')
        for x in L: print(f"{x['o'][:12]:12} t+{x['t']-t0:7.1f} {[hex(v) for v in x['b']]} len{x['len']}")
        print('playing?', await pg.evaluate('P.playing'))
        # live input passes
        await pg.evaluate('__log.length=0'); await pg.evaluate("__ins.get('i1').onmidimessage({data:new Uint8Array([0x90,60,100]),timeStamp:0})")
        print('live', await pg.evaluate('__log'))
        # stop releases held notes
        await pg.evaluate("P.loop=false"); await pg.click('#plPlay'); await pg.wait_for_timeout(300); await pg.evaluate('__log.length=0'); await pg.click('#plStop'); await pg.wait_for_timeout(400)
        print('after stop', [(x['o'][:6],[hex(v) for v in x['b']]) for x in await pg.evaluate('__log')])
        # profile popover
        await pg.locator('.prof').first.click(); await pg.wait_for_timeout(150)
        await pg.screenshot(path='b.png')
        print('errors', errs)
        await b.close()
asyncio.run(main())
