"""Hall, salles de pause, balcon, plantes, décoration murale, rue et immeubles."""
import math
from campus_lib import Model, rrect
from assets_rooms import A, asset, wall, mug, keyboard, mouse


# ---------- Hall ----------
@asset(reach=.6)
def ReceptionCounter(m):                                           # 11 m, public côté -Z, personnel côté +Z
    L = 11.0
    # Caisson plein habillé de chêne sur toutes ses faces, plateau blanc, socle et filet lumineux
    n = 5; w = L / n
    m.bx(-L / 2 + .04, L / 2 - .04, 0, .1, -.32, .32, 'charcoal', .004)
    for i in range(n): m.bx(-L / 2 + w * i, -L / 2 + w * (i + 1), .1, 1.06, -.36, .36, 'oak', 0)
    m.bx(-L / 2, L / 2, .125, .145, -.368, -.355, 'cyan', 0)
    m.bx(-L / 2 - .05, L / 2 + .05, 1.06, 1.12, -.46, .42, 'white', .012)
    for x in (-3.6, 1.5):
        with m.at((x, 1.12, .02), (0, 180, 0)):
            m.box(0, .008, -.02, .2, .014, .16, 'charcoal', .004); m.box(0, .08, -.02, .04, .14, .025, 'charcoal', .004); m.box(0, .23, 0, .5, .3, .026, 'black', .008); m.box(0, .235, .0145, .47, .27, .003, 'screen', 0)
        keyboard(m, x, 1.12, .28); mouse(m, x - .34, 1.12, .28)
    # sonnette, présentoir à brochures, plante, gobelet
    m.lathe(.3, 1.12, -.25, [(.045, 0), (.045, .01), (.04, .025), (.02, .045), (.006, .05)], 'chrome', 14); m.cyl((.3, 1.165, -.25), (.3, 1.18, -.25), .007, 'chrome', 8)
    for k, c in enumerate(('blue', 'red', 'yellow')): m.box(-1.3 + k * .13, 1.22, -.2, .1, .18, .012, c, .002, (-14, 0, 0)); m.box(-1.3 + k * .13, 1.17, -.225, .115, .09, .012, 'glassblue', .002, (-14, 0, 0))
    m.box(-1.17, 1.125, -.18, .42, .012, .14, 'plastic', .003)
    potted(m, 4.7, 1.12, -.2, .5)


def potted(m, x, y, z, s=1.0, pot='potwhite'):
    m.lathe(x, y, z, [(.11 * s, 0), (.15 * s, .22 * s), (.165 * s, .25 * s), (.14 * s, .25 * s), (.13 * s, .2 * s)], pot, 12); m.cyl((x, y + .2 * s, z), (x, y + .225 * s, z), .135 * s, 'soil', 12)
    for i in range(14):
        a = i * 2.4; r = (.12 + .2 * ((i * 7) % 5) / 5) * s; h = (.42 + .28 * ((i * 3) % 7) / 7) * s
        m.leaf((x + .03 * s * math.cos(a), y + .22 * s, z + .03 * s * math.sin(a)), (x + r * math.cos(a), y + h, z + r * math.sin(a)), .1 * s, ('leafA', 'leafB', 'leafC')[i % 3])


def bench(m, sx, sz, cuts, along):
    m.box(0, .05, 0, sx - .1, .1, sz - .1, 'charcoal', .004); m.box(0, .19, 0, sx, .19, sz, 'oak', .01)
    n = cuts
    for i in range(n):
        if along == 'x': w = sx / n; m.cushion(-sx / 2 + w * (i + .5), .365, 0, w - .008, .17, sz - .004, 'seatblue', .035)
        else: w = sz / n; m.cushion(0, .365, -sz / 2 + w * (i + .5), sx - .004, .17, w - .008, 'seatblue', .035)


@asset()
def BenchArm(m): bench(m, .8, 2.4, 2, 'z')


@asset()
def BenchBack(m): bench(m, 6.0, .8, 5, 'x')


@asset()
def Bookshelf(m):                                                  # 1,2 x 2 m, dos au mur (z = 0), face vers -Z
    w, h, d = 1.2, 2.0, .32
    for s in (-1, 1): m.bx(s * (w / 2 - .03), s * w / 2, 0, h, -d, -.004, 'oak', .005)
    m.bx(-w / 2 + .02, w / 2 - .02, .05, h - .02, -.02, -.006, 'whitewood', 0)
    cs = ('blue', 'reddark', 'teal', 'yellow', 'charcoal', 'greendark', 'offwhite', 'orange', 'navy')
    for k in range(6):
        y = .06 + k * (h - .09) / 5; m.bx(-w / 2 + .02, w / 2 - .02, y - .015, y + .015, -d + .005, -.01, 'oak', .004)
        if k == 5: break
        if k == 0:
            for s in (-1, 1): m.bx(s * .02, s * (w / 2 - .035), y + .02, y + .36, -d, -d + .02, 'whitewood', .005); m.box(s * .07, y + .2, -d - .012, .012, .1, .012, 'steel', .003)
            continue
        x = -w / 2 + .05
        while x < w / 2 - .12:
            t = m.rng.uniform(.022, .055); hh = m.rng.uniform(.2, .3)
            if m.rng.random() < .1: x += .12; continue
            c = m.rng.choice(cs); m.bx(x, x + t, y + .015, y + .015 + hh, -d + .05, -.06, c, .003); m.bx(x + t * .2, x + t * .8, y + .015 + hh * .72, y + .015 + hh * .8, -d + .0485, -d + .052, 'cream', 0); x += t + .003
    m.bx(-w / 2, w / 2, 0, .05, -d + .02, -.01, 'charcoal', .003)


# ---------- Pause ----------
@asset()
def Table(m):                                                      # 1,8 x 0,9 m, plateau à 0,75 m
    m.box(0, .733, 0, 1.79, .034, .89, 'oak', .009); m.box(0, .69, 0, 1.6, .05, .7, 'charcoal', .006)
    for sx in (-1, 1):
        for sz in (-1, 1): m.cyl((sx * .82, 0, sz * .37), (sx * .76, .7, sz * .33), .016, 'charcoal', 8, .026); m.cyl((sx * .82, 0, sz * .37), (sx * .82, .012, sz * .37), .022, 'rubber', 8)


def round_table(m, d, n, feet):
    r = d / 2
    m.lathe(0, 0, 0, [(r - .02, .69), (r, .705), (r, .74), (r - .01, .75)], 'whitewood', n); m.lathe(0, 0, 0, [(r - .12, .66), (r - .06, .692)], 'oak', n)
    m.cyl((0, .03, 0), (0, .68, 0), .06 * d ** .5, 'charcoal', 14); m.lathe(0, 0, 0, [(feet, 0), (feet, .02), (feet * .5, .04), (.07, .07)], 'charcoal', 20)


def fruit(m, y):
    m.lathe(0, y, 0, [(.07, 0), (.08, .012), (.17, .07), (.18, .085), (.165, .08), (.07, .02)], 'teal', 16)
    for x, z, c in ((.05, .03, 'apple'), (-.06, .02, 'orange'), (0, -.07, 'apple'), (.02, .08, 'green'), (-.02, 0, 'orange')): m.ball(x, y + .085 + (.04 if (x, z) == (-.02, 0) else 0), z, .038, .036, .038, c, 10, 6)
    m.tube([(-.1, y + .11, -.05), (-.05, y + .145, -.09), (.03, y + .14, -.11), (.09, y + .11, -.09)], .016, 'banana', 6)


@asset(reach=.7)
def RoundTableBig(m):
    round_table(m, 4.0, 40, .75); fruit(m, .75)
    for a, c in ((35, 'red'), (160, 'white'), (250, 'accent')): mug(m, 1.45 * math.cos(math.radians(a)), .75, 1.45 * math.sin(math.radians(a)), c)
    m.box(1.1, .757, -.9, .21, .012, .29, 'yellow', .002, (0, 30, 0)); m.box(-1.0, .757, 1.0, .3, .008, .21, 'paper', .001, (0, 48, 0))
    for a in range(0, 360, 60): m.box(.9 * math.cos(math.radians(a)), .665, .9 * math.sin(math.radians(a)), 1.5, .03, .05, 'charcoal', .005, (0, -a, 0))


@asset()
def RoundTableSmall(m):
    round_table(m, 1.6, 28, .42); mug(m, .4, .75, .2, 'blue'); mug(m, -.35, .75, -.3, 'white'); m.box(-.2, .757, .35, .21, .01, .28, 'pink', .002, (0, -20, 0))


@asset()
def HighTable(m):                                                  # 1,8 x 0,8 m, 1,05 m de haut
    m.box(0, 1.032, 0, 1.8, .036, .8, 'oak', .009); m.box(0, .985, 0, 1.5, .05, .5, 'charcoal', .006)
    for s in (-1, 1):
        for z in (-1, 1): m.box(s * .78, .49, z * .3, .045, .96, .045, 'charcoal', .006)
        m.box(s * .78, .02, 0, .05, .04, .7, 'charcoal', .008)
    m.box(0, .28, 0, 1.52, .035, .035, 'charcoal', .006)


@asset(smooth=50)
def Stool(m):                                                      # assise à 0,76 m
    m.lathe(0, 0, 0, [(.17, .70), (.185, .715), (.185, .745), (.165, .765), (.0, .77)], 'seatblue', 18); m.cyl((0, .685, 0), (0, .705, 0), .165, 'charcoal', 18)
    for i in range(4):
        a = math.radians(45 + 90 * i); c, s = math.cos(a), math.sin(a); m.cyl((c * .22, 0, s * .22), (c * .11, .69, s * .11), .011, 'steel', 8); m.cyl((c * .22, 0, s * .22), (c * .22, .012, s * .22), .015, 'rubber', 8)
    m.tube([(.182 * math.cos(math.radians(a)), .26, .182 * math.sin(math.radians(a))) for a in range(0, 360, 20)], .008, 'steel', 6, True)


@asset(wall=False)
def Fridge(m):                                                     # 0,82 x 1,85 x 0,7, dos au mur (z = 0), face vers -Z
    w = .82
    m.bx(-w / 2, w / 2, .05, 1.85, -.64, -.01, 'white', .012); m.bx(-w / 2 + .03, w / 2 - .03, 0, .06, -.6, -.04, 'charcoal', .004)
    m.bx(-w / 2, w / 2, .07, 1.285, -.70, -.645, 'white', .016); m.bx(-w / 2, w / 2, 1.30, 1.85, -.70, -.645, 'white', .016)
    m.bx(-w / 2 + .01, w / 2 - .01, .06, 1.84, -.65, -.64, 'darkgrey', 0)
    for y0, y1 in ((.7, 1.2), (1.36, 1.66)): m.tube([(w / 2 - .08, y0, -.70), (w / 2 - .08, y0 + .02, -.745), (w / 2 - .08, y1 - .02, -.745), (w / 2 - .08, y1, -.70)], .012, 'steel', 8)
    m.box(-.26, 1.74, -.702, .14, .03, .005, 'steel', .001)
    for x, y, c, r in ((-.2, 1.5, 'yellow', 6), (-.08, 1.47, 'bluelight', -5), (-.18, 1.1, 'paper', 3), (.02, 1.05, 'pink', -8)): m.box(x, y, -.7025, .09, .09, .003, c, 0, (0, 0, r)); m.box(x, y + .035, -.705, .018, .018, .006, 'red', .002)


@asset()
def Microwave(m):                                                  # 0,5 x 0,3 x 0,36, face vers -Z
    m.box(0, .155, .005, .5, .285, .34, 'white', .01); m.box(-.055, .155, -.17, .36, .26, .016, 'black', .006); m.box(-.06, .155, -.179, .27, .17, .003, 'glassdark', 0)
    m.box(.185, .155, -.168, .115, .26, .012, 'steel', .004); m.box(.185, .245, -.175, .09, .035, .003, 'black', 0); m.box(.17, .245, -.177, .04, .016, .002, 'cyan', 0)
    for r in range(4):
        for c in range(3): m.box(.158 + c * .027, .2 - r * .027, -.176, .018, .017, .005, 'white', .002)
    m.box(.185, .07, -.177, .07, .035, .01, 'white', .004); m.tube([(.108, .06, -.178), (.108, .07, -.205), (.108, .24, -.205), (.108, .25, -.178)], .007, 'steel', 6)
    for x in (-.2, .2):
        for z in (-.12, .13): m.cyl((x, 0, z), (x, .015, z), .015, 'rubber', 8)


@asset()
def CoffeeMachine(m):
    m.box(0, .02, 0, .26, .04, .36, 'charcoal', .01); m.box(0, .2, .1, .26, .36, .16, 'charcoal', .015); m.box(0, .33, -.03, .26, .12, .24, 'black', .02)
    m.box(0, .043, -.09, .2, .008, .15, 'steel', .002); m.cyl((0, .24, -.09), (0, .275, -.09), .03, 'steel', 10); m.box(0, .345, -.153, .16, .05, .005, 'screen', 0); m.box(.05, .345, -.157, .012, .012, .004, 'cyan', 0)
    m.lathe(0, .39, .06, [(.08, 0), (.095, .1), (.095, .12)], 'glassblue', 12); m.cyl((0, .505, .06), (0, .52, .06), .1, 'black', 12); mug(m, 0, .047, -.09, 'white', .032)
    for i in range(4): m.lathe(.21, .0 + i * .022, -.05, [(.028, 0), (.037, .09), (.03, .09)], 'white', 10)


@asset(smooth=45)
def Sofa(m):                                                       # 4,4 x 0,9, dos au mur (z = 0), face vers -Z ; assise 0,44
    L = 4.4
    m.bx(-L / 2 + .04, L / 2 - .04, .1, .27, -.86, -.03, 'seatdark', .02); m.cushion(0, .5, -.11, L - .3, .62, .2, 'weaveblue', .06)
    for s in (-1, 1): m.cushion(s * (L / 2 - .1), .34, -.45, .2, .5, .88, 'weaveblue', .06)
    for i in range(4):
        x = -1.5 + i * 1.0; m.cushion(x, .345, -.52, .985, .19, .72, 'weaveblue', .05); m.cushion(x, .61, -.27, .96, .38, .16, 'weaveblue', .06, (-9, 0, 0))
    for x, c, r in ((-1.7, 'yellow', 14), (1.6, 'offwhite', -16), (.4, 'teal', 9)): m.cushion(x, .60, -.41, .42, .4, .13, c, .055, (-18, 0, r))
    for x in (-2.0, -.7, .7, 2.0):
        for z in (-.8, -.1): m.cyl((x, 0, z), (x, .11, z), .015, 'woodtrim', 8, .024)


@asset()
def Babyfoot(m):                                                   # 0,75 x 1,4 (long côté le long de Z), 0,92 de haut
    w, L, top = .75, 1.4, .92
    for s in (-1, 1): m.bx(s * (w / 2 - .035), s * w / 2, .70, top, -L / 2, L / 2, 'walnut', .008); m.bx(-w / 2, w / 2, .70, top, s * (L / 2 - .035), s * L / 2, 'walnut', .008)
    m.bx(-w / 2 + .01, w / 2 - .01, .69, .72, -L / 2 + .01, L / 2 - .01, 'charcoal', .004); m.bx(-w / 2 + .03, w / 2 - .03, .765, .775, -L / 2 + .03, L / 2 - .03, 'field', 0)
    m.bx(-w / 2 + .035, w / 2 - .035, .7752, .7762, -.005, .005, 'white', 0)
    m.tube([(.12 * math.cos(math.radians(a)), .7758, .12 * math.sin(math.radians(a))) for a in range(0, 360, 24)], .004, 'white', 4, True)
    for s in (-1, 1):
        for x0, x1, z0, z1 in ((-.2, .2, .5, .508), (-.2, -.192, .5, .665), (.192, .2, .5, .665)): m.bx(x0, x1, .7752, .7762, s * z0, s * z1, 'white', 0)
        m.bx(-.1, .1, .776, .86, s * (L / 2 - .037), s * (L / 2 - .033), 'black', 0)
        for k in range(6): m.ball(-.12 + k * .048, top + .012, s * (L / 2 - .018), .016, .016, .016, 'red' if s > 0 else 'blue', 8, 4)
        for z in (-1, 1): m.box(s * (w / 2 - .07), .36, z * (L / 2 - .09), .085, .70, .085, 'charcoal', .01); m.cyl((s * (w / 2 - .07), 0, z * (L / 2 - .09)), (s * (w / 2 - .07), .03, z * (L / 2 - .09)), .05, 'steel', 12)
    m.ball(.05, .79, .06, .017, .017, .017, 'white', 8, 6)
    for i in range(8):
        z = -L / 2 + L * (i + .5) / 8; y = .872; side = -1 if i % 2 == 0 else 1; tilt = (-14, 8, 22, -8, 12, -20, 5, 0)[i]
        m.cyl((-w / 2 - .16, y, z), (w / 2 + .16, y, z), .008, 'chrome', 8); m.cyl((side * (w / 2 + .15), y, z), (side * (w / 2 + .27), y, z), .017, 'rubber', 10, .021)
        for s in (-1, 1): m.cyl((s * (w / 2 - .002), y, z), (s * (w / 2 + .012), y, z), .02, 'black', 10)
        n = 1 if i in (0, 7) else 5 if i in (3, 4) else 2 if i in (1, 6) else 3; span = w - .12; c = 'blue' if i % 2 == 0 else 'red'
        for k in range(n):
            with m.at((-span / 2 + span * (k + .5) / n, y, z), (tilt, 0, 0)):
                m.box(0, -.02, 0, .034, .055, .022, c, .005); m.box(0, -.062, 0, .024, .035, .02, 'white', .004); m.box(0, -.082, .005, .026, .014, .034, 'black', .003); m.ball(0, .025, 0, .013, .015, .013, 'cream', 8, 4)


@asset()
def VendingMachine(m):                                             # 0,95 x 1,85 x 0,8, dos au mur, face vers -Z
    m.bx(-.475, .475, .06, 1.85, -.78, -.01, 'accent', .015); m.bx(-.44, .44, 0, .07, -.74, -.05, 'black', .004)
    m.bx(-.43, .2, .52, 1.72, -.79, -.775, 'black', .005); m.bx(-.40, .17, .55, 1.69, -.7935, -.789, 'vending', 0); m.bx(-.40, .17, .2, .42, -.79, -.775, 'black', .008); m.bx(-.37, .14, .23, .39, -.794, -.788, 'charcoal', .003)
    m.bx(.25, .43, .52, 1.72, -.79, -.775, 'charcoal', .005); m.bx(.27, .41, 1.45, 1.55, -.794, -.789, 'screen', 0); m.bx(.285, .36, 1.48, 1.52, -.796, -.793, 'ledgreen', 0)
    for r in range(4):
        for c in range(3): m.box(.297 + c * .043, 1.36 - r * .05, -.794, .03, .035, .008, 'steel', .003)
    m.box(.34, 1.08, -.794, .1, .05, .008, 'steel', .003); m.box(.34, 1.08, -.799, .06, .006, .004, 'black', 0); m.box(.34, .8, -.794, .08, .08, .008, 'black', .004)
    m.bx(-.43, .43, 1.745, 1.82, -.785, -.777, 'light', .002)


@asset(smooth=45)
def WaterCooler(m):
    m.box(0, .5, -.17, .32, 1.0, .32, 'white', .025); m.box(0, .78, -.335, .26, .3, .015, 'charcoal', .008); m.box(0, .62, -.37, .24, .02, .09, 'steel', .004)
    for x, c in ((-.06, 'blue'), (.06, 'red')): m.cyl((x, .82, -.34), (x, .82, -.375), .014, 'white', 8); m.box(x, .845, -.375, .03, .03, .02, c, .005)
    m.lathe(0, .99, -.17, [(.06, 0), (.07, .04), (.135, .09), (.135, .2), (.128, .21), (.135, .22), (.135, .33), (.11, .37), (.0, .38)], 'water', 16); m.cyl((.205, .55, -.2), (.205, .85, -.2), .036, 'paper', 10)


@asset()
def RecyclingBins(m):                                              # trois bacs de tri, dos au mur, face vers -Z
    for i, c in enumerate(('blue', 'yellow', 'green')):
        x = -.42 + i * .42
        m.prism([(x - .17, .0), (x + .17, .0), (x + .195, .7), (x - .195, .7)], 'z', -.36, -.04, 'darkgrey', .008); m.bx(x - .2, x + .2, .69, .78, -.38, -.02, c, .012)
        m.cyl((x, .775, -.2), (x, .784, -.2), .075, 'black', 14); m.box(x, .42, -.366, .16, .16, .008, c, .003); m.box(x, .42, -.372, .08, .08, .004, 'white', .002, (0, 0, 45))


@asset()
def Bin(m):
    m.lathe(0, 0, 0, [(.12, 0), (.125, .01), (.15, .38), (.155, .4), (.14, .4), (.115, .02)], 'charcoal', 14)
    m.rock(0, .3, 0, .09, 'paper', .25); m.rock(.05, .32, .05, .05, 'paper', .3)


# ---------- Plantes (~1,9 m) ----------
def big_pot(m, col, kind=0):
    if kind == 0: m.lathe(0, 0, 0, [(.18, 0), (.2, .02), (.25, .46), (.262, .47), (.262, .5), (.225, .5), (.215, .43)], col, 16)
    elif kind == 1: m.lathe(0, 0, 0, [(.2, 0), (.215, .02), (.255, .2), (.25, .4), (.225, .5), (.2, .5), (.2, .43)], col, 16)
    else: m.prism([(-.23, -.23), (.23, -.23), (.23, .23), (-.23, .23)], 'y', 0, .47, col, .012)
    m.cyl((0, .4, 0), (0, .455 if kind < 2 else .474, 0), .205, 'soil', 14)


@asset(smooth=30, reach=.4)
def PlantFicus(m):                                                 # petit arbre à tronc tressé et feuillage à facettes
    big_pot(m, 'potdark', 0)
    for k in range(3): m.tube([(.035 * math.cos(k * 2.09 + i * .75), .44 + i * .11, .035 * math.sin(k * 2.09 + i * .75)) for i in range(8)], .018, ('trunk', 'trunkdark', 'trunk')[k], 6)
    for x, y, z, r, c in ((0, 1.52, 0, .33, 'leafB'), (.2, 1.36, .08, .23, 'leafA'), (-.19, 1.4, -.1, .24, 'leafA'), (.03, 1.77, .04, .22, 'leafC'), (-.06, 1.36, .2, .2, 'leafB'), (.1, 1.58, -.2, .2, 'leafC')): m.rock(x, y, z, r, c, .16, 2, .92)
    for i in range(34):
        a = i * 2.4; r = .27 + .09 * ((i * 5) % 7) / 7; y = 1.24 + .66 * ((i * 11) % 34) / 34; k = max(.35, 1 - abs(y - 1.52) * 1.6); c, s = math.cos(a), math.sin(a)
        m.leaf((c * r * k, y, s * r * k), (c * (r * k + .13), y + .05, s * (r * k + .13)), .07, ('leafC', 'leafA', 'leafB')[i % 3])


@asset(smooth=30, reach=.4)
def PlantMonstera(m):                                              # grandes feuilles sur tiges courbes
    big_pot(m, 'terracotta', 1)
    for i in range(17):
        a = i * 2.4; t = i / 16; c, s = math.cos(a), math.sin(a); h = .82 + 1.0 * t; r = .46 - .26 * t
        p1 = (c * r * .45, .45 + (h - .45) * .65, s * r * .45); p2 = (c * r, h, s * r)
        m.tube([(c * .04, .44, s * .04), p1, p2], .009, 'greendark', 5)
        L = .36 - .08 * t; tip = (c * (r + L), h - .1 + .05 * t, s * (r + L)); m.leaf(p2, tip, .3 - .05 * t, ('leafB', 'leafA', 'leafD')[i % 3], .12)


@asset(smooth=30, reach=.4)
def PlantPalm(m):                                                  # palmier d'intérieur (kentia)
    big_pot(m, 'potwhite', 0)
    for i in range(11):
        a = i * 2.4; c, s = math.cos(a), math.sin(a); H = 1.45 + .4 * ((i * 4) % 11) / 11; R = .3 + .28 * ((i * 7) % 11) / 11
        P = [(c * .04, .44, s * .04), (c * R * .25, .44 + (H - .44) * .55, s * R * .25), (c * R * .65, H - .04, s * R * .65), (c * R * 1.15, H, s * R * 1.15), (c * R * 1.55, H - .16, s * R * 1.55)]
        m.tube(P, .008, 'green', 5)
        for k in range(9):
            t = k / 8; q = 1 + t * 2.99; j = min(int(q), 3); f = q - j; b = [P[j][n] + (P[j + 1][n] - P[j][n]) * f for n in range(3)]
            for sd in (-1, 1):
                L = .24 * (1 - .5 * t); e = (b[0] + (-s * sd * .85 + c * .5) * L, b[1] - .06 - .05 * t, b[2] + (c * sd * .85 + s * .5) * L); m.leaf(b, e, .045, ('leafA', 'leafC', 'leafB')[(i + k) % 3], .1)


@asset(smooth=30)
def PlanterBox(m):                                                 # jardinière d'extérieur
    m.prism(rrect(1.0, .5, .03, 1), 'y', .05, .55, 'oak', .01); m.bx(-.52, .52, .53, .57, -.27, .27, 'charcoal', .006); m.bx(-.46, .46, .565, .58, -.21, .21, 'soil', 0)
    for y in (.17, .29, .41): m.bx(-.503, .503, y - .004, y + .004, -.253, .253, 'trunkdark', 0)
    for x in (-.42, .42): m.box(x, .03, 0, .06, .06, .4, 'charcoal', .004)
    for i in range(9): x = -.38 + i * .095; m.rock(x, .66 + .05 * (i % 3), -.02 + .07 * ((i * 2) % 3 - 1), .12 + .02 * (i % 2), ('leafB', 'leafA', 'leafD')[i % 3], .2)
    for i in range(14): x = -.42 + i * .064; z = .13 * math.sin(i * 2.3); m.ball(x, .8 + .04 * (i % 3), z, .026, .02, .026, ('pink', 'yellow', 'white')[i % 3], 6, 4)


# ---------- Murs : décoration et équipement ----------
def frame_poster(m, pat):
    m.bx(-.36, .36, 1.05, 2.05, -.012, -.002, 'paper', 0); m.bx(-.33, .33, 1.08, 2.02, -.014, -.011, pat, 0)
    for s in (-1, 1): m.bx(s * .355, s * .38, 1.03, 2.07, -.03, -.001, 'charcoal', .003)
    for y in (1.035, 2.045): m.bx(-.38, .38, y - .0125, y + .0125, -.03, -.001, 'charcoal', .003)


for _i in range(1, 5):
    def _p(m, i=_i): frame_poster(m, 'poster%d' % i)
    _p.__name__ = 'Poster%d' % _i; asset(**wall)(_p)


@asset(**wall)
def NoticeBoard(m):
    m.bx(-.88, .88, 1.05, 2.05, -.018, -.002, 'notice', 0)
    for s in (-1, 1): m.bx(s * .87, s * .91, 1.02, 2.08, -.032, -.001, 'woodtrim', .005)
    for y in (1.035, 2.065): m.bx(-.91, .91, y - .02, y + .02, -.032, -.001, 'woodtrim', .005)


@asset(**wall)
def WallClock(m):
    m.cyl((0, 2.55, -.002), (0, 2.55, -.04), .19, 'charcoal', 28); m.cyl((0, 2.55, -.038), (0, 2.55, -.044), .172, 'clock', 28)


@asset(**wall)
def Extinguisher(m):
    m.bx(-.02, .02, .55, 1.0, -.03, -.002, 'steel', .004); m.lathe(0, .42, -.11, [(.07, 0), (.08, .015), (.08, .4), (.06, .46), (.025, .49), (.025, .53)], 'red', 14); m.box(0, .66, -.189, .1, .16, .006, 'cream', .001)
    m.box(0, .97, -.12, .03, .05, .05, 'charcoal', .005); m.box(0, 1.01, -.15, .025, .014, .15, 'charcoal', .004, (-15, 0, 0)); m.tube([(.03, .96, -.12), (.1, .9, -.13), (.1, .62, -.14), (.085, .55, -.15)], .011, 'rubber', 6)
    m.bx(-.1, .1, 1.35, 1.55, -.01, -.002, 'red', .002); m.bx(-.03, .03, 1.38, 1.49, -.013, -.009, 'white', 0)


@asset(**wall)
def Radiator(m):
    for i in range(16): m.bx(-.6 + i * .075, -.6 + i * .075 + .055, .16, .74, -.1, -.045, 'white', .012)
    for y in (.2, .7): m.cyl((-.6, y, -.07), (.6, y, -.07), .02, 'white', 8)
    m.cyl((.62, .2, -.07), (.62, 0, -.07), .011, 'chrome', 8); m.cyl((.6, .7, -.07), (.7, .7, -.07), .026, 'white', 10)
    for x in (-.4, .4): m.bx(x - .015, x + .015, .3, .34, -.05, -.001, 'steel', 0)


@asset(ground=False)
def ExitSign(m):                                                   # bloc de secours : mur en z = 0, face vers -Z
    m.bx(-.2, .2, -.09, .09, -.05, -.002, 'white', .008); m.bx(-.185, .185, -.075, .075, -.054, -.049, 'exit', 0)
    m.box(.06, 0, -.056, .13, .022, .003, 'light', 0); m.prism([(-.06, 0), (.0, .045), (.0, -.045)], 'z', -.0575, -.054, 'light')
    m.bx(-.15, -.1, -.05, .05, -.0575, -.054, 'light', 0)


@asset(**wall)
def CoatRack(m):
    m.bx(-.6, .6, 1.62, 1.74, -.025, -.002, 'oak', .006)
    for i in range(6): x = -.5 + i * .2; m.tube([(x, 1.68, -.025), (x, 1.665, -.08), (x, 1.70, -.095)], .008, 'charcoal', 6); m.ball(x, 1.705, -.095, .013, .013, .013, 'charcoal', 8, 4)
    m.prism([(-.4, 1.66), (-.2, 1.66), (-.13, 1.5), (-.15, .85), (-.45, .85), (-.47, 1.5)], 'z', -.17, -.05, 'navy', .03); m.box(-.3, 1.25, -.175, .012, .75, .01, 'steel', 0)
    m.prism([(.2, 1.68), (.4, 1.68), (.45, 1.52), (.43, 1.0), (.17, 1.0), (.15, 1.52)], 'z', -.16, -.05, 'orange', .03)


@asset()
def FilingCabinet(m):
    m.bx(-.23, .23, .02, 1.32, -.6, -.01, 'lightgrey', .008)
    for i in range(4): y = .19 + i * .32; m.box(0, y, -.608, .43, .3, .018, 'lightgrey', .006); m.box(0, y + .06, -.622, .13, .016, .016, 'steel', .004); m.box(0, y + .1, -.619, .1, .035, .004, 'paper', 0)
    potted(m, .02, 1.32, -.3, .9, 'terracotta')


@asset()
def Printer(m):
    m.bx(-.3, .3, 0, .62, -.6, -.02, 'lightgrey', .012)
    for y in (.16, .36): m.box(0, y, -.606, .54, .17, .016, 'plastic', .005); m.box(0, y + .05, -.616, .16, .02, .012, 'charcoal', .003)
    m.bx(-.3, .3, .64, .98, -.6, -.02, 'white', .02); m.bx(-.25, .15, .74, .82, -.612, -.595, 'black', .003); m.box(-.05, .75, -.66, .3, .008, .14, 'paper', 0, (8, 0, 0)); m.bx(-.29, .29, .985, 1.05, -.56, -.03, 'plastic', .012)
    m.box(.21, 1.0, -.64, .16, .015, .1, 'charcoal', .004, (-25, 0, 0)); m.box(.21, 1.01, -.642, .13, .004, .07, 'cyan', 0, (-25, 0, 0))


# ---------- Rue ----------
@asset(smooth=40)
def BenchPark(m):                                                  # 2,2 m le long de Z, dossier côté +X
    for z in (-.85, .85):
        m.tube([(-.24, 0, z), (-.2, .4, z), (.2, .4, z), (.24, 0, z)], .02, 'charcoal', 6); m.tube([(.2, .4, z), (.3, .85, z)], .02, 'charcoal', 6); m.tube([(-.2, .4, z), (-.2, .62, z), (.24, .62, z)], .016, 'charcoal', 6)
    for i in range(4): m.box(-.2 + i * .125, .43, 0, .105, .03, 2.2, 'oak', .008)
    for i in range(3): m.box(.225 + i * .026, .55 + i * .125, 0, .025, .1, 2.2, 'oak', .008, (0, 0, -13))


@asset(smooth=45, reach=.8)
def LampPost(m):                                                   # 4,6 m, crosse vers -Z
    m.lathe(0, 0, 0, [(.14, 0), (.14, .06), (.1, .12), (.09, .5), (.06, .58), (.05, 4.2)], 'charcoal', 12)
    m.tube([(0, 4.1, 0), (0, 4.45, -.05), (0, 4.58, -.3), (0, 4.6, -.9)], .035, 'charcoal', 8); m.box(0, 4.58, -1.1, .28, .08, .62, 'charcoal', .03); m.box(0, 4.535, -1.1, .2, .015, .48, 'light', 0)
    m.box(0, 1.1, -.06, .1, .22, .02, 'steeldark', .004)


@asset()
def StreetSign(m):                                                 # plaque 2,4 x 0,45 à 2,55 m
    for x in (-.8, .8): m.cyl((x, 0, 0), (x, 2.85, 0), .035, 'charcoal', 10); m.ball(x, 2.87, 0, .045, .045, .045, 'charcoal', 10, 6); m.cyl((x, 0, 0), (x, .05, 0), .08, 'charcoal', 12)
    m.box(0, 2.55, 0, 2.4, .45, .03, 'accent', .006)
    for s in (-1, 1): m.bx(-1.2, 1.2, 2.55 + s * .225 - .015, 2.55 + s * .225 + .015, -.025, .025, 'exit' if False else 'white', .004); m.bx(s * 1.185, s * 1.215, 2.325, 2.775, -.025, .025, 'white', .004)


@asset(smooth=45)
def Bicycle(m):                                                    # roues le long de X, 1,75 m
    R = .335; fr, rr = (.53, R, 0), (-.53, R, 0)
    for (x, y, z) in (fr, rr):
        m.tube([(x + R * .955 * math.cos(a * math.tau / 24), y + R * .955 * math.sin(a * math.tau / 24), 0) for a in range(24)], .017, 'rubber', 6, True)
        m.tube([(x + R * .89 * math.cos(a * math.tau / 24), y + R * .89 * math.sin(a * math.tau / 24), 0) for a in range(24)], .009, 'steel', 5, True)
        m.cyl((x, y, -.045), (x, y, .045), .022, 'steel', 8)
        for a in range(10): m.cyl((x, y, .02 * (-1) ** a), (x + R * .88 * math.cos(a * math.tau / 10), y + R * .88 * math.sin(a * math.tau / 10), 0), .0022, 'steel', 3)
    bb, st, hd, hb = (-.08, .28, 0), (-.2, .72, 0), (.36, .8, 0), (.39, .66, 0)
    for a, b in ((bb, st), (st, hd), (bb, hb)): m.cyl(a, b, .017, 'red', 8)
    for z in (-.05, .05): m.cyl((rr[0], rr[1], z), (st[0] - .0, st[1] - .04, z * .3), .009, 'red', 6); m.cyl((rr[0], rr[1], z), (bb[0], bb[1], z * .5), .009, 'red', 6); m.cyl((fr[0], fr[1], z), (hb[0], hb[1], z * .5), .011, 'steel', 6)
    m.cyl(hb, (.35, .9, 0), .019, 'red', 8); m.cyl(st, (-.225, .86, 0), .012, 'steel', 8); m.cushion(-.24, .885, 0, .27, .05, .14, 'leather', .02)
    m.tube([(.25, .96, -.29), (.33, .97, -.2), (.37, .93, 0), (.33, .97, .2), (.25, .96, .29)], .011, 'steel', 8)
    for z in (-1, 1): m.cyl((.25, .96, z * .29), (.17, .955, z * .3), .016, 'leather', 8)
    m.cyl((bb[0], bb[1], .05), (bb[0], bb[1], .058), .09, 'steel', 16)
    for s in (-1, 1): m.cyl((bb[0], bb[1], s * .07), (bb[0] + s * .1, bb[1] - s * .13, s * .08), .009, 'steel', 6); m.box(bb[0] + s * .1, bb[1] - s * .13, s * .13, .09, .02, .08, 'black', .004)
    m.box(-.5, .74, 0, .36, .015, .13, 'charcoal', .004); m.cyl((-.62, .73, .05), (-.55, .36, .05), .006, 'charcoal', 5); m.box(-.7, .7, 0, .02, .04, .05, 'ledred', .005); m.box(.44, .8, 0, .04, .05, .05, 'light', .01)
    m.tube([(-.3, .3, -.05), (-.35, .0, -.17)], .009, 'steel', 6)


@asset(smooth=30, reach=1.2)
def StreetTree(m):                                                 # 5,5 m, fosse et grille au sol
    m.box(0, .01, 0, 1.3, .02, 1.3, 'steeldark', .004); m.box(0, .016, 0, .9, .02, .9, 'soil', 0)
    m.tube([(0, 0, 0), (.03, .8, .02), (-.03, 1.7, 0), (.02, 2.7, .03)], .1, 'trunk', 8)
    for a, y, L in ((20, 2.1, 1.0), (140, 2.3, .95), (260, 2.2, 1.0)): c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); m.tube([(0, y, 0), (c * L * .5, y + .5, s * L * .5), (c * L, y + 1.1, s * L)], .045, 'trunk', 6)
    for x, y, z, r, c in ((0, 4.2, 0, 1.15, 'leafB'), (.85, 3.6, .3, .8, 'leafA'), (-.75, 3.7, .55, .82, 'leafA'), (-.15, 3.6, -.9, .82, 'leafB'), (.25, 4.95, .1, .75, 'leafC'), (.5, 4.3, -.65, .7, 'leafC'), (-.65, 4.5, -.25, .72, 'leafA')): m.rock(x, y, z, r, c, .15, 2)


def car(m, col):                                                   # 4,2 m le long de X, avant vers +X
    def sect(pts, z0, z1, c, b=.03): m.prism(pts, 'z', z0, z1, c, b)
    sect([(-2.05, .32), (2.05, .32), (2.1, .55), (2.0, .78), (1.05, .9), (-1.75, .95), (-2.08, .85), (-2.1, .5)], -.86, .86, col, .07)
    sect([(1.0, .88), (.35, 1.38), (-1.05, 1.42), (-1.75, .93)], -.72, .72, 'glassdark', .06)
    sect([(.36, 1.36), (-1.04, 1.40), (-1.08, 1.45), (-.9, 1.47), (.2, 1.44)], -.69, .69, col, .03)
    for s in (-1, 1):
        for a, b in (((.99, .89), (.36, 1.38)), ((-1.74, .94), (-1.06, 1.43)), ((-.33, .92), (-.33, 1.42))): m.cyl((a[0], a[1], s * .725), (b[0], b[1], s * .675), .028, col, 6)
        for x in (1.3, -1.3):
            m.cyl((x, .33, s * .70), (x, .33, s * .875), .375, 'rubber', 18); m.cyl((x, .33, s * .72), (x, .33, s * .895), .32, 'rubber', 18); m.cyl((x, .33, s * .86), (x, .33, s * .905), .2, 'steel', 12)
            for k in range(5): a = k * math.tau / 5; m.box(x + .1 * math.cos(a), .33 + .1 * math.sin(a), s * .907, .15, .035, .012, 'chrome', .003, (0, 0, math.degrees(a)))
        m.box(2.03, .68, s * .62, .12, .13, .34, 'light', .03); m.box(-2.06, .75, s * .65, .08, .14, .3, 'ledred', .02); m.box(.72, .98, s * .92, .1, .1, .16, col, .03)
        for x in (.25, -.75): m.box(x - .3, .8, s * .875, .16, .025, .02, 'chrome', .005)
        m.box(-.34, .62, s * .872, .012, .5, .006, 'black', 0); m.box(.62, .62, s * .872, .012, .46, .006, 'black', 0)
    m.box(2.09, .47, 0, .05, .16, 1.1, 'black', .01); m.box(2.12, .47, 0, .012, .11, .46, 'white', .002); m.box(-2.12, .6, 0, .012, .11, .46, 'white', .002)
    m.box(0, .3, 0, 2.0, .1, 1.7, 'black', .02)


@asset(smooth=30)
def CarRed(m): car(m, 'carred')
@asset(smooth=30)
def CarBlue(m): car(m, 'carblue')
@asset(smooth=30)
def CarGrey(m): car(m, 'cargrey')


@asset()
def EntrancePortal(m):                                             # passage de 6 m x 3,2 m dans la façade, extérieur vers -Z
    for s in (-1, 1): m.bx(s * 3.0, s * 3.3, 0, 3.3, -.42, .02, 'charcoal', .015); m.bx(s * 2.965, s * 3.0, 0, 3.2, -.4, .1, 'steel', .005); m.bx(s * 3.12, s * 3.18, .3, 3.0, -.428, -.418, 'cyan', 0)
    m.bx(-4.0, 4.0, 3.2, 3.36, -1.7, .02, 'charcoal', .02); m.bx(-3.9, 3.9, 3.19, 3.202, -1.6, -.1, 'whitewood', 0)
    for x in (-2.4, -.8, .8, 2.4): m.cyl((x, 3.196, -.85), (x, 3.18, -.85), .1, 'light', 14)
    m.bx(-3, 3, .0, .018, -.1, .1, 'steel', .003); m.bx(-2.2, 2.2, .012, .03, .35, 1.75, 'rubber', .004); m.bx(-2.1, 2.1, .02, .032, .45, 1.65, 'weavedark', 0)


@asset(wall=True, ground=True)
def FacadeBay(m):                                                  # travée de 4 m, 3,4 m de haut, plaquée sur la façade (z = 0), extérieur vers -Z
    m.bx(-2, 2, 0, .35, -.09, 0, 'stonedark', .01); m.bx(-2, 2, .35, 3.4, -.05, 0, 'brickwall', 0); m.bx(-2, 2, 3.28, 3.42, -.13, 0, 'stone', .015)
    m.bx(-1.3, 1.3, .85, 2.75, -.06, -.045, 'glassdark', 0); m.bx(-1.42, 1.42, .74, .85, -.16, -.03, 'stone', .012); m.bx(-1.42, 1.42, 2.75, 2.95, -.11, -.03, 'stone', .01)
    for x in (-1.3, -.43, .43, 1.3): m.bx(x - .04, x + .04, .85, 2.75, -.1, -.045, 'charcoal', .006)
    for y in (.87, 2.1, 2.73): m.bx(-1.3, 1.3, y - .025, y + .025, -.09, -.045, 'charcoal', .005)
    m.bx(-2.0, -1.86, .35, 3.28, -.09, 0, 'stone', .01); m.bx(1.86, 2.0, .35, 3.28, -.09, 0, 'stone', .01)


@asset(wall=True, ground=False)
def FacadeUpper(m):                                                # travée de 4 m : les quatre étages au-dessus de FacadeBay, corniche comprise
    for f in range(4):
        y = 3.42 + f * 3.4
        m.bx(-2, 2, y, y + 3.4, -.05, 0, 'brickwall', 0); m.bx(-2, 2, y + 3.26, y + 3.4, -.11, 0, 'stone', .015)
        a, b = y + .75, y + 2.65
        m.bx(-1.3, 1.3, a, b, -.06, -.045, 'glassblue' if f % 2 else 'glassdark', 0); m.bx(-1.42, 1.42, a - .11, a, -.16, -.03, 'stone', .012); m.bx(-1.42, 1.42, b, b + .2, -.11, -.03, 'stone', .01)
        for x in (-1.3, -.43, .43, 1.3): m.bx(x - .04, x + .04, a, b, -.1, -.045, 'charcoal', 0)
        for h in (a + .02, a + 1.25, b - .02): m.bx(-1.3, 1.3, h - .025, h + .025, -.09, -.045, 'charcoal', 0)
        for s in (-1, 1): m.bx(s * 1.86, s * 2.0, y, y + 3.26, -.09, 0, 'stone', .01)
    m.bx(-2, 2, 17.02, 17.3, -.3, .1, 'stone', .02); m.bx(-2, 2, 17.3, 17.95, -.12, .1, 'brickdark', 0); m.bx(-2, 2, 17.95, 18.05, -.2, .16, 'stonedark', .015)


# ---------- Immeubles (façade vers +Z, origine au milieu au sol) ----------
def house(m, x0, w, floors, wallc, trim, d=9, shop=None, awn='red', roof='mansard', shutter=None, fh=3.0, z=0):
    """Maison de ville lilloise : rez-de-chaussée commercial, étages, corniche, toit."""
    x1 = x0 + w; gh = 3.6; H = gh + floors * fh; cx = (x0 + x1) / 2
    m.bx(x0, x1, 0, H, z - d, z, trim, 0)
    # habillage de façade par panneaux (motif de brique à la bonne échelle)
    if wallc.startswith('brick'):
        nx = max(1, round(w / 2)); ny = round((H - gh) / 1.5)
        for i in range(nx):
            for j in range(ny): m.quad([(x0 + w * i / nx, gh + (H - gh) * j / ny, z + .02), (x0 + w * (i + 1) / nx, gh + (H - gh) * j / ny, z + .02), (x0 + w * (i + 1) / nx, gh + (H - gh) * (j + 1) / ny, z + .02), (x0 + w * i / nx, gh + (H - gh) * (j + 1) / ny, z + .02)], wallc, True)
    else: m.bx(x0, x1, gh, H, z, z + .02, wallc, 0)
    n = max(2, round(w / 2.3)); ww = 1.15
    for f in range(floors):
        y = gh + f * fh + .75; h = 1.75
        for i in range(n):
            x = x0 + w * (i + .5) / n
            m.bx(x - ww / 2 - .14, x + ww / 2 + .14, y - .12, y + h + .16, z, z + .07, trim, .015); m.bx(x - ww / 2, x + ww / 2, y, y + h, z + .05, z + .08, 'glasswarm' if (f * 3 + i * 5) % 7 == 0 else 'glassblue' if (f + i) % 3 else 'glassdark', 0)
            m.bx(x - .03, x + .03, y, y + h, z + .07, z + .11, 'white', 0); m.bx(x - ww / 2, x + ww / 2, y + h * .66, y + h * .66 + .05, z + .07, z + .11, 'white', 0); m.bx(x - ww / 2 - .2, x + ww / 2 + .2, y - .16, y - .06, z, z + .2, trim, .015)
            if shutter:
                for s in (-1, 1): m.bx(x + s * (ww / 2 + .03), x + s * (ww / 2 + .5), y, y + h, z + .06, z + .11, shutter, .01); [m.bx(x + s * (ww / 2 + .08), x + s * (ww / 2 + .45), y + .15 + k * .3, y + .19 + k * .3, z + .11, z + .125, 'charcoal', 0) for k in range(5)]
            if (f == 0 and i % 2 == 0) and not shutter:
                m.bx(x - .75, x + .75, y - .1, y - .04, z, z + .5, trim, .01); m.bx(x - .75, x + .75, y + .78, y + .83, z + .46, z + .5, 'charcoal', 0)
                for k in range(11): m.bx(x - .74 + k * .147, x - .725 + k * .147, y - .05, y + .8, z + .47, z + .485, 'charcoal', 0)
                m.rock(x - .35, y + .05, z + .32, .17, 'leafA', .2); m.rock(x + .3, y + .05, z + .32, .17, 'leafB', .2)
    for y, o, t in ((gh - .12, .16, .24), (H - .15, .3, .3), (H - .32, .16, .18)): m.bx(x0, x1, y - t / 2, y + t / 2, z - .02, z + o, trim, .03)
    # rez-de-chaussée
    c = shop or 'charcoal'; m.bx(x0 + .15, x1 - .15, 0, 3.3, z, z + .1, c, .02); m.bx(x0 + .25, x1 - .25, 2.6, 3.2, z + .08, z + .16, c, .02)
    dx = x1 - 1.0; m.bx(x0 + .4, dx - .75, .6, 2.5, z + .09, z + .12, 'glasswarm' if shop else 'glassdark', 0); m.bx(dx - .5, dx + .5, .05, 2.45, z + .09, z + .13, 'glassdark', 0)
    for X in (x0 + .4, (x0 + .4 + dx - .75) / 2, dx - .75): m.bx(X - .04, X + .04, .6, 2.5, z + .1, z + .16, c, .008)
    for X in (dx - .5, dx + .5): m.bx(X - .05, X + .05, 0, 2.5, z + .1, z + .18, c, .008)
    m.cyl((dx - .38, .95, z + .2), (dx - .38, 1.35, z + .2), .02, 'brass', 8); m.bx(x0 + .3, dx - .65, .4, .6, z + .1, z + .22, trim, .02)
    if shop:
        k = 8; X0, X1 = x0 + .3, dx - .65
        for i in range(k):
            a, b = X0 + (X1 - X0) * i / k, X0 + (X1 - X0) * (i + 1) / k; cc = awn if i % 2 else 'white'
            m.add([(a, 2.62, z + .12), (b, 2.62, z + .12), (b, 2.2, z + 1.15), (a, 2.2, z + 1.15), (a, 2.0, z + 1.16), (b, 2.0, z + 1.16)], [(0, 1, 2, 3), (3, 2, 5, 4)], cc, False, True)
        for q in range(3): m.box(X0 + (X1 - X0) * (q + .5) / 3, .72, z + .14, .5, .2, .04, ('orange', 'green', 'yellow')[q], .02)
    # toit
    if roof == 'mansard':
        h2 = 2.4; m.add([(x0, H, z), (x1, H, z), (x1, H, z - d), (x0, H, z - d), (x0 + .1, H + h2, z - 1.0), (x1 - .1, H + h2, z - 1.0), (x1 - .1, H + h2, z - d + 1), (x0 + .1, H + h2, z - d + 1)], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7), (0, 1, 2, 3)], 'roof')
        for i in range(max(1, n - 1)):
            x = x0 + w * (i + 1) / n; m.bx(x - .55, x + .55, H + .3, H + 1.75, z - 1.1, z - .1, trim, .03); m.bx(x - .38, x + .38, H + .5, H + 1.5, z - .11, z - .07, 'glassblue', 0); m.bx(x - .02, x + .02, H + .5, H + 1.5, z - .08, z - .04, 'white', 0)
            m.prism([(x - .7, H + 1.72), (x + .7, H + 1.72), (x, H + 2.2)], 'z', z - 1.3, z, 'slate')
        top = H + h2
    elif roof == 'gable':                                          # pignon à gradins flamand
        for i in range(5): t = w / 2 * (1 - i / 5); m.bx(cx - t, cx + t, H + i * .6 - .01, H + (i + 1) * .6, z - .45, z, wallc if not wallc.startswith('brick') else 'brick', 0); m.bx(cx - t - .05, cx + t + .05, H + (i + 1) * .6, H + (i + 1) * .6 + .1, z - .5, z + .06, trim, .02)
        m.cyl((cx, H + 1.0, z - .02), (cx, H + 1.0, z + .06), .5, trim, 20); m.cyl((cx, H + 1.0, z + .05), (cx, H + 1.0, z + .08), .38, 'glassblue', 20)
        m.prism([(x0, H), (x1, H), (cx, H + 2.7)], 'z', z - d, z - .4, 'roof'); top = H + 2.6
    else:
        m.bx(x0 - .02, x1 + .02, H, H + .5, z - d, z + .05, trim, .03); m.bx(x0 + .3, x1 - .3, H + .49, H + .52, z - d + .3, z - .3, 'concretedark', 0); m.box(cx, H + .9, z - 4, 2, .9, 1.6, 'steeldark', .03); top = H + .4
    m.bx(x0 + .5, x0 + 1.3, top - 1.5, top + 1.0, z - d / 2 - .4, z - d / 2 + .4, 'brick', .02)
    for k in (-.18, .18): m.cyl((x0 + .9 + k, top + 1.0, z - d / 2), (x0 + .9 + k, top + 1.35, z - d / 2), .11, 'terracotta', 10)


city = dict(reach=1.2, ao=.55)


@asset(**city)
def BuildingA(m): house(m, -9, 6, 2, 'brickred', 'stone', shop='teal', awn='teal', roof='gable'); house(m, -3, 6.5, 3, 'render', 'white', shutter='renderblue'); house(m, 3.5, 5.5, 2, 'brickwall', 'stone', shop='reddark', awn='red')


@asset(**city)
def BuildingB(m): house(m, -10, 7, 3, 'brickwall', 'cream', shop='greendark', awn='green'); house(m, -3, 6, 2, 'renderblue', 'white', shutter='navy', roof='gable'); house(m, 3, 7, 3, 'brickred', 'stone', shop='navy', awn='blue')


@asset(**city)
def BuildingC(m): house(m, -9, 5.5, 2, 'render', 'stone', shop='orange', awn='orange', roof='gable'); house(m, -3.5, 7, 3, 'brickred', 'cream'); house(m, 3.5, 5.5, 2, 'brickwall', 'white', shutter='greendark', roof='gable')


@asset(**city)
def BuildingD(m): house(m, -10, 10, 3, 'renderblue', 'white', roof='flat'); house(m, 0, 6, 2, 'brickwall', 'stone', shop='navy', awn='yellow'); house(m, 6, 5, 2, 'render', 'stone', shutter='teal', roof='gable')
