import os
import duckdb
from langchain_core.tools import tool
from config import DB_PATH, REPORT_PATH

@tool
def obtener_esquema(tabla: str) -> str:
    """
    Retorna las columnas y tipos de datos de una tabla específica de DuckDB.
    Para obtener un catálogo general de TODAS las tablas de los esquemas 'retail' y 'analytics', 
    pasa el string literal '*' como argumento. 
    ¡Utiliza esto de forma rutinaria antes de "ejecutar_sql" para conocer las columnas disponibles 
    verídicas evitando alucinar columnas inexistentes!
    """
    try:
        # Sanar el input porque el LLM a veces inserta saltos de línea o comillas extraigas ('*' o "*\n")
        tabla = tabla.strip("'\"\n ")
        with duckdb.connect(DB_PATH, read_only=True) as con:
            if tabla == "*":
                query = "SELECT table_schema, table_name FROM information_schema.tables WHERE table_schema IN ('retail', 'analytics')"
                result = con.execute(query).df()
                if result.empty:
                    return "No se detectaron tablas en los esquemas 'retail' o 'analytics'."
                return f"Diccionario de Modelos y Tablas disponibles:\n{result.to_string(index=False)}"
            else:
                t_name = tabla.split('.')[-1]
                query = f"SELECT column_name, data_type FROM information_schema.columns WHERE table_name = '{t_name}'"
                result = con.execute(query).df()
                if result.empty:
                    return f"La entidad '{tabla}' NO existe o denega permisos de acceso de lectura. Revisa el nombre o usa '*' para descubrir las tablas."
                return f"Esquema exacto de tabla/vista '{tabla}':\n{result.to_string(index=False)}"
    except Exception as e:
        return f"Excepción interna (Schema Retrieval): {str(e)}"

@tool
def ejecutar_sql(query: str) -> str:
    """
    Ejecuta una consulta analítica SQL de lenguaje de consulta estándar directamente dentro de DuckDB y retorna el resultado de salida.
    Regla Obligatoria 1: Confirma los nombres reales de las columnas aplicando la Tool 'obtener_esquema' SIEMPRE antes de generar una consulta hacia acá.
    Regla Obligatoria 2: Respeta invariablemente la nomenclatura 'esquema.tabla', ej. 'analytics.mart_ventas_globales_diarias' en tus SELECTs.
    """
    try:
        with duckdb.connect(DB_PATH, read_only=True) as con:
            result = con.execute(query).df()
            if result.empty:
                return "Ejecución correcta de SQL (Sin datos devueltos: 0 Renglones)."
            return result.head(50).to_string(index=False)
    except Exception as e:
        return f"Error SQL: Fallo interpretando el SQL ({str(e)}). Revalida la Query y nombres de columnas usando tu razonamiento interno."

@tool
def resumir_reporte_calidad() -> str:
    """
    Lee en vivo el archivo autogenerado en MD ./outputs/reporte_calidad.md y retorna su documentación exhaustiva textualmente.
    Invocalo cada que tu usuario busque informarse sobre metodologías de limpieza ETL, ofuscaciones PII globales o simplemente 
    rendimiento y estadísticos expuestos pos-ejecución del Pipeline Python.
    """
    if not os.path.exists(REPORT_PATH):
        return f"Hubo un bloqueo I/O. El sistema no localizó el layout de calidad proyectado en: {REPORT_PATH}."
    try:
        with open(REPORT_PATH, "r", encoding="utf-8") as f:
            return f.read()
    except Exception as e:
        return f"Fractura persistente de lectura de metadata textual: {str(e)}"

TOOLS_LIST = [obtener_esquema, ejecutar_sql, resumir_reporte_calidad]
