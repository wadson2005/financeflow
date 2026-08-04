# FinanceFlow — Decisões de Arquitetura (ADR resumido)

Este documento registra decisões técnicas de baixo nível que não estavam explícitas no documento de Discovery, mas que impactam toda a base de código. Cada decisão é tratada como definitiva até que uma necessidade concreta justifique revisitá-la.

## ADR-01 — SQLAlchemy síncrono (não assíncrono)

**Decisão:** usar SQLAlchemy 2.0 no modo síncrono (`Session`), não `AsyncSession`.

**Contexto:** RNF11 exige suportar 100 tenants ativos simultâneos; RNF02 exige p95 < 300ms em bases de até 50 mil lançamentos por tenant. Essa escala não justifica a complexidade operacional de I/O assíncrono.

**Consequências:** evita o driver `aiosqlite` (menos maduro com Alembic) e simplifica testes e depuração. Uma migração futura para async, se necessária, não deve exigir reescrever `services/` ou `repositories/`, pois a lógica de negócio está isolada da camada de I/O.

## ADR-02 — PyJWT em vez de python-jose

**Decisão:** usar `PyJWT` para geração/validação de tokens JWT.

**Contexto:** `python-jose` tem histórico de vulnerabilidades e manutenção mais lenta. `PyJWT` é mais enxuta e suficiente para HS256.

## ADR-03 — Tipo de chave primária portável (GUID)

**Decisão:** todas as chaves primárias usam UUID, implementado via um `TypeDecorator` customizado (`app/db/types.py::GUID`) que usa `postgresql.UUID` nativo no Postgres e `CHAR(36)` no SQLite.

**Contexto:** RNF07 exige migrar de SQLite (dev) para PostgreSQL (produção) sem alterar código de domínio. SQLite não tem tipo UUID nativo.

## ADR-04 — Alembic com `render_as_batch=True`

**Decisão:** `alembic/env.py` configura `render_as_batch=True` em ambos os modos (online/offline).

**Contexto:** SQLite não suporta a maioria das operações de `ALTER TABLE`. Sem batch mode, migrations que alterem colunas existentes (comuns a partir da Fase 2) quebrariam em ambiente de desenvolvimento.

## ADR-05 — Hash de senha com Passlib + bcrypt fixado

**Decisão:** `passlib[bcrypt]` para hashing de senha (RNF04), com a dependência `bcrypt` fixada em `4.0.1`.

**Contexto:** versões do Passlib atualmente em uso detectam a versão do backend `bcrypt` via um atributo (`__about__.__version__`) removido a partir do `bcrypt>=4.1`, causando warnings/erros de compatibilidade. Fixar a versão evita esse problema conhecido sem introduzir uma dependência alternativa.

## ADR-06 — Refresh token opaco com padrão seletor/validador

**Decisão:** o refresh token entregue ao cliente é uma string opaca `"{selector}.{secret}"` (não um JWT). Apenas `selector` (índice de busca) e `sha256(secret)` são persistidos no banco (`app/core/security.py`).

**Contexto:** JWTs não podem ser revogados individualmente antes de expirar. Um token opaco pesquisável por `selector` permite revogação imediata (logout) e rotação (refresh) sem manter uma blocklist crescente. Um vazamento do banco de dados não expõe tokens utilizáveis, pois apenas o hash do segredo é armazenado.

## ADR-07 — Isolamento multi-tenant na camada de repositório

**Decisão:** todo acesso a dados de entidades tenant-scoped passa obrigatoriamente por um `BaseTenantRepository` que exige `tenant_id` no construtor e aplica o filtro em um único método privado (`_scoped_query`). Nenhum service recebe uma `Session` do SQLAlchemy diretamente.

**Contexto:** RNF01/RNF06 exigem que o isolamento entre empresas (tenants) seja uma garantia estrutural, não uma disciplina lembrada em cada endpoint novo. Ver detalhes completos no plano de implementação da Fase 1.

## ADR-08 — Tema visual via `next-themes`

**Decisão:** o tema claro/escuro (RF19) usa a biblioteca `next-themes`, não uma implementação própria.

**Contexto:** o componente `Toaster` gerado pelo `shadcn/ui` já depende de `next-themes` para sincronizar o tema dos toasts. Manter uma segunda implementação de tema customizada geraria duas fontes de verdade incompatíveis; `next-themes` também resolve, de fábrica, detecção de preferência do sistema, persistência e prevenção de flash de tema incorreto no carregamento.
