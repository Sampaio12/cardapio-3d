# ADR 0001 — FastAPI + SQLAlchemy 2 como núcleo
Status: aceito (2026-12-16)
Contexto: stack definida pelo Marcelo a partir da lista de ferramentas dele.
Decisão: API em FastAPI (Pydantic v2) e persistência com SQLAlchemy 2 (Mapped),
migrações com Alembic. PostgreSQL é o banco padrão de produção via DATABASE_URL;
SQLite é o fallback de desenvolvimento/testes para rodar sem infraestrutura.
Consequências: mesmo código nos dois bancos; tipos/validações centralizados nos schemas.
