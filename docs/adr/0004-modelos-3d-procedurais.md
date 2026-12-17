# ADR 0004 — Modelos 3D procedurais (Three.js) em vez de arquivos .glb
Status: aceito (2026-12-16)
Decisão: cada item tem um `tipo_3d` (burger, pizza, executivo, sobremesa, bebida) e o
front monta o modelo com geometrias primitivas do Three.js (cilindros, esferas, caixas)
com materiais/cores por tipo. Sem upload de arquivos 3D na v1.
Consequências: zero custo de modelagem por prato, página leve, visual consistente;
evolução futura pode aceitar .glb por item sem mudar a API.
