
import os
from sqlalchemy import create_engine
from urllib.parse import quote_plus
from dotenv import load_dotenv

# -------------------------------------------------
# 🔹 Cargar variables de entorno
# -------------------------------------------------
load_dotenv("config/config.env")

# -------------------------------------------------
# 🔹 Configuración común
# -------------------------------------------------
DEFAULT_ODBC_DRIVER = "ODBC Driver 17 for SQL Server"
SQLALCHEMY_DRIVER = "mssql+pyodbc"


# -------------------------------------------------
# 🔹 Conexión a BD PRINCIPAL (por .env)
# -------------------------------------------------
def get_engine():
    user = os.getenv("DB_USER")
    password = os.getenv("DB_PASSWORD")
    host = os.getenv("DB_HOST")
    database = os.getenv("DB_NAME")

    if not all([user, password, host, database]):
        raise ValueError("❌ Credenciales incompletas para la BD principal")

    password = quote_plus(password)

    conn_str = (
        f"{SQLALCHEMY_DRIVER}://{user}:{password}"
        f"@{host}/{database}"
        f"?driver={DEFAULT_ODBC_DRIVER.replace(' ', '+')}"
    )

    return create_engine(
        conn_str,
        pool_pre_ping=True,
        pool_recycle=3600
    )


# -------------------------------------------------
# 🔹 Conexión dinámica por configuración
# -------------------------------------------------
def get_engine_by_cfg(cfg: dict):
    """
    cfg esperado:
    {
        "user": "usuario",
        "password": "password",
        "host": "servidor",
        "database": "nombre_db",
        "odbc_driver": "ODBC Driver 17 for SQL Server"  # opcional
    }
    """

    required = ["user", "password", "host", "database"]
    if not all(cfg.get(k) for k in required):
        raise ValueError(f"❌ Configuración incompleta: {cfg}")

    password = quote_plus(cfg["password"])
    odbc_driver = cfg.get("odbc_driver", DEFAULT_ODBC_DRIVER)

    conn_str = (
        f"{SQLALCHEMY_DRIVER}://{cfg['user']}:{password}"
        f"@{cfg['host']}/{cfg['database']}"
        f"?driver={odbc_driver.replace(' ', '+')}"
    )

    return create_engine(
        conn_str,
        pool_pre_ping=True,
        pool_recycle=3600
    )