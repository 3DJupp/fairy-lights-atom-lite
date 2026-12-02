"""Gehäuse: Atom Lite + 3x WAGO 221-2411, Zugentlastung per Kabelbinder, Schiebedeckel.
Alle Maße in mm. X = Breite (zentriert), Y = Länge (Kabeleingang bei Y=0), Z = Höhe."""
import numpy as np, trimesh
from shapely.geometry import box as sbox
from trimesh.boolean import union, difference

# ---------------- Parameter ----------------
WALL, FLOOR = 2.0, 3.0
CLEAR     = 0.3                      # Spiel je Seite für den Atom Lite (passt laut Test)
W_CLEAR   = 0.1                      # Spiel je Seite für die WAGOs (0,3 war zu lose)
R_OUT     = 2.0                      # Rundung der senkrechten Außenkanten

WAGO_W, WAGO_L = 8.1, 35.5           # 221-2411 laut Datenblatt (Höhe 8,9)
N_WAGO, RIB = 3, 1.6
ATOM, ATOM_H = 24.0, 10.0            # Atom Lite 24 x 24 x ~10
ATOM_R    = 2.5                      # Eckenradius der Atom-Tasche (an echtem Atom nachmessen)
ATOM_RAIL, RAIL_W = 3.0, 3.0         # Auflageschienen, darunter Platz für die Lötdrähte
DIV       = 1.6                      # Trennwand Drahtzone / Atom
NOTCH_W   = 15.0                     # Drahtdurchlass in der Trennwand
STRAIN_L  = 12.0                     # Zone für Kabelaufteilung + Zugentlastung
WIRE_GAP  = 8.0
CABLE_W, CABLE_H, CABLE_R = 6.0, 2.0, 1.0   # flaches Kabel, 6 x 2 mm
TIE_W, TIE_T = 3.0, 1.6              # Kabelbinder-Schlitz: 3 mm in Kabelrichtung, 1,6 mm quer
TIE_X     = 4.5                      # Schlitze links/rechts vom Kabel
USB_W, USB_H, USB_R = 14.0, 8.0, 3.5 # USB-C-Öffnung mit Rundung

# Schiebedeckel
LID_T     = 2.2
GROOVE_D  = 1.0                      # Nut-Tiefe in der Seitenwand
ROOF      = 1.0                      # Material über der Nut
LID_GAP   = 0.25                     # Luft unter dem Deckel
LID_TOP   = 0.30                     # Luft über dem Deckel
LID_SIDE  = 0.35                     # Luft seitlich in der Nut
LID_FRONT = 0.30                     # Luft vorn am Anschlag
LID_TAB   = 3.0                      # Deckel steht hinten über (Griff)
BTN_D     = 18.0
BUMP_R, BUMP_X = 0.5, 9.0            # Rast-Noppen am Deckelende

# ---------------- abgeleitete Maße ----------------
w_c, l_c = WAGO_W + 2*W_CLEAR, WAGO_L + 2*W_CLEAR
inner_w  = N_WAGO*w_c + (N_WAGO-1)*RIB
half_in  = inner_w/2
half_out = half_in + WALL
atom_c   = ATOM + 2*CLEAR
y_w0     = WALL + STRAIN_L
y_w1     = y_w0 + l_c
y_div0   = y_w1 + WIRE_GAP
y_a0     = y_div0 + DIV
y_a1     = y_a0 + atom_c
L_out    = y_a1 + WALL
inner_h  = ATOM_RAIL + ATOM_H + 1.0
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
def U(parts):
    r = parts[0]
    for p in parts[1:]: r = union([r,p],engine='manifold')
    return r
def D(a,parts):
    for p in parts: a = difference([a,p],engine='manifold')
    return a

# ---------------- Unterteil ----------------
case = rprism(-half_out,half_out,0,L_out,0,z_top,R_OUT)

# Trennstege + Endanschläge der Wagos
centers = [(i-(N_WAGO-1)/2)*(w_c+RIB) for i in range(N_WAGO)]
add = []
for i in range(N_WAGO-1):
    xm = (centers[i]+centers[i+1])/2
    add.append(box(xm-RIB/2,xm+RIB/2,y_w0,y_w1,FLOOR,FLOOR+7))
cavity = box(-half_in,half_in,WALL,y_div0,FLOOR,z_top+1)
case = D(case,[cavity])
for c in centers:
    for ye in (y_w0-1.2, y_w1):
        for sgn in (-1,1):
            x0,x1 = sorted((c+sgn*2.0, c+sgn*w_c/2))
            add.append(box(x0,x1,ye,ye+1.2,FLOOR,FLOOR+6))
case = U([case]+add)

cuts = []
# Atom-Tasche mit gerundeten Ecken, Drahtdurchlass, Raum unter dem Atom
cuts.append(rprism(-atom_c/2,atom_c/2,y_a0,y_a1,FLOOR+ATOM_RAIL,z_top+1,ATOM_R))
cuts.append(box(-NOTCH_W/2,NOTCH_W/2,y_div0-0.1,y_a0+0.1,FLOOR,z_top+1))
cuts.append(box(-(atom_c/2-RAIL_W),(atom_c/2-RAIL_W),y_a0-0.01,y_a1-2.5,FLOOR,FLOOR+ATOM_RAIL+0.01))
# Deckelkanal: Nut in den Seitenwänden + offene Oberseite, hinten offen zum Einschieben
cuts.append(box(-(half_in+GROOVE_D),half_in+GROOVE_D,WALL,L_out+1,z_g0,z_g1))
cuts.append(box(-half_in,half_in,WALL,L_out+1,z_g1-0.01,z_top+1))
# Kabeleingang (gerundet) und USB-C (gerundet)
cuts.append(window_y(-CABLE_W/2,CABLE_W/2,FLOOR,FLOOR+CABLE_H,-1,WALL+1,CABLE_R))
cuts.append(window_y(-USB_W/2,USB_W/2,FLOOR+ATOM_RAIL,FLOOR+ATOM_RAIL+USB_H,y_a1-1,L_out+1,USB_R))
# Kabelbinder: Schlitze links/rechts vom Kabel (schmal quer, 3 mm lang in Kabelrichtung),
# Nut an der Unterseite quer dazwischen
for yt in (WALL+4, WALL+9):
    for sgn in (-1,1):
        cuts.append(box(sgn*TIE_X-TIE_T/2,sgn*TIE_X+TIE_T/2,yt-TIE_W/2,yt+TIE_W/2,-1,FLOOR+1))
    cuts.append(box(-TIE_X-TIE_T/2,TIE_X+TIE_T/2,yt-TIE_W/2,yt+TIE_W/2,-1,1.4))
case = D(case,cuts)
# Rast-Noppen auf der Hinterwand
case = U([case]+[sph(sx*BUMP_X,L_out-WALL/2,z_g0-0.15,BUMP_R) for sx in (-1,1)])

# ---------------- Deckel ----------------
xl = half_in + GROOVE_D - LID_SIDE
y_l0 = WALL + LID_FRONT
lid = rprism(-xl,xl,y_l0,L_out+LID_TAB,z_lb,z_lt,1.5)
lcuts = [cyl for cyl in []]
c = trimesh.creation.cylinder(radius=BTN_D/2,height=LID_T+2,sections=64)
c.apply_translation([0,y_a0+atom_c/2,(z_lb+z_lt)/2]); lcuts.append(c)
for sx in (-1,1): lcuts.append(sph(sx*BUMP_X,L_out-WALL/2,z_lb+0.1,BUMP_R+0.15))
for k in range(3):   # Griffrillen
    yy = L_out+LID_TAB-0.9-k*1.4
    lcuts.append(box(-8,8,yy-0.4,yy+0.4,z_lt-0.6,z_lt+1))
lid = D(lid,lcuts)

case.export('case-base.stl'); lid.export('case-sliding-lid.stl')
ov = trimesh.boolean.intersection([case,lid],engine='manifold')
print('Aussen %.1f x %.1f x %.1f | Deckel %.1f x %.1f x %.1f' % (2*half_out,L_out,z_top,2*xl,L_out+LID_TAB-y_l0,LID_T))
print('watertight', case.is_watertight, lid.is_watertight, '| Überschneidung Deckel/Gehäuse mm3:', round(ov.volume,3) if len(ov.faces) else 0)
print('z: Boden %.1f  Nutboden %.1f  Deckel %.2f..%.2f  Oberkante %.1f' % (FLOOR,z_g0,z_lb,z_lt,z_top))
