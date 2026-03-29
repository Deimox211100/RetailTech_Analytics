# RetailTech S.A.S - Data Engineering Pipeline & AI Agent

Este repositorio contiene la solución técnica robusta para el pipeline de **RetailTech S.A.S**. La arquitectura se basa en un paradigma **ELT** (Extract, Load, Transform) fuertemente automatizado, caracterizado por una gobernanza de datos estricta (PII Masking dinámico), estructuración avanzada de esquemas en bases de datos y documentación de linaje auto-generada.

## 🛠 Arquitectura Tecnológica

- **Orquestación y Calidad (Python / Pandas)**: Ingresa datos, los perfila, limpia aplicando severas reglas de negocio y los encripta en vuelo mediante un archivo de configuración centralizado.
- **Motor de Datos (DuckDB)**: Database analítica OLAP local y extremadamente veloz (`retail.duckdb`).
- **Transformación (dbt Core)**: Estandariza con capas `staging` (esquema `retail`) y modela lógicas de negocio con 10 `marts` (esquema `analytics`). Incluye tests personalizados y macros.
- **Gobernanza de Datos Automática**: Generación de sitio estático con metadata y linaje (`dbt docs`).
- **Infraestructura**: Despliegue agnóstico e inmutable vía **Docker**.

## 📂 Estructura del Repositorio

```text
├── Dockerfile                  # Contenedor agnóstico para automatizar el pipeline
├── requirements.txt            # Dependencias del proyecto (pandas, dbt-duckdb...)
├── pii_fields.yaml             # Configuración centralizada plana para enmascaramiento dinámico
├── outputs/                    # CSVs analíticos resultantes y reportes de calidad
│   └── reporte_calidad.md      # Output detallado de reglas aplicadas por columna
├── governance/                 # Catálogo de datos y html de documentación dbt
│   └── start_docs.command      # Script shell 1-click para prender el servidor web local
├── retail.duckdb               # Base de datos en memoria (Aislada en multi-esquemas)
├── src/
│   └── pipeline.py             # Script maestro [Fase 1 Lógica y Fase 2 Subprocesos]
├── dbt_retail/                 # Proyecto de modelado de datos dbt
│   ├── dbt_project.yml         # Orquestación de materializaciones y asignación de schemas
│   ├── macros/                 # Sobrescritura de esquemas y Tests (is_positive, valid_hash)
│   └── models/
│       ├── schema.yml          # Diccionario de datos y llamadas a los Custom Tests
│       ├── staging/            # Esquema `retail`: Tablas crudas y limpias materializadas
│       └── marts/              # Esquema `analytics`: Vistas calculadas
└── data/
    ├── raw/                    # (Mock) CSVs crudos
    └── clean/                  # CSVs de salida limpios
```

---

## 🚀 Cómo Ejecutar el Proyecto

Tienes dos modos de poner a prueba la solución ELT actual (Fase 1 y Fase 2 integradas):

### Opción 1: Ejecución Aislada con Docker (Recomendado)

Levantará Python y DuckDB sin requerir instalaciones y mapeará tu carpeta viva contra el contenedor para que veas generarse los archivos dinámicamente.

1. Construye la imagen:

```bash
docker build -t retailtech-de .
```

2. Ejecuta el pipeline mapeando la persistencia:

```bash
docker run --rm -v "$(pwd)":/app retailtech-de
```

### Opción 2: Ejecución Local Nativa (Host)

Si deseas desarrollarlo/correrlo localmente desde el entorno virtual de sistema operativo:

1. Crea y activa tu entorno virtual, luego instala requerimientos:

```bash
pip install -r requirements.txt
```

2. Inicia todo el flujo ELT en cascada de inicio a fin:

```bash
python src/pipeline.py
```

---

## 🔒 Gobernanza, PII Masking y Documentación

Este proyecto ha sido rigurosamente iterado para cumplir con altos estándares de gobernanza:

- **Enmascaramiento Centralizado PII**: Ya no se repiten reglas por tabla. Al alimentar al pipeline, este lee dinámicamente el `pii_fields.yaml` y cualquier columna del negocio que coincida (ej. `email`, `telefono`, `nombre`), se encripta de manera transversal y destructiva irreversiblemente (SHA-256).
- **Limpieza Fina por Columna**: Regex exhaustivo a espacios, sufijos no numéricos en teléfonos y `trim()` genérico para las llaves primarias antes de persistir los CSV limpios. Todo auditable en `outputs/reporte_calidad.md`.
- **Schemas Aislados en DuckDB**: Por medio de overriding en `macros/generate_schema_name.sql`, el staging vive limpiamente en `retail` y las tablas valiosas se persisten en su propio dominio `analytics`.
- **Tests Hechos a la Medida**: Además del `unique` o `not_null` usual de dbt, se desarrollaron pruebas personalizadas (`test_is_positive` y `test_valid_hash`) validadas en el YAML para blindar compresión SHA y sumas financieras.
- **Portal Data Catalog**: Al concluir la corrida, el pipeline inyecta una copia web navegable compilada con el Data Lineage (dbt docs), arrojando el resultado en `./governance/`. Podrás consultarlo instantáneamente haciendo doble clic o corriendo `gobernance/start_docs.command`.

---

## 📊 Modelado dbt de Negocio (Esquema Analytics)

Se construyeron 10 *Marts* dentro de `dbt_retail/models/marts/` orientados a resolver los retos del E-commerce:

1. `mart_abandono_carrito`: Mide pérdida de conversión en Checkout.
2. `mart_categorias_rentables`: Análisis de facturación segmentado por tipo de producto.
3. `mart_clientes_vip`: Lifetime Value (LTV) y retención cifrada.
4. `mart_funnel_conversion`: Drop-off analítico.
5. `mart_rendimiento_precios`: Sensibilidad a tickets y elasticidad.
6. `mart_retencion_clientes`: Análisis de lealtad.
7. `mart_ticket_promedio_mensual`: Evolución del Average Order Value en el tiempo.
8. `mart_top_productos_vendidos`: Análisis de Pareto Core.
9. `mart_ventas_globales_diarias`: Facturación de alto nivel.
10. `mart_volumen_pedidos_estado`: Operatividad logística consolidada.
