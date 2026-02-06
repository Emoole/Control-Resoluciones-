import os
from dotenv import load_dotenv
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
ENV_PATH = BASE_DIR / "config" / "config.env"

load_dotenv(dotenv_path=ENV_PATH, override=True)

def limpiar(valor):
    if valor is None:
        return None
    return (
        str(valor)
        .replace('\xa0', ' ')
        .strip()
    )

#print("utils cargado")
#print("ENV PATH:", ENV_PATH)

def cargar_credenciales(nombre_db: str):
    key = nombre_db.upper()

    def get(key_name):
        val = os.getenv(key_name)
        if val is None:
            return None
        return (
            val
            .replace('"', '')
            .replace("'", '')
            .strip()
        )

    return {
        "user": get(f"{key}_USER"),
        "password": get(f"{key}_PASSWORD"),
        "host": get(f"{key}_HOST"),
        "database": get(f"{key}_NAME"),
    }
