import json
import urllib.request
import urllib.parse

# Base fija garantizada para Ruta 8
radares = [
    {"id": 1001, "lat": -33.7582, "lon": -61.9445, "max": "60", "nombre": "Venado Tuerto - Calle Long"},
    {"id": 1002, "lat": -33.7661, "lon": -61.9332, "max": "60", "nombre": "Venado Tuerto - Los Teros"},
    {"id": 1003, "lat": -33.7955, "lon": -61.7331, "max": "60", "nombre": "Acceso Hughes"},
    {"id": 1004, "lat": -33.7921, "lon": -61.6485, "max": "60", "nombre": "Travesía Wheelwright"},
    {"id": 1005, "lat": -33.9115, "lon": -60.5732, "max": "80", "nombre": "Variante Pergamino"},
    {"id": 1006, "lat": -34.4375, "lon": -59.4421, "max": "80", "nombre": "Puente San Andrés de Giles"},
    {"id": 1007, "lat": -34.4582, "lon": -58.9145, "max": "110", "nombre": "Ramal Pilar km 43"},
    {"id": 1008, "lat": -34.5398, "lon": -58.4765, "max": "100", "nombre": "General Paz y Balbín"},
    {"id": 1009, "lat": -34.5441, "lon": -58.4522, "max": "80", "nombre": "Avenida Lugones - Zona River"}
]

ids_vistos = set(r["id"] for r in radares)

# Busca todas las variantes de radares y controles de velocidad en Argentina
query = """
[out:json][timeout:45];
(
  node["highway"="speed_camera"](-55.2,-73.6,-21.7,-53.5);
  node["man_made"="surveillance"]["surveillance:type"="camera"](-55.2,-73.6,-21.7,-53.5);
  node["enforcement"="maxspeed"](-55.2,-73.6,-21.7,-53.5);
);
out body;
"""

params = urllib.parse.urlencode({'data': query})
url = f"https://overpass-api.de?{params}"

req = urllib.request.Request(
    url,
    headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) CopilotoRadares/1.0'}
)

try:
    with urllib.request.urlopen(req, timeout=50) as response:
        raw = response.read().decode('utf-8')
        result = json.loads(raw)
        elementos = result.get('elements', [])
        print(f"Elementos recibidos de OSM: {len(elementos)}")
        for el in elementos:
            if el['id'] not in ids_vistos:
                ids_vistos.add(el['id'])
                tags = el.get('tags', {})
                maxspeed = tags.get('maxspeed', '60')
                nombre = tags.get('name') or tags.get('ref') or tags.get('description') or "Control de velocidad"
                radares.append({
                    "id": el['id'],
                    "lat": el['lat'],
                    "lon": el['lon'],
                    "max": str(maxspeed),
                    "nombre": nombre
                })
except Exception as e:
    print("Error en descarga:", e)

with open("radares.json", "w", encoding="utf-8") as f:
    json.dump(radares, f, ensure_ascii=False, indent=2)

print(f"Total final guardado: {len(radares)}")
