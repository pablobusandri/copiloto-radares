import json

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

try:
    with open("export.geojson", "r", encoding="utf-8") as f:
        datos = json.load(f)
        for i, item in enumerate(datos.get("features", [])):
            coords = item.get("geometry", {}).get("coordinates", [])
            props = item.get("properties", {})
            if len(coords) >= 2:
                lon, lat = coords[0], coords[1]
                max_vel = props.get("maxspeed", "60")
                nombre = props.get("name") or props.get("ref") or "Control de velocidad"
                radares.append({
                    "id": 2000 + i,
                    "lat": float(lat),
                    "lon": float(lon),
                    "max": str(max_vel),
                    "nombre": str(nombre)
                })
    print("Archivo export.geojson procesado con éxito")
except Exception as e:
    print("Error leyendo export.geojson:", e)

with open("radares.json", "w", encoding="utf-8") as f:
    json.dump(radares, f, ensure_ascii=False, indent=2)

print(f"Total final guardado: {len(radares)}")
