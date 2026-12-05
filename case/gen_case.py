"""Gehäuse: Atom Lite + 3x WAGO 221-2411, Zugentlastung per Kabelbinder, Schiebedeckel.
Alle Maße in mm. X = Breite (zentriert), Y = Länge (Kabeleingang bei Y=0), Z = Höhe."""
import numpy as np, trimesh
from shapely.geometry import box as sbox
from trimesh.boolean import union, difference

# ---------------- Parameter ----------------
WALL, FLOOR = 2.0, 3.0
CLEAR     = 0.2                      # Spiel je Seite für den Atom Lite (0,1 war zu fest, 0,45 zu lose)
W_CLEAR, L_CLEAR = 0.25, 0.1       # Spiel je Seite für die WAGOs quer / längs
STOP_H, RIB_H = 6.9, 8.0             # Höhe Endanschläge (bleiben unter den Hebelspitzen bei 7,07) / Trennstege
WAGO_LIFT = 1.2                      # Podest unter der gesamten WAGO-Aufnahme
DIV_CUT   = 3.0                      # Trennstege an beiden Enden gekürzt, die Endanschläge stehen frei davor
PAD_P, PAD_L = 0.3, 8.0              # Klemmleisten an den Trennstegen zur mittleren Klemme: Überstand, Länge
CH_W, CH_Z0, BAR = 7.0, 1.0, 0.8     # Grove-Rückführung im Boden: Kanalbreite, Bodenhaut darunter, Steg unter der Grove-Buchse
FAN_X     = 12.0                     # halbe Breite des Kabelfächers vor den WAGOs
NUB_R     = 0.6                      # Noppen an den Endanschlägen
NUB_IN, NUB_Z = 0.25, 4.3            #   untere Noppe: klemmt am Bauch der Klemme (Stirnradius, breiteste Stelle bei 4,3 mm)
HOOK_IN, HOOK_Z = 0.4, 6.2           #   obere Noppe: greift über den Bauch in den Rücksprung unter den Hebelspitzen
R_OUT     = 2.0                      # Rundung der senkrechten Außenkanten

WAGO_W, WAGO_L = 7.9, 35.3           # 221-2411 laut STEP: Körper 35,3 x 7,9 x 8,6, über die Hebelspitzen 35,7
N_WAGO, RIB = 3, 1.6
ATOM, ATOM_H = 23.7, 10.0            # Atom Lite 24 x 24 x ~10
ATOM_R    = 2.5                      # Eckenradius der Atom-Tasche (an echtem Atom nachmessen)
ATOM_RAIL, RAIL_W = 1.0, 3.0         # Auflageschienen, darunter Platz für die Lötdrähte
DIV       = 1.6                      # Trennwand Drahtzone / Atom
NOTCH_W   = 15.0                     # Drahtdurchlass in der Trennwand
STRAIN_L  = 12.0                     # Zone für Kabelaufteilung + Zugentlastung
WIRE_GAP  = 8.0
CABLE_W, CABLE_H, CABLE_R = 6.0, 2.0, 1.0   # flaches Kabel, 6 x 2 mm
TIE_W, TIE_T = 4.0, 1.6              # Kabelbinder-Schlitz: 4 mm in Kabelrichtung, 1,6 mm quer
TIE_X     = 4.5                      # Schlitze links/rechts vom Kabel
PORT_W, PORT_R = 13.0, 1.5           # U-Ausschnitt in der Rückwand für Grove (unten) + USB-C (oben), oben vom Deckel geschlossen

# Schiebedeckel
LID_T     = 2.2
GROOVE_D  = 1.0                      # Nut-Tiefe in der Seitenwand
ROOF      = 1.4                      # Material über der Nut
LID_GAP   = 0.25                     # Luft unter dem Deckel
LID_TOP   = 0.30                     # Luft über dem Deckel
LID_SIDE  = 0.15                     # Luft seitlich in der Nut
LID_FRONT = 0.30                     # Luft vorn am Anschlag
LID_TAB   = 0.0                      # Deckel schließt hinten bündig ab
BTN_W, BTN_R = 16.0, 3.0             # Deckelöffnung über dem Taster: Quadrat mit runden Ecken
BUMP_R, BUMP_X = 0.5, 9.0            # Rast-Noppen am Deckelende

# ---------------- abgeleitete Maße ----------------
w_c, l_c = WAGO_W + 2*W_CLEAR, WAGO_L + 2*L_CLEAR
inner_w  = N_WAGO*w_c + (N_WAGO-1)*RIB
half_in  = inner_w/2
half_out = half_in + WALL + 0.4       # 1,4 mm Restwand hinter der Deckelnut
atom_c   = ATOM + 2*CLEAR
y_w0     = WALL + STRAIN_L
y_w1     = y_w0 + l_c
y_div0   = y_w1 + WIRE_GAP
y_a0     = y_div0 + DIV
y_a1     = y_a0 + atom_c
L_out    = y_a1 + WALL
inner_h  = ATOM_RAIL + ATOM_H - 0.2            # Deckel liegt mit 0,05 mm Luft auf dem Atom (vorher 0,45)
z_g0     = FLOOR + inner_h                       # Oberkante der Bauteilzone = Nutboden
z_lb     = z_g0 + LID_GAP                        # Deckel Unterseite
z_lt     = z_lb + LID_T                          # Deckel Oberseite
z_g1     = z_lt + LID_TOP                        # Nutdecke
z_top    = z_g1 + ROOF                           # Oberkante Gehäuse

# ---------------- Helfer ----------------
def rprism(x0,x1,y0,y1,z0,z1,r):
    r = min(r,(x1-x0)/2-1e-3,(y1-y0)/2-1e-3)
    poly = sbox(x0+r,y0+r,x1-r,y1-r).buffer(r,resolution=24)
    m = trimesh.creation.extrude_polygon(poly,z1-z0); m.apply_translation([0,0,z0]); return m
def box(x0,x1,y0,y1,z0,z1):
    b = trimesh.creation.box(extents=[x1-x0,y1-y0,z1-z0])
    b.apply_translation([(x0+x1)/2,(y0+y1)/2,(z0+z1)/2]); return b
def sph(x,y,z,r):
    s = trimesh.creation.icosphere(subdivisions=3,radius=r); s.apply_translation([x,y,z]); return s
def window_y(x0,x1,z0,z1,y0,y1,r):
    """gerundetes Fenster (Querschnitt in XZ), Durchbruch entlang Y von y0 bis y1"""
    rr = min(r,(x1-x0)/2-1e-3,(z1-z0)/2-1e-3)
    poly = sbox(x0+rr,z0+rr,x1-rr,z1-rr).buffer(rr,resolution=24)
    m = trimesh.creation.extrude_polygon(poly,y1-y0)
    m.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2,[1,0,0]))
    m.apply_translation([0,y1,0]); return m
def prism_y(pts_xz,y0,y1):
    """Polygon in XZ, extrudiert entlang Y"""
    from shapely.geometry import Polygon
    m = trimesh.creation.extrude_polygon(Polygon(pts_xz),y1-y0)
    m.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2,[1,0,0]))
    m.apply_translation([0,y1,0]); return m
def prism_z(pts_xy,z0,z1):
    from shapely.geometry import Polygon
    m = trimesh.creation.extrude_polygon(Polygon(pts_xy),z1-z0); m.apply_translation([0,0,z0]); return m
def U(parts):
    r = parts[0]
    for p in parts[1:]: r = union([r,p],engine='manifold')
    return r
def D(a,parts):
    for p in parts: a = difference([a,p],engine='manifold')
    return a

# ---------------- Unterteil ----------------
case = rprism(-half_out,half_out,0,L_out,0,z_top,R_OUT)

# Trennstege (gekürzt) + Endanschläge der Wagos
centers = [(i-(N_WAGO-1)/2)*(w_c+RIB) for i in range(N_WAGO)]
wago_z = FLOOR + WAGO_LIFT
add = [box(-half_in,half_in,y_w0-1.2,y_w1+1.2,FLOOR,wago_z)]
for i in range(N_WAGO-1):
    xm = (centers[i]+centers[i+1])/2
    add.append(box(xm-RIB/2,xm+RIB/2,y_w0+DIV_CUT,y_w1-DIV_CUT,wago_z,wago_z+RIB_H))
cavity = box(-half_in,half_in,WALL,y_div0,FLOOR,z_top+1)
case = D(case,[cavity])
# Endanschläge: außen je eine Finne an der Seitenwand, zwischen zwei Klemmen eine gemeinsame Finne (nicht am Trennsteg)
fins = [(-half_in-0.1,centers[0]-2.0)] + [(centers[i]+2.0,centers[i+1]-2.0) for i in range(N_WAGO-1)] + [(centers[-1]+2.0,half_in+0.1)]
for ye in (y_w0-1.2, y_w1):
    for x0,x1 in fins: add.append(box(x0,x1,ye,ye+1.2,wago_z,wago_z+STOP_H))
    front = ye < y_w0
    for c in centers:
        for sgn in (-1,1):
            for inn,zz in ((NUB_IN,NUB_Z),(HOOK_IN,HOOK_Z)):
                yn = y_w0-(NUB_R-inn) if front else y_w1+(NUB_R-inn)
                add.append(sph(c+sgn*3.0,yn,wago_z+zz,NUB_R))
# Klemmleisten an den Stegflächen zur mittleren Klemme, oben angeschrägt zum Einführen
za, zb = wago_z+0.4, wago_z+RIB_H-0.8
for sgn in (-1,1):
    xw = sgn*w_c/2
    for fy in (0.27,0.73):
        yc = y_w0 + fy*l_c
        add.append(prism_y([(xw+sgn*0.2,za),(xw-sgn*PAD_P,za),(xw-sgn*PAD_P,zb-0.8),(xw+sgn*0.2,zb)][::sgn],yc-PAD_L/2,yc+PAD_L/2))
case = U([case]+add)

cuts = []
# Atom-Tasche mit gerundeten Ecken, Drahtdurchlass, Raum unter dem Atom
cuts.append(rprism(-atom_c/2,atom_c/2,y_a0,y_a1,FLOOR+ATOM_RAIL,z_top+1,ATOM_R))
cuts.append(box(-NOTCH_W/2,NOTCH_W/2,y_div0-0.1,y_a0+0.1,FLOOR,z_top+1))
cuts.append(box(-(atom_c/2-RAIL_W),(atom_c/2-RAIL_W),y_a0-0.01,y_a1-2.5,FLOOR,FLOOR+ATOM_RAIL+0.01))
# Deckelkanal: Nut in den Seitenwänden + offene Oberseite, hinten offen zum Einschieben
cuts.append(box(-(half_in+GROOVE_D),half_in+GROOVE_D,WALL,L_out+1,z_g0,z_g1))
cuts.append(box(-half_in,half_in,WALL,L_out+1,z_g1-0.01,z_top+1))
# Kabeleingang (gerundet) und USB-C/Grove-Öffnung (gerundet)
cuts.append(window_y(-CABLE_W/2,CABLE_W/2,FLOOR,FLOOR+CABLE_H,-1,WALL+1,CABLE_R))
z_at = FLOOR + ATOM_RAIL                                                             # Unterkante Atom
cuts.append(window_y(-PORT_W/2,PORT_W/2,z_at,z_top+3,y_a1-1,L_out+1,PORT_R))        # U-Ausschnitt, oben offen
# Grove-Rückführung: Kabel macht hinter dem Gehäuse eine Schlaufe und läuft unter einem dünnen Steg (BAR)
# zurück ins Gehäuse, in einem geschlossenen Kanal im Boden unter dem Atom bis in die Drahtzone.
cuts.append(window_y(-CH_W/2,CH_W/2,CH_Z0,z_at-BAR,y_a1-3,L_out+1,0.8))             # Durchlass unter dem Steg
cuts.append(box(-CH_W/2,CH_W/2,y_div0-0.1,y_a1-2.5,CH_Z0,FLOOR+0.01))               # Kanal im Boden unter dem Atom
# Kabelfächer ("Y"): vom Kanal aus breit auf alle drei Klemmen
# Tangentialer Übergang vom geraden Kanal in die beiden Fächerflanken.
fan_end = y_w1 + 1.4
fan_side = [(FAN_X, fan_end + 0.8)]
for t in np.linspace(0, 1, 33):
    ease = t*t*(3 - 2*t)
    fan_side.append((FAN_X - (FAN_X - CH_W/2)*ease,
                     y_w1 + 3.0 + (y_div0 - y_w1 - 3.0)*t))
# Viertelkreis an beiden Ecken der breiten Mündung
corner = [(FAN_X - 0.8 + 0.8*np.cos(a), fan_end + 0.8 + 0.8*np.sin(a))
          for a in np.linspace(-np.pi/2, 0, 13)]
flank = corner[:-1] + fan_side
cuts.append(prism_z(flank + [(-x,y) for x,y in reversed(flank)], CH_Z0, FLOOR+0.01))
# Kabelbinder: Schlitze links/rechts vom Kabel (schmal quer, 3 mm lang in Kabelrichtung),
# Nut an der Unterseite quer dazwischen
for yt in (WALL+5,):   # ein Kabelbinder genügt
    for sgn in (-1,1):
        cuts.append(box(sgn*TIE_X-TIE_T/2,sgn*TIE_X+TIE_T/2,yt-TIE_W/2,yt+TIE_W/2,-1,FLOOR+1))
    cuts.append(box(-TIE_X-TIE_T/2,TIE_X+TIE_T/2,yt-TIE_W/2,yt+TIE_W/2,-1,1.4))
case = D(case,cuts)
# Je zwei Rastpunkte hinten auf der Rückwand und vorn im Nutboden.
detents = [(s*x,y) for x,y in ((BUMP_X,L_out-WALL/2),
                               (half_in+GROOVE_D/2,WALL+5)) for s in (-1,1)]
case = U([case]+[sph(x,y,z_g0-0.15,BUMP_R) for x,y in detents])

# ---------------- Deckel ----------------
xl = half_in + GROOVE_D - LID_SIDE
y_l0 = WALL + LID_FRONT
lid = rprism(-xl,xl,y_l0,L_out+LID_TAB,z_lb,z_lt,1.5)
lcuts = []
yb = y_a0+atom_c/2
lcuts.append(rprism(-BTN_W/2,BTN_W/2,yb-BTN_W/2,yb+BTN_W/2,z_lb-1,z_lt+1,BTN_R))
for x,y in detents: lcuts.append(sph(x,y,z_lb+0.1,BUMP_R+0.15))
lid = D(lid,lcuts)

case.export('case-base.stl'); lid.export('case-sliding-lid.stl')
ov = trimesh.boolean.intersection([case,lid],engine='manifold')
print('Aussen %.1f x %.1f x %.1f | Deckel %.1f x %.1f x %.1f' % (2*half_out,L_out,z_top,2*xl,L_out+LID_TAB-y_l0,LID_T))
print('watertight', case.is_watertight, lid.is_watertight, '| Überschneidung Deckel/Gehäuse mm3:', round(ov.volume,3) if len(ov.faces) else 0)
print('z: Boden %.1f  Nutboden %.1f  Deckel %.2f..%.2f  Oberkante %.1f' % (FLOOR,z_g0,z_lb,z_lt,z_top))
