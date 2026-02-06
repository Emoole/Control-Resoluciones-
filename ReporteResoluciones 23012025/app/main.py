import os
import pandas as pd
import numpy as np
import logging
from sqlalchemy import text

from app.db import get_engine, get_engine_by_cfg
from app.queries import QUERY
from app.utils import cargar_credenciales
from datetime import datetime
from app.formatoExcel import aplicar_formato_excel
from app.emailUtils import enviar_reporte_email
from app.loggin_config import configurar_logging

configurar_logging()

logging.info("Inicio del proceso resoluciones: ")
def main():
    print("Iniciando programa...")
    
    # Conexión a la BD principal
    try:
        engine = get_engine()
        print("Conexión principal creada")
        logging.info("\n Inicio del proceso resoluciones: ")
    except Exception as e:
        print(f"Error conexión BD principal: {e}")
        logging.error("\n Error conexión BD principal", exc_info=True)
        return

    # Ejecutar consulta principal
    try:
        print("Ejecutando consulta principal...")
        logging.info("\n Ejecutando consulta principal...", exc_info=True)
        df = pd.read_sql(QUERY, engine)
    except Exception as e:
        print(f"Error ejecutando consulta principal: {e}")
        logging.error("\n Error ejecutando consulta principal", exc_info=True)
        return

    # Limpieza y normalización de los datos.
    df["Consecutivo_Inicial"] = pd.to_numeric(df["Consecutivo_Inicial"], errors="coerce")
    df["Consecutivo_Final"] = pd.to_numeric(df["Consecutivo_Final"], errors="coerce")
    df["FechaResol_Inicial"] = pd.to_datetime(df["FechaResol_Inicial"],dayfirst=True,errors="coerce")
    df["FechaResol_Final"] = pd.to_datetime(df["FechaResol_Final"],dayfirst=True,errors="coerce")
    # df["FechaResol_Final"] = pd.to_datetime(df["FechaResol_Final"],format="%Y-%m-%d",errors="coerce")

    df["NombreDB"] = (
        df["NombreDB"]
        .astype(str)
        .str.replace("\xa0", " ", regex=False)
        .str.replace(r"\s+", " ", regex=True)
        .str.strip()
        .str.replace("-", "_")
        .str.upper()
    )

    df["CadenaSQL"] = (
        df["CadenaSQL"]
        .astype(str)
        .str.replace("\xa0", " ", regex=False)
        .str.strip()
    )

    # Inicializar columnas de salida
    df["ConsecutivoActual"] = None
    df["Observacion"] = ""

    # Procesar por cada base de datos
    for nombre_db, df_db in df.groupby("NombreDB"):

        print(f"\n🔌 Procesando base: {nombre_db}")
        logging.info(f"\n🔌 Procesando base: {nombre_db}")

        # Cargar credenciales desde config.env
        cfg = cargar_credenciales(nombre_db)

        # print("CFG (debug):", cfg)

        # Validar SOLO campos obligatorios
        requeridos = ["user", "host", "database"]
        faltantes = [k for k in requeridos if not cfg.get(k)]

        if faltantes:
            print(f"Configuración incompleta para {nombre_db}: {faltantes}")
            logging.info(f"\n Configuración incompleta para: {nombre_db}: {faltantes}")
            df.loc[df_db.index, "Observacion"] = (
                f"Faltan parámetros: {', '.join(faltantes)}"
            )
            continue

        # Crear engine para esa base
        try:
            engine_db = get_engine_by_cfg(cfg)
        except Exception as e:
            print(f"Error creando engine para {nombre_db}: {e}")
            logging.error(f"Error creando engine para {nombre_db}", exc_info=True)
            df.loc[df_db.index, "Observacion"] = str(e)
            continue

        # Ejecutar CadenaSQL por cada resolución
        with engine_db.connect() as conn:
            for idx, fila in df_db.iterrows():
                try:
                    resultado = conn.execute(
                        text(fila["CadenaSQL"])
                    ).scalar()

                    df.loc[idx, "Consecutivo_Actual"] = (
                        resultado if resultado is not None else 0
                    )

                except Exception as e:
                    print(f"\n ⚠ Error fila {idx}: {e}")
                    logging.error(f"\n ⚠ Error fila {idx}", exc_info=True)
                    df.loc[idx, "Observacion"] = str(e)

    # Agregar observación
    #Fecha_Hoy = datetime.now().strftime("%Y-%m-%d")
    Fecha_Hoy = pd.Timestamp(datetime.now().date())
    Porc_Alerta = 0.8
    Dias_Alerta = 60
   
    df["Consecutivo_Actual"] = pd.to_numeric(df["Consecutivo_Actual"], errors="coerce")

    cond_rango = df["Consecutivo_Actual"] >= (df["Consecutivo_Final"] * Porc_Alerta)
    cond_fecha = (df["FechaResol_Final"] - Fecha_Hoy).dt.days <= Dias_Alerta
    cond_valor = (df["Consecutivo_Actual"]) <= 0

    #df["Observaciones"] = np.where(cond_rango | cond_fecha, "Rango o fecha próximos a vencerse", "")

    df["Observaciones"] = np.select(
        [
            cond_rango & cond_fecha,  # ambas condiciones
            cond_rango,               # solo consecutivo
            cond_fecha,                     # solo fecha
            cond_valor                #Consecutivo Cero  
        ],
        [
            "Rango y fecha próximos a vencerse",
            "Rango próximo a vencer",
            "Fecha próxima a vencer", 
            "Error al inspeccionar Consecutivo"
        ],
        default="Inspección Exitosa"  # si no cumple ninguna condición
    )
    
    # Exportar resultado
    
    os.makedirs("output", exist_ok=True)
    output_path = f"output/ControlResolucionesFacturacion_{datetime.now().strftime("%Y%m%d_%H%M")}.xlsx"

    df = df.sort_values(by=["FechaResol_Final", "Consecutivo_Actual", "Observaciones"], ascending=[True, False, True])
    df_Resoluciones = ['Descripcion', 'nroResol', 'Vigencia', 'Rango', 'Consecutivo_Actual', 'Prefijo', 'Observaciones']

    
    df[df_Resoluciones].to_excel(output_path, index=False, sheet_name="Resoluciones")

    print(f"Proceso finalizado. Archivo generado: {output_path}")
    logging.info(f"\n Proceso finalizado. Archivo generado: {output_path}")

    # Formato Excel
    aplicar_formato_excel(
        output_path,
        sheet_name="Resoluciones",
        columna_alerta="Observaciones",  # columna que dispara el color
    )

    # Enviar Correo Electronico
    #Parametros
    #destinatarios = ["eliana.monsalve@landers.com.co"]
    #cc = ["eliana.monsalve@landers.com.co"]
    cc = ["eliana.monsalve@landers.com.co", "sara.escobar@landers.com.co", "carlos.patino@landers.com.co"]
    destinatarios = ["luisa.gomez@landers.com.co", "maria.gutierrez@landers.com.co", "vivian.valencia@landers.com.co", "laura.sierra@landers.com.co"]
    asunto = f"Reporte de Control de Resoluciones {datetime.now().strftime('%Y-%m-%d')}"
    cuerpo = f"<p>Adjunto encontrarás el reporte de Control de Resoluciones {datetime.now().strftime('%Y-%m-%d')}. </p>"
    #output_path --Patch del archivo generado para enviar.

    try:
        enviar_reporte_email(destinatarios=destinatarios, cc=cc, asunto=asunto, cuerpo=cuerpo, archivo_adjunto=output_path)
    except Exception:
        logging.error("Proceso fallido: error en envío de correo", exc_info=True)

if __name__ == "__main__":
    configurar_logging()
    main()

#TODO --- AGREGAR FUNCION DE ENTREGA 

