# Sharp Sharp App

Production-oriented Django foundation for an AI Business Automation SaaS platform.

## Phase 1: Project Architecture

This phase establishes the base Django project structure, environment-specific settings, a core app, static/template organization, Django REST Framework wiring, secure middleware defaults, and an operational health endpoint.

## Local setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
cp .env.example .env
python manage.py migrate
python manage.py runserver
```

## Useful commands

```bash
python manage.py check
python manage.py test
ruff check .
```

## Phase 2: Database Models

This phase adds the platform's tenant-safe data foundation: custom users, organizations and memberships, AI providers/employees/tasks, knowledge bases, documents/chunks, workflows/runs, plans/subscriptions, and audit logs. Every business-owned record is scoped to an organization so later service and API layers can enforce tenant isolation consistently.

## Phase 3: Authentication

This phase adds production-ready browser authentication with signup, login, logout, password reset, a protected profile page, Django admin support for the custom user model, and django-allauth wiring for Google social login. Social providers require credentials to be configured in Django admin or environment-specific deployment settings before use.

## Phase 4: Organizations

This phase adds tenant onboarding and workspace selection: authenticated users can create organizations, receive an owner membership automatically, list accessible organizations, view tenant details, update organization settings, and store the active organization in the session. Query selectors and services centralize tenant access checks so later phases can reuse the same isolation rules.

## Phase 5: User Management

This phase adds organization member administration. Owners and admins can add existing platform users to an organization by email, assign roles, update member roles, and deactivate member access without deleting historical membership records. Non-managers are denied access to member-management views.

## Phase 6: Dashboard

This phase adds the authenticated tenant dashboard. Users are redirected to organization creation when they do not belong to a workspace; otherwise the dashboard selects the active organization, displays workspace metrics, and shows recent AI task, workflow, and audit activity.

## Phase 7: AI Integration

This phase adds encrypted AI provider credentials and provider adapters for OpenAI Responses, Anthropic Messages, and Google Gemini generateContent APIs. It also adds services for creating and executing AI tasks, normalizing provider responses, and marking tasks completed or failed with captured output/error state.
