# Example for star.py: a young man out in the cold, shocked at a phone. Copy to thumb/ beside star.py and sculpt.py and change it.
from star import *
random.seed(3); s = setup(128); s.view_settings.view_transform = "Khronos PBR Neutral"; s.view_settings.look = "None"; s.view_settings.exposure = .25
sky("#052C74", "#4DB8FF", .75, 0)
lamp((-1.8, -2.4, 2.7), (0, 0, 1.35), 105, .9, "#FFEBD2"); lamp((1.6, .9, 2.0), (0, 0, 1.35), 150, .6, "#7FE0FF"); lamp((-1.6, 1, 1.9), (0, 0, 1.35), 110, .6, "#7FE0FF"); lamp((1.2, -2.8, 1.3), (0, 0, 1.3), 34, 1.4, "#FFF6EC")
s.render.engine = "CYCLES"; s.cycles.device = "CPU"; s.cycles.samples = int(os.environ.get("SPP", 64)); s.cycles.use_denoising = True; s.cycles.max_bounces = 6
K = 2.2; g = grow(star(mood="shock", jumper=False, look=(0, -.10)), K); g.location = (math.sin(math.radians(3)) * 1.62 * K, .07, 1.135 - 1.468 * K); g.rotation_euler = (0, math.radians(-3), 0)
sc = group([scarf()]); sc.scale = (.56,) * 3; sc.location = (0, .02, 1.40)
RED = "#E3261C"
padded([(0, .08, .82), (0, .08, .3)], (.3, .33), RED, 4, .008)
snow = mat("#F6FBFF", .7, vary=.03, bump=.3, scale=20, sss=.2)
F = [box((.42, .045, .74), (0, 0, 0), mat("#D6E2F2", .2, .85, vary=0), bevel=.02), box((.392, .008, .712), (0, -.022, 0), mat("#070A18", .45, vary=0), bevel=.003)]
wh, z = glow("#FFFFFF", 1.3), .1
for zz in (.085, -.085): F.append(box((.29, .008, .015), (0, -.03, z + zz), wh, bevel=.003))
for x in (-.1375, .1375): F.append(box((.015, .008, .185), (x, -.03, z), wh, bevel=.003))
F += [box((.018, .008, .07), (.16, -.03, z), wh, bevel=.003), box((.058, .008, .127), (-.092, -.03, z), glow("#E00008", .5), bevel=.004)]
k = 5.0
o = blob([(random.uniform(-.2, .2) * k, random.uniform(-.02, .01) * k, .37 * k + random.uniform(-.03, .06), random.uniform(.12, .2)) for _ in range(46)]
         + [(x * k, -.03 * k, (.36 - q * j / 8) * k, .13 - .009 * j) for x, q in ((-.175, .13), (-.1, .06), (-.02, .085), (.07, .05), (.17, .14)) for j in range(9)], snow, .03); o.scale = (1 / k,) * 3; F.append(o)
for sx in (-1, 1):
    def hand(P, sx=sx):
        d = egg(P, (sx * .268, .035, -.1), (.055, .075, .125))
        for i in range(4):
            zz = -.2 + i * .064; r = (.031, .034, .034, .031)[i]; e = (.17, .158, .16, .172)[i]
            d = mix(d, path(P, [(sx * .268, .02, zz), (sx * .25, -.04, zz + .004), (sx * e, -.056, zz + .008)], (r, r, r * .9), .02), .014)
        return d + .0012 * np.cos(P[..., 2] * 420) * np.cos(P[..., 0] * 420)
    F.append(carve(hand, (min(sx * .12, sx * .35), -.12, -.27), (max(sx * .12, sx * .35), .13, .08), .004, woolly("#FFB81C", 90)))
    F.append(carve(lambda P, sx=sx: path(P, [(sx * .292, .07, -.2), (sx * .31, .1, -.275)], (.062, .068), .02) - .004 * np.abs(np.cos(np.arctan2(P[..., 1] - .085, P[..., 0] - sx * .3) * 12)), (min(sx * .2, sx * .42), 0, -.37), (max(sx * .2, sx * .42), .2, -.11), .004, woolly("#FFF1D8", 90)))
g = group(F); g.location = (0, -.62, .81); g.rotation_euler = (math.radians(-6), math.radians(7), 0)
for sx in (-1, 1):
    padded([(sx * .24, .03, .97), (sx * .4, -.02, .82), (sx * .47, -.17, .66), (sx * .39, -.42, .56)] if sx < 0 else [(sx * .24, .03, .97), (sx * .4, -.02, .8), (sx * .47, -.17, .63), (sx * .37, -.42, .5)], (.135, .13, .12, .1), RED, 6)
n = 0
while n < 110:
    x, y, zz = random.uniform(-.75, .75), random.uniform(-1.5, .8), random.uniform(.4, 2.5)
    if (abs(x) < .36 and y < .3 and .6 < zz < 1.85) or (zz < 1.3 and y < .3): continue
    ball(random.choice((.004, .007, .01, .015)), (x, y, zz), wh); n += 1
blob([(random.uniform(-4, 4), random.uniform(2.5, 5), .1 + random.uniform(-.2, .5), random.uniform(.6, 1.1)) for _ in range(60)], snow, .06)
camera([(1, (0, -3.6, 1.55), (0, 0, 1.555), 63)], focus=F[1], fstop=7)
finish()
