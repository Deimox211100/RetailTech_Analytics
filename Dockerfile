FROM python:3.11-slim

# Variables de entorno para optimizar la compilación de Python
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

# Actualizamos repositorios base por si alguna lib lo requiere de C++
RUN apt-get update && apt-get install -y gcc build-essential && rm -rf /var/lib/apt/lists/*

# Copiamos requerimientos e instalamos
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Exponemos el puerto oficial por el cual se servirá la UI de Streamlit
EXPOSE 8501

# El comando por defecto, sobrescribible por docker-compose
CMD ["python", "src/pipeline.py"]
