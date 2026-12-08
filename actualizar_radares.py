import json
import urllib.request
import urllib.parse

# Consulta TODOS los radares fijos cargados en la República Argentina
query = """
[out:json][timeout:60];
(
  node["highway"="speed_camera"](-55.20,-73.60,-21.70,-53.50);
);
out body;
"""

url = "https://overpass-api.de"
data = urllib.parse.urlencode({'data': query}).encode('utf-8')
req = urllib.request.Request(url, data=data)

with urllib.request.urlopen(req) as response:
    result = json.loads(response.read().decode('utf-8'))

# Base fija garantizada para los accesos críticos de Ruta 8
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

for el in result.get('elements', []):
    tags = el.get('tags', {})
    maxspeed = tags.get('maxspeed', '60')
    nombre = tags.get('name') or tags.get('ref') or "Control de velocidad"
    radares.append({
        "id": el['id'],
        "lat": el['lat'],
        "lon": el['lon'],
        "max": str(maxspeed),
        "nombre": nombre
    })

with open("radares.json", "w", encoding="utf-8") as f:
    json.dump(radares, f, ensure_ascii=False, indent=2)
