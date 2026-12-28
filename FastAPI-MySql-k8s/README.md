# FastAPI + MySQL Todo API on Kubernetes

A small Todo REST API built with FastAPI and MySQL. Use it to practice local Python development, Docker containerization, and deployment to Kubernetes with Minikube.

## Contents

- [Overview](#overview)
- [Architecture](#architecture)
- [Technology stack](#technology-stack)
- [Project structure](#project-structure)
- [API endpoints](#api-endpoints)
- [Swagger UI screenshots](#swagger-ui-screenshots)
- [Run locally](#run-locally)
- [Run with Docker](#run-with-docker)
- [Deploy to Minikube](#deploy-to-minikube)
- [Verify the database](#verify-the-database)
- [Troubleshooting](#troubleshooting)

## Overview

The API supports creating, listing, retrieving, updating, and deleting todos. MySQL stores the data, and SQLAlchemy manages database access. FastAPI also exposes health checks and interactive OpenAPI documentation.

## Architecture

### High-Level Architecture

![High-level architecture of the Todo API deployed on Minikube](docs/architecture.svg)

Clients access the FastAPI service through a Kubernetes NodePort. The API uses SQLAlchemy to communicate with MySQL through its internal ClusterIP service. MySQL stores its data on a PersistentVolumeClaim. Kubernetes Secrets provide the database connection URL and MySQL root password to the workloads.

## Technology Stack

| Component | Technology |
| --- | --- |
| Language | Python |
| API framework and server | FastAPI, Uvicorn |
| Request validation | Pydantic |
| ORM / database driver | SQLAlchemy / PyMySQL |
| Database | MySQL 8.4 |
| Containerization | Docker |
| Orchestration | Kubernetes |
| Local Kubernetes | Minikube |

## Project structure

```text
.
├── database.py
├── exceptions.py
├── main.py
├── models.py
├── requirements.txt
├── Dockerfile
├── docs/
│   └── architecture.svg
└── k8s/
    ├── deployment.yaml
    ├── fastapi-service.yaml
    ├── mysql-service.yaml
    └── mysql.yaml
```

## API endpoints

| Method | Path | Description |
| --- | --- | --- |
| `GET` | `/health` | Application liveness check |
| `GET` | `/ready` | Checks database connectivity |
| `POST` | `/todos` | Create a todo |
| `GET` | `/todos` | List todos |
| `GET` | `/todos/{todo_id}` | Retrieve one todo |
| `PUT` | `/todos/{todo_id}` | Replace a todo's title and completion status |
| `DELETE` | `/todos/{todo_id}` | Delete a todo |

Todo request body:

```json
{
  "title": "Learn FastAPI",
  "completed": false
}
```

FastAPI serves Swagger UI at `/docs`, ReDoc at `/redoc`, and the OpenAPI schema at `/openapi.json`.

## Swagger UI screenshots

The following screenshots show the API endpoint list, creating a todo, and listing todos in Swagger UI. The local Minikube URL and port shown in the browser may differ on your machine.

### 1. Available endpoints

![Swagger UI endpoint list showing health checks and Todo CRUD operations](docs/Screen-1.png)

### 2. Create a todo request

![Swagger UI request body for creating a todo](docs/screen-2.png)

### 3. Successful create response

![Swagger UI showing the successful 201 response for a created todo](docs/screen-3.png)

### 4. List todos response

![Swagger UI showing a successful response containing the todo list](docs/screen-4.png)

## Run locally

Prerequisites: Python 3.10 or newer and Docker.

1. Create and activate a virtual environment from the project directory:

   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   ```

2. Install the dependencies:

   ```powershell
   python -m pip install -r requirements.txt
   ```

3. Start MySQL in Docker:

   ```powershell
   docker run -d --name todo-mysql -p 3306:3306 `
     -e MYSQL_ROOT_PASSWORD=root `
     -e MYSQL_DATABASE=tododb mysql:8.4
   ```

   Wait for MySQL to finish starting before launching the API. You can check its logs with `docker logs todo-mysql`.

4. Set the database URL and start FastAPI:

   ```powershell
   $env:DB_URL = "mysql+pymysql://root:root@localhost:3306/tododb"
   fastapi dev main.py
   ```

5. Open [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs) to try the API.

The sample credentials are for local practice only. Use your own credentials outside this example, and never commit them to source control.

## Run with Docker

Build the API image from the project root:

```powershell
docker build -t todo-fastapi:1.0 .
```

If MySQL is running in a separate Docker container with port `3306` published on the host, run the API container with:

```powershell
docker run -d --name todo-fastapi -p 8000:8000 `
  -e DB_URL="mysql+pymysql://root:root@host.docker.internal:3306/tododb" `
  todo-fastapi:1.0
```

Visit [http://localhost:8000/docs](http://localhost:8000/docs). View API logs or stop the container with:

```powershell
docker logs todo-fastapi
docker stop todo-fastapi
```

## Deploy to Minikube

Prerequisites: Docker Desktop, Minikube, and `kubectl`. The manifests create a MySQL Deployment with a PersistentVolumeClaim, an internal MySQL Service, a FastAPI Deployment, and a NodePort Service.

1. Start Minikube and create the namespace:

   ```powershell
   minikube start
   kubectl create namespace todo-app
   ```

2. Create the Kubernetes Secret used by the manifests. This practice-only example matches the local MySQL credentials above:

   ```powershell
   kubectl create secret generic mysql-secret -n todo-app `
     --from-literal=MYSQL_ROOT_PASSWORD=root `
     --from-literal=DB_URL=mysql+pymysql://root:root@mysql-service:3306/tododb
   ```

   Do not commit real credentials or plaintext Secret manifests.

3. Deploy MySQL and its Service:

   ```powershell
   kubectl apply -f k8s/mysql.yaml -n todo-app
   kubectl apply -f k8s/mysql-service.yaml -n todo-app
   kubectl get pods,pvc -n todo-app
   ```

   Wait for the MySQL Pod to be ready before continuing.

4. Build the API image and make it available to Minikube:

   ```powershell
   docker build -t todo-fastapi:1.0 .
   minikube image load todo-fastapi:1.0
   ```

5. Deploy the API and expose it:

   ```powershell
   kubectl apply -f k8s/deployment.yaml -n todo-app
   kubectl apply -f k8s/fastapi-service.yaml -n todo-app
   kubectl get pods,services -n todo-app
   kubectl rollout status deployment/todo-fastapi -n todo-app
   ```

6. Get a URL for the NodePort Service and open Swagger UI:

   ```powershell
   minikube service todo-fastapi-service -n todo-app --url
   ```

   Append `/docs` to the URL printed by Minikube. With the Docker driver on Windows, keep the command running in its terminal while using the URL.

The Minikube manifests expect the image tag `todo-fastapi:1.0` and the Secret named `mysql-secret` in namespace `todo-app`.

## Verify the database

Connect to MySQL inside Minikube:

```powershell
kubectl exec -it deployment/mysql -n todo-app -- mysql -u root -p
```

Enter the password configured in the Secret, then run:

```sql
USE tododb;
SHOW TABLES;
SELECT * FROM todos;
```

To connect a local MySQL client to the Kubernetes database, forward its Service port:

```powershell
kubectl port-forward -n todo-app service/mysql-service 3307:3306
```

Connect to `127.0.0.1:3307` with username `root` and the configured password. Keep the port-forward command running while connected.

## Troubleshooting

```powershell
kubectl get pods,services,pvc -n todo-app
kubectl describe pod <pod-name> -n todo-app
kubectl logs deployment/todo-fastapi -n todo-app
kubectl logs deployment/mysql -n todo-app
```

If you rebuild the API image, load it into Minikube and restart the deployment:

```powershell
docker build -t todo-fastapi:1.0 .
minikube image load todo-fastapi:1.0
kubectl rollout restart deployment/todo-fastapi -n todo-app
kubectl rollout status deployment/todo-fastapi -n todo-app
```
