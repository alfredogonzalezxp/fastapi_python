# Análisis y Diseño del Sistema

Este documento presenta una visión técnica detallada de la arquitectura, los componentes y el flujo de datos de la aplicación, utilizando diagramas UML para modelar la estructura y el comportamiento.

## 1. Arquitectura del Sistema

La aplicación sigue una **Arquitectura en Capas (Layered Architecture)**, lo que promueve la separación de responsabilidades y la modularidad.

### Capas Principales
1.  **Presentation Layer (API)**: Maneja las solicitudes HTTP, valida entradas (Schemas) y delega la lógica de negocio.
    *   *Componentes*: Routers, Endpoints, Dependencies (`deps`).
2.  **Service Layer (Lógica de Negocio)**: Contiene reglas de negocio, validaciones complejas y orquestación.
    *   *Componentes*: Services (`user_service`, `course_service`).
3.  **Repository Layer (Acceso a Datos)**: Abstracción sobre la base de datos.
    *   *Componentes*: Repositories (`user_repo`, `course_repo`).
4.  **Database Layer (Persistencia)**: Modelos ORM y la base de datos física.
    *   *Componentes*: Models (`User`, `Course`), SQLAlchemy `Session`.

```mermaid
graph TD
    Client[Cliente (Frontend/Postman)] -->|HTTP Request| API[API Layer (FastAPI)]
    API -->|Valida & Delega| Service[Service Layer]
    Service -->|Reglas de Negocio| Repo[Repository Layer]
    Repo -->|SQL Query| DB[(Database)]
    DB -->|Data| Repo
    Repo -->|Objects| Service
    Service -->|Domain Objects| API
    API -->|JSON Response| Client
```

---

## 2. Diagrama de Clases (Modelos y Schemas)

Este diagrama muestra la estructura de datos principal, diferenciando entre los Modelos de Base de Datos (Persistencia) y los Schemas de Pydantic (Transferencia de Datos).

```mermaid
classDiagram
    %% Database Models
    namespace Database_Models {
        class User {
            +int id
            +str name
            +str email
            +str password
            +str rol
            +List~Course~ courses
        }
        class Course {
            +int id
            +str title
            +str description
            +int owner_id
            +User owner
        }
    }

    %% Pydantic Schemas
    namespace API_Schemas {
        class UserBase {
            +str email
            +bool is_active
        }
        class UserCreate {
            +str password
            +str name
            +str rol
        }
        class UserResponse {
            +int id
            +List~CourseResponse~ courses
        }
        class CourseBase {
            +str title
            +str description
        }
        class CourseCreate {
        }
        class CourseResponse {
            +int id
            +int owner_id
        }
    }

    %% Relationships
    User "1" -- "0..*" Course : owns
    UserBase <|-- UserCreate : extends
    UserBase <|-- UserResponse : extends
    CourseBase <|-- CourseCreate : extends
    CourseBase <|-- CourseResponse : extends
```

---

## 3. Diagrama de Secuencia (Flujo de Creación)

Este diagrama detalla el flujo de ejecución para una operación típica: **Crear un Usuario**. Ilustra cómo los datos viajan a través de las capas.

```mermaid
sequenceDiagram
    participant C as Cliente
    participant R as Router (users.py)
    participant D as Dependency (deps.get_db)
    participant S as Service (user_service.py)
    participant Repo as Repository (user_repo.py)
    participant DB as Database

    C->>R: POST /users/ {email, password...}
    R->>D: Solicita Session
    D-->>R: Retorna DB Session
    R->>R: Valida Input (UserCreate Schema)
    
    R->>S: create_user(db, user_data)
    activate S
    
    S->>Repo: get_user_by_email(email)
    activate Repo
    Repo->>DB: SELECT * FROM users WHERE email=...
    DB-->>Repo: (Result)
    Repo-->>S: User (o None)
    deactivate Repo

    alt Email ya existe
        S-->>R: Raise ValueError
        R-->>C: 400 Bad Request
    else Email disponible
        S->>S: Hash Password
        S->>Repo: create_user(db, user_data)
        activate Repo
        Repo->>DB: OBSERVE User to Session
        Repo->>DB: COMMIT
        Repo->>DB: REFRESH
        DB-->>Repo: (Saved Data)
        Repo-->>S: Created User Object
        deactivate Repo
        S-->>R: Created User Object
    end
    deactivate S

    R-->>C: 200 OK (UserResponse JSON)
```

---

## 4. Diagrama de Componentes del Sistema

Muestra cómo están organizados los módulos del código fuente (`app/`).

```mermaid
graph TB
    subgraph App_Root [Application Entry]
        Main[main.py]
        Init[initial_data.py]
    end

    subgraph API_Module [Module: API]
        Router[api/v1/router.py]
        Endpoints[api/v1/endpoints/*.py]
        Deps[api/deps.py]
    end

    subgraph Core_Module [Module: Core]
        Config[config.py]
        Security[security.py]
    end

    subgraph Data_Layer [Data & Logic]
        Services[services/*.py]
        Repos[repositories/*.py]
        Models[models/*.py]
        Schemas[schemas/*.py]
    end

    Main --> Router
    Router --> Endpoints
    Endpoints --> Deps
    Endpoints --> Schemas
    Endpoints --> Services
    Services --> Repos
    Repos --> Models
    Deps --> Config
    Deps --> Security
```

## Resumen de Diseño

1.  **Modularidad**: Cada carpeta en `app/` tiene una responsabilidad única (Separation of Concerns).
2.  **Inyección de Dependencias**: FastAPI gestiona la base de datos (`Session`) y la autenticación (`current_user`) a través de `Depends`, desacoplando la lógica de configuración del uso.
3.  **Principio DRY (Don't Repeat Yourself)**: La lógica de validación de email y hash de contraseña está centralizada en el Service, no en el Endpoint.
4.  **Tipado Fuerte**: El uso de Pydantic (Schemas) asegura que los datos de entrada y salida cumplan estrictamente con las definiciones del contrato API.
