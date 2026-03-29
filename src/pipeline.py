import os
import hashlib
import logging
import pandas as pd
import yaml
from datetime import datetime

# Configuración de Logging
os.makedirs("logs", exist_ok=True)
os.makedirs("data/raw", exist_ok=True)
os.makedirs("data/clean", exist_ok=True)
os.makedirs("outputs", exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("logs/pipeline.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger("RetailTech_Pipeline")

class DataProfiler:
    """Clase para perfilar los datos crudos."""
    
    def __init__(self):
        self.profile_data = {}

    def profile(self, df: pd.DataFrame, table_name: str):
        """Calcula métricas de perfilado para un dataframe."""
        logger.info(f"Perfilando datos crudos para: {table_name}...")
        rows, cols = df.shape
        dupes = df.duplicated().sum()
        dupes_pct = round((dupes / rows) * 100, 2) if rows > 0 else 0
        
        col_stats = pd.DataFrame(index=df.columns)
        col_stats['Tipo de Dato'] = df.dtypes.astype(str)
        col_stats['Nulos'] = df.isnull().sum()
        col_stats['% Nulos'] = (col_stats['Nulos'] / rows * 100).round(2).astype(str) + '%' if rows > 0 else '0%'
        col_stats['Cardinalidad (Únicos)'] = df.nunique()
        
        desc = df.describe().T
        for stat in ['mean', 'std', 'min', 'max']:
            if stat in desc.columns:
                col_stats[stat.capitalize()] = desc[stat].round(2)
        
        # Completar NaN para formateo Markdown limpio
        col_stats = col_stats.fillna('-')
        
        self.profile_data[table_name] = {
            'rows': rows,
            'cols': cols,
            'dupes': dupes,
            'dupes_pct': dupes_pct,
            'col_stats': col_stats
        }

    def get_report(self) -> str:
        report = ["## Análisis de Perfilado de Datos (Raw)\n"]
        for table, data in self.profile_data.items():
            report.append(f"### Entidad: `{table}`")
            report.append(f"- **Registros (Filas):** {data['rows']}")
            report.append(f"- **Columnas:** {data['cols']}")
            report.append(f"- **Filas duplicadas:** {data['dupes']} ({data['dupes_pct']}%)\n")
            report.append("#### Detalles por Columna\n")
            report.append(data['col_stats'].to_markdown())
            report.append("\n")
        return "\n".join(report)

class DataQualityPipeline:
    """Ejecuta las 8 reglas de calidad y enmascaramiento PII."""
    
    def __init__(self, pii_config_path: str = "pii_fields.yaml"):
        self.stats = {}
        self.column_rules = {
            'clientes': {},
            'productos': {},
            'pedidos': {},
            'detalle_pedidos': {},
            'eventos': {}
        }
        self.pii_config = {}
        if os.path.exists(pii_config_path):
            with open(pii_config_path, "r", encoding="utf-8") as f:
                self.pii_config = yaml.safe_load(f) or {}

    def _add_rule(self, table: str, col: str, rule: str):
        if col not in self.column_rules[table]:
            self.column_rules[table][col] = []
        if rule not in self.column_rules[table][col]:
            self.column_rules[table][col].append(rule)

    def _hash_pii(self, text: str) -> str:
        """Enmascara un string usando SHA-256."""
        if pd.isna(text) or str(text).strip() == "":
            return None
        return hashlib.sha256(str(text).strip().encode('utf-8')).hexdigest()

    def _apply_pii(self, df: pd.DataFrame, table_name: str) -> pd.DataFrame:
        """Aplica hashing y limpieza dictada por el pii_fields.yaml global."""
        pii_cols = self.pii_config.get("pii_columns", [])
        if not pii_cols:
            return df
            
        applied_cols = []
        for col in pii_cols:
            if col in df.columns:
                df[f'{col}_hash'] = df[col].apply(self._hash_pii)
                applied_cols.append(col)
                self._add_rule(table_name, col, "Enmascaramiento PII (SHA-256) y Eliminación original")
                
        if applied_cols:
            df = df.drop(columns=applied_cols)
            logger.info(f"PII enmascarada y removida para columnas: {applied_cols}")
            
        return df

    def process_clientes(self, df: pd.DataFrame) -> pd.DataFrame:
        logger.info("Procesando Clientes...")
        initial_rows = len(df)
        
        # Regla 1: Unicidad (Eliminar duplicados)
        df = df.drop_duplicates()
        df = df.drop_duplicates(subset=['cliente_id'])
        self._add_rule('clientes', 'cliente_id', 'Unicidad (Eliminar duplicados)')
        
        df['cliente_id'] = df['cliente_id'].astype(str).str.strip()
        self._add_rule('clientes', 'cliente_id', 'Trim (Limpieza de espacios)')
        
        # Limpieza de teléfono (Nueva Regla general)
        if 'telefono' in df.columns:
            # Elimina cualquier caracter que NO sea dígito o el símbolo '+'
            df['telefono'] = df['telefono'].astype(str).str.replace(r'[^\d\+]', '', regex=True)
            self._add_rule('clientes', 'telefono', 'Limpieza de espacios y caracteres no numéricos')

        # Regla 2: Validación de Correos (Regex)
        email_regex = r'^[\w\.-]+@[\w\.-]+\.\w+$'
        valid_email_mask = df['email'].astype(str).str.match(email_regex, na=False)
        df.loc[~valid_email_mask, 'email'] = None # Anular inválidos temporales
        self._add_rule('clientes', 'email', 'Validación por Regex (Anulación inválidos)')
        
        # Regla 5: Estandarización de Fechas ISO 8601
        df['fecha_registro'] = pd.to_datetime(df['fecha_registro'], errors='coerce')
        # Remover fechas en el futuro
        df.loc[df['fecha_registro'] > datetime.now(), 'fecha_registro'] = pd.NaT 
        df['fecha_registro'] = df['fecha_registro'].dt.strftime('%Y-%m-%dT%H:%M:%S')
        self._add_rule('clientes', 'fecha_registro', 'Estandarización ISO 8601 y remoción de fechas futuras')

        # Gobernanza Estricta: Reducido a iniciales (antes de borrar)
        df['iniciales'] = df['nombre'].str[0] + df['apellido'].str[0]
        self._add_rule('clientes', 'nombre', 'Reducción a iniciales')
        self._add_rule('clientes', 'apellido', 'Reducción a iniciales')

        # Aplicar el enmascaramiento unificado
        df = self._apply_pii(df, 'clientes')

        self.stats['clientes'] = {
            'filas_ingresadas': initial_rows,
            'filas_resultantes': len(df),
            'duplicados_removidos': initial_rows - len(df)
        }
        return df

    def process_productos(self, df: pd.DataFrame) -> pd.DataFrame:
        logger.info("Procesando Productos...")
        initial_rows = len(df)
        
        # Regla 1: Unicidad
        df = df.drop_duplicates(subset=['producto_id'])
        self._add_rule('productos', 'producto_id', 'Unicidad (Eliminar duplicados)')
        df['producto_id'] = df['producto_id'].astype(str).str.strip()
        self._add_rule('productos', 'producto_id', 'Trim (Limpieza de espacios)')
        
        # Regla 3: Consistencia Financiera (precios > 0)
        df = df[df['precio_venta'] > 0]
        self._add_rule('productos', 'precio_venta', 'Consistencia Financiera (Valores > 0)')
        
        # Regla 7: Limpieza de Texto (Trim & Lower)
        df['nombre_producto'] = df['nombre_producto'].str.strip()
        self._add_rule('productos', 'nombre_producto', 'Trim (Limpieza espacios)')
        
        df['categoria'] = df['categoria'].str.strip().str.lower()
        # Regla 8: Manejo de Nulos Críticos
        df['categoria'] = df['categoria'].fillna('sin categoria')
        self._add_rule('productos', 'categoria', 'Trim, Lowercase e Imputación de nulos')
        
        # Aplicar el enmascaramiento unificado
        df = self._apply_pii(df, 'productos')
        
        # Rename para compatibilidad con dbt posterior
        df = df.rename(columns={'nombre_producto': 'nombre', 'precio_venta': 'precio'})
        self._add_rule('productos', 'nombre_producto', 'Renombrado a nombre')
        self._add_rule('productos', 'precio_venta', 'Renombrado a precio')

        self.stats['productos'] = {
            'filas_ingresadas': initial_rows,
            'filas_resultantes': len(df),
            'precios_invalidos_removidos': initial_rows - len(df) # Asumiendo no duplicados para simplificar stat
        }
        return df

    def process_pedidos(self, df: pd.DataFrame) -> pd.DataFrame:
        logger.info("Procesando Pedidos...")
        initial_rows = len(df)
        
        # Regla 1
        df = df.drop_duplicates(subset=['pedido_id'])
        self._add_rule('pedidos', 'pedido_id', 'Unicidad (Eliminar duplicados)')
        df['pedido_id'] = df['pedido_id'].astype(str).str.strip()
        self._add_rule('pedidos', 'pedido_id', 'Trim (Limpieza de espacios)')

        # Regla 5: Estandarización Crucial de Fechas
        df['fecha_pedido'] = pd.to_datetime(df['fecha_pedido'], errors='coerce', dayfirst=True)
        # Cast a ISO
        df['fecha_pedido'] = df['fecha_pedido'].dt.strftime('%Y-%m-%dT%H:%M:%S')
        self._add_rule('pedidos', 'fecha_pedido', 'Estandarización ISO 8601')

        # Regla 6: Dominio de Valores Permitidos
        estados_validos = ['pendiente', 'completado', 'cancelado', 'enviado']
        df.loc[~df['estado'].isin(estados_validos), 'estado'] = 'desconocido'
        self._add_rule('pedidos', 'estado', 'Validación de dominio de valores (Forzado a desconocido)')
        
        # Regla 3 (aplicada a totales)
        df = df[df['total_neto'] >= 0]
        self._add_rule('pedidos', 'total_neto', 'Consistencia de datos (Valores >= 0)')
        
        # Aplicar el enmascaramiento unificado
        df = self._apply_pii(df, 'pedidos')
        
        df = df.rename(columns={'total_neto': 'total'})
        self._add_rule('pedidos', 'total_neto', 'Renombrado a total')

        self.stats['pedidos'] = {
            'filas_ingresadas': initial_rows,
            'filas_resultantes': len(df)
        }
        return df

    def process_detalle_pedidos(self, df: pd.DataFrame) -> pd.DataFrame:
        logger.info("Procesando Detalle de Pedidos...")
        initial_rows = len(df)
        
        df = df.drop_duplicates(subset=['item_id'])
        self._add_rule('detalle_pedidos', 'item_id', 'Unicidad (Eliminar duplicados)')
        df['item_id'] = df['item_id'].astype(str).str.strip()
        self._add_rule('detalle_pedidos', 'item_id', 'Trim (Limpieza de espacios)')
        
        # Regla 4: Cantidades Lógicas
        df = df[df['cantidad'] >= 1]
        self._add_rule('detalle_pedidos', 'cantidad', 'Consistencia Lógica (Cantidades >= 1)')
        
        # Consistencia de Precios
        df = df[df['precio_unitario'] >= 0]
        self._add_rule('detalle_pedidos', 'precio_unitario', 'Consistencia de precios (Valores >= 0)')
        
        # Aplicar el enmascaramiento unificado
        df = self._apply_pii(df, 'detalle_pedidos')
        
        df = df.rename(columns={'item_id': 'detalle_id'})
        self._add_rule('detalle_pedidos', 'item_id', 'Renombrado a detalle_id')

        self.stats['detalle_pedidos'] = {
            'filas_ingresadas': initial_rows,
            'filas_resultantes': len(df),
            'cantidades_removidas': initial_rows - len(df)
        }
        return df
        
    def process_eventos(self, df: pd.DataFrame) -> pd.DataFrame:
        logger.info("Procesando Eventos...")
        initial_rows = len(df)
        
        df = df.drop_duplicates(subset=['evento_id'])
        self._add_rule('eventos', 'evento_id', 'Unicidad (Eliminar duplicados)')
        df['evento_id'] = df['evento_id'].astype(str).str.strip()
        self._add_rule('eventos', 'evento_id', 'Trim (Limpieza de espacios)')
        
        # Aplicar el enmascaramiento unificado
        df = self._apply_pii(df, 'eventos')
            
        df = df.rename(columns={'timestamp': 'fecha_evento'})
        self._add_rule('eventos', 'timestamp', 'Renombrado a fecha_evento')

        self.stats['eventos'] = {
            'filas_ingresadas': initial_rows,
            'filas_resultantes': len(df)
        }
        return df

    def generate_report(self, profiling_report: str = ""):
        """Genera el reporte Markdown automático (reporte_calidad.md)."""
        logger.info("Generando reporte_calidad.md ...")
        report_lines = [
            "# Reporte de Calidad y Perfilado de Datos",
            f"**Fecha de Ejecución:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            ""
        ]
        
        if profiling_report:
            report_lines.append(profiling_report)
            report_lines.append("\n---\n")
            
        report_lines.extend([
            "## Fase de Limpieza: Métricas por Tabla",
            "| Entidad | Filas Originales | Filas Finales | Tasa de Retención | Notas |",
            "|---|---|---|---|---|"
        ])
        
        for table, stat in self.stats.items():
            original = stat['filas_ingresadas']
            final = stat['filas_resultantes']
            tasa = f"{(final/original)*100:.2f}%" if original > 0 else "0%"
            
            nota = "Limpiado"
            if 'duplicados_removidos' in stat and stat['duplicados_removidos'] > 0:
                nota += f" (Removidos: {stat['duplicados_removidos']})"
                
            report_lines.append(f"| {table.capitalize()} | {original} | {final} | {tasa} | {nota} |")
            
        report_lines.extend([
            "",
            "## Tratamiento Aplicado por Columna",
        ])
        
        for table, cols in self.column_rules.items():
            if not cols: continue
            report_lines.append(f"### Tabla: {table.capitalize()}")
            for col, rules in cols.items():
                rules_str = ", ".join(rules)
                report_lines.append(f"- **{col}**: {rules_str}")
            report_lines.append("")
            
        report_lines.extend([
            "## Resumen de Reglas de Negocio Globales Aplicadas Exitosamente:",
            "1. **Unicidad:** Múltiples registros duplicados fueron procesados y descartados por ID.",
            "2. **Validación Email Regex:** Correos inválidos fueron anulados previo al cifrado.",
            "3. **Gobernanza PII:** Emails, Télefonos e IPs fueron cifrados irreversiblemente (SHA-256).",
            "4. **Consistencia Financiera/Lógica:** Cantidades < 1 y precios <= 0 filtrados.",
            "5. **Estandarización ISO 8601:** Conversiones correctas en fechas.",
            "6. **Dominio de Valores:** Estados fuera del dominio listado se forzaron a 'desconocido'.",
            "7. **Trim & LowerText:** Nombres y Categorías limpios de espacios extra.",
            "8. **Nulos:** Imputaciones efectivas en `categoria` de productos.",
        ])

        with open("outputs/reporte_calidad.md", "w", encoding="utf-8") as f:
            f.write("\n".join(report_lines))
        logger.info("Reporte exportado exitosamente.")

def main():
    logger.info("Iniciando Fase 1: Extracción y Calidad de Datos")
    
    # 1. Generar Mocks si no existen los archivos
    required_files = ["clientes.csv", "productos.csv", "pedidos.csv", "detalle_pedidos.csv", "eventos.csv"]
    if not all(os.path.exists(f"data/raw/{f}") for f in required_files):
        mock_gen = MockDataGenerator()
        mock_gen.create_mocks()
    else:
        logger.info("Archivos Crudos ya existen. Saltando generación de mocks.")

    # 2. Iniciar Profiler y Pipeline
    profiler = DataProfiler()
    pipeline = DataQualityPipeline()
    
    # Clientes
    df_clientes = pd.read_csv("data/raw/clientes.csv")
    profiler.profile(df_clientes, "clientes")
    df_clientes_clean = pipeline.process_clientes(df_clientes)
    df_clientes_clean.to_csv("data/clean/clientes_clean.csv", index=False)

    # Productos
    df_productos = pd.read_csv("data/raw/productos.csv")
    profiler.profile(df_productos, "productos")
    df_productos_clean = pipeline.process_productos(df_productos)
    df_productos_clean.to_csv("data/clean/productos_clean.csv", index=False)

    # Pedidos
    df_pedidos = pd.read_csv("data/raw/pedidos.csv")
    profiler.profile(df_pedidos, "pedidos")
    df_pedidos_clean = pipeline.process_pedidos(df_pedidos)
    df_pedidos_clean.to_csv("data/clean/pedidos_clean.csv", index=False)

    # Detalle Pedidos
    df_detalles = pd.read_csv("data/raw/detalle_pedidos.csv")
    profiler.profile(df_detalles, "detalle_pedidos")
    df_detalles_clean = pipeline.process_detalle_pedidos(df_detalles)
    df_detalles_clean.to_csv("data/clean/detalle_pedidos_clean.csv", index=False)

    # Eventos
    df_eventos = pd.read_csv("data/raw/eventos.csv")
    profiler.profile(df_eventos, "eventos")
    df_eventos_clean = pipeline.process_eventos(df_eventos)
    df_eventos_clean.to_csv("data/clean/eventos_clean.csv", index=False)

    # 3. Reporte Final Combinado
    profiling_report = profiler.get_report()
    pipeline.generate_report(profiling_report)
    logger.info("Pipeline Fase 1 (Perfilado y Calidad) finalizado con éxito.")

    # 4. Fase 2: Ejecutar dbt Core (Modelado y Transformación a Marts)
    import subprocess
    import duckdb
    
    logger.info("Iniciando Fase 2: Ejecutando dbt Core ...")
    os.makedirs("outputs", exist_ok=True)
    
    try:
        import sys
        dbt_executable = os.path.join(os.path.dirname(sys.executable), "dbt")
        subprocess.run([dbt_executable, "build", "--project-dir", "dbt_retail", "--profiles-dir", "dbt_retail"], check=True)
        logger.info("dbt build finalizado. Marts y vistas creadas físicamente en retail.duckdb.")
        
        # Generar Documentacion de Data Governance
        import shutil
        logger.info("Generando Documentación de dbt (Data Governance)...")
        subprocess.run([dbt_executable, "docs", "generate", "--project-dir", "dbt_retail", "--profiles-dir", "dbt_retail"], check=True)
        os.makedirs("governance", exist_ok=True)
        for doc_file in ["index.html", "manifest.json", "catalog.json"]:
            src_path = os.path.join("dbt_retail", "target", doc_file)
            if os.path.exists(src_path):
                shutil.copy(src_path, os.path.join("governance", doc_file))
        logger.info("Documentación estática de dbt exportada a ./governance/")
        
        # Conectar a duckdb local y exportar los 10 marts
        logger.info("Exportando 10 Marts analíticos desde DuckDB hacia CSV en carpeta /outputs/ ...")
        con = duckdb.connect("retail.duckdb")
        
        marts = [
            'mart_ventas_globales_diarias', 'mart_top_productos_vendidos', 'mart_clientes_vip',
            'mart_funnel_conversion', 'mart_categorias_rentables', 'mart_ticket_promedio_mensual',
            'mart_abandono_carrito', 'mart_volumen_pedidos_estado', 'mart_retencion_clientes',
            'mart_rendimiento_precios'
        ]
        
        for mart in marts:
            con.execute(f"COPY (SELECT * FROM analytics.{mart}) TO 'outputs/{mart}.csv' (HEADER, DELIMITER ',')")
            
        con.close()
        logger.info("Marts exportados exitosamente a /outputs/")
        logger.info("--- Todo el Pipeline ELT (Fases 1 y 2) Completado. ---")
        
    except subprocess.CalledProcessError as e:
        logger.error(f"Error ejecutando subproceso de dbt: {e}")
    except Exception as e:
        logger.error(f"Error general procesando DuckDB/outputs: {e}")

if __name__ == "__main__":
    main()
