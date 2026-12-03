-- Respaldo de la base de datos de Plataforma Coworking
-- Generado con mariadb-dump el 30-11-2026 22:42 (hora de Chile)
-- Esquema con el modelo de usuario propio cowork_cuenta (Cuenta extiende AbstractUser).
-- No incluye las filas de django_session (sesiones abiertas).
-- Para importarlo: crea una base vacía y ejecuta este archivo.

/*M!999999\- enable the sandbox mode */ 

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*M!100616 SET @OLD_NOTE_VERBOSITY=@@NOTE_VERBOSITY, NOTE_VERBOSITY=0 */;
DROP TABLE IF EXISTS `auth_group`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `auth_group` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `name` varchar(150) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `name` (`name`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `auth_group` WRITE;
/*!40000 ALTER TABLE `auth_group` DISABLE KEYS */;
/*!40000 ALTER TABLE `auth_group` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `auth_group_permissions`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `auth_group_permissions` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `group_id` int(11) NOT NULL,
  `permission_id` int(11) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `auth_group_permissions_group_id_permission_id_0cd325b0_uniq` (`group_id`,`permission_id`),
  KEY `auth_group_permissio_permission_id_84c5c92e_fk_auth_perm` (`permission_id`),
  CONSTRAINT `auth_group_permissio_permission_id_84c5c92e_fk_auth_perm` FOREIGN KEY (`permission_id`) REFERENCES `auth_permission` (`id`),
  CONSTRAINT `auth_group_permissions_group_id_b120cbf9_fk_auth_group_id` FOREIGN KEY (`group_id`) REFERENCES `auth_group` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `auth_group_permissions` WRITE;
/*!40000 ALTER TABLE `auth_group_permissions` DISABLE KEYS */;
/*!40000 ALTER TABLE `auth_group_permissions` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `auth_permission`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `auth_permission` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `name` varchar(255) NOT NULL,
  `content_type_id` int(11) NOT NULL,
  `codename` varchar(100) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `auth_permission_content_type_id_codename_01ab375a_uniq` (`content_type_id`,`codename`),
  CONSTRAINT `auth_permission_content_type_id_2f476e4b_fk_django_co` FOREIGN KEY (`content_type_id`) REFERENCES `django_content_type` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=57 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `auth_permission` WRITE;
/*!40000 ALTER TABLE `auth_permission` DISABLE KEYS */;
INSERT INTO `auth_permission` VALUES
(1,'Can add log entry',1,'add_logentry'),
(2,'Can change log entry',1,'change_logentry'),
(3,'Can delete log entry',1,'delete_logentry'),
(4,'Can view log entry',1,'view_logentry'),
(5,'Can add permission',3,'add_permission'),
(6,'Can change permission',3,'change_permission'),
(7,'Can delete permission',3,'delete_permission'),
(8,'Can view permission',3,'view_permission'),
(9,'Can add group',2,'add_group'),
(10,'Can change group',2,'change_group'),
(11,'Can delete group',2,'delete_group'),
(12,'Can view group',2,'view_group'),
(13,'Can add content type',4,'add_contenttype'),
(14,'Can change content type',4,'change_contenttype'),
(15,'Can delete content type',4,'delete_contenttype'),
(16,'Can view content type',4,'view_contenttype'),
(17,'Can add session',5,'add_session'),
(18,'Can change session',5,'change_session'),
(19,'Can delete session',5,'delete_session'),
(20,'Can view session',5,'view_session'),
(21,'Can add cuenta de acceso',7,'add_cuenta'),
(22,'Can change cuenta de acceso',7,'change_cuenta'),
(23,'Can delete cuenta de acceso',7,'delete_cuenta'),
(24,'Can view cuenta de acceso',7,'view_cuenta'),
(25,'Can add sede',12,'add_sede'),
(26,'Can change sede',12,'change_sede'),
(27,'Can delete sede',12,'delete_sede'),
(28,'Can view sede',12,'view_sede'),
(29,'Can add tipo de espacio',13,'add_tipoespacio'),
(30,'Can change tipo de espacio',13,'change_tipoespacio'),
(31,'Can delete tipo de espacio',13,'delete_tipoespacio'),
(32,'Can view tipo de espacio',13,'view_tipoespacio'),
(33,'Can add espacio',8,'add_espacio'),
(34,'Can change espacio',8,'change_espacio'),
(35,'Can delete espacio',8,'delete_espacio'),
(36,'Can view espacio',8,'view_espacio'),
(37,'Can add reserva',11,'add_reserva'),
(38,'Can change reserva',11,'change_reserva'),
(39,'Can delete reserva',11,'delete_reserva'),
(40,'Can view reserva',11,'view_reserva'),
(41,'Can add usuario',14,'add_usuario'),
(42,'Can change usuario',14,'change_usuario'),
(43,'Can delete usuario',14,'delete_usuario'),
(44,'Can view usuario',14,'view_usuario'),
(45,'Can add historial estado reserva',10,'add_historialestadoreserva'),
(46,'Can change historial estado reserva',10,'change_historialestadoreserva'),
(47,'Can delete historial estado reserva',10,'delete_historialestadoreserva'),
(48,'Can view historial estado reserva',10,'view_historialestadoreserva'),
(49,'Can add evento auditoria',9,'add_eventoauditoria'),
(50,'Can change evento auditoria',9,'change_eventoauditoria'),
(51,'Can delete evento auditoria',9,'delete_eventoauditoria'),
(52,'Can view evento auditoria',9,'view_eventoauditoria'),
(53,'Can add administrador',6,'add_administrador'),
(54,'Can change administrador',6,'change_administrador'),
(55,'Can delete administrador',6,'delete_administrador'),
(56,'Can view administrador',6,'view_administrador');
/*!40000 ALTER TABLE `auth_permission` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `cowork_cuenta`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `cowork_cuenta` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `password` varchar(128) NOT NULL,
  `last_login` datetime(6) DEFAULT NULL,
  `is_superuser` tinyint(1) NOT NULL,
  `username` varchar(150) NOT NULL,
  `first_name` varchar(150) NOT NULL,
  `last_name` varchar(150) NOT NULL,
  `email` varchar(254) NOT NULL,
  `is_staff` tinyint(1) NOT NULL,
  `is_active` tinyint(1) NOT NULL,
  `date_joined` datetime(6) NOT NULL,
  `telefono` varchar(20) DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `username` (`username`)
) ENGINE=InnoDB AUTO_INCREMENT=107 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `cowork_cuenta` WRITE;
/*!40000 ALTER TABLE `cowork_cuenta` DISABLE KEYS */;
INSERT INTO `cowork_cuenta` VALUES
(101,'pbkdf2_sha256$1500000$e8oAzwXBBS2bIj2a3uheL4$YqR/wnXyDzMCrq23SWOeZv9nhIv/3/GP/b0etAEdwXM=','2026-12-01 01:40:42.967309',1,'admin_demo','Valentina','Rojas','admin.demo@example.com',1,1,'2026-08-01 13:00:00.000000',NULL),
(102,'pbkdf2_sha256$1500000$e8oAzwXBBS2bIj2a3uheL4$YqR/wnXyDzMCrq23SWOeZv9nhIv/3/GP/b0etAEdwXM=','2026-10-16 17:30:11.890040',0,'ana_demo','Ana','Muñoz','ana.demo@example.com',0,1,'2026-08-05 14:00:00.000000',NULL),
(103,'pbkdf2_sha256$1500000$e8oAzwXBBS2bIj2a3uheL4$YqR/wnXyDzMCrq23SWOeZv9nhIv/3/GP/b0etAEdwXM=',NULL,0,'bruno_demo','Bruno','Soto','bruno.demo@example.com',0,1,'2026-08-10 15:00:00.000000',NULL),
(104,'pbkdf2_sha256$1500000$e8oAzwXBBS2bIj2a3uheL4$YqR/wnXyDzMCrq23SWOeZv9nhIv/3/GP/b0etAEdwXM=',NULL,0,'carla_demo','Carla','Fuentes','carla.demo@example.com',0,1,'2026-08-15 16:00:00.000000',NULL),
(105,'pbkdf2_sha256$1500000$e8oAzwXBBS2bIj2a3uheL4$YqR/wnXyDzMCrq23SWOeZv9nhIv/3/GP/b0etAEdwXM=',NULL,0,'diego_demo','Diego','Contreras','diego.demo@example.com',0,0,'2026-08-20 17:00:00.000000',NULL),
(106,'pbkdf2_sha256$1500000$281rzlTKUWjGnt3zZ5Zk1h$rnHfKji5hOG3p8nJTiKm34CYRpgJ2DSZhVXYyUVQkj4=',NULL,1,'admin','','','',1,1,'2026-10-16 17:09:58.348003',NULL);
/*!40000 ALTER TABLE `cowork_cuenta` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `cowork_cuenta_groups`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `cowork_cuenta_groups` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `cuenta_id` bigint(20) NOT NULL,
  `group_id` int(11) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `cowork_cuenta_groups_cuenta_id_group_id_8b6c65a1_uniq` (`cuenta_id`,`group_id`),
  KEY `cowork_cuenta_groups_group_id_915e9373_fk_auth_group_id` (`group_id`),
  CONSTRAINT `cowork_cuenta_groups_cuenta_id_e95b9921_fk_cowork_cuenta_id` FOREIGN KEY (`cuenta_id`) REFERENCES `cowork_cuenta` (`id`),
  CONSTRAINT `cowork_cuenta_groups_group_id_915e9373_fk_auth_group_id` FOREIGN KEY (`group_id`) REFERENCES `auth_group` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `cowork_cuenta_groups` WRITE;
/*!40000 ALTER TABLE `cowork_cuenta_groups` DISABLE KEYS */;
/*!40000 ALTER TABLE `cowork_cuenta_groups` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `cowork_cuenta_user_permissions`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `cowork_cuenta_user_permissions` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `cuenta_id` bigint(20) NOT NULL,
  `permission_id` int(11) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `cowork_cuenta_user_permi_cuenta_id_permission_id_cd27663f_uniq` (`cuenta_id`,`permission_id`),
  KEY `cowork_cuenta_user_p_permission_id_d62d7f0b_fk_auth_perm` (`permission_id`),
  CONSTRAINT `cowork_cuenta_user_p_cuenta_id_bc1d65fb_fk_cowork_cu` FOREIGN KEY (`cuenta_id`) REFERENCES `cowork_cuenta` (`id`),
  CONSTRAINT `cowork_cuenta_user_p_permission_id_d62d7f0b_fk_auth_perm` FOREIGN KEY (`permission_id`) REFERENCES `auth_permission` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `cowork_cuenta_user_permissions` WRITE;
/*!40000 ALTER TABLE `cowork_cuenta_user_permissions` DISABLE KEYS */;
/*!40000 ALTER TABLE `cowork_cuenta_user_permissions` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `cowork_espacio`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `cowork_espacio` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `nombre` varchar(120) NOT NULL,
  `descripcion_publica` longtext NOT NULL,
  `capacidad` int(10) unsigned NOT NULL CHECK (`capacidad` >= 0),
  `sede_id` bigint(20) NOT NULL,
  `tipo_id` bigint(20) NOT NULL,
  `estado` varchar(20) NOT NULL,
  `observaciones_privadas` longtext NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `espacio_nombre_unico_por_sede` (`sede_id`,`nombre`),
  KEY `cowork_espacio_tipo_id_908c32ea_fk_cowork_tipoespacio_id` (`tipo_id`),
  CONSTRAINT `cowork_espacio_sede_id_2d813e98_fk_cowork_sede_id` FOREIGN KEY (`sede_id`) REFERENCES `cowork_sede` (`id`),
  CONSTRAINT `cowork_espacio_tipo_id_908c32ea_fk_cowork_tipoespacio_id` FOREIGN KEY (`tipo_id`) REFERENCES `cowork_tipoespacio` (`id`),
  CONSTRAINT `espacio_capacidad_minima` CHECK (`capacidad` >= 1),
  CONSTRAINT `espacio_estado_valido` CHECK (`estado` in ('disponible','mantenimiento','inactivo'))
) ENGINE=InnoDB AUTO_INCREMENT=109 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `cowork_espacio` WRITE;
/*!40000 ALTER TABLE `cowork_espacio` DISABLE KEYS */;
INSERT INTO `cowork_espacio` VALUES
(101,'Sala Andes','Sala con pantalla de 65\" y videoconferencia.',8,1,4,'disponible','Control remoto en recepción.','2026-10-15 18:26:47.456009','2026-10-15 18:26:47.511393'),
(102,'Sala Pacífico','Sala pequeña para reuniones rápidas.',4,1,4,'disponible','','2026-10-15 18:26:47.456009','2026-10-15 18:26:47.511393'),
(103,'Oficina 201','Oficina privada con ventana y pizarra.',5,2,3,'disponible','Llave en conserjería, piso 2.','2026-10-15 18:26:47.456009','2026-10-15 18:26:47.511393'),
(104,'Zona abierta A','Área de escritorios compartidos con casilleros.',20,2,1,'disponible','','2026-10-15 18:26:47.456009','2026-10-15 18:26:47.511393'),
(105,'Cabina 1','Cabina insonorizada para llamadas.',1,1,5,'disponible','','2026-10-15 18:26:47.456009','2026-10-15 18:26:47.511393'),
(106,'Auditorio Costa','Espacio para talleres con proyector y sonido.',40,3,6,'disponible','Solicitar técnico con 48 h de anticipación.','2026-10-15 18:26:47.456009','2026-10-15 18:26:47.511393'),
(107,'Escritorio 12','Escritorio fijo junto a la ventana.',1,3,2,'mantenimiento','Cambio de silla pendiente.','2026-10-15 18:26:47.456009','2026-10-15 18:26:47.511393'),
(108,'Sala Biobío','Sala de reuniones de la sede Concepción.',6,4,4,'inactivo','Fuera de servicio por remodelación.','2026-10-15 18:26:47.456009','2026-10-15 18:26:47.511393');
/*!40000 ALTER TABLE `cowork_espacio` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `cowork_eventoauditoria`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `cowork_eventoauditoria` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `fecha` datetime(6) NOT NULL,
  `accion` varchar(80) NOT NULL,
  `tipo_entidad` varchar(80) NOT NULL,
  `id_entidad` bigint(20) unsigned NOT NULL CHECK (`id_entidad` >= 0),
  `valores_anteriores` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin NOT NULL CHECK (json_valid(`valores_anteriores`)),
  `valores_nuevos` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin NOT NULL CHECK (json_valid(`valores_nuevos`)),
  `actor_id` bigint(20) DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `cowork_eventoauditoria_actor_id_69e243bb_fk_cowork_usuario_id` (`actor_id`),
  CONSTRAINT `cowork_eventoauditoria_actor_id_69e243bb_fk_cowork_usuario_id` FOREIGN KEY (`actor_id`) REFERENCES `cowork_usuario` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=9 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `cowork_eventoauditoria` WRITE;
/*!40000 ALTER TABLE `cowork_eventoauditoria` DISABLE KEYS */;
INSERT INTO `cowork_eventoauditoria` VALUES
(1,'2026-10-16 16:33:58.940711','crear','reserva',113,'{}','{\"id\": 113, \"usuario_id\": 104, \"espacio_id\": 101, \"inicio\": \"2026-10-16T17:33:00Z\", \"fin\": \"2026-10-16T19:33:00Z\", \"cantidad_personas\": 1, \"estado\": \"pendiente\", \"fecha_creacion\": \"2026-10-16T16:33:58.935Z\", \"updated_at\": \"2026-10-16T16:33:58.935Z\", \"observaciones\": \"\", \"motivo_cancelacion\": \"\"}',101),
(2,'2026-10-16 16:34:01.995099','confirmar_reserva','reserva',113,'{\"id\": 113, \"usuario_id\": 104, \"espacio_id\": 101, \"inicio\": \"2026-10-16T17:33:00Z\", \"fin\": \"2026-10-16T19:33:00Z\", \"cantidad_personas\": 1, \"estado\": \"pendiente\", \"fecha_creacion\": \"2026-10-16T16:33:58.935Z\", \"updated_at\": \"2026-10-16T16:33:58.935Z\", \"observaciones\": \"\", \"motivo_cancelacion\": \"\"}','{\"id\": 113, \"usuario_id\": 104, \"espacio_id\": 101, \"inicio\": \"2026-10-16T17:33:00Z\", \"fin\": \"2026-10-16T19:33:00Z\", \"cantidad_personas\": 1, \"estado\": \"confirmada\", \"fecha_creacion\": \"2026-10-16T16:33:58.935Z\", \"updated_at\": \"2026-10-16T16:33:58.935Z\", \"observaciones\": \"\", \"motivo_cancelacion\": \"\"}',101),
(3,'2026-10-16 17:54:53.279581','crear','reserva',114,'{}','{\"id\": 114, \"usuario_id\": 102, \"espacio_id\": 101, \"inicio\": \"2026-10-26T16:14:00Z\", \"fin\": \"2026-10-27T16:12:00Z\", \"cantidad_personas\": 1, \"estado\": \"pendiente\", \"fecha_creacion\": \"2026-10-16T17:54:53.276Z\", \"updated_at\": \"2026-10-16T17:54:53.276Z\", \"observaciones\": \"\", \"motivo_cancelacion\": \"\"}',102),
(4,'2026-10-16 17:55:08.620278','eliminar','reserva',114,'{\"id\": 114, \"usuario_id\": 102, \"espacio_id\": 101, \"inicio\": \"2026-10-26T16:14:00Z\", \"fin\": \"2026-10-27T16:12:00Z\", \"cantidad_personas\": 1, \"estado\": \"pendiente\", \"fecha_creacion\": \"2026-10-16T17:54:53.276Z\", \"updated_at\": \"2026-10-16T17:54:53.276Z\", \"observaciones\": \"\", \"motivo_cancelacion\": \"\"}','{}',102),
(5,'2026-10-16 17:57:08.805821','cancelar_reserva','reserva',105,'{\"id\": 105, \"usuario_id\": 103, \"espacio_id\": 106, \"inicio\": \"2026-11-20T21:00:00Z\", \"fin\": \"2026-11-21T00:00:00Z\", \"cantidad_personas\": 30, \"estado\": \"pendiente\", \"fecha_creacion\": \"2026-10-12T19:00:00Z\", \"updated_at\": \"2026-10-15T18:26:47.571Z\", \"observaciones\": \"Taller de emprendimiento.\", \"motivo_cancelacion\": \"\"}','{\"id\": 105, \"usuario_id\": 103, \"espacio_id\": 106, \"inicio\": \"2026-11-20T21:00:00Z\", \"fin\": \"2026-11-21T00:00:00Z\", \"cantidad_personas\": 30, \"estado\": \"cancelada\", \"fecha_creacion\": \"2026-10-12T19:00:00Z\", \"updated_at\": \"2026-10-15T18:26:47.571Z\", \"observaciones\": \"Taller de emprendimiento.\", \"motivo_cancelacion\": \"todo\"}',101),
(6,'2026-10-16 17:57:14.489037','eliminar','reserva',105,'{\"id\": 105, \"usuario_id\": 103, \"espacio_id\": 106, \"inicio\": \"2026-11-20T21:00:00Z\", \"fin\": \"2026-11-21T00:00:00Z\", \"cantidad_personas\": 30, \"estado\": \"cancelada\", \"fecha_creacion\": \"2026-10-12T19:00:00Z\", \"updated_at\": \"2026-10-15T18:26:47.571Z\", \"observaciones\": \"Taller de emprendimiento.\", \"motivo_cancelacion\": \"todo\"}','{}',101),
(7,'2026-10-16 17:57:29.780056','cancelar_reserva','reserva',103,'{\"id\": 103, \"usuario_id\": 104, \"espacio_id\": 103, \"inicio\": \"2026-11-05T13:00:00Z\", \"fin\": \"2026-11-05T20:00:00Z\", \"cantidad_personas\": 3, \"estado\": \"confirmada\", \"fecha_creacion\": \"2026-10-09T18:00:00Z\", \"updated_at\": \"2026-10-15T18:26:47.571Z\", \"observaciones\": \"Jornada de trabajo del equipo.\", \"motivo_cancelacion\": \"\"}','{\"id\": 103, \"usuario_id\": 104, \"espacio_id\": 103, \"inicio\": \"2026-11-05T13:00:00Z\", \"fin\": \"2026-11-05T20:00:00Z\", \"cantidad_personas\": 3, \"estado\": \"cancelada\", \"fecha_creacion\": \"2026-10-09T18:00:00Z\", \"updated_at\": \"2026-10-15T18:26:47.571Z\", \"observaciones\": \"Jornada de trabajo del equipo.\", \"motivo_cancelacion\": \"todo\"}',101),
(8,'2026-10-16 17:57:33.544660','eliminar','reserva',103,'{\"id\": 103, \"usuario_id\": 104, \"espacio_id\": 103, \"inicio\": \"2026-11-05T13:00:00Z\", \"fin\": \"2026-11-05T20:00:00Z\", \"cantidad_personas\": 3, \"estado\": \"cancelada\", \"fecha_creacion\": \"2026-10-09T18:00:00Z\", \"updated_at\": \"2026-10-15T18:26:47.571Z\", \"observaciones\": \"Jornada de trabajo del equipo.\", \"motivo_cancelacion\": \"todo\"}','{}',101);
/*!40000 ALTER TABLE `cowork_eventoauditoria` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `cowork_historialestadoreserva`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `cowork_historialestadoreserva` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `estado_anterior` varchar(20) NOT NULL,
  `estado_nuevo` varchar(20) NOT NULL,
  `fecha_cambio` datetime(6) NOT NULL,
  `motivo` longtext NOT NULL,
  `reserva_id` bigint(20) NOT NULL,
  `responsable_id` bigint(20) DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `cowork_historialesta_reserva_id_e6edce92_fk_cowork_re` (`reserva_id`),
  KEY `cowork_historialesta_responsable_id_f7a50143_fk_cowork_us` (`responsable_id`),
  CONSTRAINT `cowork_historialesta_reserva_id_e6edce92_fk_cowork_re` FOREIGN KEY (`reserva_id`) REFERENCES `cowork_reserva` (`id`),
  CONSTRAINT `cowork_historialesta_responsable_id_f7a50143_fk_cowork_us` FOREIGN KEY (`responsable_id`) REFERENCES `cowork_usuario` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=179 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `cowork_historialestadoreserva` WRITE;
/*!40000 ALTER TABLE `cowork_historialestadoreserva` DISABLE KEYS */;
INSERT INTO `cowork_historialestadoreserva` VALUES
(101,'','pendiente','2026-10-10 13:00:00.000000','Creación de la reserva',101,102),
(102,'','pendiente','2026-10-10 14:00:00.000000','Creación de la reserva',102,103),
(103,'pendiente','confirmada','2026-10-11 12:00:00.000000','',102,101),
(106,'','pendiente','2026-10-08 15:00:00.000000','Creación de la reserva',104,102),
(107,'pendiente','cancelada','2026-10-09 11:00:00.000000','La llamada se reprogramó.',104,102),
(109,'','pendiente','2026-10-12 20:00:00.000000','Creación de la reserva',106,104),
(110,'','pendiente','2026-10-11 13:00:00.000000','Creación de la reserva',107,102),
(111,'pendiente','confirmada','2026-10-11 15:00:00.000000','',107,101),
(112,'','pendiente','2026-09-25 13:00:00.000000','Creación de la reserva',108,102),
(113,'pendiente','confirmada','2026-09-26 12:00:00.000000','',108,101),
(114,'confirmada','finalizada','2026-10-01 15:30:00.000000','',108,101),
(115,'','pendiente','2026-09-30 12:00:00.000000','Creación de la reserva',109,103),
(116,'pendiente','confirmada','2026-09-30 14:00:00.000000','',109,101),
(117,'confirmada','finalizada','2026-10-05 21:30:00.000000','',109,101),
(118,'','pendiente','2026-10-01 13:00:00.000000','Creación de la reserva',110,104),
(119,'pendiente','confirmada','2026-10-02 12:00:00.000000','',110,101),
(120,'confirmada','cancelada','2026-10-06 21:00:00.000000','Corte de energía programado en la sede.',110,101),
(121,'','pendiente','2026-09-10 13:00:00.000000','Creación de la reserva',111,105),
(122,'pendiente','confirmada','2026-09-10 15:00:00.000000','',111,101),
(123,'confirmada','finalizada','2026-09-15 14:30:00.000000','',111,101),
(124,'','pendiente','2026-10-02 18:00:00.000000','Creación de la reserva',112,103),
(125,'pendiente','confirmada','2026-10-03 12:00:00.000000','',112,101),
(126,'confirmada','finalizada','2026-10-08 16:15:00.000000','',112,101),
(127,'','pendiente','2026-10-16 16:33:58.936936','Creación de la reserva',113,101),
(128,'pendiente','confirmada','2026-10-16 16:34:01.993656','',113,101),
(129,'','pendiente','2026-10-16 13:00:00.000000','Creación de la reserva',114,102),
(130,'','pendiente','2026-10-20 14:00:00.000000','Creación de la reserva',115,103),
(131,'','pendiente','2026-10-22 10:00:00.000000','Creación de la reserva',116,104),
(132,'','pendiente','2026-10-14 11:00:00.000000','Creación de la reserva',117,102),
(133,'','pendiente','2026-10-18 16:00:00.000000','Creación de la reserva',118,103),
(134,'','pendiente','2026-10-12 09:00:00.000000','Creación de la reserva',119,102),
(135,'','pendiente','2026-10-24 15:00:00.000000','Creación de la reserva',120,104),
(136,'','pendiente','2026-10-15 10:00:00.000000','Creación de la reserva',121,103),
(137,'','pendiente','2026-10-21 09:30:00.000000','Creación de la reserva',122,102),
(138,'','pendiente','2026-10-19 17:00:00.000000','Creación de la reserva',123,104),
(139,'','pendiente','2026-10-13 10:00:00.000000','Creación de la reserva',124,104),
(140,'','pendiente','2026-10-17 14:00:00.000000','Creación de la reserva',125,102),
(141,'','pendiente','2026-10-16 15:30:00.000000','Creación de la reserva',126,103),
(142,'','pendiente','2026-10-10 10:00:00.000000','Creación de la reserva',127,102),
(143,'','pendiente','2026-10-23 19:00:00.000000','Creación de la reserva',128,104),
(144,'','pendiente','2026-10-25 10:00:00.000000','Creación de la reserva',129,102),
(145,'','pendiente','2026-10-22 11:00:00.000000','Creación de la reserva',130,103),
(146,'','pendiente','2026-10-20 18:00:00.000000','Creación de la reserva',131,102),
(147,'','pendiente','2026-10-10 12:00:00.000000','Creación de la reserva',132,103),
(148,'','pendiente','2026-10-06 09:00:00.000000','Creación de la reserva',133,102),
(149,'','pendiente','2026-10-13 14:00:00.000000','Creación de la reserva',134,104),
(150,'','pendiente','2026-09-25 18:00:00.000000','Creación de la reserva',135,103),
(151,'','pendiente','2026-10-16 17:00:00.000000','Creación de la reserva',136,102),
(152,'','pendiente','2026-09-30 10:00:00.000000','Creación de la reserva',137,104),
(153,'','pendiente','2026-09-28 15:00:00.000000','Creación de la reserva',138,103),
(154,'','pendiente','2026-09-20 12:00:00.000000','Creación de la reserva',139,105),
(155,'pendiente','confirmada','2026-10-17 12:00:00.000000','',114,101),
(156,'pendiente','confirmada','2026-10-15 12:00:00.000000','',117,101),
(157,'pendiente','confirmada','2026-10-13 12:30:00.000000','',119,101),
(158,'pendiente','confirmada','2026-10-16 12:00:00.000000','',121,101),
(159,'pendiente','confirmada','2026-10-20 12:00:00.000000','',123,101),
(160,'pendiente','confirmada','2026-10-14 12:00:00.000000','',124,101),
(161,'pendiente','confirmada','2026-10-17 12:00:00.000000','',126,101),
(162,'pendiente','confirmada','2026-10-11 13:00:00.000000','',127,101),
(163,'pendiente','confirmada','2026-10-23 12:00:00.000000','',130,101),
(164,'pendiente','confirmada','2026-10-21 12:00:00.000000','',131,101),
(165,'pendiente','confirmada','2026-10-11 12:00:00.000000','',132,101),
(166,'confirmada','finalizada','2026-10-20 14:30:00.000000','',132,101),
(167,'pendiente','confirmada','2026-10-07 12:00:00.000000','',133,101),
(168,'confirmada','finalizada','2026-10-22 17:30:00.000000','',133,101),
(169,'pendiente','confirmada','2026-10-14 12:00:00.000000','',134,101),
(170,'confirmada','finalizada','2026-10-23 16:30:00.000000','',134,101),
(171,'pendiente','confirmada','2026-09-26 12:00:00.000000','',135,101),
(172,'confirmada','finalizada','2026-10-09 23:30:00.000000','',135,101),
(173,'pendiente','confirmada','2026-10-17 12:00:00.000000','',136,101),
(174,'confirmada','finalizada','2026-10-26 19:30:00.000000','',136,101),
(175,'pendiente','cancelada','2026-10-05 12:00:00.000000','Feriado administrativo en la sede.',137,104),
(176,'pendiente','cancelada','2026-10-02 10:00:00.000000','La entrevista se realizó en línea.',138,103),
(177,'pendiente','confirmada','2026-09-21 12:00:00.000000','',139,101),
(178,'confirmada','finalizada','2026-10-02 12:30:00.000000','',139,101);
/*!40000 ALTER TABLE `cowork_historialestadoreserva` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `cowork_reserva`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `cowork_reserva` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `inicio` datetime(6) NOT NULL,
  `fin` datetime(6) NOT NULL,
  `cantidad_personas` int(10) unsigned NOT NULL CHECK (`cantidad_personas` >= 0),
  `estado` varchar(20) NOT NULL,
  `fecha_creacion` datetime(6) NOT NULL,
  `observaciones` longtext NOT NULL,
  `espacio_id` bigint(20) NOT NULL,
  `usuario_id` bigint(20) NOT NULL,
  `motivo_cancelacion` longtext NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `cowork_reserva_usuario_id_357bac53_fk_cowork_usuario_id` (`usuario_id`),
  KEY `reserva_disponibilidad_idx` (`espacio_id`,`estado`,`inicio`,`fin`),
  CONSTRAINT `cowork_reserva_espacio_id_bda80dc7_fk_cowork_espacio_id` FOREIGN KEY (`espacio_id`) REFERENCES `cowork_espacio` (`id`),
  CONSTRAINT `cowork_reserva_usuario_id_357bac53_fk_cowork_usuario_id` FOREIGN KEY (`usuario_id`) REFERENCES `cowork_usuario` (`id`),
  CONSTRAINT `reserva_fin_posterior_al_inicio` CHECK (`fin` > `inicio`),
  CONSTRAINT `reserva_cantidad_personas_minima` CHECK (`cantidad_personas` >= 1),
  CONSTRAINT `reserva_estado_valido` CHECK (`estado` in ('pendiente','confirmada','cancelada','finalizada'))
) ENGINE=InnoDB AUTO_INCREMENT=140 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `cowork_reserva` WRITE;
/*!40000 ALTER TABLE `cowork_reserva` DISABLE KEYS */;
INSERT INTO `cowork_reserva` VALUES
(101,'2026-11-03 12:00:00.000000','2026-11-03 14:00:00.000000',6,'pendiente','2026-10-10 13:00:00.000000','Reunión de planificación.',101,102,'','2026-10-15 18:26:47.571753'),
(102,'2026-11-03 14:00:00.000000','2026-11-03 15:00:00.000000',4,'confirmada','2026-10-10 14:00:00.000000','',101,103,'','2026-10-15 18:26:47.571753'),
(104,'2026-11-04 18:00:00.000000','2026-11-04 18:30:00.000000',1,'cancelada','2026-10-08 15:00:00.000000','',105,102,'La llamada se reprogramó.','2026-10-15 18:26:47.571753'),
(106,'2026-11-10 12:00:00.000000','2026-11-10 13:00:00.000000',2,'pendiente','2026-10-12 20:00:00.000000','',102,104,'','2026-10-15 18:26:47.571753'),
(107,'2026-10-15 12:00:00.000000','2026-10-15 16:00:00.000000',1,'confirmada','2026-10-11 13:00:00.000000','',104,102,'','2026-10-15 18:26:47.571753'),
(108,'2026-10-01 12:00:00.000000','2026-10-01 15:00:00.000000',5,'finalizada','2026-09-25 13:00:00.000000','Presentación a clientes.',101,102,'','2026-10-15 18:26:47.571753'),
(109,'2026-10-05 11:00:00.000000','2026-10-05 21:00:00.000000',1,'finalizada','2026-09-30 12:00:00.000000','',104,103,'','2026-10-15 18:26:47.571753'),
(110,'2026-10-07 17:00:00.000000','2026-10-07 19:00:00.000000',2,'cancelada','2026-10-01 13:00:00.000000','',103,104,'Corte de energía programado en la sede.','2026-10-15 18:26:47.571753'),
(111,'2026-09-15 13:00:00.000000','2026-09-15 14:00:00.000000',2,'finalizada','2026-09-10 13:00:00.000000','',102,105,'','2026-10-15 18:26:47.571753'),
(112,'2026-10-08 12:00:00.000000','2026-10-08 16:00:00.000000',4,'finalizada','2026-10-02 18:00:00.000000','',103,103,'','2026-10-15 18:26:47.571753'),
(113,'2026-10-16 17:33:00.000000','2026-10-16 19:33:00.000000',1,'confirmada','2026-10-16 16:33:58.935428','',101,104,'','2026-10-16 16:33:58.935456'),
(114,'2026-11-24 13:00:00.000000','2026-11-24 16:00:00.000000',6,'confirmada','2026-10-16 13:00:00.000000','Reunión de cierre de trimestre.',101,102,'','2026-10-16 13:00:00.000000'),
(115,'2026-12-01 15:00:00.000000','2026-12-01 17:00:00.000000',4,'pendiente','2026-10-20 14:00:00.000000','Demo de producto con proveedor.',101,103,'','2026-10-20 14:00:00.000000'),
(116,'2026-12-08 11:00:00.000000','2026-12-08 13:00:00.000000',8,'pendiente','2026-10-22 10:00:00.000000','Capacitación del equipo comercial.',101,104,'','2026-10-22 10:00:00.000000'),
(117,'2026-11-12 14:00:00.000000','2026-11-12 15:00:00.000000',3,'confirmada','2026-10-14 11:00:00.000000','',102,102,'','2026-10-14 11:00:00.000000'),
(118,'2026-11-18 19:00:00.000000','2026-11-18 20:00:00.000000',2,'pendiente','2026-10-18 16:00:00.000000','',102,103,'','2026-10-18 16:00:00.000000'),
(119,'2026-11-26 10:00:00.000000','2026-11-26 18:00:00.000000',5,'confirmada','2026-10-12 09:00:00.000000','Sprint de diseño del equipo.',103,102,'','2026-10-12 09:00:00.000000'),
(120,'2026-12-03 15:00:00.000000','2026-12-03 17:00:00.000000',3,'pendiente','2026-10-24 15:00:00.000000','',103,104,'','2026-10-24 15:00:00.000000'),
(121,'2026-11-30 09:00:00.000000','2026-11-30 18:00:00.000000',12,'confirmada','2026-10-15 10:00:00.000000','Jornada de trabajo del equipo.',104,103,'','2026-10-15 10:00:00.000000'),
(122,'2026-12-04 09:00:00.000000','2026-12-04 14:00:00.000000',8,'pendiente','2026-10-21 09:30:00.000000','',104,102,'','2026-10-21 09:30:00.000000'),
(123,'2026-12-10 15:00:00.000000','2026-12-10 21:00:00.000000',10,'confirmada','2026-10-19 17:00:00.000000','Encuentro de freelancers.',104,104,'','2026-10-19 17:00:00.000000'),
(124,'2026-11-06 10:00:00.000000','2026-11-06 10:30:00.000000',1,'confirmada','2026-10-13 10:00:00.000000','Llamada con cliente internacional.',105,104,'','2026-10-13 10:00:00.000000'),
(125,'2026-11-06 11:00:00.000000','2026-11-06 11:30:00.000000',1,'pendiente','2026-10-17 14:00:00.000000','',105,102,'','2026-10-17 14:00:00.000000'),
(126,'2026-12-02 17:00:00.000000','2026-12-02 18:00:00.000000',1,'confirmada','2026-10-16 15:30:00.000000','Entrevista de selección.',105,103,'','2026-10-16 15:30:00.000000'),
(127,'2026-11-14 18:00:00.000000','2026-11-14 22:00:00.000000',25,'confirmada','2026-10-10 10:00:00.000000','Meetup de comunidad tech.',106,102,'','2026-10-10 10:00:00.000000'),
(128,'2026-12-09 20:00:00.000000','2026-12-09 23:00:00.000000',15,'pendiente','2026-10-23 19:00:00.000000','Noche de networking.',106,104,'','2026-10-23 19:00:00.000000'),
(129,'2026-12-15 16:00:00.000000','2026-12-15 18:00:00.000000',5,'pendiente','2026-10-25 10:00:00.000000','',101,102,'','2026-10-25 10:00:00.000000'),
(130,'2026-12-17 09:00:00.000000','2026-12-17 12:00:00.000000',4,'confirmada','2026-10-22 11:00:00.000000','Revisión de contratos.',103,103,'','2026-10-22 11:00:00.000000'),
(131,'2026-12-11 19:00:00.000000','2026-12-11 22:00:00.000000',20,'confirmada','2026-10-20 18:00:00.000000','Presentación de fin de año.',106,102,'','2026-10-20 18:00:00.000000'),
(132,'2026-10-20 12:00:00.000000','2026-10-20 14:00:00.000000',4,'finalizada','2026-10-10 12:00:00.000000','Reunión con inversionistas.',101,103,'','2026-10-10 12:00:00.000000'),
(133,'2026-10-22 09:00:00.000000','2026-10-22 17:00:00.000000',15,'finalizada','2026-10-06 09:00:00.000000','Hackathon interno.',104,102,'','2026-10-06 09:00:00.000000'),
(134,'2026-10-23 14:00:00.000000','2026-10-23 16:00:00.000000',3,'finalizada','2026-10-13 14:00:00.000000','',103,104,'','2026-10-13 14:00:00.000000'),
(135,'2026-10-09 20:00:00.000000','2026-10-09 23:00:00.000000',30,'finalizada','2026-09-25 18:00:00.000000','Charla abierta de emprendimiento.',106,103,'','2026-09-25 18:00:00.000000'),
(136,'2026-10-26 18:00:00.000000','2026-10-26 19:00:00.000000',2,'finalizada','2026-10-16 17:00:00.000000','',102,102,'','2026-10-16 17:00:00.000000'),
(137,'2026-10-12 09:00:00.000000','2026-10-12 12:00:00.000000',6,'cancelada','2026-09-30 10:00:00.000000','',104,104,'Feriado administrativo en la sede.','2026-09-30 10:00:00.000000'),
(138,'2026-10-06 15:00:00.000000','2026-10-06 15:30:00.000000',1,'cancelada','2026-09-28 15:00:00.000000','',105,103,'La entrevista se realizó en línea.','2026-09-28 15:00:00.000000'),
(139,'2026-10-02 10:00:00.000000','2026-10-02 12:00:00.000000',2,'finalizada','2026-09-20 12:00:00.000000','Trabajo remoto del equipo.',104,105,'','2026-09-20 12:00:00.000000');
/*!40000 ALTER TABLE `cowork_reserva` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `cowork_sede`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `cowork_sede` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `nombre` varchar(120) NOT NULL,
  `direccion` varchar(255) NOT NULL,
  `ciudad` varchar(120) NOT NULL,
  `activa` tinyint(1) NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `cowork_sede` WRITE;
/*!40000 ALTER TABLE `cowork_sede` DISABLE KEYS */;
INSERT INTO `cowork_sede` VALUES
(1,'Sede Centro','Av. Libertador Bernardo O\'Higgins 1234','Santiago',1,'2026-10-15 18:26:47.626761','2026-10-15 18:26:47.683836'),
(2,'Sede Providencia','Av. Providencia 2150','Providencia',1,'2026-10-15 18:26:47.626761','2026-10-15 18:26:47.683836'),
(3,'Sede Viña del Mar','Av. Libertad 1050','Viña del Mar',1,'2026-10-15 18:26:47.626761','2026-10-15 18:26:47.683836'),
(4,'Sede Concepción','Calle Barros Arana 800','Concepción',1,'2026-10-15 18:26:47.626761','2026-10-15 18:26:47.683836');
/*!40000 ALTER TABLE `cowork_sede` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `cowork_tipoespacio`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `cowork_tipoespacio` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `nombre` varchar(80) NOT NULL,
  `descripcion` longtext NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `nombre` (`nombre`)
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `cowork_tipoespacio` WRITE;
/*!40000 ALTER TABLE `cowork_tipoespacio` DISABLE KEYS */;
INSERT INTO `cowork_tipoespacio` VALUES
(1,'Escritorio compartido','Puesto de trabajo libre en un área abierta, sin ubicación asignada.','2026-10-15 18:26:47.735296','2026-10-15 18:26:47.786873'),
(2,'Escritorio fijo','Puesto de trabajo asignado en un área abierta.','2026-10-15 18:26:47.735296','2026-10-15 18:26:47.786873'),
(3,'Oficina privada','Oficina cerrada para equipos pequeños.','2026-10-15 18:26:47.735296','2026-10-15 18:26:47.786873'),
(4,'Sala de reuniones','Sala cerrada con mesa, pantalla y videoconferencia.','2026-10-15 18:26:47.735296','2026-10-15 18:26:47.786873'),
(5,'Cabina telefónica','Cabina individual para llamadas y videollamadas.','2026-10-15 18:26:47.735296','2026-10-15 18:26:47.786873'),
(6,'Sala de eventos','Espacio amplio para talleres, charlas y presentaciones.','2026-10-15 18:26:47.735296','2026-10-15 18:26:47.786873');
/*!40000 ALTER TABLE `cowork_tipoespacio` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `cowork_usuario`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `cowork_usuario` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `nombre` varchar(150) NOT NULL,
  `apellido` varchar(150) NOT NULL,
  `correo` varchar(254) NOT NULL,
  `rol` varchar(20) NOT NULL,
  `activo` tinyint(1) NOT NULL,
  `fecha_registro` datetime(6) NOT NULL,
  `cuenta_id` bigint(20) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `correo` (`correo`),
  UNIQUE KEY `cuenta_id` (`cuenta_id`),
  CONSTRAINT `cowork_usuario_cuenta_id_bbc569e7_fk_cowork_cuenta_id` FOREIGN KEY (`cuenta_id`) REFERENCES `cowork_cuenta` (`id`),
  CONSTRAINT `usuario_rol_valido` CHECK (`rol` in ('MIEMBRO','ADMINISTRADOR'))
) ENGINE=InnoDB AUTO_INCREMENT=106 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `cowork_usuario` WRITE;
/*!40000 ALTER TABLE `cowork_usuario` DISABLE KEYS */;
INSERT INTO `cowork_usuario` VALUES
(101,'Valentina','Rojas','admin.demo@example.com','ADMINISTRADOR',1,'2026-08-01 13:00:00.000000',101,'2026-08-01 13:00:00.000000'),
(102,'Ana','Muñoz','ana.demo@example.com','MIEMBRO',1,'2026-08-05 14:00:00.000000',102,'2026-08-05 14:00:00.000000'),
(103,'Bruno','Soto','bruno.demo@example.com','MIEMBRO',1,'2026-08-10 15:00:00.000000',103,'2026-08-10 15:00:00.000000'),
(104,'Carla','Fuentes','carla.demo@example.com','MIEMBRO',1,'2026-08-15 16:00:00.000000',104,'2026-08-15 16:00:00.000000'),
(105,'Diego','Contreras','diego.demo@example.com','MIEMBRO',0,'2026-08-20 17:00:00.000000',105,'2026-08-20 17:00:00.000000');
/*!40000 ALTER TABLE `cowork_usuario` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `django_admin_log`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `django_admin_log` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `action_time` datetime(6) NOT NULL,
  `object_id` longtext DEFAULT NULL,
  `object_repr` varchar(200) NOT NULL,
  `action_flag` smallint(5) unsigned NOT NULL CHECK (`action_flag` >= 0),
  `change_message` longtext NOT NULL,
  `content_type_id` int(11) DEFAULT NULL,
  `user_id` bigint(20) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `django_admin_log_content_type_id_c4bce8eb_fk_django_co` (`content_type_id`),
  KEY `django_admin_log_user_id_c564eba6_fk_cowork_cuenta_id` (`user_id`),
  CONSTRAINT `django_admin_log_content_type_id_c4bce8eb_fk_django_co` FOREIGN KEY (`content_type_id`) REFERENCES `django_content_type` (`id`),
  CONSTRAINT `django_admin_log_user_id_c564eba6_fk_cowork_cuenta_id` FOREIGN KEY (`user_id`) REFERENCES `cowork_cuenta` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `django_admin_log` WRITE;
/*!40000 ALTER TABLE `django_admin_log` DISABLE KEYS */;
/*!40000 ALTER TABLE `django_admin_log` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `django_content_type`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `django_content_type` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `app_label` varchar(100) NOT NULL,
  `model` varchar(100) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `django_content_type_app_label_model_76bd3d3b_uniq` (`app_label`,`model`)
) ENGINE=InnoDB AUTO_INCREMENT=15 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `django_content_type` WRITE;
/*!40000 ALTER TABLE `django_content_type` DISABLE KEYS */;
INSERT INTO `django_content_type` VALUES
(1,'admin','logentry'),
(2,'auth','group'),
(3,'auth','permission'),
(4,'contenttypes','contenttype'),
(6,'cowork','administrador'),
(7,'cowork','cuenta'),
(8,'cowork','espacio'),
(9,'cowork','eventoauditoria'),
(10,'cowork','historialestadoreserva'),
(11,'cowork','reserva'),
(12,'cowork','sede'),
(13,'cowork','tipoespacio'),
(14,'cowork','usuario'),
(5,'sessions','session');
/*!40000 ALTER TABLE `django_content_type` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `django_migrations`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `django_migrations` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `app` varchar(255) NOT NULL,
  `name` varchar(255) NOT NULL,
  `applied` datetime(6) NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=26 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

LOCK TABLES `django_migrations` WRITE;
/*!40000 ALTER TABLE `django_migrations` DISABLE KEYS */;
INSERT INTO `django_migrations` VALUES
(1,'contenttypes','0001_initial','2026-12-01 01:27:43.916472'),
(2,'contenttypes','0002_remove_content_type_name','2026-12-01 01:27:43.969899'),
(3,'auth','0001_initial','2026-12-01 01:27:44.150140'),
(4,'auth','0002_alter_permission_name_max_length','2026-12-01 01:27:44.184085'),
(5,'auth','0003_alter_user_email_max_length','2026-12-01 01:27:44.189685'),
(6,'auth','0004_alter_user_username_opts','2026-12-01 01:27:44.194754'),
(7,'auth','0005_alter_user_last_login_null','2026-12-01 01:27:44.199277'),
(8,'auth','0006_require_contenttypes_0002','2026-12-01 01:27:44.201599'),
(9,'auth','0007_alter_validators_add_error_messages','2026-12-01 01:27:44.206334'),
(10,'auth','0008_alter_user_username_max_length','2026-12-01 01:27:44.210819'),
(11,'auth','0009_alter_user_last_name_max_length','2026-12-01 01:27:44.215399'),
(12,'auth','0010_alter_group_name_max_length','2026-12-01 01:27:44.239432'),
(13,'auth','0011_update_proxy_permissions','2026-12-01 01:27:44.244770'),
(14,'auth','0012_alter_user_first_name_max_length','2026-12-01 01:27:44.250197'),
(15,'cowork','0001_sede_y_tipo_espacio','2026-12-01 01:27:44.539459'),
(16,'admin','0001_initial','2026-12-01 01:27:44.773860'),
(17,'admin','0002_logentry_remove_auto_add','2026-12-01 01:27:44.783972'),
(18,'admin','0003_logentry_add_action_flag_choices','2026-12-01 01:27:44.792495'),
(19,'cowork','0002_espacio_y_reserva','2026-12-01 01:27:45.676333'),
(20,'cowork','0003_renombrar_campos_diagrama','2026-12-01 01:27:45.822831'),
(21,'cowork','0004_modelos_diagrama','2026-12-01 01:27:47.132016'),
(22,'cowork','0004_interaccion_del_usuario','2026-12-01 01:27:47.134486'),
(23,'cowork','0005_administrador_diagrama','2026-12-01 01:27:47.139212'),
(24,'cowork','0006_fechas_creacion_actualizacion','2026-12-01 01:27:47.809144'),
(25,'sessions','0001_initial','2026-12-01 01:27:47.884535');
/*!40000 ALTER TABLE `django_migrations` ENABLE KEYS */;
UNLOCK TABLES;
DROP TABLE IF EXISTS `django_session`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `django_session` (
  `session_key` varchar(40) NOT NULL,
  `session_data` longtext NOT NULL,
  `expire_date` datetime(6) NOT NULL,
  PRIMARY KEY (`session_key`),
  KEY `django_session_expire_date_a5c62663` (`expire_date`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*M!100616 SET NOTE_VERBOSITY=@OLD_NOTE_VERBOSITY */;

