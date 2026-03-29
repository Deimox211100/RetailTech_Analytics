# RetailTech S.A.S - Data Engineering Pipeline & AI Agent

Este repositorio contiene la arquitectura completa (End-to-End) diseñada para el reto técnico de **RetailTech S.A.S**. El proyecto orquesta un **Pipeline ELT Avanzado** acoplado a un estricto modelo de Gobernanza de Datos (Data Cataloging y PII Masking). Todo este ecosistema de datos habilita en la **Fase Final la instauración de una Inteligencia Artificial Conversacional (Agentic AI)** empoderada para responder preguntas ejecutivas en milisegundos traduciendo lenguaje natural a sentencias analíticas de bases de datos.

---

## 🛠 Arquitectura Tecnológica y Fases del Proyecto

El ciclo de vida del dato está segmentado de la siguiente y muy rigurosa forma:

1. **Fase de Extracción, Perfilado y Calidad (Python / Pandas / Regex):** Toma archivos transaccionales sintéticos emulados (Mocks crudos). Antes de su alteración, emplea un **DataProfiler** que realiza un análisis profundo calculando métricas de perfilado automáticas (cardinalidad, % nulos, duplicados, estadísticas). Luego, una tubería de control de calidad realiza una rigurosa depuración: unifica tipos de datos críticos como la estandarización `ISO 8601`, elimina valores negativos/vacíos, perfila campos mediante Regex y ofusca la Información Personal Identificable (PII) bajo configuración. Todo el análisis queda consolidado en un reporte de calidad unificado.
2. **Fase de Modelado y Gobierno de Datos (DuckDB + dbt Core):** Los registros curados y _hasheados_ son depositados local e inmutablemente. Empleamos `dbt` para compilar e inyectar el código dividiéndolo semánticamente: un esquema `retail` exclusivo para las jerarquías crudas `staging`, y un elegante cubo analítico (OLAP) segregado en el esquema `analytics` con _10 Data Marts_. Simultáneamente se ejecutan Unit Tests personalizados (Ej. Validando el tamaño aritmético preciso del cifrado `SHA-256` en PII y sumas positivas de capital de ingresos) generándose un sitio estático del Diccionario de Datos.
3. **Fase Inteligente (LangChain / Streamlit / Google Gemini):** Un Front-End moderno sirve de nexo entre accionistas y la base de datos `retail.duckdb`. Un agente impulsado por el framework cognoscitivo `ReAct` (Reasoning and Acting) dialoga, formula sus propias Querys SQL y retorna la visualización cruda de los KPIs protegiendo cualquier colisión con datos ofuscados (PII).

### Gráfico Dinámico de Arquitectura

```mermaid
graph LR
    %% Visual Styles
    classDef phase fill:#fdfdfd,stroke:#e0e0e0,stroke-width:2px,rx:10px,ry:10px,color:#333;
    classDef ingest fill:#e3f2fd,stroke:#64b5f6,stroke-width:1px,rx:6px,ry:6px,color:#000;
    classDef warehouse fill:#f3e5f5,stroke:#ba68c8,stroke-width:1px,rx:6px,ry:6px,color:#000;
    classDef ai fill:#fff8e1,stroke:#ffd54f,stroke-width:1px,rx:6px,ry:6px,color:#000;
    classDef user fill:#e8f5e9,stroke:#81c784,stroke-width:2px,rx:20px,ry:20px,color:#000;

    %% Phase 1
    subgraph Phase1 ["📥 Phase 1: Data Ingestion & Quality"]
        A["📄 Raw Data"] -->|Pandas CSV| A1{"🕵️ DataProfiler"}
        A1 -->|Raw DFs| B("🧹 Regex Cleaning")
        A1 -->|Baseline Report| E("📊 Quality Report")
        B -->|pii_fields| C["🔒 SHA-256 Masker"]
        C --> D["✨ Clean CSVs"]
        C -.->|Metrics| E
    end

    %% Phase 2
    subgraph Phase2 ["🗄️ Phase 2: Data Warehouse (DuckDB + dbt)"]
        D -->|Load| F[("🦆 DuckDB OLAP")]
        F --> G["🏗️ dbt Staging"]
        G --> H("📦 retail.*")
        H --> I["🧩 dbt Marts"]
        I -->|Read-Only| J("📈 analytics.*")
        I --> K["📚 dbt Docs"]
        K -.-> L["🌐 HTML Portal"]
    end

    %% Phase 3
    subgraph Phase3 ["🤖 Phase 3: ReAct AI Agent"]
        M((("👤 User"))) -->|Natural Language| N("💻 Streamlit UI")
        N <--> O{"🧠 Gemini ReAct"}
        O <--> P("⚙️ Modular Engine")
        P <--> Q{"🧰 Toolbox"}
        Q -.->|Schema| F
        Q -.->|Execute SQL| J
        Q -.->|Read| E
        P -->|Final Answer| N
    end

    %% Class Assignment
    class Phase1,Phase2,Phase3 phase;
    class A,A1,B,C,D,E ingest;
    class F,G,H,I,J,K,L warehouse;
    class N,O,P,Q ai;
    class M user;
```

---

## 📂 Estructura del Repositorio Modular

```text
├── Dockerfile                  # Contenedor agnóstico para automatizar las corridas
├── requirements.txt            # Dependencias del proyecto (pandas, dbt-duckdb, langchain, streamlit)
├── pii_fields.yaml             # Configuración Plana (Config-Driven) para el enmascaramiento transversal
├── outputs/                    # CSVs de Marts Exportados Finales (Ej. LTV, Funnel)
│   └── reporte_calidad.md      # Auto-Auditoría técnica listando Transformaciones Columnar
├── governance/                 # Catálogo de datos nativo y html de documentación dbt
│   └── start_docs.command      # Script shell 1-click para renderizar el sitio localmente
├── agent/                      # Lógica de Inteligencia Artificial (Desacoplado)
│   ├── config.py               # Puente absoluto de ruteo y lectura de Entornos (.env)
│   ├── tools.py                # Set de Herramientas Analíticas ReAct (Querys, Schemas y Lector Markdown)
│   ├── agent_core.py           # Guardrails y Engine base instanciando LangChain con Gemini LLM
│   └── agente.py               # Agente Streamlit y UI principal
├── retail.duckdb               # Datawarehouse OLAP Local compilado (Aislado en multi-esquemas)
├── src/                        
│   └── pipeline.py             # Script maestro [Fase 1 Lógica y Fase 2 Subprocesos]
├── dbt_retail/                 # Proyecto de modelado de datos y transformaciones dbt
│   ├── dbt_project.yml         # Inversión de materializaciones (Staging=Table | Marts=View)
│   ├── macros/                 # Sobrescritura lógica de esquemas orgánicos y Custom Data Tests
│   └── models/
│       ├── schema.yml          # Declaración funcional de linaje
│       ├── staging/            # Esquema `retail`: Tablas analíticas depuradas
│       └── marts/              # Esquema `analytics`: Vistas calculadas al vuelo hiper veloces
└── data/
    ├── raw/                    # Csv transaccionales sucios
    └── clean/                  # Csv depurados con integridad referencial PII resuelta
```

---

## 🚀 Cómo Inicializar y Ejecutar el Proyecto

Tienes tres modos progresivos de interactuar con la infraestructura desarrollada:

### Opción 1: Ejecución Aislada Automática (Pipeline ELT vía Docker)

Levantará aisladamente Python instalando dependencias en un contenedor ciego para correr el Pipeline, una vez genere las Tablas, levantará un segundo contenedor exponiendo automáticamente la UI Web del Agente en tu puerto 8501.

1. Inicia la orquestación integral desde la raíz del proyecto:

```bash
docker-compose up --build
```

1. Y luego sólo ingresa a `http://localhost:8501` para conversar con tu IA.

### Opción 2: Depuración y Procesamiento Local Host (Python + dbt)

Si prefieres generar el flujo directamente usando tu sistema operativo e invocar el proceso `src/pipeline.py` desde `venv` manualmente:

1. Crea, activa tu VirtualEnv e instala todo el soporte:

```bash
pip install -r requirements.txt
```

2. Ejecuta la compilación de la Fase 1 (Limpieza) y Fase 2 (dbt build):

```bash
python src/pipeline.py
```

### Opción 3: 🤖 Interactuar con la Inteligencia Analítica (AI Agent UI)

Una vez el pipeline asienta sus bases creando `retail.duckdb`, el LLM despierta asimilando el control analítico a través del Dashboard de _Streamlit_.

1. Agrega el archivo vital **`.env`** a la raíz principal con tu provisión del Motor LLM:

```env
GOOGLE_API_KEY="AIzaSyAXXXXXXX_Tu_KEY"
```

1. Arranca el Agente ReAct altamente modular:

```bash
streamlit run agent/agente.py
```

---

## 🗣️ Guía Práctica: ¿Cómo dialogar con el IA Data Agent?

La interfaz construida es conversacional e intuitiva. Su inteligencia subyace en que no intenta 'Adivinar' qué base de datos tiene enfrente.

Para hacerle Preguntas Ejecutivas o de Negocio sigue estas pautas, la IA reaccionará auto-corrigiéndose y leyendo metadatos detrás de cada _Prompt_:

1. **Investigar el Data Lineage Empírico (Data Discovery):** Pregúntale _"¿Qué tablas tengo para analizar o listame el esquema de clientes VIP?"_. La Inteligencia Artificial ejecutará automáticamente un sondeo (`SELECT ... FROM information_schema.tables/columns`) reconociendo orgánicamente las tablas _'retail.clientes'_ y sus pares analíticos en _'analytics.*'_.
2. **Traducción Contextual a Cifras (Text-to-SQL):** Desafialo: _"Dime las ventas totales diarias durante la última semana por favor"_. El agente ensamblará lógicamente sobre DuckDB la consulta selectiva (`SELECT fecha, ingresos_totales FROM analytics.mart_ventas_globales_diarias...`), pre-formateándola para humanos.
3. **Auditar el Reporte de Gobierno y ETL (Lector de Ficheros):** Dado que se dotó de una Tool extra, puedes pedirle _"Hazme un resumen del reporte de calidad o cuéntame qué limpieza de telefonos hubo..."_. Invocará el Markdown resultante (`outputs/reporte_calidad.md`) listando las iteraciones técnicas (`Trim`, `SHA-256`, Imputaciones Null) realizadas al principio del Pipeline.

### 🧰 Las Herramientas del Agente (Agent Tools)

Para alcanzar esa autonomía, el agente ha sido empaquetado y dotado con el siguiente _Toolbox_ cognitivo que le permite percibir e interactuar con su entorno (ReAct):

- **`obtener_esquema(tabla)`**: Su radar arquitectónico. Permite al LLM consultar el catálogo general de esquemas (`*`) o las columnas de una tabla específica dentro de DuckDB, evitando alucinaciones y asegurando veracidad al estructurar `JOINs` complejos.
- **`ejecutar_sql(query)`**: Su motor de ejecución. Le otorga la capacidad de disparar SQL analítico directamente en DuckDB. Si comete un error sintáctico, la excepción retornada es capturada por el agente, quien puede razonar un "Fix" e inmediatamente re-ejecutar la iteración correcta.
- **`resumir_reporte_calidad()`**: Su interfaz documental. Lee en milisegundos nuestro Markdown consolidado (`outputs/reporte_calidad.md`), habilitándole resolver de inmediato dudas sobre cardinalidad, duplicados, % de nulos calculados por el **DataProfiler** crudo o de qué modelo se transformó/ofuscó la data sensitiva (PII).

### Las Líneas Rojas y los "Guardrails" Cognitivos (Anti-Alucinaciones)

En el módulo **`agent/agent_core.py`** hemos instruido un Prompt Maestro o System Constraints que son inquebrantables:

- **Resguardo PII Estricto:** Si las SQL Querys logran extraer identificadores humanos cifrados (ej `email_hash` o `telefono_hash`) el agente activamente omitirá exponer este resultado textualmente argumentando políticas obligatorias de anonimización GDPR.
- **Cero Inventivas:** Bajo ningún concepto o contexto inferirá datos ausentes. Si cruza tablas y los conjuntos vacíos regresan nulos o con errores lógicos, la IA notificará con franqueza el fallo o insuficiencia del _Warehouse_ para contestar sobre lo desconocido.

---

## 🔒 Certificación y Portal Data Catalog

Cada corrida finalizada en el ecosistema dbt, crea un Portal compilado conteniendo todos los diagramas DAG, metadata transaccional y resultados del Testing (dbt Docs).

Puedes visualizar el catálogo técnico local, auditando este sitio alojado transparentemente dentro de `./governance/` en unos simples segundos:
- **En macOS:** Doble Clic sobre `start_docs.command` dentro de la carpeta _governance_.
- **En Ubuntu/Linux:** Ejecutando en tu terminal `bash ./governance/start_docs.command`
