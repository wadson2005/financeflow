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

## ADR-09 — Alertas gerados sob demanda, sem scheduler

**Decisão:** não há fila/cron no stack aprovado, então `GET /alerts` recomputa as condições (vencimento próximo/vencido, fluxo de caixa negativo, despesa incomum) a cada chamada, apagando e recriando as linhas da tabela `alerts` — preservando `is_read` via a chave `(type, reference_id)`.

**Contexto:** um scheduler (Celery, APScheduler) não estava no escopo aprovado. Gerar sob demanda mantém a lista sempre consistente com o estado atual dos lançamentos (uma condição resolvida — ex.: lançamento pago — some automaticamente) sem exigir infraestrutura adicional. `reference_id` é `String(64)`, não FK estrita, para acomodar tanto o id de uma transação quanto uma chave sintética (ex.: `projection:2026-08-04` para o alerta de fluxo de caixa negativo).

## ADR-10 — E-mail de alerta é best-effort, disparado inline

**Decisão:** `app/core/email.py::send_email` nunca lança exceção — loga e retorna `False` se o SMTP não estiver configurado ou falhar. O envio é acionado dentro do próprio fluxo de geração de alertas (`GET /alerts`), não por um job assíncrono.

**Contexto:** sem fila de background, o único gatilho disponível é a própria requisição que gera os alertas. Um timeout curto (5s) no SMTP evita que uma configuração quebrada trave a requisição. Só alertas "críticos" (vencido, fluxo de caixa negativo) novos disparam e-mail — vencimento próximo e despesa incomum são informativos.

## ADR-11 — Importação CSV: parsing no navegador, backend só recebe lote resolvido

**Decisão:** o CSV é lido e mapeado inteiramente no frontend (parser próprio em `lib/csv.ts`); o backend expõe apenas `POST /transactions/import`, que recebe uma lista de `TransactionCreate` já resolvidos (conta fixa para o lote, categoria casada por nome, tipo derivado da categoria) e cria o que for válido, reportando erros por índice.

**Contexto:** evita upload multipart e um round-trip extra de "preview" no servidor — o frontend já tem em cache as contas/categorias/centros de custo do tenant, então casar nomes e montar a pré-visualização localmente é mais simples e mais rápido. RN11 (nunca sobrescrever, duplicidade é responsabilidade do usuário) é satisfeita trivialmente já que o backend só faz `INSERT`.

## ADR-12 — Sanitização de texto para exportação em PDF

**Decisão:** todo texto renderizado no PDF (`export_service._pdf_safe`) passa por `encode("latin-1", errors="replace").decode("latin-1")` antes de `pdf.cell(...)`.

**Contexto:** a fonte core do fpdf2 (`Helvetica`) só suporta Latin-1. Texto digitado por usuários (descrição de lançamento, nome de categoria/empresa) pode conter qualquer caractere — um traço em risca, aspas curvas, emoji — e sem essa sanitização a exportação quebra com uma exceção não tratada em vez de gerar o PDF com um caractere substituído. Não foi embutida uma fonte Unicode (TTF) para manter a dependência simples; se o produto precisar de suporte total a Unicode no PDF no futuro, essa é a extensão natural.
