CREATE TABLE IF NOT EXISTS colaborador (
    id_colaborador       INT          AUTO_INCREMENT PRIMARY KEY,
    nombre               VARCHAR(50)  NOT NULL,
    apellido             VARCHAR(50)  NOT NULL,
    especialidad         VARCHAR(50)  NOT NULL,
    estado_disponibilidad VARCHAR(20) DEFAULT 'Activo'
        CHECK (estado_disponibilidad IN ('Activo', 'Inactivo'))
);

-- ─── 2. USUARIO ─────────────────────────────────────────────
-- Entidad de acceso. Relación 1:1 con colaborador (UNIQUE en id_colaborador).
-- rol_sistema controla permisos: Admin / Estandar.
CREATE TABLE IF NOT EXISTS usuario (
    id_usuario     INT          AUTO_INCREMENT PRIMARY KEY,
    nombre_usuario VARCHAR(25)  NOT NULL UNIQUE,
    email          VARCHAR(100) NOT NULL UNIQUE,
    contrasena     VARCHAR(100) NOT NULL,
    rol_sistema    VARCHAR(25)  DEFAULT 'Estandar'
        CHECK (rol_sistema IN ('Admin', 'Estandar')),
    id_colaborador INT          NOT NULL UNIQUE,
    CONSTRAINT fk_usuario_colaborador
        FOREIGN KEY (id_colaborador) REFERENCES colaborador(id_colaborador)
);

-- ─── 3. CLIENTE ─────────────────────────────────────────────
-- Empresa o persona que solicita proyectos a la agencia.
CREATE TABLE IF NOT EXISTS cliente (
    id_cliente INT          AUTO_INCREMENT PRIMARY KEY,
    nombre     VARCHAR(50)  NOT NULL,
    apellido   VARCHAR(50)  NOT NULL,
    nit        VARCHAR(20)  NOT NULL UNIQUE,
    telefono   VARCHAR(15)  NOT NULL,
    email      VARCHAR(100) NOT NULL UNIQUE,
    encargo    VARCHAR(200) NOT NULL,
    sector     VARCHAR(50)  NOT NULL
);

-- ─── 4. PROYECTO ────────────────────────────────────────────
-- Esfuerzo principal de trabajo vinculado a un cliente.
-- fecha_fin_estimada y fecha_fin_real separadas para medir retrasos.
CREATE TABLE IF NOT EXISTS proyecto (
    id_proyecto        INT          AUTO_INCREMENT PRIMARY KEY,
    nombre_proyecto    VARCHAR(100) NOT NULL,
    descripcion        VARCHAR(500) NOT NULL,
    fecha_inicio       DATE         NOT NULL,
    fecha_fin_estimada DATE         NOT NULL,
    fecha_fin_real     DATE,
    estado             VARCHAR(20)  DEFAULT 'En proceso'
        CHECK (estado IN ('En proceso', 'Finalizado', 'Cancelado', 'En pausa')),
    id_cliente         INT          NOT NULL,
    CONSTRAINT fk_proyecto_cliente
        FOREIGN KEY (id_cliente) REFERENCES cliente(id_cliente)
);

-- ─── 5. ASIGNACION_PROYECTO ─────────────────────────────────
-- Tabla intermedia N:N entre colaborador y proyecto.
-- Registra rol, fecha de vinculación y estado de asignación.
-- UNIQUE(id_proyecto, id_colaborador) evita duplicados.
CREATE TABLE IF NOT EXISTS asignacion_proyecto (
    id_asignacion     INT         AUTO_INCREMENT PRIMARY KEY,
    id_proyecto       INT         NOT NULL,
    id_colaborador    INT         NOT NULL,
    fecha_vinculacion DATE        NOT NULL,
    rol_en_proyecto   VARCHAR(50) DEFAULT 'Desarrollador',
    estado_asignacion VARCHAR(20) DEFAULT 'Activo'
        CHECK (estado_asignacion IN ('Activo', 'Inactivo')),
    CONSTRAINT fk_asig_proyecto
        FOREIGN KEY (id_proyecto) REFERENCES proyecto(id_proyecto),
    CONSTRAINT fk_asig_colaborador
        FOREIGN KEY (id_colaborador) REFERENCES colaborador(id_colaborador),
    CONSTRAINT uc_colaborador_proyecto
        UNIQUE (id_proyecto, id_colaborador)
);

-- ─── 6. TAREA ───────────────────────────────────────────────
-- Unidad de trabajo asignable dentro de un proyecto.
-- Incluye fechas propias y referencia directa al colaborador asignado.
CREATE TABLE IF NOT EXISTS tarea (
    id_tarea       INT          AUTO_INCREMENT PRIMARY KEY,
    nombre_tarea   VARCHAR(100) NOT NULL,
    objetivo       VARCHAR(500) NOT NULL,
    estado         VARCHAR(20)  DEFAULT 'Pendiente'
        CHECK (estado IN ('Pendiente', 'En progreso', 'Completada', 'Cancelada')),
    fecha_inicio   DATE         NOT NULL,
    fecha_fin      DATE,
    id_proyecto    INT          NOT NULL,
    id_colaborador INT          NOT NULL,
    CONSTRAINT fk_tarea_proyecto
        FOREIGN KEY (id_proyecto) REFERENCES proyecto(id_proyecto),
    CONSTRAINT fk_tarea_colaborador
        FOREIGN KEY (id_colaborador) REFERENCES colaborador(id_colaborador)
);

-- ─── 7. SUB_TAREA ───────────────────────────────────────────
-- Paso técnico granular dependiente de una tarea padre.
-- Bloquea el cierre de la tarea si hay subtareas pendientes.
CREATE TABLE IF NOT EXISTS sub_tarea (
    id_sub_tarea INT          AUTO_INCREMENT PRIMARY KEY,
    descripcion  VARCHAR(300) NOT NULL,
    estado       VARCHAR(25)  DEFAULT 'Pendiente'
        CHECK (estado IN ('Pendiente', 'En progreso', 'Completada')),
    fecha_inicio DATE,
    fecha_fin    DATE,
    id_tarea     INT          NOT NULL,
    CONSTRAINT fk_sub_tarea_tarea
        FOREIGN KEY (id_tarea) REFERENCES tarea(id_tarea)
);

CREATE TABLE IF NOT EXISTS evaluaciones_fisicas (
    id_evaluacion              INT AUTO_INCREMENT PRIMARY KEY,
    id_cliente                 INT NOT NULL,
    id_entrenador              INT,
    fecha_evaluacion           DATE NOT NULL,
    peso_kg                    DECIMAL(5,2),
    talla_cm                   DECIMAL(5,1),
    imc                        DECIMAL(5,2),
    porcentaje_grasa           DECIMAL(5,2),
    porcentaje_musculo         DECIMAL(5,2),
    presion_arterial           VARCHAR(20),
    frecuencia_cardiaca_reposo INT,
    flexibilidad_cm            DECIMAL(5,1),
    resistencia_nivel          ENUM('baja','media','alta','excelente'),
    observaciones              TEXT,
    creado_en                  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (id_cliente)   REFERENCES clientes(id_cliente) ON DELETE CASCADE,
    FOREIGN KEY (id_entrenador) REFERENCES entrenadores(id_entrenador) ON DELETE SET NULL
) ENGINE=InnoDB;

-- -----------------------------------------------
-- Tabla: planes_entrenamiento
-- -----------------------------------------------
CREATE TABLE IF NOT EXISTS planes_entrenamiento (
    id_plan_entrenamiento INT AUTO_INCREMENT PRIMARY KEY,
    id_cliente            INT NOT NULL,
    id_entrenador         INT,
    nombre_plan           VARCHAR(150) NOT NULL,
    objetivo              VARCHAR(200) NOT NULL,
    nivel_dificultad      ENUM('principiante','intermedio','avanzado') NOT NULL DEFAULT 'intermedio',
    duracion_semanas      INT NOT NULL DEFAULT 4,
    dias_por_semana       INT NOT NULL DEFAULT 3,
    fecha_inicio          DATE NOT NULL,
    estado                ENUM('activo','completado','suspendido') NOT NULL DEFAULT 'activo',
    observaciones         TEXT,
    creado_en             DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (id_cliente)   REFERENCES clientes(id_cliente) ON DELETE CASCADE,
    FOREIGN KEY (id_entrenador) REFERENCES entrenadores(id_entrenador) ON DELETE SET NULL
) ENGINE=InnoDB;

-- -----------------------------------------------
-- Tabla: ejercicios_plan
-- -----------------------------------------------
CREATE TABLE IF NOT EXISTS ejercicios_plan (
    id_ejercicio_plan     INT AUTO_INCREMENT PRIMARY KEY,
    id_plan_entrenamiento INT NOT NULL,
    nombre_ejercicio      VARCHAR(150) NOT NULL,
    grupo_muscular        VARCHAR(100),
    series                INT NOT NULL DEFAULT 3,
    repeticiones          INT NOT NULL DEFAULT 10,
    peso_kg               DECIMAL(6,2),
    descanso_segundos     INT,
    dia_semana            INT NOT NULL DEFAULT 1 COMMENT '1=Lunes, 2=Martes, ..., 7=Domingo',
    orden                 INT NOT NULL DEFAULT 1,
    notas                 TEXT,
    FOREIGN KEY (id_plan_entrenamiento)
        REFERENCES planes_entrenamiento(id_plan_entrenamiento) ON DELETE CASCADE
) ENGINE=InnoDB;

-- -----------------------------------------------
-- Verificacion
-- -----------------------------------------------
SELECT 'Tablas nuevas creadas correctamente' AS resultado;
SHOW TABLES;

-- ============================================================
--  DATOS DE PRUEBA
-- ============================================================

-- Colaboradores
INSERT IGNORE INTO colaborador (nombre, apellido, especialidad, estado_disponibilidad) VALUES
    ('Laura',  'Martínez',  'Backend Python',      'Activo'),
    ('Juan',   'Hernández', 'Frontend React',      'Activo'),
    ('Sofía',  'Torres',    'Base de datos MySQL',  'Activo'),
    ('Diego',  'Ramírez',   'DevOps',               'Activo'),
    ('Andrea', 'López',     'QA / Testing',         'Activo');

-- Usuarios (contraseña: admin123 para admin, pass123 para los demás)
INSERT IGNORE INTO usuario (nombre_usuario, email, contrasena, rol_sistema, id_colaborador) VALUES
    ('admin',    'admin@agenciacode.com',   'admin124', 'Admin',    1),
    ('juanh',    'juan@agenciacode.com',    'pass123',  'Estandar', 2),
    ('sofiat',   'sofia@agenciacode.com',   'pass123',  'Estandar', 3),
    ('diegor',   'diego@agenciacode.com',   'pass123',  'Estandar', 4),
    ('andreal',  'andrea@agenciacode.com',  'pass123',  'Estandar', 5);

-- Clientes
INSERT IGNORE INTO cliente (nombre, apellido, nit, telefono, email, encargo, sector) VALUES
    ('Carlos',  'Gómez',     '900123456-1', '3001234567', 'cgomez@techsol.com',   'Portal web corporativo',         'Tecnología'),
    ('María',   'Rodríguez', '800987654-2', '3109876543', 'mrodriguez@dinova.com','App móvil de inventario',        'Logística'),
    ('Andrés',  'Pérez',     '700456789-3', '3204567890', 'aperez@globalsoft.com','Sistema de facturación en línea', 'Finanzas');

-- Proyectos
INSERT IGNORE INTO proyecto (nombre_proyecto, descripcion, fecha_inicio, fecha_fin_estimada, estado, id_cliente) VALUES
    ('Portal Corporativo TechSol',    'Desarrollo del portal web institucional con módulo de noticias y contacto.', '2025-01-10', '2025-06-30', 'En proceso',  1),
    ('App Inventario DiNova',         'Aplicación móvil para gestión de inventario en tiempo real.',                '2025-02-01', '2025-07-31', 'En proceso',  2),
    ('Sistema Facturación GlobalSoft','Módulo de facturación electrónica integrado con DIAN.',                     '2025-03-15', '2025-09-15', 'En proceso',  3);

-- Asignaciones a proyectos
INSERT IGNORE INTO asignacion_proyecto (id_proyecto, id_colaborador, fecha_vinculacion, rol_en_proyecto, estado_asignacion) VALUES
    (1, 1, '2025-01-10', 'Lider',        'Activo'),
    (1, 2, '2025-01-10', 'Desarrollador','Activo'),
    (2, 3, '2025-02-01', 'Lider',        'Activo'),
    (2, 4, '2025-02-01', 'Desarrollador','Activo'),
    (3, 1, '2025-03-15', 'Desarrollador','Activo'),
    (3, 5, '2025-03-15', 'QA',           'Activo');

-- Tareas
INSERT IGNORE INTO tarea (nombre_tarea, objetivo, estado, fecha_inicio, fecha_fin, id_proyecto, id_colaborador) VALUES
    ('Diseño de wireframes',      'Crear mockups de todas las pantallas del portal.',         'Completada',  '2025-01-12', '2025-01-25', 1, 2),
    ('Desarrollo módulo noticias','Implementar el CRUD de noticias con editor enriquecido.',  'En progreso', '2025-01-26', '2025-03-15', 1, 1),
    ('Diseño BD inventario',      'Modelar y crear el esquema de base de datos de inventario.','Completada', '2025-02-03', '2025-02-20', 2, 3),
    ('API REST inventario',       'Desarrollar endpoints REST para el módulo de inventario.', 'En progreso', '2025-02-21', '2025-04-30', 2, 4),
    ('Módulo DIAN',               'Integrar servicio de facturación electrónica con DIAN.',   'Pendiente',   '2025-04-01', NULL,         3, 1);

-- Subtareas
INSERT IGNORE INTO sub_tarea (descripcion, estado, fecha_inicio, fecha_fin, id_tarea) VALUES
    ('Definir paleta de colores y tipografía',     'Completada',  '2025-01-12', '2025-01-15', 1),
    ('Mockup de pantalla de inicio',               'Completada',  '2025-01-16', '2025-01-20', 1),
    ('Mockup de pantalla de noticias',             'Completada',  '2025-01-21', '2025-01-25', 1),
    ('Crear tabla noticias en BD',                 'Completada',  '2025-01-26', '2025-01-28', 2),
    ('Implementar CRUD backend',                   'En progreso', '2025-01-29', NULL,         2),
    ('Integrar editor de texto enriquecido',       'Pendiente',   NULL,         NULL,         2),
    ('Normalización diagrama ER',                  'Completada',  '2025-02-03', '2025-02-10', 3),
    ('Crear scripts DDL',                          'Completada',  '2025-02-11', '2025-02-20', 3),
    ('Endpoint GET /productos',                    'Completada',  '2025-02-21', '2025-03-05', 4),
    ('Endpoint POST /productos',                   'En progreso', '2025-03-06', NULL,         4),
    ('Endpoint PUT y DELETE /productos',           'Pendiente',   NULL,         NULL,         4);