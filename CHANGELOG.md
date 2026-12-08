# Changelog

Todas as mudanças relevantes deste projeto são documentadas neste arquivo, agrupadas por fase do [roadmap](docs/01-discovery.md#13-cronograma-de-desenvolvimento-por-fases).

## [Fase 5] — Deploy

### Adicionado
- Scripts e configurações de deploy em VPS (`deploy/`): preparação do servidor, nginx, serviço systemd, PostgreSQL ajustado para pouca memória, backup diário do banco e deploy com releases versionadas e rollback.
- O backend se recusa a iniciar em produção sem uma `SECRET_KEY` forte.
- HTTPS com Let's Encrypt e cabeçalhos de segurança em todas as rotas (HSTS, `X-Frame-Options`, `X-Content-Type-Options`, `Referrer-Policy`).
- O deploy volta automaticamente para a release anterior se a API não responder ao `/health`.

### Corrigido
- No Windows, o Git Bash convertia `VITE_API_BASE_URL=/api/v1` em caminho local e o build apontava para uma URL inválida. A URL agora vem de `frontend/.env.production`, e o deploy recusa um build com URL errada.

## [Fase 4] — Fechamento do MVP

### Adicionado
- Configurações da empresa (`GET/PATCH /settings/company`): nome, moeda (BRL, USD, EUR) e mês de início do ano fiscal. Leitura para todos os papéis, edição só para admin. Os valores em todo o frontend passam a usar a moeda da empresa.
- Tela "Meu perfil": nome, e-mail, foto (URL) e troca de senha. Trocar senha ou e-mail exige a senha atual.
- Lançamentos recorrentes: ao criar um lançamento semanal ou mensal, informa-se o número de ocorrências (2 a 60) e as futuras são geradas como pendentes. Vencimentos no fim do mês são ajustados (31/01 → 28/02).
- Gráfico de receitas e despesas por categoria no dashboard (`GET /dashboard/by-category`).
- Botão "marcar como pago" direto na tabela de lançamentos.
- Menu de navegação para celular e ajustes de layout para telas pequenas.
- Logs de login (sucesso e falha), cadastro, criação/edição/exclusão de lançamentos, importação CSV e alteração de configurações, sem dados sensíveis (RNF09/RNF12).

### Corrigido
- Seletores exibiam o valor interno (ex.: `this-month` ou o UUID da conta) em vez do rótulo da opção.
- Dashboard e alertas não eram atualizados após criar, editar ou excluir um lançamento.
- Datas dos filtros de período eram calculadas em UTC e podiam cair no dia anterior em fusos a leste de UTC.
- Removido TODO esquecido em `category_service`: a inativação de categoria (RN05) é sempre permitida e os lançamentos vinculados mantêm a referência.
- Testes do frontend falhavam no Node 25+ por causa do `localStorage` experimental do Node.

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
