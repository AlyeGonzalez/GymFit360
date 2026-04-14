# GymFit360 — Sistema de Gestión de Centro de Acondicionamiento Físico

## Requisitos del sistema
- Python 3.8 o superior
- MySQL 5.7+ o MariaDB 10.3+
- Paquete: `mysql-connector-python`

## Instalación

### 1. Instalar dependencias Python
```bash
pip install mysql-connector-python
```

### 2. Crear la base de datos
Ejecute el script SQL en su cliente MySQL (MySQL Workbench, HeidiSQL, terminal, etc.):
```bash
mysql -u root -p < gymfit360_database.sql
```
O pegue el contenido de `gymfit360_database.sql` en su cliente y ejecútelo.

### 3. Ejecutar la aplicación
```bash
python main.py
```

## Credenciales de acceso por defecto
| Campo      | Valor    |
|------------|----------|
| Usuario    | admin    |
| Contraseña | admin123 |
| Host DB    | localhost|
| Contraseña DB | (su contraseña de MySQL root) |

## Estructura del Proyecto
```
gymfit360/
├── main.py                          # Punto de entrada
├── gymfit360_database.sql           # Script de base de datos
├── config/
│   ├── __init__.py
│   └── database_connection.py       # Funciones de conexión a MySQL
├── models/
│   ├── __init__.py
│   ├── client_model.py              # Acceso a datos: clientes
│   ├── trainer_model.py             # Acceso a datos: entrenadores
│   ├── membership_model.py          # Acceso a datos: planes y membresías
│   ├── class_model.py               # Acceso a datos: clases grupales
│   ├── attendance_model.py          # Acceso a datos: asistencias
│   └── payment_model.py             # Acceso a datos: pagos
├── controllers/
│   ├── __init__.py
│   ├── client_controller.py         # Lógica de negocio: clientes
│   ├── trainer_controller.py        # Lógica de negocio: entrenadores
│   ├── membership_controller.py     # Lógica de negocio: membresías
│   ├── class_controller.py          # Lógica de negocio: clases
│   ├── attendance_controller.py     # Lógica de negocio: asistencias
│   └── payment_controller.py        # Lógica de negocio: pagos
└── views/
    ├── __init__.py
    ├── login_view.py                # Ventana de login
    ├── main_menu_view.py            # Menú principal
    ├── client_view.py               # CRUD clientes
    ├── trainer_view.py              # CRUD entrenadores
    ├── membership_view.py           # CRUD planes y membresías
    ├── class_view.py                # CRUD clases grupales
    ├── attendance_view.py           # Registro asistencias
    ├── payment_view.py              # Registro pagos
    └── report_view.py               # Reportes gerenciales
```

## Módulos disponibles

| Módulo              | Funcionalidades                                                   |
|---------------------|-------------------------------------------------------------------|
| Clientes            | Registro, edición, eliminación lógica, búsqueda                  |
| Entrenadores        | CRUD completo con cédula única                                    |
| Planes de Membresía | CRUD de planes con precio y duración                             |
| Membresías          | Asignación cliente-plan, cancelación, validación de duplicados    |
| Clases Grupales     | CRUD con validación de horario de entrenador y cupo               |
| Asistencias         | Registro con validación de membresía activa y cupo disponible     |
| Pagos               | Registro vinculado a cliente/membresía, eliminación               |
| Reportes            | Asistencias por rango de fechas / Ingresos por plan               |

## Reglas de negocio implementadas

1. **Membresía única activa**: Un cliente no puede tener dos membresías activas simultáneas.
2. **Conflicto de horario**: Un entrenador no puede asignarse a dos clases en el mismo horario.
3. **Cupo máximo**: No se registra asistencia si la clase alcanzó su cupo máximo.
4. **Membresía para asistir**: Solo clientes con membresía activa pueden registrar asistencia.
5. **Cliente válido para pago**: No se registra pago si el cliente no existe en la base de datos.
6. **Asistencia diaria única**: No se permite registrar dos asistencias del mismo cliente a la misma clase el mismo día.

## Notas de uso

- En el formulario de clases, use el formato `YYYY-MM-DD HH:MM` para el horario (ej: `2025-06-15 08:00`).
- Las fechas de inicio de membresías usan el formato `YYYY-MM-DD`.
- Los reportes se generan por rango de fechas desde el primer día del mes actual hasta hoy por defecto.
- Use el botón "Recargar Combos" en cada ventana si agrega registros nuevos y necesita actualizar los desplegables.

- autor : Alye Gonzalez
