import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

load_dotenv()

DATABASE_URI = os.environ.get('DATABASE_URI', 'sqlite:///pqrs.db')
engine = create_engine(DATABASE_URI)

with engine.connect() as conn:
    conn.execute(text("""
        CREATE TABLE IF NOT EXISTS vista_pqrs_tunel_agentes (
            id INTEGER PRIMARY KEY,
            numero_incapacidad VARCHAR(80),
            numero_radicado VARCHAR(500),
            identificacion VARCHAR(30) NOT NULL,
            nombre_colaborador VARCHAR(255) NOT NULL,
            fecha_inicio DATE NOT NULL,
            fecha_fin DATE NOT NULL,
            dias_incapacidad INTEGER NOT NULL,
            codigo_diagnostico VARCHAR(20),
            nit VARCHAR(30) NOT NULL,
            nombre_empresa VARCHAR(180) NOT NULL,
            correo_pqrs VARCHAR(150),
            estado VARCHAR(120) NOT NULL,
            fecha_radicacion DATE,
            pqr_eps_id INTEGER,
            numero_radicado_pqr VARCHAR(500),
            fecha_radicado DATE,
            fecha_respuesta DATE,
            accion VARCHAR(22) NOT NULL
        )
    """))

    conn.execute(text("""
        CREATE TABLE IF NOT EXISTS incapacidad_pqrs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            empresa_id INTEGER NOT NULL,
            incapacidad_id INTEGER NOT NULL UNIQUE,
            dirigida_tipo VARCHAR(20) NOT NULL,
            dirigida_entidad_id INTEGER,
            dirigida_nombre_snapshot VARCHAR(255) NOT NULL,
            numero_radicado VARCHAR(500) NOT NULL,
            fecha_radicado DATE NOT NULL,
            fecha_respuesta DATE,
            created_by INTEGER NOT NULL,
            updated_by INTEGER,
            created_at TIMESTAMP,
            updated_at TIMESTAMP
        )
    """))

    # Datos de prueba
    conn.execute(text("""
        INSERT OR IGNORE INTO vista_pqrs_tunel_agentes (
            id, numero_incapacidad, identificacion, nombre_colaborador,
            fecha_inicio, fecha_fin, dias_incapacidad, nit, nombre_empresa,
            estado, accion
        ) VALUES (
            1, 'INC-001', '123456789', 'Juan Pérez',
            '2025-01-01', '2025-01-10', 10, '900123456', 'Empresa SAS',
            'Pendiente', 'pendiente accion'
        )
    """))

    conn.execute(text("""
        INSERT OR IGNORE INTO incapacidad_pqrs (
            empresa_id, incapacidad_id, dirigida_tipo, dirigida_nombre_snapshot,
            numero_radicado, fecha_radicado, created_by, created_at
        ) VALUES (
            1, 1, 'EPS', 'EPS Prueba',
            'PENDIENTE', '2025-01-01', 1, CURRENT_TIMESTAMP
        )
    """))

    conn.commit()

print("Base de datos de prueba inicializada.")
