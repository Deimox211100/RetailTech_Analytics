#!/bin/bash
# Cambiar al directorio donde se encuentra este mismo script
cd "$(dirname "$0")"

echo "=========================================="
echo " Data Governance - DBT Documentation "
echo "=========================================="
echo "Iniciando el servidor estático en el puerto 8000..."
echo "Te redirigiremos automáticamente a tu navegador en unos segundos."
echo "Para cerrar el servidor, presiona [Ctrl+C] o simplemente cierra esta ventana."

# Levantar el navegador de manera multiplataforma (Funciona en Mac, Linux y Windows)
python3 -c "import webbrowser, time; time.sleep(1.5); webbrowser.open('http://localhost:8000')" &

# Levantar el servidor
python3 -m http.server 8000
