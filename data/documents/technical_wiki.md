# TEYZIX CORE — Technical Wiki
Internal Developer Documentation | Engineering Team

---

## 1. Development Environment Setup

### 1.1 Prerequisites
All developers must have the following tools installed before starting:
- Python 3.10 or higher
- Node.js 18 LTS
- Docker Desktop 4.x
- Git 2.40+
- VS Code with recommended extensions (list on intranet)

### 1.2 Repository Access
Request repository access through the IT Service Desk (ticket category: Dev Tools Access). Access is provisioned within 1 business day. All code lives in the company GitLab instance at gitlab.teyzixcore.internal.

### 1.3 Local Environment
Clone the monorepo using:
  git clone git@gitlab.teyzixcore.internal:teyzix/core-platform.git

Copy the .env.example file to .env and fill in credentials from the Vault (see Section 2.4). Run docker-compose up -d to start all local services.

---

## 2. Architecture Overview

### 2.1 System Components
TEYZIX CORE platform consists of five main services:
- API Gateway: handles all inbound requests, authentication, and rate limiting
- Core Service: business logic, written in Python/FastAPI
- Data Service: manages database operations (PostgreSQL 15)
- Notification Service: sends emails and push notifications via SendGrid
- Admin Dashboard: internal management UI (React + TypeScript)

### 2.2 Technology Stack
Backend: Python 3.11, FastAPI, SQLAlchemy, Celery, Redis
Frontend: React 18, TypeScript, Tailwind CSS, Vite
Database: PostgreSQL 15 (primary), Redis 7 (cache/queue)
Infrastructure: AWS (EKS, RDS, ElastiCache, S3), Terraform

### 2.3 API Standards
All APIs follow REST principles and return JSON. Versioning is path-based (/api/v1/, /api/v2/). Authentication uses JWT Bearer tokens. API documentation is auto-generated via Swagger at /docs on each service.

### 2.4 Secrets Management
Secrets are stored in HashiCorp Vault at vault.teyzixcore.internal. Use the vault CLI or the Python hvac library to access secrets. Never commit secrets to Git. The pre-commit hook will reject commits containing common secret patterns.

---

## 3. Deployment Process

### 3.1 Branching Strategy
We use GitHub Flow: feature branches off main, pull request for review, merge to main triggers CI/CD. Branch names must follow the pattern: feature/ticket-id-short-description.

### 3.2 CI/CD Pipeline
All merges to main trigger the GitLab CI pipeline which runs: linting (ruff, eslint), unit tests (pytest, jest), integration tests, Docker image build, and deployment to staging. Production deployment requires manual approval from a senior engineer.

### 3.3 Release Process
Releases follow semantic versioning (MAJOR.MINOR.PATCH). Release notes must be updated in CHANGELOG.md. Production releases happen every two weeks on Wednesdays at 2:00 PM.

### 3.4 Rollback Procedure
If a production issue is detected, the on-call engineer can trigger a rollback via the deploy dashboard at deploy.teyzixcore.internal. Rollbacks revert to the previous stable image. Always file a post-mortem within 48 hours of a rollback.

---

## 4. Database Guidelines

### 4.1 Migrations
Use Alembic for all schema changes. Generate a migration with: alembic revision --autogenerate -m "description". Never edit the database schema directly. All migrations are peer-reviewed before merging.

### 4.2 Query Optimisation
Use EXPLAIN ANALYZE for any query returning more than 1,000 rows. Add indexes for frequently filtered columns. Avoid N+1 queries — use eager loading or batch fetching. Database query time SLA is under 100ms for 95th percentile.

### 4.3 Backups
PostgreSQL is backed up daily at 2:00 AM UTC with 30-day retention. Point-in-time recovery (PITR) is available with 7-day WAL archiving. Restore drills are conducted quarterly.

---

## 5. Monitoring & Alerting

### 5.1 Observability Stack
Metrics: Prometheus + Grafana (grafana.teyzixcore.internal)
Logs: ELK Stack — Elasticsearch, Logstash, Kibana (kibana.teyzixcore.internal)
Traces: Jaeger for distributed tracing (jaeger.teyzixcore.internal)
Uptime: Uptime Kuma for public endpoint monitoring

### 5.2 Alert Escalation
P1 (Critical): PagerDuty alert to on-call engineer — respond within 15 minutes.
P2 (High): Slack alert in #alerts-high — respond within 2 hours.
P3 (Medium): Ticket created automatically — respond within 1 business day.

### 5.3 SLA Targets
API Uptime: 99.9% monthly
Response time (p95): < 200ms
Error rate: < 0.1%

---

## 6. Coding Standards

### 6.1 Python Standards
Follow PEP 8. Use type hints for all function signatures. Maximum line length: 100 characters. Docstrings required for all public functions. Run ruff check . before committing.

### 6.2 Testing Requirements
Minimum 80% unit test coverage for all new code. Integration tests required for all API endpoints. Use pytest fixtures for test isolation. Mock external services in unit tests.

### 6.3 Code Review Process
Every PR requires at least one approving review from a senior engineer. PRs must be kept under 400 lines of changed code where possible. Address all review comments before merging.

---

*For technical support: #dev-help on Slack | emergency: devops@teyzixcore.internal*
