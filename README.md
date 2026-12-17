# Cardápio 3D

Plataforma SaaS de **cardápio digital com visualização 3D interativa dos pratos**.
O restaurante cadastra categorias e itens em um painel web; o cliente final abre o
cardápio público por link/QR e **gira, amplia e explora cada prato em 3D** (Three.js,
modelos procedurais por tipo: burger, pizza, prato executivo, sobremesa e bebida),
com preço, descrição e ingredientes.

Produto da **NEXUS Digital Systems / BYPASS Info**, pensado para venda por assinatura
a restaurantes, lanchonetes e marmitas.

## Arquitetura

```mermaid
flowchart LR
    subgraph Cliente["Cliente final (sem login)"]
        PUB["Página pública<br/>Three.js 3D"]
    end
    subgraph Dono["Restaurante (admin)"]
        ADM["Painel admin web"]
    end
    API["FastAPI<br/>/api/* + páginas"]
    CACHE{"Cache<br/>Redis ou memória"}
    DB[("PostgreSQL (prod)<br/>SQLite (dev/teste)")]
    PUB -->|GET /api/publico/:slug| API
    ADM -->|JWT Bearer| API
    API --> CACHE
    API --> DB
```

```mermaid
sequenceDiagram
    participant C as Cliente
    participant A as API
    participant K as Cache
    participant B as Banco
    C->>A: GET /api/publico/{slug}
    A->>K: menu:{slug}
    alt cache hit
        K-->>A: JSON do cardápio
    else cache miss
        A->>B: restaurante + categorias + itens ativos
        B-->>A: dados
        A->>K: grava (TTL 60s)
    end
    A-->>C: cardápio + tipos 3D
```

Decisões registradas em [`docs/adr/`](docs/adr/) · Spec em [`docs/SPEC.md`](docs/SPEC.md).

## Instalação em 3 passos

```bash
python3 -m venv .venv && source .venv/bin/activate   # 1) ambiente
pip install -r requirements.txt                       # 2) dependências
cp .env.example .env                                  # 3) configuração
```

## Como rodar

**Local (SQLite, zero infraestrutura):**

```bash
uvicorn app.main:app --reload --port 8000
```

- Página inicial: http://127.0.0.1:8000/
- Painel do restaurante: http://127.0.0.1:8000/admin
- Cardápio público: http://127.0.0.1:8000/cardapio/{slug}
- Documentação interativa da API: http://127.0.0.1:8000/docs

**Com Docker (API + PostgreSQL + Redis):**

```bash
export SECRET_KEY=$(python3 -c "import secrets; print(secrets.token_urlsafe(48))")
docker compose up --build
```

**Migrações (produção):** `alembic upgrade head` (o modo dev/SQLite cria as tabelas
automaticamente na subida; produção deve usar Alembic).

## Variáveis de ambiente

| Variável | Padrão | Descrição |
|---|---|---|
| `DATABASE_URL` | `sqlite:///./cardapio.db` | SQLAlchemy; produção: `postgresql+psycopg://...` |
| `SECRET_KEY` | *(efêmera em dev)* | Assina os JWT. **Obrigatória e fixa em produção.** |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `1440` | Validade do token |
| `CORS_ORIGINS` | localhost | Origens permitidas, separadas por vírgula |
| `REDIS_URL` | *(vazio)* | Se definido, cache usa Redis; senão, memória |
| `CACHE_TTL_SECONDS` | `60` | TTL do cache do cardápio público |
| `ENVIRONMENT` | `dev` | `prod` liga o HSTS |

## Endpoints principais

| Método | Rota | Acesso | Descrição |
|---|---|---|---|
| GET | `/health`, `/ready` | público | Saúde / prontidão (banco) |
| POST | `/api/auth/register` | público | Cadastro do restaurante (201) |
| POST | `/api/auth/login` | público, rate limit | Retorna JWT |
| GET/PUT | `/api/restaurante/me` | dono | Perfil do restaurante |
| CRUD | `/api/categorias` | dono (admin) | Categorias do próprio cardápio |
| CRUD | `/api/itens` | dono (admin) | Itens (preço, ingredientes, `tipo_3d`, ativo) |
| GET | `/api/publico/{slug}` | público | Cardápio completo (cacheado, `?busca=`) |
| GET | `/cardapio/{slug}` | público | Página web com visualizador 3D |
| GET | `/admin` | público | Painel web (login via API) |

## Testes

```bash
pip install -r requirements-dev.txt
pytest --cov=app            # 29 testes: auth, CRUD, público, segurança, propriedades
ruff check .                # lint
mypy app                    # tipos
bandit -r app               # segurança estática
```

Suíte inclui 4 testes de propriedade com **Hypothesis** (slug sempre válido e
idempotente, roundtrip de JWT, roundtrip de preço válido, rejeição de preço ≤ 0).

## Segurança (OWASP)

- Senhas com **Argon2id** (pwdlib); JWT HS256 com expiração e assinatura verificada
  em tempo constante; segredos **somente** por ambiente (`.env.example` versionado,
  `.env` ignorado).
- Headers: CSP, `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`,
  `Referrer-Policy`, `Permissions-Policy` e HSTS em produção.
- Rate limiting no login (5 tentativas/min por IP → 429), validação de toda entrada
  com Pydantic, isolamento total entre donos (recursos alheios retornam 404),
  RBAC por papel, erros 500 sem stack trace, SQL sempre via ORM parametrizado.
- CI (GitHub Actions): ruff + mypy + bandit + pytest a cada push/PR.

## Matriz de qualidade (estado real em 2026-12-16)

| Item | Estado |
|---|---|
| pytest (29 testes) | **PASSOU** |
| Cobertura (app) | **PASSOU** — 92% |
| ruff / mypy / bandit | **PASSOU** — limpos |
| API ao vivo via curl (health, registro, login, CRUD, público) | **PASSOU** |
| Migração Alembic (`upgrade head` em SQLite) | **PASSOU** |
| PostgreSQL real | **PENDENTE** — não testado nesta VM (só SQLite) |
| Docker / docker-compose | **PENDENTE** — arquivos criados; Docker não roda nesta VM |
| Redis real | **PENDENTE** — fallback em memória testado; Redis não testado |
| Playwright E2E | **PENDENTE** — só config; browsers não baixados |
| Visual 3D no navegador | **PENDENTE** — página e código revisados; renderização WebGL não executada aqui |

Detalhes e saídas reais em [`RELATORIO-ENTREGA.md`](RELATORIO-ENTREGA.md).
