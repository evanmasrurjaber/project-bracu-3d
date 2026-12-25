"""Seamless surface textures made from scratch to match the real materials. Raw RGBA out; encode.mjs turns them into WebP.
colour files: rgb = colour (sRGB), a = roughness. normal files: rg = slope, b = height."""
import numpy as np, os, json
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); O = R+'/data/tex'; os.makedirs(O, exist_ok=True); rng = np.random.default_rng(4); META = {}
def noise(n, beta, lo=1, hi=None, ax=1., ay=1.):
    """Seamless cloud noise, 0 mean, unit spread. beta: smoothness; ax/ay stretch it."""
    f = np.fft.fftfreq(n)*n; fx, fy = np.meshgrid(f/ax, f/ay); r = np.hypot(fx, fy); r[0, 0] = 1; a = r**(-beta/2); a[r < lo] = 0
    if hi: a *= np.exp(-(r/hi)**2)
    a[0, 0] = 0; z = np.fft.ifft2(a*np.exp(2j*np.pi*rng.random((n, n)))).real; return (z-z.mean())/z.std()
def srgb(c): c = np.clip(c, 0, 1); return np.where(c <= .0031308, c*12.92, 1.055*c**(1/2.4)-.055)
def slope(h, metres, n): k = n/metres; return np.stack([(np.roll(h, 1, 1)-np.roll(h, -1, 1))*k/2, (np.roll(h, 1, 0)-np.roll(h, -1, 0))*k/2], -1)
def save(name, col, rough, h, metres, amp=1.):
    n = col.shape[0]; s = np.clip(slope(h, metres, n)*amp*.5+.5, 0, 1); hh = (h-h.min())/(np.ptp(h)+1e-9)
    np.concatenate([(srgb(col)*255+.5).astype(np.uint8), (np.clip(rough, 0, 1)*255).astype(np.uint8)[..., None]], -1)[::-1].tofile(O+f'/{name}_c.raw'); np.concatenate([(s*255+.5).astype(np.uint8), (hh*255).astype(np.uint8)[..., None]], -1)[::-1].tofile(O+f'/{name}_n.raw')
    META[name] = dict(size=n, metres=metres, mean=[round(float(v), 4) for v in col.reshape(-1, 3).mean(0)]); print(name, META[name]['mean'], flush=True)
N = 1024; Y, X = np.mgrid[0:N, 0:N]/N
def boards(m=4., bh=.125):
    """Board-marked concrete: 12.5 cm planks, each with its own tone and grain."""
    k = int(m/bh); r = (Y*k).astype(int); fy = Y*k-r; off = rng.random(k); ln = rng.integers(2, 4, k); u = X*ln[r]+off[r]; pid = (np.floor(u) % ln[r]).astype(int); fx = u-np.floor(u); tone = rng.normal(0, 1, (k, 4))[r, pid]; dep = rng.normal(0, 1, (k, 4))[r, pid]
    grain = noise(N, 1.3, 2, 220, 9., .55); cloud = noise(N, 2.8, 1); fine = noise(N, .4, 20); stain = np.clip(noise(N, 2.4, 1, None, .35, 3.2), 0, 3); joint = np.exp(-(np.minimum(fy, 1-fy)*bh/.0045)**2); jv = np.exp(-(np.minimum(fx, 1-fx)*m/ln[r]/.004)**2)
    pores = (noise(N, 0, 1) > 3.35).astype(float); pores = sum(np.roll(np.roll(pores, i, 0), j, 1) for i in (0, 1) for j in (0, 1)) > 0
    base = np.array([.415, .378, .318]); v = 1+.055*tone+.075*cloud+.028*fine+.026*grain-.085*stain*.55-.23*joint-.16*jv-.30*pores; c = base*v[..., None]; c *= 1+np.array([.022, 0, -.03])*cloud[..., None]
    save('concrete', c, .80+.05*fine-.05*cloud, .0014*dep+.0005*grain-.0042*joint-.003*jv-.003*pores+.0003*fine, m, .9)
def bricks(name, m, bw, bh, base, var, mortar, gap, bond, deep, rough, amp=1.):
    ny = round(m/bh); nx = round(m/bw); r = (Y*ny).astype(int); fy = Y*ny-r; u = X*nx+(r % 2)*bond; cxi = np.floor(u).astype(int) % nx; fx = u-np.floor(u); d = np.minimum(np.minimum(fx, 1-fx)*m/nx, np.minimum(fy, 1-fy)*m/ny); e = noise(N, 1.2, 8)*.0011; b = np.clip((d-gap/2+e)/.0022, 0, 1); b = b*b*(3-2*b)
    t = rng.normal(0, 1, (ny, nx))[r, cxi]; t2 = rng.normal(0, 1, (ny, nx))[r, cxi]; fine = noise(N, .6, 12); cl = noise(N, 2.6, 1); c = np.array(base)*(1+var*t[..., None]+.07*fine[..., None]+.07*cl[..., None])*(1+np.array([.03, -.02, -.05])*t2[..., None]); c = c*b[..., None]+np.array(mortar)*(1+.12*fine[..., None])*(1-b[..., None])
    save(name, c, rough+.05*fine-.04*b, deep*b+.0006*fine*b+.0008*t*b, m, amp)
def turf():
    a = noise(N, .9, 10, None, .5, 1.5); b = noise(N, 2.6, 1); f = noise(N, .1, 60); h = a*.5+f*.6; v = 1+.17*a+.10*f+.09*b; c = np.array([.062, .165, .022])*v[..., None]; dry = np.clip(noise(N, 2.2, 2)-.7, 0, 2)*.16; c = c*(1-dry[..., None])+np.array([.17, .20, .06])*dry[..., None]; save('turf', c, .86+0*a, h*.006, 3., .5)
def soil():
    a = noise(N, 1.6, 3); f = noise(N, .3, 30); g = np.clip(noise(N, 1.9, 2), -1, 2); c = np.array([.082, .066, .040])*(1+.25*a+.18*f)[..., None]; k = np.clip(g*.55+.35, 0, 1)[..., None]; c = c*(1-k)+np.array([.052, .105, .020])*(1+.3*f+.15*a)[..., None]*k; save('garden', c, .92+0*a, (a*.4+f*.4+g*.5)*.02, 4., .6)
def asphalt():
    f = noise(N, .15, 40); a = noise(N, 2.4, 1); c = np.array([.225, .220, .210])*(1+.10*f+.11*a)[..., None]; save('drive', c, .84+.04*a, f*.0016, 4., .7)
def water():
    h = sum(np.sin(2*np.pi*(X*a+Y*b)+p)*w for a, b, p, w in [(int(rng.integers(-14, 15)), int(rng.integers(-14, 15)), rng.uniform(0, 6.28), rng.uniform(.4, 1)) for _ in range(34)]); h = h/np.abs(h).max()+.10*noise(N, 1.6, 8, 60); save('water', np.zeros((N, N, 3))+.02, .05+0*h, h*.02, 4., 2.2)
boards(); bricks('brick', 1.92, .24, .08, (.395, .135, .068), .15, (.30, .235, .185), .009, .5, .006, .82); bricks('paver', 1.6, .2, .1, (.255, .128, .088), .17, (.12, .095, .075), .006, .5, .003, .83); turf(); soil(); asphalt(); water()
json.dump(META, open(O+'/meta.json', 'w'), indent=1)
