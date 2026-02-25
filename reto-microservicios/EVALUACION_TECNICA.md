# Evaluación Técnica - Sprint 1: Plataforma de Pedidos por Microservicios

## 1. Cumplimiento de Requerimientos

| Requerimiento (PDF Reto) | Cumplimiento | Evidencia |
|-------------------------|-------------|-----------|
| **Infraestructura Core** | ✅ | Creado `docker-compose.yml` base con PostgreSQL 16 y RabbitMQ 3. |
| **Arquitectura de Microservicios** | ✅ | Creación del Monorepo `reto-microservicios` con servicios independientes, cada uno con su `pom.xml`, y configuraciones dedicadas (Application Layer). |
| **API Gateway** | ✅ | Microservicio en el puerto 8080, usando `spring-cloud-starter-gateway`. Enruta el tráfico a `auth` (8081), `catalog` (8082) y `orders` (8083). |
| **Auth Service Core** | ✅ | Creado de forma Code-First: `UserEntity`, `Role`. Endpoints `register` y `login` funcionales. |
| **Generación de JWT** | ✅ | Dependencias jjwt inyectadas. `JwtService` genera token válido con vigencia, y se almacena el rol como claim. |
| **Base de Datos por Servicio** | ✅ | Configurada en el YML del Auth Service la base de datos `authdb` apuntando a Postgres. DDL-auto configurado como update, para que `users` se cree de formar code-first. |
| **Trazabilidad Distribuida** | ✅ | Creado `CorrelationIdFilter` en el Gateway que inyecta en todo Request un header UUID `X-Correlation-Id` si no está presente. |
| **Catalog y Orders Services** | ✅ | Sólo base creada con su endpoint `GET /ping` respondiendo OK, según limitación de "Fuera de alcance" en S1 de la *Guía*. |
| **Exposición Actuator** | ✅ | Incluida y expuesta la dependencia actuator en todos los servicios para los Health Checks (`/actuator/health`). |

---

## 2. Decisiones Arquitectónicas
Se siguió firmemente la Guía de Biblioteca aplicando las estructuras **Capa a Capa**:
- **Application Layer**: No mezclamos lógicas. El `AuthController` delega directo a `AuthService`, quien a su vez inyecta `UserRepository`.
- **Dto's (Contratos)**: `RegisterRequest`, `LoginRequest` y `TokenResponse` fueron creados para evitar el acoplamiento directo entre las Entidades de la base de datos y la exposición HTTP.
- **Manejo Excepciones Global**: Implementado un `@RestControllerAdvice` como `GlobalExceptionHandler` encapsulando `BusinessException` que devuelve JSON profesional (401, 403, 409).
- **Code First Entity**: Configuradas todas las entidades de Auth como sugiere la guía, usando `@Table(name="users")` para persistir la lógica de usuarios en Spring Security.
- **Configuraciones de Seguridad**: Desactivación del CSRF, uso de sessiones `STATELESS` (vía `SecurityConfig.java`), validación de Auth por JWT.

---

## 3. Instrucciones de Ejecución y Pruebas

#### Paso 1: Levantar infraestructura
```bash
cd reto-microservicios
docker-compose up -d
```
Valida en consola que `reto_postgres` (5432) y `reto_rabbitmq` (5672, 15672) estén corriendo.

#### Paso 2: Iniciar aplicaciones Spring Boot
Puedes compilar e iniciar las aplicaciones ejecutando Maven en el directorio de cada microservicio:
```bash
# Gateway
cd services/api-gateway
mvn spring-boot:run

# Repetir para los demás en diferentes consolas:
# services/auth-service
# services/catalog-service
# services/order-service
```

#### Paso 3: Colección de Postman
Importa la colección `Postman_Collection_Sprint1.json` ubicada en la raíz del proyecto.
1. Ejecuta la petición **Auth - Register** para crear un usuario `ADMIN`.
2. Ejecuta la petición **Auth - Login** con las credenciales creadas. Verás que la colección *extrae automáticamente el Token JWT* usando los Scripts de Postman y la asignará a la variable de colección `jwt_token`.
3. Ejecuta **Catalog - Ping** o **Order - Ping**. Te deben responder `catalog ok` y `order ok` vía Gateway.
