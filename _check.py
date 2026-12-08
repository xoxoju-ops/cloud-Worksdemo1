import os as _os
_os.environ["LD_LIBRARY_PATH"]="/workspace/.libs/usr/lib/x86_64-linux-gnu:/workspace/work/syslibs:/workspace/work/wk/libpath:/workspace/work/wk/root/usr/lib/x86_64-linux-gnu:"+_os.environ.get("LD_LIBRARY_PATH","")
_os.environ.setdefault("WK_EXTRA_LIBS","/workspace/work/wk/libpath")
_os.environ.setdefault("LIBGL_DRIVERS_PATH","/workspace/work/wk/root/usr/lib/x86_64-linux-gnu/dri")
_os.environ.setdefault("LIBGL_ALWAYS_SOFTWARE","1")
_os.environ.setdefault("WEBKIT_DISABLE_COMPOSITING_MODE","1")
import os, functools, threading
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright

BASE = os.path.dirname(os.path.abspath(__file__))
srv = ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(SimpleHTTPRequestHandler, directory=BASE))
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = f'http://127.0.0.1:{srv.server_address[1]}'

PAGES = ['index.html', 'lp-shower.html', 'banner.html']
WIDTHS = [1280, 390, 360, 320]

JS = """() => {
  const w = document.documentElement.clientWidth;
  const out = [];
  document.querySelectorAll('body *').forEach(el=>{
    const r = el.getBoundingClientRect();
    if (r.width>0 && (r.right > w+1.5 || r.left < -1.5)) {
      const st = getComputedStyle(el);
      if (st.position==='fixed') return;
      out.push({tag:el.tagName, cls:(el.className||'').toString().slice(0,40), left:Math.round(r.left), right:Math.round(r.right), w:Math.round(r.width)});
    }
  });
  const broken = [...document.images].filter(i=>!i.complete || i.naturalWidth===0).map(i=>i.currentSrc.split('/').pop());
  return {vw:w, sw:document.documentElement.scrollWidth, bw:document.body.scrollWidth, over:out.slice(0,12), broken};
}"""

with sync_playwright() as p:
    for eng_name in ['webkit', 'chromium']:
        for f in PAGES:
            for w in WIDTHS:
                eng = getattr(p, eng_name)
                b = eng.launch()
                ctx = b.new_context(viewport={'width': w, 'height': 900}, device_scale_factor=1,
                                    is_mobile=(w < 500 and eng_name == 'chromium'), has_touch=(w < 500))
                pg = ctx.new_page()
                pg.goto(f'{URL}/{f}', wait_until='networkidle')
                pg.wait_for_timeout(400)
                r = pg.evaluate(JS)
                flag = 'OK ' if (r['sw'] <= r['vw'] + 1 and not r['over']) else 'NG '
                print(f"{flag}{eng_name:9s} {w:5d} {f:16s} vw={r['vw']} sw={r['sw']} over={len(r['over'])} broken={r['broken']}")
                for o in r['over'][:4]:
                    print('        ', o)
                ctx.close(); b.close()
print('done')
