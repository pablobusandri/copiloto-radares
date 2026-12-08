import json
import urllib.request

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

# Fuentes directas sin bloqueo de IP (Portal Datos Abiertos Argentina / ANSV)
fuentes = [
    "https://transporte.gob.ar",
    "https://githubusercontent.com"
]

descargado = False
for url in fuentes:
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=20) as response:
            datos = json.loads(response.read().decode('utf-8'))
            items = datos.get('features', datos) if isinstance(datos, dict) else datos
            for i, item in enumerate(items):
                if isinstance(item, dict):
                    # Soporta formato GeoJSON o JSON plano
                    if 'geometry' in item and 'coordinates' in item['geometry']:
                        lon, lat = item['geometry']['coordinates'][:2]
                        props = item.get('properties', {})
                        max_vel = props.get('maxspeed') or props.get('velocidad') or "60"
                        nombre = props.get('name') or props.get('localidad') or "Radar Fijo"
                    else:
                        lat = item.get('lat') or item.get('latitud')
                        lon = item.get('lon') or item.get('longitud')
                        max_vel = item.get('max') or item.get('velocidad') or "60"
                        nombre = item.get('nombre') or item.get('localidad') or "Radar Fijo"
                    
                    if lat and lon:
                        radares.append({
                            "id": 2000 + i,
                            "lat": float(lat),
                            "lon": float(lon),
                            "max": str(max_vel),
                            "nombre": str(nombre)
                        })
            print(f"Descarga exitosa desde: {url}")
            descargado = True
            break
    except Exception as e:
        print(f"Fuente no disponible ({url}): {e}")

with open("radares.json", "w", encoding="utf-8") as f:
    json.dump(radares, f, ensure_ascii=False, indent=2)

print(f"Total final guardado: {len(radares)}")
