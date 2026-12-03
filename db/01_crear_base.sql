-- Script de creación de la base de datos de Plataforma Coworking.
-- Ejecutar como administrador del servidor (root) en MariaDB 10.11+ o MySQL 8.4+:
--   sudo mariadb < db/01_crear_base.sql
--   mysql -u root -p < db/01_crear_base.sql
-- El nombre debe coincidir con NAME en el archivo .env.
-- Las tablas no se crean aquí: las crea Django con `python manage.py migrate`.

CREATE DATABASE IF NOT EXISTS plataforma_coworking_local
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;
