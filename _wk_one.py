import os as _os
_os.environ["LD_LIBRARY_PATH"]="/workspace/.libs/usr/lib/x86_64-linux-gnu:/workspace/work/syslibs:/workspace/work/wk/libpath:/workspace/work/wk/root/usr/lib/x86_64-linux-gnu:"+_os.environ.get("LD_LIBRARY_PATH","")
_os.environ.setdefault("WK_EXTRA_LIBS","/workspace/work/wk/libpath")
_os.environ.setdefault("LIBGL_DRIVERS_PATH","/workspace/work/wk/root/usr/lib/x86_64-linux-gnu/dri")
_os.environ.setdefault("LIBGL_ALWAYS_SOFTWARE","1")
_os.environ.setdefault("WEBKIT_DISABLE_COMPOSITING_MODE","1")
import os, sys, functools, threading
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
BASE=os.path.dirname(os.path.abspath(__file__))
srv=ThreadingHTTPServer(('127.0.0.1',0), functools.partial(SimpleHTTPRequestHandler,directory=BASE))
threading.Thread(target=srv.serve_forever,daemon=True).start()
URL=f'http://127.0.0.1:{srv.server_address[1]}'
page=sys.argv[1]; w=int(sys.argv[2]); y=int(sys.argv[3]); out=sys.argv[4]
with sync_playwright() as p:
    b=p.webkit.launch()
    ctx=b.new_context(viewport={'width':w,'height':900},device_scale_factor=1)
    pg=ctx.new_page()
    pg.goto(f'{URL}/{page}',wait_until='load'); pg.wait_for_timeout(1200)
    print('height',pg.evaluate('document.documentElement.scrollHeight'))
    pg.evaluate(f'window.scrollTo(0,{y})'); pg.wait_for_timeout(400)
    pg.screenshot(path=out)
    print('shot ok')
    ctx.close(); b.close()
