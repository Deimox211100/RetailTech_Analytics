import os
from dotenv import load_dotenv

# Cargar variables de entorno estáticas globalmente
load_dotenv()

# Rutas dinámicas seguras inferidas desde la ubicación del proyecto
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "retail.duckdb")
REPORT_PATH = os.path.join(BASE_DIR, "outputs", "reporte_calidad.md")
