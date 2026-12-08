import os as _os
_os.environ["LD_LIBRARY_PATH"]="/workspace/.libs/usr/lib/x86_64-linux-gnu:/workspace/work/syslibs:/workspace/work/wk/libpath:/workspace/work/wk/root/usr/lib/x86_64-linux-gnu:"+_os.environ.get("LD_LIBRARY_PATH","")
import os, sys, functools, threading
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
BASE=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.join(BASE,'_shots')
srv=ThreadingHTTPServer(('127.0.0.1',0), functools.partial(SimpleHTTPRequestHandler,directory=BASE))
threading.Thread(target=srv.serve_forever,daemon=True).start()
URL=f'http://127.0.0.1:{srv.server_address[1]}'
page=sys.argv[1]; w=int(sys.argv[2]); h=int(sys.argv[3]); tag=sys.argv[4]; mobile = len(sys.argv)>5
with sync_playwright() as p:
    b=p.chromium.launch()
    ctx=b.new_context(viewport={'width':w,'height':h},device_scale_factor=1.5 if mobile else 1, is_mobile=mobile, has_touch=mobile)
    pg=ctx.new_page(); pg.goto(f'{URL}/{page}',wait_until='networkidle'); pg.wait_for_timeout(800)
    total=pg.evaluate('document.documentElement.scrollHeight'); print('total',total)
    i=0;y=0
    while y<total:
        pg.evaluate(f'window.scrollTo(0,{y})'); pg.wait_for_timeout(250)
        pg.screenshot(path=os.path.join(OUT,f'{tag}-{i}.png')); i+=1; y+=h-50
    print('shots',i); ctx.close(); b.close()
