import asyncio
import pathlib, os
os.chdir(pathlib.Path(__file__).parent)
PAGE = (pathlib.Path(__file__).parent.parent / 'index.html').resolve().as_uri()
from playwright.async_api import async_playwright
MOCK = open('run.py').read().split('MOCK = """')[1].split('"""')[0]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width':420,'height':1300})
        errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.add_init_script(MOCK); await pg.goto(''+PAGE+''); await pg.wait_for_timeout(300)
        await pg.set_input_files('#plFile','song.mid'); await pg.wait_for_timeout(150)
        await pg.uncheck('#plPre') if await pg.is_enabled('#plPre') else None
        await pg.click('#plPlay'); await pg.wait_for_timeout(300)
        await pg.evaluate('__log.length=0'); t=await pg.evaluate('performance.now()')
        await pg.click('#plStop'); await pg.wait_for_timeout(400)
        print('stop ->', [(x['o'][:6],[hex(v) for v in x['b']], round(x['t']-t)) for x in await pg.evaluate('__log')])
        await pg.click('#plPlay'); await pg.wait_for_timeout(300); await pg.evaluate('__log.length=0')
        await pg.evaluate('plSeek(1500)'); await pg.wait_for_timeout(500)
        print('seek ->', [(x['o'][:6],[hex(v) for v in x['b']]) for x in await pg.evaluate('__log')])
        await pg.evaluate('__log.length=0'); await pg.click('#panic'); await pg.wait_for_timeout(400)
        print('panic msgs', len(await pg.evaluate('__log')), 'playing', await pg.evaluate('P.playing'))
        await pg.screenshot(path='m.png', full_page=True)
        print('errors', errs); await b.close()
asyncio.run(main())
