import os as _os
_os.environ["LD_LIBRARY_PATH"]="/workspace/.libs/usr/lib/x86_64-linux-gnu:/workspace/work/syslibs:/workspace/work/wk/libpath:/workspace/work/wk/root/usr/lib/x86_64-linux-gnu:"+_os.environ.get("LD_LIBRARY_PATH","")
_os.environ.setdefault("WK_EXTRA_LIBS","/workspace/work/wk/libpath")
_os.environ.setdefault("LIBGL_DRIVERS_PATH","/workspace/work/wk/root/usr/lib/x86_64-linux-gnu/dri")
_os.environ.setdefault("LIBGL_ALWAYS_SOFTWARE","1")
_os.environ.setdefault("WEBKIT_DISABLE_COMPOSITING_MODE","1")
import os, functools, threading
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
BASE=os.path.dirname(os.path.abspath(__file__))
_h=functools.partial(SimpleHTTPRequestHandler, directory=BASE)
_srv=ThreadingHTTPServer(('127.0.0.1',0),_h)
threading.Thread(target=_srv.serve_forever,daemon=True).start()
URL=f'http://127.0.0.1:{_srv.server_address[1]}'; OUT=os.path.join(BASE,'_shots'); os.makedirs(OUT,exist_ok=True)
def cap(pg,name,step,h):
    total=pg.evaluate("document.documentElement.scrollHeight")
    i=0; y=0
    while y < total:
        pg.evaluate(f"window.scrollTo(0,{y})"); pg.wait_for_timeout(260)
        pg.screenshot(path=os.path.join(OUT,f"{name}-{i}.png"))
        i+=1; y+=h-40
    print(name,'height',total,'shots',i)
with sync_playwright() as p:
    b=p.webkit.launch()
    for f,name,w,h in [('index.html','idx',1280,900),('lp-shower.html','lpd',1280,900),('banner.html','bnd',1280,900),
                       ('lp-shower.html','lpm',390,844),('index.html','idxm',390,844)]:
        ctx=b.new_context(viewport={'width':w,'height':h},device_scale_factor=1.6)
        pg=ctx.new_page(); pg.goto(f'{URL}/{f}',wait_until='networkidle'); pg.wait_for_timeout(600)
        cap(pg,name,900,h); ctx.close()
    b.close()
