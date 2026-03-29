import streamlit as st
from langchain_community.callbacks.streamlit import StreamlitCallbackHandler
from langchain_core.messages import HumanMessage, AIMessage

# Forzamos la carga de entorno (por si se ejecuta este módulo en solitario)
import config
from agent_core import create_ecommerce_agent

# ==========================================
# Interfaz Gráfica (Streamlit UI)
# ==========================================

st.set_page_config(
    page_title="RetailTech - Data Agent",
    page_icon="🤖",
    layout="centered"
)

st.title("RetailTech Data Agent 🤖")
st.markdown("💬 **Consultas conversacionales analíticas certificadas contra el Data Warehouse RetailTech (DuckDB Local).**")

# Instancia Historial Memoria Interfaz
if "messages" not in st.session_state:
    st.session_state["messages"] = [
        AIMessage(content="¡Hola! Soy tu IA de Análisis de Negocio certificada. Puedes preguntarme el rendimiento inter-semanal de inventarios analizando la metadata de las vistas en `analytics.*` o consultar métricas sobre nuestra gobernanza de calidad de Pipeline PII.")
    ]

# Renderizamos la ventana pre-existente
for msg in st.session_state.messages:
    if isinstance(msg, AIMessage):
        st.chat_message("assistant").write(msg.content)
    elif isinstance(msg, HumanMessage):
        st.chat_message("user").write(msg.content)

# Entrada Usuario Principal
prompt_usuario = st.chat_input("Ej: Generar catálogo general de métricas o detallar el LTV del modelo Clientes VIP...")

if prompt_usuario:
    st.session_state.messages.append(HumanMessage(content=prompt_usuario))
    st.chat_message("user").write(prompt_usuario)

    # Inyección de orquestador core modularizado
    if "agent_executor" not in st.session_state:
        st.session_state.agent_executor = create_ecommerce_agent()

    # Chat Callback con Pensamiento Reactivo Expansivo
    with st.chat_message("assistant"):
        st_callback = StreamlitCallbackHandler(st.container(), expand_new_thoughts=True)
        
        try:
            respuesta_generativa = st.session_state.agent_executor.invoke(
                {
                    "input": prompt_usuario,
                    "chat_history": st.session_state.messages
                },
                {"callbacks": [st_callback]}
            )
            
            output = respuesta_generativa["output"]
            st.session_state.messages.append(AIMessage(content=output))
            st.write(output)
            
        except Exception as e:
            msg_fallo = f"Lo siento, existió un bloqueo funcional en la propagación de inferencia del LLM: {str(e)}"
            st.error(msg_fallo)
            st.session_state.messages.append(AIMessage(content=msg_fallo))
