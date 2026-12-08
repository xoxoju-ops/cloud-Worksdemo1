import os as _os
_os.environ["LD_LIBRARY_PATH"]="/workspace/.libs/usr/lib/x86_64-linux-gnu:/workspace/work/syslibs:/workspace/work/wk/libpath:/workspace/work/wk/root/usr/lib/x86_64-linux-gnu:"+_os.environ.get("LD_LIBRARY_PATH","")
import os
from playwright.sync_api import sync_playwright
BASE=os.path.dirname(os.path.abspath(__file__))
FRAMES=[('b700','item-700x700'),('b400','item-400x400'),('b970','shop-970x500'),
        ('b728','banner-728x90'),('b300','banner-300x250'),('b1200','ad-1200x628')]
with sync_playwright() as p:
    b=p.chromium.launch()
    for dsf, out in [(1,'assets/banners'),(2,'assets/banners@2x')]:
        OUT=os.path.join(BASE,out); os.makedirs(OUT,exist_ok=True)
        pg=b.new_page(viewport={'width':1400,'height':1000}, device_scale_factor=dsf)
        pg.goto('file://'+os.path.join(BASE,'_banner-src.html'), wait_until='networkidle')
        pg.wait_for_timeout(700)
        for fid,name in FRAMES:
            el=pg.query_selector('#'+fid)
            el.screenshot(path=os.path.join(OUT,name+'.png'))
            print(out, name, el.bounding_box()['width'], 'x', el.bounding_box()['height'])
        pg.close()
    b.close()
