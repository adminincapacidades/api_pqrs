#!/bin/bash
set -e

APP_DIR=/opt/api_pqrs
SERVICE=api_pqrs

echo "=== Instalando dependencias ==="
apt-get update
apt-get install -y python3-venv python3-pip nginx

echo "=== Creando directorio de la app ==="
mkdir -p $APP_DIR
mkdir -p /var/run/api_pqrs
mkdir -p /var/log/api_pqrs

echo "=== Copiando archivos (ejecutar desde el directorio del proyecto) ==="
cp -r . $APP_DIR/

echo "=== Creando entorno virtual ==="
cd $APP_DIR
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

echo "=== Configurando permisos ==="
chown -R www-data:www-data $APP_DIR
chown -R www-data:www-data /var/run/api_pqrs
chown -R www-data:www-data /var/log/api_pqrs
chmod 600 $APP_DIR/.env

echo "=== Configurando systemd ==="
cp api_pqrs.service /etc/systemd/system/
systemctl daemon-reload
systemctl enable api_pqrs

echo "=== Configurando Nginx ==="
cp nginx_api_pqrs.conf /etc/nginx/sites-available/api_pqrs
ln -sf /etc/nginx/sites-available/api_pqrs /etc/nginx/sites-enabled/
rm -f /etc/nginx/sites-enabled/default
nginx -t
systemctl restart nginx

echo "=== Iniciando API ==="
systemctl restart api_pqrs

echo "=== Estado ==="
systemctl status api_pqrs --no-pager
