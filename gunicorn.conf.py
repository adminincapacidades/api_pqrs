"""Configuración de Gunicorn para producción en EC2 + Nginx.

Stack esperado:
- EC2 (t3.small recomendado inicial)
- Gunicorn escuchando en un UNIX socket local
- Nginx como proxy reverso expuesto al público (HTTPS/HTTP)
- systemd gestionando el servicio de Gunicorn
- Aurora MySQL como base de datos existente

Perfil de carga:
- ~10 agentes concurrentes
- Pocos requests por minuto
- Uso 24/7
- Latencia objetivo < 100 ms
"""

import os
import multiprocessing

# Gunicorn escucha en un socket UNIX local para comunicarse con Nginx.
# Si prefieres TCP, sobreescribe con GUNICORN_BIND=127.0.0.1:8000
bind = os.environ.get('GUNICORN_BIND', 'unix:/var/run/api_pqrs/gunicorn.sock')

# Workers: con poca carga y una instancia t3.small (2 vCPU), 3 workers es razonable.
# Para una t3.micro (1 vCPU) bajar a 1 worker.
cpu_count = multiprocessing.cpu_count()
workers = int(os.environ.get('GUNICORN_WORKERS', min(cpu_count * 2 + 1, 4)))

# Worker con threads: buen balance para I/O de base de datos sin crear muchos procesos.
worker_class = os.environ.get('GUNICORN_WORKER_CLASS', 'gthread')
threads = int(os.environ.get('GUNICORN_THREADS', 4))

# Timeout: suficiente para consultas a Aurora. Ajustar si hay queries lentas.
timeout = int(os.environ.get('GUNICORN_TIMEOUT', 30))

# Reinicio graceful
timeout = int(os.environ.get('GUNICORN_TIMEOUT', 30))
graceful_timeout = int(os.environ.get('GUNICORN_GRACEFUL_TIMEOUT', 30))

# Límite de requests por worker antes de reiniciarse (evita fugas de memoria)
max_requests = int(os.environ.get('GUNICORN_MAX_REQUESTS', 1000))
max_requests_jitter = int(os.environ.get('GUNICORN_MAX_REQUESTS_JITTER', 50))

# Keep-alive y backlog
keepalive = int(os.environ.get('GUNICORN_KEEPALIVE', 5))
backlog = int(os.environ.get('GUNICORN_BACKLOG', 2048))

# Nombre del proceso
proc_name = 'api_pqrs'

# Logs: en EC2 podés mandar a archivos o a syslog; aquí usamos archivos.
log_dir = os.environ.get('GUNICORN_LOG_DIR', '/var/log/api_pqrs')
os.makedirs(log_dir, exist_ok=True)
accesslog = os.environ.get('GUNICORN_ACCESS_LOG', os.path.join(log_dir, 'access.log'))
errorlog = os.environ.get('GUNICORN_ERROR_LOG', os.path.join(log_dir, 'error.log'))
loglevel = os.environ.get('GUNICORN_LOG_LEVEL', 'info')

# PID file: ubicación fija para systemd y scripts de reinicio.
pidfile = os.environ.get('GUNICORN_PIDFILE', '/var/run/api_pqrs/gunicorn.pid')

# NO daemon: systemd maneja el proceso.
daemon = False

# Recargar en desarrollo (NO en producción)
reload = os.environ.get('GUNICORN_RELOAD', 'false').lower() in ('true', '1', 'yes')

# Capturar salida de stdout/stderr de la app
capture_output = True

# Preload app: ahorra memoria al compartir código entre workers.
preload_app = True


def on_starting(server):
    """Hook antes de iniciar el master."""
    pass


def on_reload(server):
    """Hook al recibir SIGHUP."""
    pass


def when_ready(server):
    """Hook cuando el master está listo."""
    pass
