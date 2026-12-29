"""Mobilier de bureau, salles de cours, amphi, portes, fenêtres, escaliers, ascenseur, toilettes."""
import math
from campus_lib import Model, rrect

A = {}


def asset(**kw):
    def deco(f):
        def make(name=f.__name__):
            m = Model(name, **kw); f(m); return m.finish()
        A[f.__name__] = make
        return f
    return deco


wall = dict(ground=False, wall=True)

# ---------- Bureaux (1,87 x 1,02 m, plateau à 0,76 m) : la personne est assise côté -Z et regarde vers +Z ----------
W, D, H = 1.872, 1.0, .76


def metal_legs(m, w, d, h, col='charcoal', r=.022, inset=.07):
    for s in (-1, 1):
        x = s * (w / 2 - inset)
        m.box(x, .02, 0, .05, .03, d - .12, col, .008)
        for z in (-d / 2 + .12, d / 2 - .12): m.box(x, h / 2, z, .045, h - .02, .045, col, .006)
        m.box(x, h - .025, 0, .045, .03, d - .2, col, .006)
        for z in (-d / 2 + .1, d / 2 - .1): m.cyl((x, 0, z), (x, .012, z), .025, 'rubber', 8)


@asset()
def DeskStudent(m):
    m.box(0, H - .016, 0, W - .006, .032, D, 'whitewood', .007)
    m.box(0, H - .040, 0, W - .03, .014, D - .03, 'oak', .003)
    metal_legs(m, W, D, H - .045)
    m.box(0, H - .085, D / 2 - .14, W - .2, .05, .03, 'charcoal', .005)
    m.box(0, .5, D / 2 - .13, W - .2, .34, .018, 'bluelight', .005)                       # voile de fond
    m.cyl((.62, H - .002, .36), (.62, H + .004, .36), .035, 'charcoal', 12)               # passe-câbles
    m.box(0, H - .1, D / 2 - .24, .9, .05, .1, 'darkgrey', .008)                          # goulotte
    m.box(.72, .27, .12, .17, .4, .42, 'black', .012); m.box(.72, .27, -.095, .14, .36, .012, 'charcoal', .004)   # unité centrale
    m.box(.72, .4, -.103, .1, .012, .006, 'steeldark', .001); m.box(.69, .43, -.103, .012, .012, .006, 'cyan', .001)
    for y in (.16, .18, .2, .22): m.box(.72, y, -.102, .1, .006, .004, 'steeldark', 0)
    m.box(.72, .035, .12, .2, .02, .36, 'charcoal', .004)


def pedestal(m, x, col, front, z=0.0):
    m.box(x, .36, z, .42, .64, .78, col, .008); m.box(x, .02, z, .38, .04, .74, 'charcoal', .004)
    for y, h in ((.58, .16), (.40, .16), (.18, .24)):
        m.box(x, y, z - .395, .4, h, .018, front, .006); m.box(x, y + h / 2 - .035, z - .413, .14, .014, .02, 'steel', .004)


@asset()
def DeskTeacher(m):
    m.box(0, H - .02, 0, W, .04, D, 'walnut', .008); m.box(0, H - .048, 0, W - .04, .016, D - .04, 'charcoal', .003)
    pedestal(m, .66, 'charcoal', 'walnut', .03)
    m.box(-.88, .36, 0, .05, .70, D - .1, 'charcoal', .008)
    m.box(-.1, .42, D / 2 - .1, 1.5, .56, .025, 'walnut', .006)                           # façade
    for x in (-.55, -.1, .35): m.box(x, .42, D / 2 - .082, .012, .52, .01, 'charcoal', 0)
    # portable, dossier, gobelet à crayons, tasse
    m.box(-.1, H + .009, -.1, .36, .016, .25, 'steel', .005); m.box(-.1, H + .018, -.13, .31, .004, .13, 'keys', 0)
    m.box(-.1, H + .125, .065, .36, .235, .012, 'steel', .004, (12, 0, 0)); m.box(-.1, H + .125, .058, .335, .205, .004, 'screen', 0, (12, 0, 0))
    m.box(.42, H + .008, -.12, .23, .014, .31, 'blue', .003, (0, 12, 0)); m.box(.42, H + .017, -.12, .21, .004, .29, 'paper', 0, (0, 12, 0))
    m.lathe(.72, H, .2, [(.035, 0), (.04, .1), (.034, .1), (.03, .01)], 'charcoal', 12)
    for i, c in enumerate(('blue', 'red', 'yellow')): m.cyl((.72 + .01 * i - .01, H + .01, .2), (.73 + .02 * (i - 1), H + .16, .2 + .015 * (i - 1)), .005, c, 6)
    mug(m, -.6, H, -.2, 'accent')
    m.box(-.62, H + .02, .2, .22, .035, .3, 'bluedark', .004, (0, -8, 0)); m.box(-.61, H + .055, .2, .2, .03, .27, 'reddark', .004, (0, 6, 0))


def mug(m, x, y, z, c, r=.038):
    m.lathe(x, y, z, [(r * .85, 0), (r, .01), (r, .09), (r * .85, .09), (r * .8, .07)], c, 12)
    m.cyl((x, y + .068, z), (x, y + .072, z), r * .82, 'trunkdark', 10)
    m.tube([(x + r * .9, y + .075, z), (x + r * 1.7, y + .068, z), (x + r * 1.7, y + .032, z), (x + r * .9, y + .022, z)], .006, c, 6)


@asset()
def DeskOffice(m):
    m.box(0, H - .018, 0, W, .036, D, 'oak', .008); m.box(0, H - .044, 0, W - .04, .016, D - .04, 'white', .003)
    pedestal(m, .66, 'white', 'blue', .03)
    metal_legs_one(m, -W / 2 + .08)
    m.box(0, H + .17, D / 2 - .03, W - .1, .34, .03, 'weaveblue', .01); m.box(0, H + .345, D / 2 - .03, W - .08, .016, .036, 'alu', .004)   # écran acoustique
    m.box(-.1, .45, D / 2 - .12, 1.4, .4, .02, 'white', .005)
    # écran, clavier, souris, téléphone, bannette, plante, tasse
    m.box(-.1, H + .008, .24, .24, .014, .18, 'charcoal', .004); m.box(-.1, H + .12, .27, .04, .22, .025, 'charcoal', .004)
    m.box(-.1, H + .34, .235, .62, .37, .026, 'black', .008); m.box(-.1, H + .345, .2205, .59, .335, .003, 'screen', 0)
    keyboard(m, -.1, H, -.2); mouse(m, .2, H, -.2)
    m.box(.62, H + .02, .2, .17, .035, .2, 'charcoal', .008, (-8, 0, 0)); m.box(.57, H + .05, .2, .045, .03, .2, 'black', .01); m.box(.65, H + .044, .2, .07, .008, .09, 'keys', 0, (-8, 0, 0))
    for y in (0, .06): m.bx(-.8, -.52, H + y, H + y + .008, .1, .42, 'plastic', .002); m.bx(-.8, -.79, H + y, H + y + .05, .1, .42, 'plastic', .002); m.bx(-.53, -.52, H + y, H + y + .05, .1, .42, 'plastic', .002)
    m.box(-.66, H + .02, .26, .21, .02, .29, 'paper', .002); m.box(-.66, H + .078, .26, .21, .016, .29, 'paper', .002)
    mug(m, .42, H, -.05, 'red')


def metal_legs_one(m, x):
    m.box(x, .02, 0, .05, .03, D - .12, 'charcoal', .008); m.box(x, .36, 0, .045, .68, .07, 'charcoal', .008)


def keyboard(m, x, y, z):
    m.box(x, y + .011, z, .44, .018, .15, 'black', .005, (-3, 0, 0)); m.box(x, y + .0215, z, .42, .004, .13, 'keys', 0, (-3, 0, 0))


def mouse(m, x, y, z):
    m.box(x, y + .0015, z, .22, .003, .2, 'navy', .001); m.ball(x, y + .012, z, .031, .02, .052, 'black', 10, 6); m.box(x, y + .03, z + .025, .006, .008, .016, 'cyan', .002)


# Poste de travail posé sur le bureau d'élève : origine au milieu du plateau
def workstation(m):
    keyboard(m, 0, 0, -.2); mouse(m, .36, 0, -.2)


@asset()
def DeskSetA(m):
    workstation(m)
    m.box(-.52, .008, -.16, .21, .014, .29, 'blue', .003, (0, -10, 0)); m.box(-.52, .0165, -.16, .19, .003, .27, 'paper', 0, (0, -10, 0))
    m.cyl((-.38, .008, -.28), (-.36, .008, -.13), .005, 'red', 6)
    mug(m, .7, 0, .1, 'white')


@asset()
def DeskSetB(m):
    workstation(m)
    m.box(-.55, .016, -.05, .2, .03, .28, 'reddark', .004, (0, 8, 0)); m.box(-.55, .046, -.05, .19, .026, .26, 'teal', .004, (0, -6, 0)); m.box(-.55, .068, -.06, .16, .014, .23, 'yellow', .003, (0, 14, 0))
    m.lathe(.68, 0, .12, [(.03, 0), (.033, .01), (.033, .15), (.016, .19), (.016, .215), (.002, .215)], 'glassblue', 12); m.cyl((.68, .21, .12), (.68, .235, .12), .018, 'blue', 10)


@asset()
def DeskSetC(m):
    workstation(m)
    # casque audio + gobelet + feuilles
    m.tube([(-.62, .02, .02), (-.625, .1, .02), (-.58, .165, .02), (-.52, .165, .02), (-.475, .1, .02), (-.48, .02, .02)], .009, 'charcoal', 6)
    for x in (-.61, -.49): m.cyl((x - .018, .045, .02), (x + .018, .045, .02), .042, 'leather', 12)
    m.box(-.5, .003, -.24, .21, .004, .29, 'paper', .001, (0, 7, 0)); m.box(-.47, .007, -.22, .21, .004, .29, 'paper', .001, (0, -5, 0))
    m.lathe(.66, 0, .06, [(.026, 0), (.037, .1), (.032, .1), (.024, .01)], 'white', 12); m.cyl((.66, .1, .06), (.66, .112, .06), .039, 'charcoal', 12); m.cyl((.66, .035, .06), (.66, .075, .06), .0365, 'kraft', 12, .0385)


# Écran de PC : image de 0,587 x 0,33 m centrée à (0 ; 0,34 ; -0,03), vue depuis -Z
@asset(ground=True)
def Monitor(m):
    m.prism(rrect(.26, .18, .03), 'y', 0, .014, 'charcoal', .003)
    m.box(0, .13, .035, .055, .25, .02, 'steeldark', .005); m.box(0, .25, .02, .1, .1, .05, 'charcoal', .008)
    m.box(0, .34, -.004, .612, .356, .036, 'charcoal', .008); m.box(0, .34, .02, .44, .24, .03, 'black', .012)
    m.bx(-.2935, .2935, .175, .505, -.0265, -.02, 'screen', 0)
    for x0, x1, y0, y1 in ((-.31, .31, .505, .517), (-.31, .31, .152, .175), (-.31, -.2935, .175, .505), (.2935, .31, .175, .505)): m.bx(x0, x1, y0, y1, -.034, -.004, 'black', .002)
    m.box(.27, .163, -.035, .012, .004, .003, 'cyan', 0); m.box(0, .163, -.035, .05, .005, .002, 'steel', 0)
    for i in range(5): m.box(0, .28 + .03 * i, .0355, .3, .006, .003, 'rubber', 0)


# ---------- Chaises : assise à 0,48 m, on regarde vers +Z ----------
def star_base(m, y=.10, r=.29, col='charcoal', wheel='rubber'):
    for i in range(5):
        a = math.radians(72 * i + 90); c, s = math.cos(a), math.sin(a)
        m.box(c * r * .52, y - .012, s * r * .52, r * .98, .032, .046, col, .01, (0, -math.degrees(a), -4))
        px, pz = c * r, s * r
        m.cyl((px, .05, pz), (px, .1, pz), .011, 'steel', 6)
        for k in (-.016, .016): m.cyl((px - s * (k - .009), .028, pz + c * (k - .009)), (px - s * (k + .009), .028, pz + c * (k + .009)), .028, wheel, 10)
    m.cyl((0, y - .03, 0), (0, y + .04, 0), .04, col, 12)
    m.cyl((0, y, 0), (0, .3, 0), .028, col, 10); m.cyl((0, .28, 0), (0, .42, 0), .017, 'chrome', 10)


def shell(m, x, y, z, w, h, t, col, curve=.05, rot=0, n=6, back=None):
    """Dossier galbé arrondi (face vers +Z)."""
    out = rrect(w, h, min(w, h) * .22, 4)
    def P(p, d): return (p[0], p[1], d + curve * (p[0] / (w / 2)) ** 2)
    k = len(out); ins = [(a * .93, b * .94) for a, b in out]
    vs = [P(p, t / 2) for p in ins] + [P(p, t * .2) for p in out] + [P(p, -t * .3) for p in out] + [P(p, -t / 2) for p in ins]
    vs += [(0, h * .02, t / 2 - .0), (0, h * .02, -t / 2)]
    fs = [(j * k + i, j * k + (i + 1) % k, (j + 1) * k + (i + 1) % k, (j + 1) * k + i) for j in range(3) for i in range(k)]
    fs += [(i, (i + 1) % k, 4 * k) for i in range(k)] + [(3 * k + i, 3 * k + (i + 1) % k, 4 * k + 1) for i in range(k)]
    with m.at((x, y, z), (rot, 0, 0)): m.add(vs, fs, col)


@asset(smooth=50)
def ChairTask(m):
    star_base(m)
    m.box(0, .41, 0, .22, .035, .26, 'charcoal', .01); m.cyl((.1, .405, .02), (.26, .4, .02), .007, 'charcoal', 6); m.box(.27, .4, .02, .05, .014, .024, 'black', .005)
    m.cushion(0, .455, .02, .48, .065, .47, 'weaveblue', .028); m.box(0, .422, .02, .45, .02, .44, 'charcoal', .008)
    m.box(0, .56, -.255, .06, .34, .022, 'charcoal', .008, (-6, 0, 0)); m.box(0, .41, -.17, .06, .022, .18, 'charcoal', .006)
    shell(m, 0, .80, -.245, .45, .46, .06, 'weaveblue', .05, -8); shell(m, 0, .80, -.268, .42, .43, .04, 'charcoal', .045, -8)
    for s in (-1, 1):
        m.box(s * .19, .415, -.02, .16, .018, .05, 'charcoal', .005); m.box(s * .265, .53, -.02, .025, .24, .05, 'charcoal', .008); m.cushion(s * .265, .66, .02, .07, .028, .25, 'rubber', .012)


@asset(smooth=50)
def ChairVisitor(m):
    r = .0115
    for s in (-1, 1):
        x = s * .225
        m.tube([(x, .012, .23), (x, .43, .2), (x, .445, .18), (x, .445, -.17), (x * 1.0, .47, -.2), (x * .95, .84, -.275)], r, 'chrome', 8)
        m.tube([(x, .012, -.27), (x, .43, -.14)], r, 'chrome', 8)
        for z in (.23, -.27): m.cyl((x, 0, z), (x, .02, z), .016, 'rubber', 8)
    m.cyl((-.225, .43, .19), (.225, .43, .19), r * .9, 'chrome', 8); m.cyl((-.225, .43, -.14), (.225, .43, -.14), r * .9, 'chrome', 8)
    m.cushion(0, .462, .01, .46, .045, .43, 'weavegrey', .02); m.box(0, .438, .01, .43, .012, .4, 'charcoal', .004)
    shell(m, 0, .74, -.25, .44, .3, .045, 'weavegrey', .04, -10); shell(m, 0, .74, -.268, .42, .28, .025, 'charcoal', .037, -10)


@asset(smooth=50)
def ChairExecutive(m):
    star_base(m, r=.31, col='steel')
    m.box(0, .405, 0, .26, .04, .3, 'charcoal', .01)
    m.cushion(0, .45, .02, .52, .085, .5, 'leather', .035); m.cushion(0, .475, .03, .4, .05, .4, 'leather', .022)
    with m.at((0, .47, -.22), (-9, 0, 0)):
        m.cushion(0, .36, -.01, .5, .7, .085, 'leather', .038)
        for y in (.17, .36, .53): m.cushion(0, y, .035, .4, .165, .05, 'leather', .022)
        m.cushion(0, .65, .04, .34, .13, .07, 'leather', .03)
    for s in (-1, 1):
        m.tube([(s * .2, .41, .06), (s * .29, .42, .08), (s * .3, .62, .1), (s * .3, .665, .02), (s * .3, .66, -.18), (s * .25, .64, -.25)], .013, 'steel', 8)
        m.cushion(s * .3, .682, .0, .06, .035, .27, 'leather', .015)


# ---------- Tableaux, estrade, amphi ----------
@asset(**wall)
def Blackboard(m):
    w, h = 6.0, 1.5
    m.box(0, 1.45, -.02, w - .04, h - .04, .03, 'board', 0)
    for y in (.72, 2.18): m.box(0, y, -.035, w, .05, .062, 'alu', .008)
    for x in (-w / 2 + .025, w / 2 - .025, -1.62, 1.62): m.box(x, 1.45, -.034, .05 if abs(x) > 2 else .025, h, .058, 'alu', .006)
    m.box(0, .70, -.085, w * .6, .02, .11, 'alu', .006); m.box(0, .715, -.137, w * .6, .03, .01, 'alu', .003)
    for i, c in enumerate(('chalk', 'yellow', 'bluelight', 'chalk')): m.cyl((-.9 + i * .13, .717, -.08), (-.82 + i * .13, .717, -.085), .007, c, 6)
    m.box(.7, .732, -.08, .16, .035, .06, 'woodtrim', .006); m.box(.7, .713, -.08, .15, .012, .055, 'darkgrey', .002)
    # schémas à la craie sur les volets latéraux
    def line(x0, y0, x1, y1): m.cyl((x0, y0, -.0365), (x1, y1, -.0365), .0045, 'chalk', 4)
    for k in range(5): line(-2.75, 1.9 - k * .13, -2.75 + (.9, .7, .82, .5, .65)[k], 1.905 - k * .13)
    line(-2.7, .95, -1.85, .95); line(-2.7, .95, -2.7, 1.22); line(-2.7, 1.0, -2.4, 1.1); line(-2.4, 1.1, -2.15, 1.04); line(-2.15, 1.04, -1.9, 1.2)
    for a, b in (((1.9, 1.75), (2.3, 1.75)), ((2.3, 1.75), (2.3, 1.98)), ((2.3, 1.98), (1.9, 1.98)), ((1.9, 1.98), (1.9, 1.75)), ((2.3, 1.86), (2.5, 1.5)), ((2.5, 1.5), (2.75, 1.5)), ((2.75, 1.5), (2.75, 1.25)), ((2.75, 1.25), (2.3, 1.25)), ((2.3, 1.25), (2.3, 1.5)), ((2.3, 1.5), (2.5, 1.5)), ((1.9, 1.05), (2.7, 1.05))): line(*a, *b)


@asset(**wall)
def AmphiScreen(m):
    w, h = 12.0, 1.9
    m.box(0, 1.9, -.025, w, h, .045, 'navy', .004)
    for y in (.93, 2.87): m.box(0, y, -.04, w + .14, .07, .075, 'black', .012)
    for x in (-w / 2 - .035, w / 2 + .035): m.box(x, 1.9, -.04, .07, h, .075, 'black', .012)
    m.box(0, .93, -.08, w, .012, .008, 'cyan', 0)
    for s in (-1, 1):                                              # colonnes de son
        m.box(s * 6.55, 1.9, -.13, .3, 1.5, .24, 'black', .02); m.box(s * 6.55, 1.9, -.253, .25, 1.42, .01, 'rubber', .003)
        for i in range(5): m.cyl((s * 6.55, 1.36 + i * .27, -.255), (s * 6.55, 1.36 + i * .27, -.266), .09, 'charcoal', 14, .1)


@asset()
def Lectern(m):
    m.box(0, .02, 0, .62, .04, .5, 'charcoal', .01); m.box(0, .5, .03, .5, .95, .36, 'walnut', .012); m.box(0, .52, .218, .36, .5, .01, 'accent', .004)
    m.box(0, 1.02, 0, .64, .04, .5, 'walnut', .01, (-14, 0, 0)); m.box(0, .965, -.24, .62, .05, .02, 'charcoal', .005)
    m.box(0, 1.048, 0, .3, .004, .22, 'paper', 0, (-14, 0, 0))
    m.tube([(.22, 1.06, .16), (.22, 1.22, .15), (.2, 1.32, .06), (.17, 1.34, -.02)], .006, 'charcoal', 6); m.ball(.165, 1.34, -.04, .018, .018, .03, 'rubber', 8, 5)


@asset(ground=False, wall=False)
def Projector(m):                                                  # suspendu : origine au plafond, objectif vers +Z
    m.cyl((0, 0, 0), (0, -.02, 0), .07, 'white', 12); m.cyl((0, 0, 0), (0, -.32, 0), .018, 'white', 8)
    m.box(0, -.4, 0, .4, .13, .32, 'white', .025); m.box(0, -.34, 0, .16, .02, .16, 'steel', .005)
    m.cyl((.09, -.4, .15), (.09, -.4, .2), .05, 'charcoal', 14); m.cyl((.09, -.4, .19), (.09, -.4, .204), .038, 'glassblue', 14)
    for i in range(6): m.box(-.1 + i * .022, -.4, .161, .01, .07, .004, 'darkgrey', 0)
    m.box(-.15, -.4, .162, .012, .012, .004, 'ledgreen', 0)


# ---------- Portes (même repère que le prefab WoodDoors) ----------
@asset(ground=True, reach=.25)
def DoorLeaf(m):                                                   # axe des gonds en x = 0, battant de x = -1 à 0, épaisseur z 0..0,035
    x0, x1, z0, z1 = -.994, -.006, .001, .036
    wx0, wx1, wy0, wy1 = -.80, -.58, 1.05, 1.85                    # oculus vitré
    for a, b, c, d in ((x0, wx0, .006, 2.094), (wx1, x1, .006, 2.094), (wx0, wx1, .006, wy0), (wx0, wx1, wy1, 2.094)): m.bx(a, b, c, d, z0, z1, 'blue', 0)
    for z, s in ((z0, -1), (z1, 1)):
        for a, b, c, d in ((wx0 - .025, wx0, wy0 - .025, wy1 + .025), (wx1, wx1 + .025, wy0 - .025, wy1 + .025), (wx0, wx1, wy0 - .025, wy0), (wx0, wx1, wy1, wy1 + .025)): m.bx(a, b, c, d, z - .001, z + s * .008, 'steel', .002)
        m.bx(x0 + .03, x1 - .03, .03, .25, z - .001, z + s * .004, 'steel', .001)       # plaque de propreté
        m.bx(-.96, -.905, .94, 1.16, z - .001, z + s * .006, 'steel', .002)
        zz = z + s * .05
        m.cyl((-.932, 1.06, z), (-.932, 1.06, zz), .011, 'chrome', 10); m.tube([(-.932, 1.06, zz), (-.80, 1.06, zz), (-.785, 1.06, zz - s * .02)], .011, 'chrome', 8)
        m.cyl((-.932, .98, z), (-.932, .98, z + s * .01), .014, 'chrome', 10)
        m.bx(-.50, -.06, .06 + .25, .92, z - .0005, z + s * .003, 'bluedark', .001); m.bx(-.50, -.06, 1.05, 2.0, z - .0005, z + s * .003, 'bluedark', .001)
    for y in (.25, 1.05, 1.85): m.cyl((-.002, y - .05, z0 - .006), (-.002, y + .05, z0 - .006), .008, 'steel', 8)


@asset(ground=True, reach=.3)
def DoorFrame(m):                                                  # origine au sol, milieu du passage, mur de 0,2 m
    for s in (-1, 1):
        m.bx(s * .503, s * .56, 0, 2.157, -.108, .108, 'charcoal', .003)
        for z in (-1, 1): m.bx(s * .515, s * .615, 0, 2.21, z * .1, z * .122, 'charcoal', .005)
        m.bx(s * .485, s * .505, 0, 2.1, .045, .07, 'charcoal', .003)
    m.bx(-.56, .56, 2.103, 2.157, -.108, .108, 'charcoal', .003); m.bx(-.505, .505, 2.085, 2.105, .045, .07, 'charcoal', .003)
    for z in (-1, 1): m.bx(-.615, .615, 2.115, 2.215, z * .1, z * .122, 'charcoal', .005)
    m.bx(-.503, .503, 0, .014, -.1, .1, 'steel', .003)


@asset(ground=False, reach=.3)
def WindowFrame(m):                                                # ouverture 2,4 m de large, de 0,35 à 2,9 m, mur 0,2 m, le long de X
    y0, y1, w = .35, 2.9, 1.2
    for s in (-1, 1): m.bx(s * (w - .06), s * w, y0, y1, -.105, .105, 'charcoal', .004)
    m.bx(-w, w, y1 - .06, y1, -.105, .105, 'charcoal', .004); m.bx(-w, w, y0, y0 + .06, -.105, .105, 'charcoal', .004)
    for x in (-.4, .4): m.bx(x - .022, x + .022, y0 + .05, y1 - .05, -.045, .045, 'charcoal', .004)
    m.bx(-w + .05, w - .05, 2.2, 2.245, -.045, .045, 'charcoal', .004)
    for z in (-1, 1):
        m.bx(-w - .06, w + .06, y0 - .035, y0 + .012, z * .09, z * .165, 'whitewood', .008)
        for s in (-1, 1): m.bx(s * w, s * (w + .05), y0, y1 + .05, z * .098, z * .115, 'charcoal', .004)
        m.bx(-w, w, y1, y1 + .05, z * .098, z * .115, 'charcoal', .004)


@asset(ground=False, reach=.3)
def FrenchWindowFrame(m):                                          # porte-fenêtre du balcon : passage de 2 m x 2,157 m, vantaux ouverts vers +Z
    for s in (-1, 1):
        m.bx(s * .95, s * 1.0, 0, 2.157, -.105, .105, 'charcoal', .004)
        for z in (-1, 1): m.bx(s * .98, s * 1.06, 0, 2.21, z * .1, z * .12, 'charcoal', .004)
    m.bx(-1, 1, 2.107, 2.157, -.105, .105, 'charcoal', .004); m.bx(-1, 1, 0, .012, -.1, .1, 'steel', .003)
    for z in (-1, 1): m.bx(-1.06, 1.06, 2.14, 2.215, z * .1, z * .12, 'charcoal', .004)


@asset(ground=False, reach=.3)
def Passage(m):                                                    # habillage d'une ouverture sans porte de 2 m (toilettes), étirable en X
    for s in (-1, 1):
        m.bx(s * .97, s * 1.0, 0, 2.157, -.108, .108, 'steel', .003)
        for z in (-1, 1): m.bx(s * .98, s * 1.05, 0, 2.2, z * .1, z * .115, 'steel', .003)
    m.bx(-1, 1, 2.127, 2.157, -.108, .108, 'steel', .003)
    for z in (-1, 1): m.bx(-1.05, 1.05, 2.14, 2.205, z * .1, z * .115, 'steel', .003)


# ---------- Escalier : une volée de 8 marches (giron 0,5625, hauteur 0,18889, largeur 6,4), monte vers +Z ----------
RUN, RISE, SW = .5625, 3.4 / 18, 6.4


@asset(ground=False, reach=.35)
def StairFlight(m):
    for i in range(8):
        y, z = RISE * (i + 1), RUN * i
        m.bx(-SW / 2 + .02, SW / 2 - .02, y, y + .016, z - .025, z + RUN - .002, 'oak', .004)
        m.bx(-SW / 2 + .02, SW / 2 - .02, y - .035, y + .0165, z - .027, z - .004, 'charcoal', .004)     # nez de marche
        m.bx(-SW / 2 + .05, SW / 2 - .05, y + .0155, y + .0185, z + .02, z + .06, 'yellow', 0)
    # mains courantes de chaque côté
    slope = RISE / RUN
    for s in (-1, 1):
        x = s * (SW / 2 - .09)
        f = lambda z, h: (x, RISE + slope * z + h, z)
        m.tube([(s * SW / 2, RISE + .9, -.1), (x, RISE + .9 - slope * .1, -.1), f(8 * RUN - .1, .9), (s * SW / 2, f(8 * RUN - .1, .9)[1], 8 * RUN - .1)], .022, 'steel', 8)
        for k in range(5):
            z = .3 + k * .95; p = f(z, .9); m.cyl((s * SW / 2, p[1] - .06, z), (x, p[1] - .06, z), .008, 'steel', 6); m.cyl((x, p[1] - .06, z), (x, p[1] - .01, z), .008, 'steel', 6)
            m.cyl((s * SW / 2, p[1] - .06, z), (s * (SW / 2 - .008), p[1] - .06, z), .03, 'steel', 10)


@asset(ground=True, reach=.3)
def GuardRail(m):                                                  # garde-corps le long de Z, 1 m de long, 1 m de haut, étirable
    m.bx(-.03, .03, .96, 1.0, -.5, .5, 'steel', .008); m.bx(-.02, .02, .08, .11, -.5, .5, 'steeldark', .004)
    for i in range(8): z = -.4375 + i * .125; m.bx(-.008, .008, .1, .97, z - .008, z + .008, 'steeldark', 0)
    m.bx(-.025, .025, 0, .97, -.025, .025, 'charcoal', .004)


@asset(ground=True, reach=.3)
def BalconyRail(m):                                                # module de 2 m le long de X, vitrage à part
    m.bx(-1, 1, 1.03, 1.075, -.04, .04, 'steel', .01); m.bx(-1, 1, .05, .09, -.025, .025, 'charcoal', .004)
    m.bx(-.03, .03, 0, 1.04, -.03, .03, 'charcoal', .006); m.box(0, .01, 0, .14, .02, .14, 'charcoal', .004)
    for x in (-.97, .97):
        for y in (.25, .8): m.box(x, y, 0, .05, .06, .05, 'steel', .006)


# ---------- Ascenseur (repère de la porte : mur en z = 0, couloir vers +Z) ----------
@asset(ground=True, wall=False, reach=.25)
def ElevatorFrame(m):
    w, h = .8, 2.1
    for s in (-1, 1): m.bx(s * w, s * (w + .12), 0, h + .12, 0, .085, 'steel', .01)
    m.bx(-w, w, h, h + .12, 0, .085, 'steel', .01); m.bx(-w - .12, w + .12, 0, .008, 0, .12, 'steeldark', .002)
    m.bx(-.2, .2, h + .025, h + .095, .084, .092, 'black', .004); m.bx(-.05, -.02, h + .04, h + .08, .092, .094, 'ledred', 0)
    m.prism([(.02, h + .042), (.08, h + .042), (.05, h + .08)], 'z', .092, .094, 'ledgreen')
    for s in (-1, 1): m.bx(s * (w + .12), s * 1.62, 0, h + .12, 0, .078, "alu", .006); m.bx(s * 1.24, s * 1.25, .05, h + .07, .077, .0795, "steeldark", 0)   # les battants coulissent derrière
    m.bx(1.02, 1.14, .95, 1.25, .07, .086, "steel", .006)
    for y in (1.15, 1.05): m.cyl((1.08, y, .084), (1.08, y, .094), .026, "chrome", 14); m.cyl((1.08, y, .093), (1.08, y, .097), .017, "light", 12)


@asset(ground=False, reach=.25)
def ElevatorCabin(m):                                              # cabine derrière le mur (0,2 m) : portes en z = 0, fond en z = -2, on y entre vers -Z
    W, H, F, B = .95, 2.3, -.2, -1.95
    m.bx(-W, W, 0, .03, B, F, 'charcoal', 0); m.bx(-.8, .8, .0, .032, F, .02, 'steel', 0)
    for s in (-1, 1):
        m.bx(s * W, s * (W + .05), 0, H, B - .05, F, 'steel', 0); m.bx(s * .8, s * W, 0, H, F - .04, F, 'steel', 0); m.bx(s * .785, s * .8, 0, 2.1, F, 0, 'steeldark', 0)
        for i in range(3): z = B + .1 + i * .55; m.bx(s * (W - .012), s * W, .16, 2.12, z, z + .5, 'oak' if i < 2 else 'steeldark', 0)
        m.bx(s * (W - .02), s * W, .03, .13, B, F - .04, 'steeldark', 0)
        m.tube([(s * (W - .06), .95, B + .1), (s * (W - .06), .95, B + 1.15)], .016, 'chrome', 8)
    m.bx(-W, W, 0, H, B - .05, B, 'steel', 0); m.bx(-.8, .8, 1.05, 2.12, B, B + .012, 'mirror', 0); m.bx(-.8, .8, .16, .92, B, B + .012, 'oak', 0)
    m.tube([(-.8, .97, B + .06), (.8, .97, B + .06)], .016, 'chrome', 8); m.bx(-W, W, 2.1, H, F - .04, F, 'steel', 0)
    # pupitre à boutons, à droite en regardant la porte
    m.bx(-W + .012, -W + .03, .9, 1.65, -.62, -.4, 'steel', .003); m.bx(-W + .03, -W + .034, 1.47, 1.6, -.58, -.44, 'black', 0); m.bx(-W + .034, -W + .036, 1.5, 1.57, -.53, -.49, 'cyan', 0)
    for y in (1.05, 1.2, 1.35): m.cyl((-W + .03, y, -.51), (-W + .042, y, -.51), .03, 'chrome', 12); m.cyl((-W + .041, y, -.51), (-W + .046, y, -.51), .02, 'light', 10)
    # plafond visible seulement de dessous : en vue du dessus on voit dans la cabine
    def down(x0, x1, z0, z1, y, c): m.quad([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], c)
    down(-W, W, B, F, H, 'alu')
    for x in (-.45, .45): down(x - .16, x + .16, B + .3, F - .3, H - .005, 'light')


@asset(ground=False, reach=.2)
def ElevatorLeaf(m):                                               # centré, 0,79 x 2,1 m
    m.box(0, 0, 0, .79, 2.1, .03, 'steel', .004)
    for z in (-.0155, .0155):
        for x in (-.2, 0, .2): m.box(x, 0, z, .012, 1.96, .002, 'steeldark', 0)
    m.box(0, -.95, .016, .75, .14, .003, 'steeldark', 0)


# ---------- Toilettes ----------
@asset(ground=True, wall=True)
def SinkUnit(m):                                                   # module de 1 m : dos au mur (z = 0), face vers -Z
    m.bx(-.5, .5, .80, .85, -.5, -.005, 'stone', .008); m.bx(-.5, .5, .845, .93, -.03, -.004, 'stone', .005)
    m.bx(-.5, .5, .66, .805, -.47, -.45, 'whitewood', .004)
    m.lathe(0, .84, -.27, [(.15, 0), (.2, .02), (.215, .075), (.2, .078), (.17, .03), (.02, .012)], 'ceramic', 20, 1, .78)
    m.cyl((0, .852, -.27), (0, .857, -.27), .02, 'chrome', 10)
    m.cyl((0, .85, -.075), (0, 1.0, -.075), .014, 'chrome', 10); m.tube([(0, .99, -.075), (0, 1.03, -.09), (0, 1.035, -.15), (0, 1.0, -.19)], .011, 'chrome', 8); m.box(0, 1.03, -.06, .012, .012, .07, 'chrome', .004, (20, 0, 0))
    m.cyl((0, .4, -.24), (0, .84, -.24), .016, 'chrome', 8); m.tube([(0, .42, -.24), (0, .39, -.2), (0, .43, -.12), (0, .43, 0)], .016, 'chrome', 8)
    m.bx(-.44, .44, 1.13, 1.98, -.022, -.004, 'mirror', 0)
    for x in (-.45, .45): m.bx(x - .012, x + .012, 1.12, 1.99, -.03, -.002, 'steel', .003)
    for y in (1.12, 1.98): m.bx(-.46, .46, y - .012, y + .012, -.03, -.002, 'steel', .003)
    m.bx(-.3, .3, 2.04, 2.08, -.09, -.004, 'steel', .005); m.bx(-.28, .28, 2.03, 2.042, -.08, -.02, 'light', 0)
    m.bx(.32, .4, .99, 1.09, -.09, -.004, 'white', .01); m.box(.36, .985, -.06, .03, .02, .03, 'charcoal', .004)


@asset(ground=True, smooth=45)
def Toilet(m):                                                     # réservoir contre le mur (z = 0), vers -Z
    m.lathe(0, 0, -.40, [(.105, 0), (.11, .05), (.10, .16), (.15, .28), (.185, .37), (.19, .395)], 'ceramic', 16, 1, 1.25)
    m.box(0, .19, -.17, .2, .36, .22, 'ceramic', .03)
    m.lathe(0, .395, -.40, [(.192, 0), (.195, .012), (.19, .022), (.0, .024)], 'white', 18, 1, 1.25); m.lathe(0, .421, -.395, [(.185, 0), (.188, .01), (.17, .02), (.0, .026)], 'white', 18, 1, 1.22)
    m.cushion(0, .60, -.105, .38, .38, .17, 'ceramic', .025); m.box(0, .80, -.105, .4, .03, .19, 'ceramic', .01)
    m.cyl((0, .812, -.105), (0, .822, -.105), .028, 'chrome', 12)
    m.cyl((.3, .72, -.02), (.3, .72, -.09), .006, 'chrome', 6); m.cyl((.25, .72, -.09), (.36, .72, -.09), .05, 'paper', 14); m.cyl((.245, .72, -.09), (.365, .72, -.09), .018, 'kraft', 8)
    m.lathe(-.32, 0, -.1, [(.045, 0), (.05, .02), (.045, .12), (.02, .14)], 'white', 10); m.cyl((-.32, .13, -.1), (-.32, .38, -.1), .008, 'steel', 6)


@asset(ground=True)
def StallPartition(m):                                             # cloison de 2 m de profondeur, du mur (z = 0) vers -Z
    m.bx(-.015, .015, .15, 2.0, -1.98, -.003, 'bluelight', .004)
    for z in (-.25, -1.75): m.cyl((0, 0, z), (0, .16, z), .016, 'steel', 8); m.cyl((0, 0, z), (0, .012, z), .035, 'steel', 10)
    m.bx(-.022, .022, 1.995, 2.03, -2.0, 0, 'steel', .005)


@asset(ground=True)
def StallFront(m):                                                 # façade d'une cabine de 1,6 m centrée, en z = 0, intérieur vers +Z, porte entrouverte
    for s in (-1, 1):
        m.bx(s * .36, s * .79, .15, 2.0, -.015, .015, 'bluelight', .004); m.cyl((s * .6, 0, 0), (s * .6, .16, 0), .016, 'steel', 8); m.cyl((s * .6, 0, 0), (s * .6, .012, 0), .035, 'steel', 10)
    m.bx(-.8, .8, 1.995, 2.03, -.022, .022, 'steel', .005)
    with m.at((-.355, 0, 0), (0, -72, 0)):
        m.bx(.005, .70, .17, 1.96, -.013, .013, 'blue', .004); m.cyl((.63, 1.05, -.04), (.63, 1.05, .04), .02, 'chrome', 10); m.box(.6, 1.05, .03, .1, .035, .02, 'steel', .005)
    for y in (.4, 1.7): m.cyl((-.357, y - .05, .012), (-.357, y + .05, .012), .012, 'steel', 8)


@asset(**wall)
def HandDryer(m):
    m.cushion(0, 1.2, -.11, .28, .32, .2, 'white', .03); m.box(0, 1.04, -.12, .14, .02, .1, 'charcoal', .004); m.box(0, 1.25, -.212, .1, .03, .004, 'steel', .001); m.box(.09, 1.3, -.212, .014, .014, .004, 'ledgreen', 0)


@asset(ground=False)
def LightPanel(m):                                                 # dalle LED 1,2 x 0,6 m, face vers le bas, haut en y = 0
    m.bx(-.58, .58, -.022, -.004, -.28, .28, 'light', 0)
    for s in (-1, 1): m.bx(s * .57, s * .6, -.032, 0, -.3, .3, 'white', .004); m.bx(-.6, .6, -.032, 0, s * .27, s * .3, 'white', .004)
