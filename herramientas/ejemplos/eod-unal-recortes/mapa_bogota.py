# Mapa esquemático de Bogotá urbana por localidades, generado desde coordenadas aproximadas
# (centroides de cada localidad y un contorno urbano simplificado). Celdas de Voronoi
# recortadas al contorno, con un leve temblor de borde para que parezcan recortadas a mano.
import math, random
import numpy as np
from scipy.spatial import Voronoi
from shapely.geometry import Polygon, Point, box
from shapely.ops import unary_union

LON0, LAT0 = -74.215, 4.835
KM_LON = 111.32 * math.cos(math.radians(4.63))
KM_LAT = 110.57


def km(lat, lon):
    return ((lon - LON0) * KM_LON, (LAT0 - lat) * KM_LAT)


# Contorno urbano aproximado (lat, lon), en sentido horario desde el norte
CONTORNO = [(4.832, -74.072), (4.834, -74.030), (4.790, -74.024), (4.752, -74.027), (4.715, -74.033),
            (4.682, -74.043), (4.650, -74.052), (4.622, -74.058), (4.597, -74.062), (4.575, -74.068),
            (4.552, -74.075), (4.530, -74.083), (4.505, -74.092), (4.478, -74.102), (4.466, -74.118),
            (4.480, -74.134), (4.500, -74.150), (4.522, -74.166), (4.548, -74.180), (4.575, -74.196),
            (4.598, -74.214), (4.625, -74.207), (4.648, -74.186), (4.668, -74.172), (4.690, -74.160),
            (4.712, -74.150), (4.735, -74.138), (4.760, -74.124), (4.785, -74.106), (4.808, -74.090)]

# Centroides aproximados de la parte urbana de cada localidad (lat, lon) y nombre corto
LOCALIDADES = {
    'Usaquén': (4.735, -74.038, 'Usaquén'),
    'Suba': (4.752, -74.090, 'Suba'),
    'Chapinero': (4.655, -74.058, 'Chapinero'),
    'Barrios Unidos': (4.668, -74.074, 'B. Unidos'),
    'Engativá': (4.706, -74.112, 'Engativá'),
    'Teusaquillo': (4.638, -74.082, 'Teusaquillo'),
    'Fontibón': (4.676, -74.148, 'Fontibón'),
    'Santa Fe': (4.611, -74.064, 'Santa Fe'),
    'La Candelaria': (4.597, -74.073, 'Candelaria'),
    'Los Mártires': (4.606, -74.087, 'Mártires'),
    'Puente Aranda': (4.618, -74.113, 'P. Aranda'),
    'Antonio Nariño': (4.588, -74.098, 'A. Nariño'),
    'Kennedy': (4.625, -74.158, 'Kennedy'),
    'San Cristóbal': (4.562, -74.083, 'S. Cristóbal'),
    'Rafael Uribe Uribe': (4.568, -74.112, 'R. Uribe'),
    'Tunjuelito': (4.580, -74.134, 'Tunjuelito'),
    'Bosa': (4.610, -74.195, 'Bosa'),
    'Ciudad Bolívar': (4.540, -74.156, 'C. Bolívar'),
    'Usme': (4.505, -74.112, 'Usme'),
}
UNAL = km(4.6365, -74.0835)   # Ciudad Universitaria


def _temblor(coords, amp, seed):
    """Añade puntos intermedios con un leve desvío perpendicular (borde de tijera)."""
    rnd = random.Random(seed)
    out = []
    for (x1, y1), (x2, y2) in zip(coords, coords[1:]):
        L = math.hypot(x2 - x1, y2 - y1)
        n = max(1, int(L / 1.6))
        for j in range(n):
            t = j / n
            x, y = x1 + (x2 - x1) * t, y1 + (y2 - y1) * t
            if j:
                nx, ny = -(y2 - y1) / L, (x2 - x1) / L
                d = rnd.uniform(-amp, amp)
                x, y = x + nx * d, y + ny * d
            out.append((x, y))
    return out


def piezas():
    """{nombre: {'pts': [(x,y) km], 'c': (cx, cy) km, 'corto': str}} y el contorno en km."""
    contorno = Polygon([km(a, b) for a, b in CONTORNO]).buffer(0)
    nombres = list(LOCALIDADES)
    semillas = np.array([km(LOCALIDADES[n][0], LOCALIDADES[n][1]) for n in nombres])
    lejos = np.array([[-200, -200], [200, -200], [-200, 200], [200, 200]])
    vor = Voronoi(np.vstack([semillas, lejos]))
    out = {}
    for i, n in enumerate(nombres):
        reg = vor.regions[vor.point_region[i]]
        celda = Polygon([vor.vertices[j] for j in reg if j >= 0]).intersection(contorno)
        if celda.geom_type != 'Polygon':
            celda = max(celda.geoms, key=lambda g: g.area)
        # el temblor solo en bordes internos sería ideal; con amplitud pequeña se ve bien en todos
        pts = _temblor(list(celda.exterior.coords), 0.12, i * 7 + 3)
        c = celda.representative_point()
        out[n] = {'pts': pts, 'c': (c.x, c.y), 'corto': LOCALIDADES[n][2], 'area': celda.area}
    return out, contorno


if __name__ == '__main__':
    p, cont = piezas()
    minx, miny, maxx, maxy = cont.bounds
    print('ancho km', round(maxx - minx, 1), 'alto km', round(maxy - miny, 1))
    for n, d in p.items():
        print(f'{n:20s} área {d["area"]:6.1f} km²')
