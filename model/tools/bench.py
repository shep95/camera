"""aureon §15 benchmark: one camera frame vs the reconstruction, against a scene with a known answer.
run after tools/build_web.py:  python tools/bench.py   (needs google chrome; about 90 s)"""
import os, numpy as np, json, http.server, threading, io, base64, sys
from PIL import Image
from playwright.sync_api import sync_playwright
W,H=640,360
# test scene with a known answer: night sky gradient, roofline, a lit wall, a string of lights
yy,xx=np.mgrid[:H,:W]; base=np.zeros((H,W,3))
base[...]=np.stack([70+30*yy/H,78+30*yy/H,74+34*yy/H],-1)
base[yy>220+20*np.sin(xx/90.0)]=(28,28,32); base[(yy>250)&(xx>180)&(xx<430)]=(70,120,235)
for k in range(24): base[(np.hypot(yy-(262+10*np.sin(k/3.0)),xx-(190+k*10))<2.2)]=(255,255,255)
base[(np.abs(yy-120-0.08*xx)<1.2)]=(30,30,34)
from scipy.ndimage import gaussian_filter as _g
base=np.stack([_g(base[...,c],0.8) for c in range(3)],-1)
def y4m(path, pan, sigma, mover=False, nfr=90):
    rng=np.random.default_rng(1)
    with open(path,'wb') as f:
        f.write(b"YUV4MPEG2 W%d H%d F30:1 Ip A1:1 C420jpeg\n"%(W,H))
        for i in range(nfr):
            fr=np.roll(base,int(round(pan*i)),axis=1).copy()
            if mover: x=40+ (i*6)%500; fr[150:200,x:x+40]=230
            rgb=np.clip(fr+rng.normal(0,sigma,(H,W,3)),0,255); r,g,b=rgb[...,0],rgb[...,1],rgb[...,2]
            y=0.299*r+0.587*g+0.114*b; u=-0.1687*r-0.3313*g+0.5*b+128; v=0.5*r-0.4187*g-0.0813*b+128
            f.write(b"FRAME\n"+b"".join(np.clip(p,0,255).astype(np.uint8).tobytes() for p in (y,u[::2,::2],v[::2,::2])))
class S(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k): super().__init__(*a,directory=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),"web","dist"),**k)
    def log_message(self,*a): pass
srv=http.server.ThreadingHTTPServer(("127.0.0.1",0),S); port=srv.server_address[1]; threading.Thread(target=srv.serve_forever,daemon=True).start()
def grab(pg,split):
    pg.evaluate("s=>{LN.state.split=s;LN.render()}",split)
    png=base64.b64decode(pg.evaluate("()=>document.getElementById('c').toDataURL('image/png').split(',')[1]")); return np.asarray(Image.open(io.BytesIO(png)).convert("RGB")).astype(float)
psnr=lambda a,b: 10*np.log10(255**2/np.mean((a-b)**2))
from scipy.ndimage import gaussian_filter
import colour, warnings; warnings.filterwarnings('ignore')
def ssim(a,b):
    a=a.mean(-1); b=b.mean(-1); g=lambda x: gaussian_filter(x,1.5); C1,C2=(0.01*255)**2,(0.03*255)**2
    ma,mb=g(a),g(b); va,vb,cab=g(a*a)-ma*ma,g(b*b)-mb*mb,g(a*b)-ma*mb
    return float((((2*ma*mb+C1)*(2*cab+C2))/((ma*ma+mb*mb+C1)*(va+vb+C2))).mean())
def de2000(a,b):
    lab=lambda x: colour.XYZ_to_Lab(colour.sRGB_to_XYZ(np.clip(x[::4,::4]/255,0,1)))
    return float(np.mean(colour.delta_E(lab(a),lab(b),method='CIE 2000')))
def mtf50(img, x0=200, x1=440, y0=40, y1=200):
    # slanted-edge method: project pixels onto the edge normal (4x oversampled), differentiate, fourier transform
    g = img[y0:y1, x0:x1].mean(-1); ys, xs = np.mgrid[y0:y1, x0:x1]
    d = (xs - EDGE_X0) - (ys - EDGE_Y0) * EDGE_SLOPE                      # signed distance along x from the edge
    keep = np.abs(d) < 24; b = np.round((d[keep] + 24) * 4).astype(int)
    esf = np.bincount(b, g[keep], 193)[:192] / np.maximum(np.bincount(b, None, 193)[:192], 1)
    lsf = np.diff(esf) * np.hanning(191); m = np.abs(np.fft.rfft(lsf, 2048)); m /= m[0]
    f = np.fft.rfftfreq(2048, 0.25); i = int(np.argmax(m < 0.5))
    return float(f[i - 1] + (0.5 - m[i - 1]) * (f[i] - f[i - 1]) / (m[i] - m[i - 1])) if i > 0 else float('nan')
EDGE_X0, EDGE_Y0, EDGE_SLOPE = 320.0, 120.0, 0.09
scene = base
edge = np.full((H, W, 3), 40.0); edge[(xx - EDGE_X0) - (yy - EDGE_Y0) * EDGE_SLOPE > 0] = 200.0
edge = np.stack([_g(edge[..., c], 0.6) for c in range(3)], -1)
out={}
with sync_playwright() as p:
    for name,pan,sig,mover in (("slanted edge, heavy grain (sharpness)",0,12,"edge"),("static, heavy grain",0,12,False),("static, light grain",0,2.5,False),("slow pan 0.5 px/frame",0.5,12,False),("moving object",0,12,True)):
        base = edge if mover == 'edge' else scene
        if mover == 'edge': mover = False; is_edge = True
        else: is_edge = False
        y4m('/tmp/b.y4m',pan,sig,mover)
        b=p.chromium.launch(channel="chrome",args=["--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist","--use-fake-device-for-media-stream","--use-fake-ui-for-media-stream","--use-file-for-fake-video-capture=/tmp/b.y4m"])
        pg=b.new_page(viewport={"width":900,"height":600}); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)))
        pg.goto(f"http://127.0.0.1:{port}/"); pg.wait_for_timeout(12000)
        pg.evaluate("()=>{LN.state.freeze=true}"); pg.wait_for_timeout(300)
        cam=grab(pg,1); rec=grab(pg,-1); o=pg.evaluate("()=>LN.auto.obs"); ms=pg.evaluate("()=>LN.auto.ms")
        # truth for this instant: best-matching pan position (and mover position) against the camera frame
        best=None
        for k in range(0,W if pan else 1):
            tr=np.roll(base,k,axis=1)
            cands=[tr] if not mover else [np.where((np.arange(W)[None,:,None]>=x)&(np.arange(W)[None,:,None]<x+40)&(np.arange(H)[:,None,None]>=150)&(np.arange(H)[:,None,None]<200),230.0,tr) for x in range(40,540,6)]
            for t in cands:
                e=np.mean((cam-t)**2)
                if best is None or e<best[0]: best=(e,t)
        t=best[1]
        res=dict(sigma=round(o['sigma'],2),frames=o['nmax'],psnr_camera=round(psnr(cam,t),2),psnr_recon=round(psnr(rec,t),2),
                 snr_gain=round(float(np.sqrt(np.mean((cam-t)**2)/np.mean((rec-t)**2))),2),ssim_camera=round(ssim(cam,t),3),ssim_recon=round(ssim(rec,t),3),
                 dE00_camera=round(de2000(cam,t),2),dE00_recon=round(de2000(rec,t),2),measure_ms=round(ms,2))
        if is_edge: res.update(mtf50_truth=round(mtf50(t),3), mtf50_camera=round(mtf50(cam),3), mtf50_recon=round(mtf50(rec),3))
        if pan: res['flow_endpoint_error_px']=round(float(np.hypot(o['u']*W/96-pan,o['v']*H/54)),3)
        if mover:
            m=(np.abs(t-base).max(-1)>50)|(np.abs(np.roll(t,-12,axis=1)-np.roll(base,-12,axis=1)).max(-1)>50)
            band=np.zeros((H,W),bool); band[150:200]=True
            res['psnr_recon_in_object_row']=round(psnr(rec[band],t[band]),2); res['psnr_camera_in_object_row']=round(psnr(cam[band],t[band]),2)
        print(name,res,errs,flush=True); out[name]=res; b.close()
srv.shutdown(); json.dump(out,open('/tmp/bench.json','w'))
