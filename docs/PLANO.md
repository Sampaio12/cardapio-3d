# PLANO — Cardápio 3D (ordem de execução)

1. [x] Ambiente: venv + dependências da stack pedida.
2. [x] Spec (docs/SPEC.md) e ADRs (docs/adr/).
3. [ ] Núcleo: config (env), database, models, schemas.
4. [ ] Segurança: hash Argon2, JWT HS256 (stdlib), deps de auth/RBAC, rate limit.
5. [ ] Cache: Redis opcional com fallback em memória.
6. [ ] Routers: health, auth, restaurantes, categorias, itens, público.
7. [ ] Web: página pública 3D (Three.js) + painel admin.
8. [ ] Migrações Alembic (env + revisão inicial).
9. [ ] Testes: auth, CRUD, público, segurança, propriedades (Hypothesis).
10. [ ] Qualidade: ruff, mypy, bandit — corrigir até limpo/justificado.
11. [ ] Prova viva: uvicorn + curl (health, registro, login, item, público).
12. [ ] Docker/CI (arquivos), README, RELATORIO-ENTREGA.md, commit local.
