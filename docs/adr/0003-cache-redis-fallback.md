# ADR 0003 — Cache do cardápio público: Redis opcional, fallback em memória
Status: aceito (2026-12-16)
Decisão: o GET público por slug é cacheado. Se REDIS_URL estiver definido e o Redis
responder, usa Redis (TTL 60s); caso contrário, cache em memória com o mesmo TTL.
Toda escrita (categoria/item/perfil) invalida o cache do slug afetado.
Consequências: roda em qualquer lugar sem Redis; em produção com Redis, o cache é
compartilhado entre réplicas.
