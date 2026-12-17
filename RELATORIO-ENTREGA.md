# RELATORIO DE ENTREGA — Cardápio 3D v1.0.0

Data: 2026-12-16 · Ambiente: VM Linux, Python 3.12.3, venv próprio em `.venv`.
Metodologia: Superpowers (spec → plano → TDD → verificação) + MUSE ELITE /
MUSE ENGINEERING STANDARD. **Sem push e sem repositório no GitHub** (regra D4 —
publicação é fluxo separado, com aprovação do Marcelo).

## O que foi construído

- **API FastAPI** completa: auth (registro/login, Argon2id, JWT HS256 stdlib, RBAC
  `admin`), perfil do restaurante, CRUD de categorias e itens com isolamento por dono,
  cardápio público por slug com cache (Redis opcional/fallback memória) e busca.
- **Página pública 3D** (`/cardapio/{slug}`): Three.js via CDN (import map, unpkg),
  modelos procedurais por `tipo_3d` (burger, pizza, executivo, sobremesa, bebida)
  com primitivas, OrbitControls (girar/zoom), rotação automática, filtro por
  categoria e busca com debounce.
- **Painel admin web** (`/admin`): cadastro, login (JWT em localStorage) e CRUD de
  categorias/itens via fetch, com o link público do cardápio.
- **Segurança OWASP**: headers (CSP, nosniff, X-Frame-Options DENY, Referrer-Policy,
  Permissions-Policy, HSTS em prod), CORS por env, rate limit no login (5/min/IP),
  validação Pydantic em tudo, erros 500 sem stack, segredos só por env.
- **Operação**: `/health`, `/ready` (checa o banco), logging estruturado em JSON,
  Alembic configurado com revisão inicial gerada e aplicada, Dockerfile +
  docker-compose (api/postgres/redis), CI GitHub Actions (ruff/mypy/bandit/pytest),
  diagramas Mermaid no README, 4 ADRs em `docs/adr/`, spec e plano em `docs/`.

## Evidências (saídas reais desta execução)

### pytest — 29 testes, todos verdes
```
29 passed, 1 warning in 22.50s
```
Cobertura: **92%** sobre `app/` (567 statements, 45 miss) — `pytest --cov=app`.
Inclui 4 testes de propriedade (Hypothesis): slugify sempre gera slug válido e
idempotente (60 exemplos), roundtrip de JWT (40), roundtrip de preço válido (25),
rejeição de preço ≤ 0 (15). Primeira rodada teve 3 falhas reais (health check do
Hypothesis com fixtures e contagem do rate limit incluindo o login da fixture) —
corrigidas na causa, sem afrouxar nenhuma asserção.

### Scans
```
ruff check .        -> All checks passed!
mypy app            -> Success: no issues found in 16 source files
bandit -r app       -> No issues identified.
```
Ajustes feitos: `B008` resolvido com `extend-immutable-calls` para
`fastapi.Depends/Query` (padrão canônico do FastAPI, documentado no pyproject);
`migrations/` fora do lint (código do Alembic).

### API ao vivo (uvicorn na porta 8123, SQLite) — saídas reais
```
GET  /health                         -> {"status":"ok"}
GET  /ready                          -> {"status":"ready","database":"ok"}
POST /api/auth/register              -> 201 {"id":1,"nome":"Burger House Demo","slug":"burger-house-demo",...}
POST /api/auth/login                 -> 200, token JWT emitido (eyJhbGciOiJIUzI1NiIs...)
POST /api/categorias (com token)     -> 201 {"id":1,"nome":"Lanches","ordem":1}
POST /api/itens (com token)          -> 201 {"id":1,"nome":"X-Burger 3D","preco":"32.90","tipo_3d":"burger",...}
GET  /api/publico/burger-house-demo  -> 200 com categorias e itens (sem auth)
GET  /cardapio/burger-house-demo     -> 200 (página 3D)
GET  /api/categorias (sem token)     -> 401
Headers                              -> CSP presente, x-content-type-options: nosniff,
                                        x-frame-options: DENY, referrer-policy: no-referrer
```

### Alembic
```
alembic revision --autogenerate -m "tabelas iniciais" -> b2109b79fb81 gerada
alembic upgrade head (SQLite descartável)             -> Running upgrade -> b2109b79fb81 ✓
```

## Matriz final (honesta)

| Item | Estado |
|---|---|
| Funcionalidades 1–6 da tarefa (auth, CRUD, público 3D, admin, segurança, health) | **PASSOU** (testes + prova viva) |
| pytest / cobertura 92% | **PASSOU** |
| ruff / mypy / bandit | **PASSOU** |
| Alembic upgrade em SQLite | **PASSOU** |
| Git local (branch `entrega/cardapio-3d`, commit local, sem push) | **PASSOU** |
| PostgreSQL real | **PENDENTE** — sem servidor PostgreSQL nesta VM; código usa SQLAlchemy portável e `DATABASE_URL` |
| Docker / docker-compose | **BLOQUEADO nesta VM** — Docker não roda aqui; arquivos escritos e revisados, não executados |
| Redis real | **PENDENTE** — fallback em memória testado pelos testes; Redis não estava disponível |
| Playwright E2E | **PENDENTE** — apenas `playwright.config.py`/requirements; browsers não baixados (fora do escopo pedido) |
| Renderização WebGL no navegador | **PENDENTE** — HTML/JS revisados e página servida (200); nenhum navegador executou o 3D nesta VM |
| Publicação no GitHub | **PENDENTE por regra (D4)** — aguarda aprovação do Marcelo |

## Como rodar

```bash
cd ~/workspace/github-projetos/cardapio-3d
source .venv/bin/activate
uvicorn app.main:app --port 8000     # http://127.0.0.1:8000/admin
```

## Próximos passos sugeridos (decisão do Marcelo)
1. Aprovar a publicação (fluxo D4) e criar o repositório.
2. Testar em máquina com Docker/PostgreSQL (PC dele) e validar o compose.
3. Evoluções v2: upload de modelos .glb, QR code gerado no painel, pedidos via WhatsApp.
