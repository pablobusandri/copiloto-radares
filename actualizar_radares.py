import json
import urllib.request
import urllib.parse
import time

# Dividimos Argentina en 3 franjas para que el servidor responda rápido y sin cortes
franjas = [
    (-36.50, -66.00, -29.00, -56.50), # Centro (Santa Fe, Buenos Aires, Córdoba, Entre Ríos, La Pampa)
    (-29.00, -69.50, -21.70, -53.50), # Norte (NOA y NEA)
    (-55.20, -73.60, -36.50, -56.50)  # Sur y Patagonia
]

    query = f"""
    [out:json][timeout:45];
    node["highway"="speed_camera"]({sur},{oeste},{norte},{este});
    out body;
    """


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

for sur, oeste, norte, este in franjas:
    query = f"""
    [out:json][timeout:45];
    node["highway"="speed_camera"]({sur},{oeste},{norte},{este});
    out body;
    """
    data = urllib.parse.urlencode({'data': query}).encode('utf-8')
    req = urllib.request.Request(
        url, 
        data=data, 
        headers={'User-Agent': 'CopilotoRadaresAR/1.0 (https://github.com)'}
    )
    try:
        with urllib.request.urlopen(req, timeout=50) as response:
            result = json.loads(response.read().decode('utf-8'))
            for el in result.get('elements', []):
                if el['id'] not in ids_vistos:
                    ids_vistos.add(el['id'])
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
        time.sleep(2) # Pausa breve entre franjas para no saturar el servidor
    except Exception as e:
        print(f"Error en franja ({sur}, {oeste}):", e)

with open("radares.json", "w", encoding="utf-8") as f:
    json.dump(radares, f, ensure_ascii=False, indent=2)

print(f"Total final guardado: {len(radares)} radares")
