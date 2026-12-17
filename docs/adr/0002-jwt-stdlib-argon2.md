# ADR 0002 — JWT HS256 com stdlib + senha Argon2
Status: aceito (2026-12-16)
Decisão: tokens JWT HS256 implementados com hmac/hashlib/base64 da stdlib
(assinatura verificada com compare_digest, expiração obrigatória) para não somar
dependências; senhas com pwdlib[argon2] (padrão atual recomendado pela OWASP).
SECRET_KEY vem só do ambiente; sem ela, uma chave efêmera é gerada e logada como
aviso (modo dev) — produção DEVE definir SECRET_KEY fixa.
Consequências: menos superfície de dependências; rotação de chave invalida tokens.
