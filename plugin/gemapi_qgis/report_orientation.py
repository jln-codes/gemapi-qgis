"""Cadrage des rapports, coordonnées projetées en mètres.

Angle positif : le nord de grille est incliné vers la droite de la page.
Le repère écran est direct, avec y vers le haut. Aucun rendu n'est exécuté
pendant la recherche.
"""
from dataclasses import dataclass
from math import cos, sin, radians, isfinite, isclose
from time import perf_counter_ns


def hull(points):
    pts = sorted({(x,y) for x,y in points})
    if not pts:
        raise ValueError('Aucune géométrie métier localisable')
    if not all(isfinite(x) and isfinite(y) for x,y in pts):
        raise ValueError('Coordonnées invalides')
    if len(pts) <= 2:
        return pts
    def cross(o,a,b):
        return (a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0])
    def half(seq):
        chain=[]
        for p in seq:
            while len(chain)>=2 and cross(chain[-2],chain[-1],p)<=0:
                chain.pop()
            chain.append(p)
        return chain
    return half(pts)[:-1]+half(reversed(pts))[:-1]


def canonical(angle):
    return (angle+90)%180-90


@dataclass(frozen=True)
class Fit:
    angle: int
    center_x: float
    center_y: float
    denominator: float
    width: float
    height: float
    margin_m: float

    def project(self,x,y):
        c,s=cos(radians(self.angle)),sin(radians(self.angle))
        dx,dy=x-self.center_x,y-self.center_y
        return c*dx+s*dy,-s*dx+c*dy

    def world(self,u,v):
        c,s=cos(radians(self.angle)),sin(radians(self.angle))
        return self.center_x+c*u-s*v,self.center_y+s*u+c*v


def optimize(points,width_mm,height_mm,*,minimum_scale=7500,margin_m=None,symbol_mm=3):
    start=perf_counter_ns()
    points=list(points)
    if min(width_mm,height_mm)<=2*symbol_mm or minimum_scale<=0 or symbol_mm<0:
        raise ValueError('Dimensions de carte invalides')
    outline=hull(points)
    origin_x,origin_y=outline[0]
    local=[(x-origin_x,y-origin_y) for x,y in outline]
    xspan=max(x for x,y in local)-min(x for x,y in local)
    yspan=max(y for x,y in local)-min(y for x,y in local)
    # Marge identique quelle que soit l'orientation. Politique du témoin:
    # 75 m ou 2 % de la plus grande dimension au nord, plus sécurité symbole.
    if margin_m is None:
        margin_m=max(75,.02*max(xspan,yspan))
    if margin_m<0:
        raise ValueError('Marge négative')
    usable_w=width_mm-2*symbol_mm
    usable_h=height_mm-2*symbol_mm

    def fit(angle):
        a=canonical(angle)
        c,s=cos(radians(a)),sin(radians(a))
        uv=[(c*x+s*y,-s*x+c*y) for x,y in local]
        us,vs=zip(*uv)
        low_u,high_u=min(us),max(us)
        low_v,high_v=min(vs),max(vs)
        mid_u,mid_v=(low_u+high_u)/2,(low_v+high_v)/2
        denom=max(minimum_scale,1000*(high_u-low_u+2*margin_m)/usable_w,
                  1000*(high_v-low_v+2*margin_m)/usable_h)
        return Fit(a,origin_x+c*mid_u-s*mid_v,origin_y+s*mid_u+c*mid_v,
                   denom,width_mm*denom/1000,height_mm*denom/1000,margin_m)

    def best(options):
        lowest=min(f.denominator for f in options)
        # Les égalités numériques (1e-10 relatif) favorisent le nord.
        tied=[f for f in options if isclose(f.denominator,lowest,rel_tol=1e-10)]
        return min(tied,key=lambda f:(abs(f.angle),f.angle))

    coarse=best([fit(a) for a in range(0,180,10)])
    fine=best([fit(a) for a in range(coarse.angle-10,coarse.angle+11)])
    north=fit(0)
    # Le seuil s'applique au gain linéaire effectivement imprimé, borne d'échelle comprise.
    gain=north.denominator/fine.denominator
    final=fine if gain>=1.10-1e-12 else north
    elapsed=(perf_counter_ns()-start)/1e6
    # Invariant exact sur les sommets (l'enveloppe convexe suffit aux extrêmes).
    for result in (north,final):
        for x,y in outline:
            u,v=result.project(x,y)
            pad=margin_m+symbol_mm*result.denominator/1000
            assert abs(u)+pad<=result.width/2+1e-6
            assert abs(v)+pad<=result.height/2+1e-6
    return north,final,dict(coarse=coarse.angle,best=fine.angle,gain_potential=gain,
                           points=len(points),hull_vertices=len(outline),elapsed_ms=elapsed)
