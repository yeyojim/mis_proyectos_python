import json
import os
import shutil

# Usar ruta absoluta relativa a este archivo para evitar problemas con el CWD
RUTA_DB = os.path.join(os.path.dirname(__file__), "estudiantes.json")
RUTA_BACKUP = RUTA_DB + ".bak"

def cargar_estudiantes():
    # Si no existe el archivo, crearlo con lista vacía
    if not os.path.exists(RUTA_DB):
        with open(RUTA_DB, "w") as f:
            json.dump([], f, indent=4)
        return []

    # Si existe pero está vacío o corrupto
    try:
        with open(RUTA_DB, "r") as f:
            data = json.load(f)
            if isinstance(data, list):
                return data
            else:
                return []
    except Exception:
        # Si está corrupto lo reescribimos
        with open(RUTA_DB, "w") as f:
            json.dump([], f, indent=4)
        return []

def guardar_estudiantes(estudiantes):
    try:
        # Asegurar que el directorio existe
        db_dir = os.path.dirname(RUTA_DB)
        if db_dir and not os.path.exists(db_dir):
            os.makedirs(db_dir, exist_ok=True)

        # Crear copia de seguridad (si el archivo existe, hacer backup antes de sobrescribir)
        if os.path.exists(RUTA_DB):
            try:
                shutil.copy2(RUTA_DB, RUTA_BACKUP)
            except Exception:
                # Si falla el backup, continuar igual (no es crítico)
                pass

        with open(RUTA_DB, "w") as f:
            json.dump(estudiantes, f, indent=4)
        return True
    except Exception:
        # No elevar excepción para no romper la UI; devolver False para indicar fallo
        return False

def restaurar_desde_backup():
    """Restaura la base de datos desde el archivo de backup (.bak).
    Devuelve True si la restauración fue exitosa, False si no hay backup o falló."""
    if not os.path.exists(RUTA_BACKUP):
        return False
    try:
        shutil.copy2(RUTA_BACKUP, RUTA_DB)
        return True
    except Exception:
        return False
