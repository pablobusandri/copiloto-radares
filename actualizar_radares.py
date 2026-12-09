import json
import urllib.request
import urllib.parse
import time

# 1. Cargamos únicamente los radares exactos desde export.geojson
radares_base = []

try:
    with open("export.geojson", "r", encoding="utf-8") as f:
        datos = json.load(f)
        for i, item in enumerate(datos.get("features", [])):
            coords = item.get("geometry", {}).get("coordinates", [])
            props = item.get("properties", {})
            if len(coords) >= 2:
                radares_base.append({
                    "id": 2000 + i,
                    "lat": float(coords[1]),
                    "lon": float(coords[0]),
                    "max": str(props.get("maxspeed", "60")),
                    "nombre": str(props.get("name") or props.get("ref") or "Control de velocidad")
                })
except Exception:
    pass

# 2. Intentamos descargar novedades en vivo rotando entre 3 servidores mundiales
servidores = [
    "https://overpass-api.de",
    "https://overpass-api.de",
    "https://kumi.systems"
]

query = '[out:json][timeout:40];node["highway"="speed_camera"](-55.2,-73.6,-21.7,-53.5);out body;'
nuevos_radares = []

for srv in servidores:
    try:
        params = urllib.parse.urlencode({'data': query})
        req = urllib.request.Request(
            f"{srv}?{params}",
            headers={'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) CopilotoRadares/2.0'}
        )
        with urllib.request.urlopen(req, timeout=45) as resp:
            texto = resp.read().decode('utf-8')
            if texto.strip().startswith('{'):
                data_json = json.loads(texto)
                elementos = data_json.get('elements', [])
                if len(elementos) > 1000:
                    for el in elementos:
                        tags = el.get('tags', {})
                        nuevos_radares.append({
                            "id": el['id'],
                            "lat": el['lat'],
                            "lon": el['lon'],
                            "max": str(tags.get('maxspeed', '60')),
                            "nombre": str(tags.get('name') or tags.get('ref') or "Control de velocidad")
                        })
                    print(f"Actualización automática exitosa desde {srv}: {len(nuevos_radares)} radares")
                    break
    except Exception:
        time.sleep(3)

# 3. Guardamos solo los puntos reales y exactos (1.683 actuales o los nuevos descargados)
lista_final = nuevos_radares if len(nuevos_radares) > 1000 else radares_base

with open("radares.json", "w", encoding="utf-8") as f:
    json.dump(lista_final, f, ensure_ascii=False, indent=2)

print(f"Total exacto guardado: {len(lista_final)} radares")
