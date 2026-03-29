# RetailTech S.A.S - Data Engineering Pipeline & AI Agent

Este repositorio contiene la solución técnica para el rol de Data Engineer de **RetailTech S.A.S**. La arquitectura se basa en un paradigma **ELT** (Extract, Load, Transform) potenciado con gobernanza de datos estricta (PII Masking) y un ecosistema analítico moderno orientado a habilitar un Agente GenAI de negocio.

## 🛠 Arquitectura Tecnológica
- **Orquestación y Calidad (Python / Pandas)**: Ingresa datos, los perfila, limpia aplicando 8 reglas de negocio y los encripta en vuelo.
- **Motor de Datos (DuckDB)**: Database analítica OLAP local y veloz (`retail.duckdb`).
- **Transformación (dbt Core)**: Estandariza con capas `staging` y modela lógicas de negocio con 10 `marts`.
- **Inteligencia (LangChain)**: Agente ReAct conversacional con barandillas anti-PII.
- **Infraestructura**: Despliegue agnóstico e inmutable vía **Docker**.

## 📂 Estructura del Repositorio

```text
├── Dockerfile                  # Contenedor agnóstico para automatizar el pipeline
├── requirements.txt            # Dependencias del proyecto (pandas, dbt-duckdb, langchain...)
├── reporte_calidad.md          # Output autogenerado métricas y perfiles tras la limpieza
├── retail.duckdb               # Base de datos en memoria hidratada tras correr el pipeline
├── src/
│   └── pipeline.py             # Script maestro [Fase 1 y Fase 2] de Pandas y subprocesos
├── dbt_retail/                 # Proyecto de modelado de datos dbt
│   ├── dbt_project.yml
│   ├── profiles.yml
│   └── models/
│       ├── schema.yml          # Diccionario de datos y Linaje
│       ├── staging/            # Staging views (Vistas crudas directas a DuckDB)
│       └── marts/              # Las 10 Tablas de casos de uso (Funnel, Ventas, LTV)
├── data/
│   ├── raw/                    # (Mock) CSVs crudos autogenerados con errores adrede
│   └── clean/                  # CSVs de salida limpios y Encriptados en SHA-256 (Fase 1)
└── outputs/                    # CSVs generados correspondientes a los 10 Marts de negocio
```

---

## 🚀 Cómo Ejecutar el Proyecto

Tienes dos modos de poner a prueba la solución ELT actual (Fase 1 y Fase 2 integradas):

### Opción 1: Ejecución Aislada con Docker (Recomendado)
Esta opción levantará el Python y DuckDB sin requerir instalaciones y mapeará tu carpeta viva contra el contenedor para que veas generarse los archivos en tiempo real.

**Pre-requisitos:** Tener `Docker Desktop` o el demonio Docker corriendo.

1. Abre tu terminal en la raíz del proyecto.
2. Construye la imagen (toma unos segundos):
```bash
docker build -t retailtech-de .
```
3. Ejecuta el pipeline mapeando como un volumen el directorio actual:
```bash
docker run --rm -v "$(pwd)":/app retailtech-de
```
4. **¡Listo!** Revisa las carpetas `data/clean/` y `outputs/` para validar el modelado.

---

### Opción 2: Ejecución Local Nativa (Host)
Si deseas depurar, correrlo localmente sin Docker y directamente desde el entorno virtual de tu sistema operativo:

1. Instala los requerimientos:
```bash
pip install -r requirements.txt
```
2. Inicia todo el flujo en cascada:
```bash
python src/pipeline.py
```

---

## 🔒 Gobernanza y Reglas de Calidad 
Durante el paso por `src/pipeline.py`, el pipeline intercepta los datos antes de bajarlos a disco/base de datos y aplica:
* Unicidad estricta y limpieza de strings.
* Estandarización de Fechas ISO 8601.
* Limpieza de precios y consistencia > 0.
* Validación por Expresiones Regulares sobre emails.
* **Enmascaramiento SHA-256 (Gobernanza ISO):** Datos directos como Teléfonos, Emails Personales e IPs son cifrados de extremo a extremo e ilegibles a simple vista.

## 📊 Modelado dbt de Negocio
Se construyeron 10 *Marts* dentro de `dbt_retail/models/marts/` orientados a resolver los retos del E-commerce:
1. `mart_abandono_carrito`: Mide pérdida de conversión en Checkout.
2. `mart_categorias_rentables`: Análisis de facturación segmentado por tipo de producto.
3. `mart_clientes_vip`: Lifetime Value (LTV) y retención.
4. `mart_funnel_conversion`: Drop-off entre Page Views -> Adds -> Compras.
5. `mart_rendimiento_precios`: Sensibilidad a tickets y elasticidad.
6. `mart_retencion_clientes`: Análisis de fidelidad.
7. `mart_ticket_promedio_mensual`: Evolución del Average Order Value en el tiempo.
8. `mart_top_productos_vendidos`: Análisis de Pareto de los productos core.
9. `mart_ventas_globales_diarias`: Facturación de alto nivel.
10. `mart_volumen_pedidos_estado`: Operatividad logística diaria.
