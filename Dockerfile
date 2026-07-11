FROM python:3.11-slim

WORKDIR /app

# Instalar dependencias primero para aprovechar cache de Docker
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copiar código
COPY . .

# Puerto por defecto
EXPOSE 8000

# Comando de arranque en producción
CMD ["gunicorn", "--config", "gunicorn.conf.py", "wsgi:app"]
