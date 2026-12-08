import json
import urllib.request
import urllib.parse
import csv
import io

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

query = '[out:csv(::id,::lat,::lon,"maxspeed","name";false;",")][timeout:30];node["highway"="speed_camera"](-55.2,-73.6,-21.7,-53.5);out;'

# Enviamos la consulta por URL (método GET) para evitar el Error 405
url = "https://overpass-api.de" + urllib.parse.quote(query)

req = urllib.request.Request(
    url,
    headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) CopilotoRadares/1.0'}
)

try:
    with urllib.request.urlopen(req, timeout=35) as response:
        texto_csv = response.read().decode('utf-8')
        lector = csv.reader(io.StringIO(texto_csv), delimiter=',')
        for fila in lector:
            if len(fila) >= 3:
                try:
                    rid = int(fila[0])
                    lat = float(fila[1])
                    lon = float(fila[2])
                    max_vel = fila[3] if len(fila) > 3 and fila[3] else "60"
                    nombre = fila[4] if len(fila) > 4 and fila[4] else "Control de velocidad"
                    radares.append({
                        "id": rid,
                        "lat": lat,
                        "lon": lon,
                        "max": str(max_vel),
                        "nombre": nombre
                    })
                except ValueError:
                    continue
    print("CSV descargado correctamente")
except Exception as e:
    print("Error en descarga:", e)

with open("radares.json", "w", encoding="utf-8") as f:
    json.dump(radares, f, ensure_ascii=False, indent=2)

print(f"Total final: {len(radares)}")
