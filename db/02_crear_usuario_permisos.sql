-- Script de creación del usuario de la aplicación y sus permisos.
-- Ejecutar como administrador del servidor (root) después de 01_crear_base.sql:
--   sudo mariadb < db/02_crear_usuario_permisos.sql
--   mysql -u root -p < db/02_crear_usuario_permisos.sql
-- El usuario y la contraseña deben coincidir con USER y PASSWORD en el archivo .env.
-- Reemplaza REEMPLAZA_CON_TU_CONTRASENA antes de ejecutarlo.

CREATE USER IF NOT EXISTS 'coworking_local'@'127.0.0.1'
    IDENTIFIED BY 'REEMPLAZA_CON_TU_CONTRASENA';

-- Permisos solo sobre la base de la aplicación.
GRANT ALL PRIVILEGES ON plataforma_coworking_local.*
    TO 'coworking_local'@'127.0.0.1';

-- Base temporal que crea y elimina `python manage.py test`.
GRANT ALL PRIVILEGES ON test_plataforma_coworking_local.*
    TO 'coworking_local'@'127.0.0.1';

-- Comprobación: muestra los permisos asignados.
SHOW GRANTS FOR 'coworking_local'@'127.0.0.1';
