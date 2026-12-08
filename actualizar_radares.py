import json
import urllib.request
import urllib.parse
import time

# 1. Cargamos tu base sólida de 1.692 radares (export.geojson + Ruta 8) como respaldo garantizado
radares_base = [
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
                    # Mantenemos los 9 fijos de Ruta 8 + todos los nuevos descargados
                    nuevos_radares = radares_base[:9]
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
    except Exception as e:
        print(f"Servidor {srv} ocupado, probando el siguiente...")
        time.sleep(3)

# 3. Solo reemplazamos la base si la descarga automática trajo datos completos; si no, mantenemos los 1.692
lista_final = nuevos_radares if len(nuevos_radares) > 1000 else radares_base

with open("radares.json", "w", encoding="utf-8") as f:
    json.dump(lista_final, f, ensure_ascii=False, indent=2)

print(f"Total activo en la app: {len(lista_final)} radares")
