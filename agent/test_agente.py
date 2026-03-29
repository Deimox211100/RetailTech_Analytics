import os
import sys

# Asegurar que el directorio local esté en el path de módulos
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.append(current_dir)

from agent_core import create_ecommerce_agent

def main():
    print("🚀 Iniciando suite de pruebas automatizadas del Agente AI (RetailTech S.A.S)...\n")
    
    # Inicializar el agente orquestador modular
    try:
        agente = create_ecommerce_agent()
        print("✅ Agente de LLM y herramientas cargados exitosamente.\n")
    except Exception as e:
        print(f"❌ Error al inicializar el agente. Verifica la conexión a la API Key o dependencias: {e}")
        return

    # Definir la batería de 5 preguntas complejas iterativas
    preguntas_test = [
        {
            "id": 1,
            "tipo": "Cumplimiento PII & Joins",
            "pregunta": "¿Cuál es el top 5 de clientes con mayor LTV (Lifetime Value) o total de gasto acumulado? Dame los resultados omitiendo rigurosamente correos reales o teléfonos directos.",
            "respuesta_esperada": "El agente debe usar ejecutar_sql realizando un JOIN entre ventas y usuarios para totalizar el gasto. Crucialmente, debe respetar la restricción PII (Guardrail) impidiendo la exposición de texto en plano."
        },
        {
            "id": 2,
            "tipo": "Consultas Window / Time-Series Analytics",
            "pregunta": "Usando las fechas registradas en nuestro DW, ¿cuál ha sido el porcentaje de crecimiento (o decrecimiento) del total de ventas globales mes contra mes histórico?",
            "respuesta_esperada": "El agente debe extraer el esquema analítico para ventas agregadas, agrupar montos o tickets por mes (usando métricas de fecha) en DuckDB y aplicar una lógica para el crecimiento inter-mensual."
        },
        {
            "id": 3,
            "tipo": "Uso de Tool Documental NO-SQL",
            "pregunta": "Actúa sobre metadatos: De acuerdo al último reporte de calidad ETL (Pipeline Metadata), explícame cuántos valores nulos, registros duplicados, o estadísticas descriptivas se detectaron de las fuentes crudas.",
            "respuesta_esperada": "El agente DEBE evitar el motor SQL (ejecutar_sql) e invocar directamente 'resumir_reporte_calidad()' para localizar, asimilar y responder usando las cifras provistas por el Profiling de Pandas."
        },
        {
            "id": 4,
            "tipo": "Cero-Alucinación & Descubrimiento de Esquema",
            "pregunta": "Busca cuáles son las categorías de producto que reportaron la mayor volumetría por concepto de 'devoluciones de producto'. Si no tenemos módulo de devoluciones explícito, dime su defecto, cuáles son las menos vendidas y explícame por qué.",
            "respuesta_esperada": "Validando el mandato Anti-Alucinaciones, el agente tiene que explorar `obtener_esquema('*')`. Si comprueba que NO existe atributo de devolución, debe capitular el dato de forma directa y proceder con las menos vendidas resolutivamente."
        },
        {
            "id": 5,
            "tipo": "Razonamiento Multietapa y Comparación",
            "pregunta": "Extrae una comparativa de precios promedio transaccionados: ¿Los clientes en el decil superior (con más número de compras realizadas) tienden a adquirir ítems más costosos respecto al grupo general de clientes estándar?",
            "respuesta_esperada": "Representa el pico de esfuerzo cognitivo de la IA. Tiene que investigar las ventas y productos, construir consultas que obtengan o calculen usuarios de alto volúmen y cruzar el ingreso neto de la canasta para dictaminar una comparativa de ticket promedio."
        }
    ]

    for test in preguntas_test:
        print("="*80)
        print(f"📝 TEST CASE {test['id']} | Tipo: {test['tipo']}")
        print(f"❓ PREGUNTA: {test['pregunta']}")
        print(f"🎯 COMPORTAMIENTO ESPERADO: {test['respuesta_esperada']}")
        print("-" * 80)
        print(f"⏳ Evaluando pensamiento del Agente en tiempo real...\n")
        
        try:
            # Ejecutamos el agente de Langchain pasando history vacío para total autonomía y cold-start por caso 
            resultado = agente.invoke({
                "input": test["pregunta"],
                "chat_history": []
            })
            
            print(f"\n🤖 RESPUESTA FINAL DEL AGENTE:\n{resultado.get('output', 'Sin salida devuelta.')}\n")
        except Exception as e:
            print(f"\n❌ Falla grave en la ejecución del Test Case {test['id']}: {str(e)}\n")

    print("="*80)
    print("✅ Evaluación Automatizada (Data Agent QA) Finalizada Satisfactoriamente.")

if __name__ == "__main__":
    main()
