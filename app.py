import os
from functools import wraps
from datetime import datetime, timedelta

import jwt
from dotenv import load_dotenv
from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy

# Cargar variables de entorno desde .env
load_dotenv()

app = Flask(__name__)

# Configuración de seguridad y base de datos
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'super-secret-key-change-in-production')
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URI', 'sqlite:///pqrs.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

PERSONAL_ACCESS_TOKEN = os.environ.get('PERSONAL_ACCESS_TOKEN', 'mi-token-secreto-pqrs')
ALGORITHM = 'HS256'

# Usuario fijo para actualizaciones provenientes de este API
API_USER_ID = 89

db = SQLAlchemy(app)


class VistaPQRS(db.Model):
    """Vista de solo lectura con los PQRS disponibles para los agentes."""
    __tablename__ = 'vista_pqrs_tunel_agentes'

    id = db.Column(db.BigInteger, primary_key=True)
    numero_incapacidad = db.Column(db.String(80))
    numero_radicado = db.Column(db.String(500))
    identificacion = db.Column(db.String(30))
    nombre_colaborador = db.Column(db.String(255))
    fecha_inicio = db.Column(db.Date)
    fecha_fin = db.Column(db.Date)
    dias_incapacidad = db.Column(db.Integer)
    codigo_diagnostico = db.Column(db.String(20))
    nit = db.Column(db.String(30))
    nombre_empresa = db.Column(db.String(180))
    correo_pqrs = db.Column(db.String(150))
    estado = db.Column(db.String(120))
    fecha_radicacion = db.Column(db.Date)
    pqr_eps_id = db.Column(db.BigInteger)
    numero_radicado_pqr = db.Column(db.String(500))
    fecha_radicado = db.Column(db.Date)
    fecha_respuesta = db.Column(db.Date)
    accion = db.Column(db.String(22))

    def to_dict(self):
        return {
            'id': self.id,
            'numero_incapacidad': self.numero_incapacidad,
            'numero_radicado': self.numero_radicado,
            'identificacion': self.identificacion,
            'nombre_colaborador': self.nombre_colaborador,
            'fecha_inicio': self.fecha_inicio.isoformat() if self.fecha_inicio else None,
            'fecha_fin': self.fecha_fin.isoformat() if self.fecha_fin else None,
            'dias_incapacidad': self.dias_incapacidad,
            'codigo_diagnostico': self.codigo_diagnostico,
            'nit': self.nit,
            'nombre_empresa': self.nombre_empresa,
            'correo_pqrs': self.correo_pqrs,
            'estado': self.estado,
            'fecha_radicacion': self.fecha_radicacion.isoformat() if self.fecha_radicacion else None,
            'pqr_eps_id': self.pqr_eps_id,
            'numero_radicado_pqr': self.numero_radicado_pqr,
            'fecha_radicado': self.fecha_radicado.isoformat() if self.fecha_radicado else None,
            'fecha_respuesta': self.fecha_respuesta.isoformat() if self.fecha_respuesta else None,
            'accion': self.accion
        }


class IncapacidadPQRS(db.Model):
    """Tabla existente donde se actualizan los datos de PQRS."""
    __tablename__ = 'incapacidad_pqrs'

    id = db.Column(db.BigInteger, primary_key=True)
    empresa_id = db.Column(db.BigInteger, nullable=False)
    incapacidad_id = db.Column(db.BigInteger, nullable=False, unique=True)
    dirigida_tipo = db.Column(db.Enum('EPS', 'ARL', 'SUPERSALUD'))
    dirigida_entidad_id = db.Column(db.BigInteger)
    dirigida_nombre_snapshot = db.Column(db.String(255), nullable=False)
    numero_radicado = db.Column(db.String(500), nullable=False)
    fecha_radicado = db.Column(db.Date, nullable=False)
    fecha_respuesta = db.Column(db.Date)
    created_by = db.Column(db.BigInteger, nullable=False)
    updated_by = db.Column(db.BigInteger)
    created_at = db.Column(db.DateTime)
    updated_at = db.Column(db.DateTime)

    def to_dict(self):
        return {
            'id': self.id,
            'empresa_id': self.empresa_id,
            'incapacidad_id': self.incapacidad_id,
            'dirigida_tipo': self.dirigida_tipo,
            'dirigida_entidad_id': self.dirigida_entidad_id,
            'dirigida_nombre_snapshot': self.dirigida_nombre_snapshot,
            'numero_radicado': self.numero_radicado,
            'fecha_radicado': self.fecha_radicado.isoformat() if self.fecha_radicado else None,
            'fecha_respuesta': self.fecha_respuesta.isoformat() if self.fecha_respuesta else None,
            'created_by': self.created_by,
            'updated_by': self.updated_by,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }


def require_auth(f):
    """Decorator que exige un JWT válido o un personal access token para acceder."""
    @wraps(f)
    def decorated(*args, **kwargs):
        auth_header = request.headers.get('Authorization', '')
        if not auth_header:
            return jsonify({'error': 'Falta el header Authorization'}), 401

        parts = auth_header.split()
        if len(parts) != 2:
            return jsonify({'error': 'Formato de Authorization inválido. Usa Bearer <token> o Token <token>'}), 401

        scheme, token = parts

        if scheme.lower() == 'token':
            if token != PERSONAL_ACCESS_TOKEN:
                return jsonify({'error': 'Personal access token inválido'}), 401
            return f(*args, **kwargs)

        if scheme.lower() == 'bearer':
            try:
                payload = jwt.decode(token, app.config['SECRET_KEY'], algorithms=[ALGORITHM])
                request.user = payload
                return f(*args, **kwargs)
            except jwt.ExpiredSignatureError:
                return jsonify({'error': 'JWT expirado'}), 401
            except jwt.InvalidTokenError:
                return jsonify({'error': 'JWT inválido'}), 401

        return jsonify({'error': 'Esquema de autenticación no soportado'}), 401

    return decorated


@app.route('/api/login', methods=['POST'])
def login():
    """Genera un JWT si se proporciona el personal access token."""
    data = request.get_json(silent=True) or {}
    if data.get('token') != PERSONAL_ACCESS_TOKEN:
        return jsonify({'error': 'Personal access token inválido'}), 401

    payload = {
        'sub': 'api-user',
        'iat': datetime.utcnow(),
        'exp': datetime.utcnow() + timedelta(hours=24)
    }
    token = jwt.encode(payload, app.config['SECRET_KEY'], algorithm=ALGORITHM)
    return jsonify({'access_token': token}), 200


@app.route('/api/health', methods=['GET'])
@require_auth
def health():
    try:
        db.session.execute(db.text('SELECT 1'))
        db_status = 'ok'
    except Exception as e:
        db_status = f'error: {str(e)}'
    return jsonify({'status': 'ok', 'db_status': db_status}), 200


@app.route('/api/pqrs', methods=['GET'])
@require_auth
def list_pqrs():
    """Lista los PQRS desde la vista vista_pqrs_tunel_agentes."""
    items = VistaPQRS.query.order_by(VistaPQRS.id.desc()).all()
    return jsonify([item.to_dict() for item in items]), 200


@app.route('/api/pqrs/<int:incapacidad_id>', methods=['GET'])
@require_auth
def get_pqrs(incapacidad_id):
    """Consulta un PQRS específico desde la vista por incapacidad_id."""
    item = VistaPQRS.query.filter_by(id=incapacidad_id).first()
    if not item:
        return jsonify({'error': 'PQRS no encontrado en la vista'}), 404
    return jsonify(item.to_dict()), 200


@app.route('/api/pqrs/<int:incapacidad_id>', methods=['POST'])
@require_auth
def update_pqrs(incapacidad_id):
    """Actualiza numero_radicado y fecha_radicado en la tabla incapacidad_pqrs."""
    data = request.get_json(silent=True) or {}

    # Se exige al menos uno de los campos editables
    if 'numero_radicado' not in data and 'fecha_radicado' not in data:
        return jsonify({'error': 'Debe enviar numero_radicado y/o fecha_radicado para actualizar'}), 400

    # Buscar el registro por incapacidad_id
    registro = IncapacidadPQRS.query.filter_by(incapacidad_id=incapacidad_id).first()
    if not registro:
        return jsonify({'error': 'Registro no encontrado en incapacidad_pqrs'}), 404

    if 'numero_radicado' in data:
        registro.numero_radicado = data['numero_radicado']
    if 'fecha_radicado' in data:
        fecha_str = data['fecha_radicado']
        try:
            registro.fecha_radicado = datetime.strptime(fecha_str, '%Y-%m-%d').date()
        except (ValueError, TypeError):
            return jsonify({'error': f'fecha_radicado debe tener formato YYYY-MM-DD, recibido: {fecha_str}'}), 400

    registro.updated_by = API_USER_ID
    registro.updated_at = datetime.utcnow()

    db.session.commit()
    return jsonify(registro.to_dict()), 200


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
