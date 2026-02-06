
 Imagen base ligera con Python
FROM python:3.11-slim

# Configuraciones recomendadas
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Directorio de trabajo dentro del contenedor
WORKDIR /app

# Copiar el archivo de dependencias
COPY requirements.txt .

# Instalar dependencias
RUN pip install --no-cache-dir -r requirements.txt

# Copiar la carpeta app al contenedor
COPY app/ app/

# Comando para ejecutar tu programa
CMD ["python", "app/main.py"]
