# SPEC — Cardápio 3D

## Problema
Restaurantes pequenos vendem por cardápio em PDF/foto, sem apelo visual. Um cardápio
web com visualização 3D interativa de cada prato aumenta conversão e pode ser vendido
como SaaS (NEXUS/BYPASS) por assinatura.

## Usuários
- **Dono do restaurante (admin)**: cadastra perfil, categorias e itens; recebe link/QR público.
- **Cliente final (público, sem login)**: abre o link, navega por categorias, busca,
  gira/amplia o modelo 3D de cada prato e vê preço, descrição e ingredientes.

## Escopo (v1)
1. Auth: registro/login com senha Argon2, JWT HS256, RBAC (papel `admin` do restaurante).
2. CRUD protegido e isolado por dono: perfil do restaurante, categorias, itens
   (nome, descrição, preço, ingredientes, `tipo_3d`, ativo).
3. Cardápio público por `slug`: API JSON + página web com visualizador Three.js
   (modelos procedurais por `tipo_3d`: burger, pizza, executivo, sobremesa, bebida),
   rotação automática, orbit/zoom, busca e filtro por categoria.
4. Painel admin web (HTML servido pela API) com login e CRUD via fetch.
5. Segurança OWASP: headers, CORS por env, rate limit no login, validação Pydantic,
   segredos só por env, erros sem stack trace.
6. Operação: /health, /ready, logging estruturado, cache do cardápio público
   (Redis se houver, senão memória), Docker + CI.

## Fora de escopo (v1)
Pedidos/pagamento, upload de modelos .glb reais (modelos são procedurais), multi-idioma,
multi-restaurante por usuário.

## Critérios de aceite
- Suíte pytest verde cobrindo auth, CRUD, público e segurança + testes de propriedade.
- ruff/mypy/bandit limpos (achados justificados documentados).
- API sobe com SQLite local sem nenhuma variável obrigatória; com DATABASE_URL
  PostgreSQL em produção; docker-compose descreve api+postgres+redis.
