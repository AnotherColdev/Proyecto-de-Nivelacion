import os

base_dir = r"e:\Universidad\reto-microservicios"
os.makedirs(base_dir, exist_ok=True)

# docker-compose.yml
docker_compose = """services:
  postgres:
    image: postgres:16
    container_name: reto_postgres
    environment:
      POSTGRES_USER: reto
      POSTGRES_PASSWORD: reto
      POSTGRES_DB: authdb
    ports:
      - "5432:5432"
    volumes:
      - pgdata:/var/lib/postgresql/data

  rabbitmq:
    image: rabbitmq:3-management
    container_name: reto_rabbitmq
    ports:
      - "5672:5672"
      - "15672:15672"
    environment:
      RABBITMQ_DEFAULT_USER: reto
      RABBITMQ_DEFAULT_PASS: reto

volumes:
  pgdata:
"""
with open(os.path.join(base_dir, "docker-compose.yml"), "w", encoding="utf-8") as f:
    f.write(docker_compose)

def create_service(name, port, group_id, artifact_id, dependencies, package, main_class_name, extra_files=None):
    svc_dir = os.path.join(base_dir, "services", name)
    os.makedirs(svc_dir, exist_ok=True)
    
    # POM
    pom = f"""<?xml version="1.0" encoding="UTF-8"?>
<project xmlns="http://maven.apache.org/POM/4.0.0" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
\txsi:schemaLocation="http://maven.apache.org/POM/4.0.0 https://maven.apache.org/xsd/maven-4.0.0.xsd">
\t<modelVersion>4.0.0</modelVersion>
\t<parent>
\t\t<groupId>org.springframework.boot</groupId>
\t\t<artifactId>spring-boot-starter-parent</artifactId>
\t\t<version>3.2.3</version>
\t\t<relativePath/> <!-- lookup parent from repository -->
\t</parent>
\t<groupId>{group_id}</groupId>
\t<artifactId>{artifact_id}</artifactId>
\t<version>0.0.1-SNAPSHOT</version>
\t<name>{name}</name>
\t<properties>
\t\t<java.version>21</java.version>
\t</properties>
"""
    if name == "api-gateway":
        pom += """\t<dependencyManagement>
\t\t<dependencies>
\t\t\t<dependency>
\t\t\t\t<groupId>org.springframework.cloud</groupId>
\t\t\t\t<artifactId>spring-cloud-dependencies</artifactId>
\t\t\t\t<version>2023.0.0</version>
\t\t\t\t<type>pom</type>
\t\t\t\t<scope>import</scope>
\t\t\t</dependency>
\t\t</dependencies>
\t</dependencyManagement>
"""
    pom += "\t<dependencies>\n"
    for d in dependencies:
        pom += f"\t\t<dependency>\n\t\t\t<groupId>{d[0]}</groupId>\n\t\t\t<artifactId>{d[1]}</artifactId>\n"
        if len(d) > 2:
            pom += f"\t\t\t<version>{d[2]}</version>\n"
        pom += "\t\t</dependency>\n"
        
    pom += """\t</dependencies>
\t<build>
\t\t<plugins>
\t\t\t<plugin>
\t\t\t\t<groupId>org.springframework.boot</groupId>
\t\t\t\t<artifactId>spring-boot-maven-plugin</artifactId>
\t\t\t</plugin>
\t\t</plugins>
\t</build>
</project>
"""
    with open(os.path.join(svc_dir, "pom.xml"), "w", encoding="utf-8") as f:
        f.write(pom)
        
    # application.yml
    res_dir = os.path.join(svc_dir, "src", "main", "resources")
    os.makedirs(res_dir, exist_ok=True)
    app_yml = ""
    if name == "api-gateway":
        app_yml = f"""server:
  port: {port}
spring:
  application:
    name: api-gateway
  cloud:
    gateway:
      routes:
        - id: auth-service
          uri: http://localhost:8081
          predicates:
            - Path=/auth/**
        - id: catalog-service
          uri: http://localhost:8082
          predicates:
            - Path=/catalog/**
        - id: order-service
          uri: http://localhost:8083
          predicates:
            - Path=/orders/**
"""
    elif name == "auth-service":
        app_yml = f"""server:
  port: {port}
spring:
  application:
    name: auth-service
  datasource:
    url: jdbc:postgresql://localhost:5432/authdb
    username: reto
    password: reto
  jpa:
    hibernate:
      ddl-auto: update
    show-sql: true
    properties:
      hibernate:
        format_sql: true
security:
  jwt:
    secret: "CAMBIAR_ESTA_CLAVE_SUPER_LARGA_DE_32_CHARS_MINIMO_!!"
    expiration-minutes: 60
"""
    else:
        app_yml = f"""server:
  port: {port}
spring:
  application:
    name: {name}
"""
    with open(os.path.join(res_dir, "application.yml"), "w", encoding="utf-8") as f:
        f.write(app_yml)
        
    # Main Class
    pkg_dir = os.path.join(svc_dir, "src", "main", "java", *package.split('.'))
    os.makedirs(pkg_dir, exist_ok=True)
    
    main_cls = f"""package {package};

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

@SpringBootApplication
public class {main_class_name} {{
\tpublic static void main(String[] args) {{
\t\tSpringApplication.run({main_class_name}.class, args);
\t}}
}}
"""
    with open(os.path.join(pkg_dir, f"{main_class_name}.java"), "w", encoding="utf-8") as f:
        f.write(main_cls)
        
    if extra_files:
        for fpath, content in extra_files.items():
            full_path = os.path.join(pkg_dir, fpath)
            os.makedirs(os.path.dirname(full_path), exist_ok=True)
            with open(full_path, "w", encoding="utf-8") as f:
                f.write(content)

# API Gateway
create_service(
    name="api-gateway",
    port=8080,
    group_id="com.reto",
    artifact_id="api-gateway",
    dependencies=[
        ("org.springframework.cloud", "spring-cloud-starter-gateway"),
        ("org.springframework.boot", "spring-boot-starter-actuator")
    ],
    package="com.reto.gateway",
    main_class_name="ApiGatewayApplication"
)

# Auth Service
create_service(
    name="auth-service",
    port=8081,
    group_id="com.reto",
    artifact_id="auth-service",
    dependencies=[
        ("org.springframework.boot", "spring-boot-starter-web"),
        ("org.springframework.boot", "spring-boot-starter-data-jpa"),
        ("org.springframework.boot", "spring-boot-starter-validation"),
        ("org.springframework.boot", "spring-boot-starter-security"),
        ("org.springframework.boot", "spring-boot-starter-actuator"),
        ("org.postgresql", "postgresql"),
        ("io.jsonwebtoken", "jjwt-api", "0.11.5"),
        ("io.jsonwebtoken", "jjwt-impl", "0.11.5"),
        ("io.jsonwebtoken", "jjwt-jackson", "0.11.5")
    ],
    package="com.reto.auth",
    main_class_name="AuthServiceApplication"
)

# Catalog Service
catalog_ping = """package com.reto.catalog.controller;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/catalog")
public class PingController {
    @GetMapping("/ping")
    public String ping() {
        return "catalog ok";
    }
}
"""
create_service(
    name="catalog-service",
    port=8082,
    group_id="com.reto",
    artifact_id="catalog-service",
    dependencies=[
        ("org.springframework.boot", "spring-boot-starter-web"),
        ("org.springframework.boot", "spring-boot-starter-actuator")
    ],
    package="com.reto.catalog",
    main_class_name="CatalogServiceApplication",
    extra_files={
        "controller/PingController.java": catalog_ping
    }
)

# Order Service
order_ping = """package com.reto.order.controller;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/orders")
public class PingController {
    @GetMapping("/ping")
    public String ping() {
        return "order ok";
    }
}
"""
create_service(
    name="order-service",
    port=8083,
    group_id="com.reto",
    artifact_id="order-service",
    dependencies=[
        ("org.springframework.boot", "spring-boot-starter-web"),
        ("org.springframework.boot", "spring-boot-starter-actuator")
    ],
    package="com.reto.order",
    main_class_name="OrderServiceApplication",
    extra_files={
        "controller/PingController.java": order_ping
    }
)

print("Scaffolding complete!")
