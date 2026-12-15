# CLAUDE.md

@AGENTS.md

[AGENTS.md](AGENTS.md) is authoritative for agent startup, rules and skills (`.agents/skills/`). Use Python 3.13 with Django 5.2.5 by default or 5.2.20 for comparison.

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a **deliberately vulnerable Django application** based on the Django Polls tutorial. It is designed for security testing and demonstrates common web vulnerabilities including XSS and SQL injection. The application intentionally disables Django's built-in security protections.

**SECURITY WARNING**: This codebase contains intentional vulnerabilities and should NEVER be deployed to production or exposed to the public internet.

## Development Commands

### Docker Development

**All-in-One Container:**
```bash
docker-compose up --build
```

**Microservice Architecture:**
```bash
# Full setup with migrations, admin user, and seed data
./scripts/build-and-run.sh

# Build and run with security scanning
./scripts/build-and-scan.sh
```

**Manual Microservice Setup:**
```bash
docker-compose -f docker-micro.yml build
docker-compose -f docker-micro.yml up --detach
./scripts/migrations.sh
```

### Local Development

Follow [local setup](README.md#local-setup) for separate environments.
Run `python scripts/run_local.py serve` as an ordinary user to start the localhost
server with a fresh database and five polls. Ctrl-C stops it and removes the data. Only Docker creates the default admin account.

**Testing and Code Quality:**
```bash
python scripts/run_local.py test
python scripts/run_local.py --sqlite test
flake8 <changed files>
coverage run --source='.' manage.py test
```

## Architecture Overview

### Application Structure
- **vuln_django/**: Main Django project configuration
  - `settings.py`: Django settings with intentionally relaxed security
  - `urls.py`: Root URL configuration
- **polls/**: Main application with polling functionality
  - `models.py`: Question and Choice models
  - `views.py`: Contains vulnerable views with CSRF exemptions
  - `templates/`: HTML templates for polls interface
- **templates/**: Shared templates including admin customizations

### Key Components

**Database Support:**
- PostgreSQL 16 by default through `scripts/run_local.py`
- Temporary SQLite with `--sqlite`, persistent SQLite with direct `manage.py` defaults

### Environment Configuration

The application uses environment variables for configuration:
- `SECRET_KEY`: Django secret key
- `DEBUG`: Enable/disable debug mode
- `DJANGO_ALLOWED_HOSTS`: Space-separated allowed hosts
- `SQL_*` variables: Database configuration (ENGINE, DATABASE, USER, PASSWORD, HOST, PORT)

### Testing Framework

- Uses Django's built-in testing framework
- Coverage reporting available via coverage.py
- The launcher migrates and runs `seed_polls` before `serve` and `manage`

### CI/CD Integration

Multiple CI/CD configurations provided:
- GitLab CI variants (BASE, LOCAL, REMOTE, HAWKSCAN)
- Travis CI (`stackhawk-travis.yml`)
- CircleCI (`stackhawk-circleci.yml`)
- StackHawk security scanning integration

## Development Notes

- Docker admin credentials: admin/adminpassword
- Application runs on port 8020 by default
- Uses `seed_polls` for fixed test data
- Request logging enabled via `django-request-logging`
- Static files served from `/static/` URL path
