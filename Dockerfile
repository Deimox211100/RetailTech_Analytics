FROM python:3.11-slim

# Environment variables to optimize python execution
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# El comando por defecto asume que el contenedor
# se correrá mapeando la carpeta actual a /app:
# docker run -v $(pwd):/app mi_imagen 
CMD ["python", "src/pipeline.py"]
