# Changelog

Todas as mudanças relevantes deste projeto são documentadas neste arquivo, agrupadas por fase do [roadmap](docs/01-discovery.md#13-cronograma-de-desenvolvimento-por-fases).

## [Fase 3] — Diferenciais

### Adicionado
- Indicadores inteligentes (`GET /dashboard/insights`): variação percentual de receitas/despesas vs. período anterior, maior categoria de gasto, maior cliente, maior fornecedor.
- Alertas gerados sob demanda (vencimento próximo/vencido, fluxo de caixa projetado negativo, despesa incomum) com notificação por e-mail best-effort para alertas críticos.
- Configurações de alerta por e-mail (`/settings/alerts`, admin-only).
- Importação de lançamentos em lote via CSV, com wizard de mapeamento de colunas e pré-visualização no frontend.
- Exportação de lançamentos em Excel (.xlsx) e de resumo financeiro em PDF.

### Corrigido
- Exportação em PDF quebrava com qualquer caractere fora do Latin-1 (emoji, aspas curvas, travessão) em descrições de lançamento — texto agora é sanitizado antes de renderizar.

## [Fase 2] — Núcleo financeiro

### Adicionado
- CRUD de lançamentos financeiros (receita/despesa) com filtros por período, conta, categoria, centro de custo, status e busca textual, com paginação.
- Dashboard com saldo consolidado, receitas/despesas/lucro do período e gráfico de fluxo de caixa.

### Corrigido
- Migration reutilizando um enum do PostgreSQL já criado por uma migration anterior falhava com "type already exists" ao reaplicar — corrigido com `create_type=False`.
- Comparação de datas timezone-aware/naive quebrava entre SQLite e PostgreSQL — corrigido com um tipo de coluna customizado que normaliza para UTC em ambos os dialetos.

## [Fase 0 + 1] — Setup e fundação multi-tenant

### Adicionado
- Estrutura de projeto (backend FastAPI + SQLAlchemy + Alembic via `uv`; frontend React + Vite + Tailwind + shadcn/ui via `pnpm`), Docker Compose para PostgreSQL local e CI (GitHub Actions).
- Multi-tenancy real com isolamento estrutural na camada de repositório (`BaseTenantRepository`), autenticação JWT com refresh token rotativo, RBAC (admin/financeiro/visualizador).
- CRUD de contas bancárias, categorias (com hierarquia) e centros de custo.
- Frontend: autenticação, rotas protegidas, shell da aplicação, tema claro/escuro, telas de CRUD para as entidades acima.

---

Convenção de versionamento: este projeto ainda não publicou uma versão `1.0.0` — o desenvolvimento é rastreado por fase do roadmap, não por número semântico, até a primeira release estável (Fase 5).
