# AWS Docker SRE Task Tracker

A containerized task management application deployed on AWS EC2, built to demonstrate Site Reliability Engineering practices including Docker orchestration, CI/CD automation, monitoring, alerting, backup, and recovery.

## Project Overview

This project combines a Flask REST API with MySQL and Redis, deployed using Docker Compose and exposed through an Nginx reverse proxy.

The infrastructure is monitored using Prometheus, Grafana, Node Exporter, cAdvisor, and Blackbox Exporter.

## Technology Stack

| Category | Technologies |
|---|---|
| Cloud | AWS EC2, IAM, ECR, SSM, S3 |
| Backend | Python, Flask |
| Database | MySQL 8.4 |
| Cache | Redis 7 |
| Containerization | Docker, Docker Compose |
| Reverse Proxy | Nginx |
| Monitoring | Prometheus, Grafana |
| Exporters | Node Exporter, cAdvisor, Blackbox Exporter |
| CI/CD | GitHub Actions |
| Security | IAM, GitHub OIDC, Security Groups |
| Backup | MySQL logical backup, Redis RDB, Amazon S3 |

## Architecture

```mermaid
flowchart TD
    U[User] --> N[Nginx Reverse Proxy]
    N --> F[Flask Application]
    F --> M[(MySQL Database)]
    F --> R[(Redis)]

    subgraph "AWS EC2"
        N
        F
        M
        R
        P[Prometheus]
        G[Grafana]
        NE[Node Exporter]
        CA[cAdvisor]
        B[Blackbox Exporter]

        NE --> P
        CA --> P
        B --> P
        P --> G
    end

    GH[GitHub Actions] --> ECR[AWS ECR]
    GH --> SSM[AWS Systems Manager]
    ECR --> SSM
    SSM --> F

    M --> MB[MySQL Backup]
    R --> RB[Redis RDB Backup]
    MB --> S3[(Amazon S3)]
    RB --> S3

```

## Application Features

- Flask REST API with CRUD operations.
- MySQL database integration.
- Redis service.
- Nginx reverse proxy.
- Application health monitoring.
- Docker-based deployment.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | /tasks | Create task |
| GET | /tasks | List tasks |
| GET | /tasks/{id} | Get task |
| PUT | /tasks/{id} | Update task |
| DELETE | /tasks/{id} | Delete task |
| GET | /health | Health check |

## CI/CD Pipeline

GitHub Actions automates deployment:

1. Build the Docker image.
2. Authenticate with AWS using GitHub OIDC.
3. Push the image to Amazon ECR.
4. Trigger deployment through AWS Systems Manager.
5. Validate application health.
6. Use the configured rollback mechanism if deployment fails.

## Monitoring and Alerting

Prometheus collects metrics from Node Exporter, cAdvisor and Blackbox Exporter. Grafana provides dashboards and email notifications.

Configured alerts:

- CPU utilization above 80%.
- Memory utilization above 85%.
- Disk utilization above 80%.
- Flask container unavailable.
- Flask health check failure.

## Backup and Recovery

- MySQL logical backups.
- Redis RDB snapshots.
- Encrypted Amazon S3 backup storage.
- SHA-256 integrity verification.
- Successful isolated MySQL and Redis restore tests.

See [RECOVERY.md](RECOVERY.md) for recovery procedures.

## Security

- SSH and Grafana access restricted through AWS Security Groups.
- GitHub OIDC authentication.
- IAM-based AWS permissions.
- S3 public access blocked.
- S3 AES-256 encryption.
- Credentials excluded through .gitignore.

## Author

**Manas Sarkar**

[GitHub Profile](https://github.com/Manas310702)

[Project Repository](https://github.com/Manas310702/aws-docker-sre-task-tracker)

## Monitoring Dashboard Screenshots

### AWS EC2 – SRE Monitoring
![EC2 SRE Monitoring](screenshots/ec2-sre-monitoring.png)

### Docker Container Monitoring
![Docker Container Monitoring](screenshots/docker-container-monitoring.png)
