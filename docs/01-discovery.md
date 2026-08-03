# FinanceFlow — Documento de Discovery

**Versão:** 1.0
**Status:** Aguardando aprovação para iniciar implementação
**Data:** 2026-08-03

---

## 0. Contexto e decisões de escopo confirmadas

Antes de detalhar os 13 itens, seguem as decisões que fecham o escopo e orientam toda a arquitetura abaixo:

| Decisão | Definição |
|---|---|
| Modelo de produto | **SaaS multi-tenant real** — uma única instância da aplicação atende múltiplas empresas cadastradas, com isolamento lógico de dados por tenant |
| Hospedagem | **Cloud gerenciada** — frontend em Vercel, backend em Railway/Render/Fly.io, banco Postgres gerenciado em produção; SQLite apenas para desenvolvimento local |
| Prazo | Sem data-alvo rígida — cronograma dividido em fases, priorizando qualidade |
| Integrações externas no MVP | **Nenhuma integração de terceiros** (sem Open Finance, sem gateway de pagamento para cobrança de assinantes). **Notificações por e-mail** (transacional, ex: SMTP/Resend) fazem parte do MVP para alertas |
| Cobrança dos assinantes do SaaS | Fora do MVP — arquitetura deve deixar espaço para planos/billing futuro, mas não será implementado agora |

---

## 1. Levantamento de requisitos

### Problema

Pequenas empresas, prestadores de serviço e autônomos no Brasil geralmente controlam suas finanças em planilhas soltas, cadernos ou sistemas genéricos complexos demais para sua realidade. Isso resulta em:

- Falta de visão clara de saldo, fluxo de caixa e lucratividade real;
- Decisões financeiras tomadas "no feeling", sem indicadores;
- Retrabalho manual para gerar relatórios simples (Excel, PDF);
- Ferramentas robustas demais (ERPs) ou simples demais (planilhas) — sem meio-termo elegante.

### Objetivo do produto

Oferecer um sistema de gestão financeira **simples, rápido e visualmente elegante**, que dê ao pequeno empresário controle total da movimentação financeira e insights acionáveis, sem a complexidade de um ERP tradicional.

### Público-alvo

- Pequenas empresas (varejo, serviços);
- Prestadores de serviço (consultores, agências, profissionais liberais);
- Comércio de pequeno porte;
- Profissionais autônomos (MEI).

### Critérios de sucesso do MVP

- Um usuário consegue, sem treinamento, cadastrar uma conta bancária, lançar receitas/despesas e entender seu saldo e fluxo de caixa em menos de 5 minutos de uso;
- O dashboard responde com indicadores corretos (saldo, receitas, despesas, lucro) para qualquer período filtrado;
- Isolamento de dados entre tenants é 100% garantido (nenhum vazamento de dados entre empresas);
- Interface percebida como "produto comercial", não como CRUD genérico — validado por comparação direta com as referências visuais (Stripe, Linear, Notion, Vercel, Supabase, Clerk).

---

## 2. Requisitos funcionais

| ID | Requisito |
|---|---|
| RF01 | O sistema deve permitir cadastro de uma nova empresa (tenant) com um usuário administrador inicial |
| RF02 | O sistema deve permitir login/logout via e-mail e senha, com autenticação JWT (access + refresh token) |
| RF03 | O sistema deve permitir convidar/gerenciar usuários adicionais dentro do mesmo tenant, com papéis (admin, financeiro, visualizador) |
| RF04 | O sistema deve permitir CRUD de contas bancárias (nome, banco, tipo, saldo inicial) |
| RF05 | O sistema deve permitir CRUD de categorias de receita e despesa, organizadas em hierarquia simples (categoria e subcategoria opcional) |
| RF06 | O sistema deve permitir CRUD de centros de custo |
| RF07 | O sistema deve permitir CRUD de lançamentos financeiros (receita ou despesa), vinculados a conta bancária, categoria, centro de custo (opcional), cliente/fornecedor (texto livre ou cadastro simples), data, valor, status (pago/pendente), recorrência opcional |
| RF08 | O sistema deve permitir filtrar lançamentos por período, conta, categoria, centro de custo, status e texto livre (pesquisa) |
| RF09 | O sistema deve paginar listagens de lançamentos |
| RF10 | O sistema deve exibir um dashboard com: saldo atual consolidado, receitas do mês, despesas do mês, lucro do mês, gráfico de fluxo de caixa (série temporal), gráfico de receitas x despesas por categoria |
| RF11 | O sistema deve calcular e exibir indicadores inteligentes: variação percentual de receitas e despesas vs. período anterior, maior categoria de gasto, maior cliente, maior fornecedor |
| RF12 | O sistema deve gerar alertas automáticos: contas/lançamentos pendentes próximos do vencimento, fluxo de caixa projetado negativo, despesas fora do padrão histórico da categoria |
| RF13 | O sistema deve enviar e-mail para alertas críticos configuráveis pelo usuário (ex: vencimento em X dias, saldo projetado negativo) |
| RF14 | O sistema deve permitir importação de lançamentos via CSV, com mapeamento de colunas e pré-visualização antes de confirmar |
| RF15 | O sistema deve permitir exportação de lançamentos filtrados em Excel (.xlsx) |
| RF16 | O sistema deve permitir exportação de relatórios em PDF (resumo financeiro do período) |
| RF17 | O sistema deve permitir edição de perfil do usuário (nome, e-mail, senha, avatar) |
| RF18 | O sistema deve permitir configurações da empresa (nome, moeda, ano fiscal, preferências de alerta) |
| RF19 | O sistema deve suportar tema claro e escuro, com persistência da preferência do usuário |
| RF20 | O sistema deve ser responsivo (desktop, tablet, mobile) |

---

## 3. Requisitos não funcionais

| ID | Requisito |
|---|---|
| RNF01 | **Isolamento multi-tenant**: nenhuma query de aplicação pode retornar dados de outro tenant; isolamento reforçado em nível de serviço/repositório, não apenas confiado ao filtro do endpoint |
| RNF02 | Tempo de resposta da API p95 < 300ms para operações de leitura em bases de até 50 mil lançamentos por tenant |
| RNF03 | Dashboard deve carregar em até 2 segundos em conexão 4G típica |
| RNF04 | Senhas armazenadas com hash via Passlib (bcrypt/argon2), nunca em texto plano |
| RNF05 | Tokens JWT com expiração curta (access token) e renovação via refresh token com rotação |
| RNF06 | Todas as rotas autenticadas devem validar tenant_id do token contra o recurso solicitado |
| RNF07 | Sistema deve ter estrutura pronta para migrar de SQLite (dev) para PostgreSQL (produção) sem alteração de código de domínio (uso de SQLAlchemy + Alembic) |
| RNF08 | Interface deve atender critérios básicos de acessibilidade (contraste AA, navegação por teclado, labels em formulários) |
| RNF09 | Logs estruturados de erros e eventos relevantes (login, criação/edição de lançamentos, falhas de importação) |
| RNF10 | Código organizado em camadas testáveis (routers/services/repositories no backend; componentes/hooks/services no frontend), com cobertura de testes nos fluxos críticos (auth, cálculo de indicadores, isolamento de tenant) |
| RNF11 | Sistema deve suportar ao menos 100 tenants ativos simultâneos na infraestrutura inicial sem degradação perceptível |
| RNF12 | Dados sensíveis (senhas, tokens) nunca devem aparecer em logs |

---

## 4. Personas

### Persona 1 — Marina, prestadora de serviço autônoma

- 34 anos, designer freelancer, atende 8-10 clientes recorrentes;
- Hoje controla tudo em planilha do Google, perde tempo consolidando no fim do mês;
- Quer saber rapidamente "quanto sobrou" e "quem me deve";
- Usa majoritariamente celular e notebook; baixa tolerância a sistemas complexos.

### Persona 2 — Carlos, dono de pequeno comércio

- 45 anos, loja de materiais de construção, 3 funcionários;
- Já usa um sistema de vendas/PDV separado, mas nada de gestão financeira integrada;
- Precisa entender fluxo de caixa para negociar prazos com fornecedores;
- Delega parte do controle financeiro para uma funcionária de confiança (persona secundária: usuário "financeiro").

### Persona 3 — Beatriz, gestora financeira de uma pequena empresa de serviços

- 29 anos, cuida das finanças de uma empresa com 12 funcionários;
- Precisa de centro de custo por departamento e relatórios para a diretoria;
- É a persona mais próxima de "power user" — usa filtros avançados, exporta relatórios com frequência.

---

## 5. Casos de uso

| ID | Caso de uso | Ator principal |
|---|---|---|
| UC01 | Cadastrar nova empresa e criar conta de administrador | Novo cliente |
| UC02 | Autenticar-se no sistema | Todos os usuários |
| UC03 | Cadastrar conta bancária | Admin / Financeiro |
| UC04 | Cadastrar categoria de receita/despesa | Admin / Financeiro |
| UC05 | Cadastrar centro de custo | Admin / Financeiro |
| UC06 | Lançar receita ou despesa manualmente | Admin / Financeiro |
| UC07 | Importar lançamentos via CSV | Admin / Financeiro |
| UC08 | Consultar dashboard com indicadores do período | Todos os usuários |
| UC09 | Filtrar e pesquisar lançamentos | Todos os usuários |
| UC10 | Exportar lançamentos filtrados em Excel | Admin / Financeiro |
| UC11 | Exportar resumo financeiro em PDF | Admin / Financeiro |
| UC12 | Visualizar e responder a alertas (vencimento, caixa negativo, despesa incomum) | Admin / Financeiro |
| UC13 | Configurar preferências de alerta e receber e-mail | Admin |
| UC14 | Convidar novo usuário para o tenant e definir papel | Admin |
| UC15 | Alternar entre tema claro e escuro | Todos os usuários |
| UC16 | Editar perfil (dados pessoais, senha, avatar) | Todos os usuários |

**Fluxo detalhado — UC06 (Lançar receita ou despesa):**
1. Usuário acessa "Novo lançamento";
2. Seleciona tipo (receita/despesa), conta bancária, categoria, centro de custo (opcional);
3. Informa valor, data, descrição, cliente/fornecedor, status (pago/pendente);
4. Opcionalmente marca como recorrente (mensal, semanal);
5. Sistema valida (valor > 0, data válida, categoria pertence ao tenant);
6. Sistema salva e atualiza indicadores do dashboard em tempo real (invalidação de cache do TanStack Query).

---

## 6. Regras de negócio

| ID | Regra |
|---|---|
| RN01 | Todo registro (conta, categoria, centro de custo, lançamento, usuário) pertence a exatamente um tenant e nunca pode ser acessado por outro tenant |
| RN02 | Um lançamento deve ter valor estritamente positivo; o sinal (receita/despesa) é definido pelo campo `tipo`, não pelo valor |
| RN03 | Saldo de uma conta bancária = saldo inicial + soma de receitas pagas − soma de despesas pagas vinculadas àquela conta |
| RN04 | Lançamentos com status "pendente" não entram no saldo atual, mas entram na projeção de fluxo de caixa futuro |
| RN05 | Uma categoria não pode ser excluída se possuir lançamentos vinculados; deve ser inativada (soft delete) |
| RN06 | O primeiro usuário criado ao registrar uma empresa recebe automaticamente o papel "admin" |
| RN07 | Apenas usuários com papel "admin" podem convidar/remover usuários e alterar configurações da empresa |
| RN08 | Usuários com papel "visualizador" têm acesso somente leitura a todos os módulos |
| RN09 | Um alerta de "vencimento próximo" é dividido em: pendente com vencimento em ≤ 7 dias e pendente vencido (não pago após a data) |
| RN10 | Uma despesa é considerada "incomum" quando seu valor excede em mais de 50% a média das últimas 6 ocorrências da mesma categoria (regra inicial, ajustável) |
| RN11 | Importação CSV nunca sobrescreve lançamentos existentes — cria novos registros; duplicidade é responsabilidade do usuário revisar na pré-visualização |
| RN12 | Exclusão de lançamento é soft delete (auditável), não remoção física do banco |

---

## 7. Riscos

| Risco | Impacto | Probabilidade | Mitigação |
|---|---|---|---|
| Vazamento de dados entre tenants (bug de isolamento) | Crítico — quebra confiança do produto | Média | Isolamento reforçado na camada de repositório/serviço (não só no filtro do endpoint) + testes automatizados dedicados de isolamento |
| Escopo inflar ("scope creep") por ser projeto próprio sem cliente externo pressionando prazo | Alto — risco de nunca "terminar" o MVP | Alta | Backlog priorizado fechado por fase (seção 8); novas ideias vão para roadmap, não para o MVP em andamento |
| Complexidade da importação CSV (formatos variados de banco/planilha) | Médio | Alta | MVP cobre um formato de template próprio + mapeamento manual de colunas; parsers específicos por banco ficam fora do MVP |
| Geração de PDF/Excel com boa qualidade visual consome tempo desproporcional | Médio | Média | Definir biblioteca e template no início da Fase 3, sem tentar pixel-perfect na v1 |
| Cálculo de indicadores "inteligentes" (incomum, variação %) gerar falsos positivos e reduzir confiança nos alertas | Médio | Média | Regras simples e explicáveis na v1 (RN10), com ajuste fino após uso real |
| Migração SQLite → PostgreSQL revelar incompatibilidades tardiamente | Médio | Baixa | Usar tipos e features compatíveis desde o início (evitar recursos exclusivos do SQLite), rodar Postgres localmente via Docker antes do primeiro deploy |
| Segurança do multi-tenant JWT (token vazado usado para acessar outro tenant) | Alto | Baixa | Validar tenant_id do token contra cada recurso no backend, nunca confiar apenas no payload sem checar vínculo no banco |

---

## 8. Backlog priorizado

Organizado por fase (ver cronograma, seção 13). Prioridade MoSCoW dentro do MVP.

### Fase 1 — Fundação (Must have)
- Setup do projeto (frontend + backend + CI básico)
- Modelo multi-tenant + autenticação JWT (signup empresa, login, refresh token)
- Gestão de usuários e papéis (admin/financeiro/visualizador)
- CRUD de contas bancárias
- CRUD de categorias e centros de custo

### Fase 2 — Núcleo financeiro (Must have)
- CRUD de lançamentos (receita/despesa)
- Filtros, pesquisa e paginação
- Dashboard com indicadores básicos (saldo, receitas, despesas, lucro, fluxo de caixa)

### Fase 3 — Diferenciais (Should have)
- Indicadores inteligentes (variação %, maior categoria/cliente/fornecedor)
- Alertas (vencimento, caixa negativo, despesa incomum) + notificação por e-mail
- Importação CSV
- Exportação Excel e PDF

### Fase 4 — Experiência e polimento (Should have)
- Tema claro/escuro
- Responsividade completa
- Perfil de usuário e configurações da empresa
- Refinamento visual e animações discretas

### Fora do MVP (Could have / roadmap futuro)
- Integração Open Finance / conexão bancária automática
- Billing/assinatura para cobrar os tenants (Stripe)
- App mobile nativo
- Cadastro completo de clientes/fornecedores (CRM leve)
- Orçamento planejado vs. realizado
- Múltiplas moedas

---

## 9. Arquitetura proposta

### Modelo multi-tenant

Estratégia recomendada: **shared database, shared schema com `tenant_id`** em todas as tabelas de domínio (em vez de schema-por-tenant ou banco-por-tenant).

**Por quê:** com Alembic + SQLAlchemy, schema-por-tenant multiplica a complexidade de migrations (uma migration por tenant) e não compensa no estágio atual (dezenas/centenas de tenants, não milhares com requisitos regulatórios de isolamento físico). `tenant_id` com índice composto e um `TenantScopedRepository` que injeta o filtro automaticamente entrega isolamento seguro com muito menos complexidade operacional. Se no futuro houver exigência de isolamento físico (ex: cliente enterprise exigindo banco dedicado), a estrutura em camadas permite migrar tenants específicos sem reescrever o domínio.

### Visão geral

```mermaid
flowchart LR
    subgraph Client
        A[React SPA - Vite]
    end
    subgraph Backend[FastAPI Backend]
        B[Routers / Controllers]
        C[Services - regras de negócio]
        D[Repositories - acesso a dados com tenant scoping]
    end
    E[(PostgreSQL / SQLite)]
    F[SMTP / Email Provider]

    A -- REST + JWT --> B
    B --> C
    C --> D
    D --> E
    C -- alertas --> F
```

### Backend — camadas

- **Routers**: validam entrada (Pydantic), extraem `tenant_id`/`user` do JWT, delegam para services;
- **Services**: regras de negócio (cálculo de saldo, indicadores, validações de RN);
- **Repositories**: única camada que toca SQLAlchemy; todo repositório de entidade tenant-scoped herda um `BaseTenantRepository` que exige `tenant_id` em toda query;
- **Core**: configuração, segurança (JWT, hashing), logging.

### Frontend — camadas

- **Pages** (rotas via React Router) → **Features** (módulos: dashboard, lançamentos, contas, categorias, etc.) → **Components** (shadcn/ui + componentes próprios) → **Hooks/Services** (TanStack Query para cache/estado de servidor, React Hook Form + Zod para formulários).

### Autenticação e multi-tenancy no token

JWT contém `sub` (user_id), `tenant_id`, `role`. Todo endpoint autenticado usa uma dependency do FastAPI que decodifica o token e injeta um `TenantContext` obrigatório em todas as chamadas de repositório — impossível montar uma query sem tenant_id explícito.

### Deploy

- Frontend: Vercel (build estático Vite);
- Backend: Railway/Render/Fly.io (container Python);
- Banco: Postgres gerenciado (Railway/Neon/Supabase DB) em produção; SQLite local para desenvolvimento;
- E-mail: provedor transacional (ex: Resend/SendGrid) via SMTP ou API.

---

## 10. Wireframes descritos em texto

### Login / Signup
- Tela dividida: lado esquerdo com formulário (e-mail/senha ou "criar empresa"), lado direito com ilustração/branding e frase de valor. Toggle de tema claro/escuro no canto superior.

### Dashboard
- Header com seletor de período (este mês, mês passado, trimestre, personalizado) e busca global;
- Linha de 4 cards de indicadores: Saldo atual, Receitas do mês, Despesas do mês, Lucro;
- Gráfico principal de fluxo de caixa (linha/área, série temporal) ocupando 2/3 da largura;
- Painel lateral (1/3) com indicadores inteligentes (variação %, maior categoria, maior cliente/fornecedor) e lista de alertas ativos;
- Gráfico secundário de despesas por categoria (donut ou barras horizontais) abaixo.

### Lançamentos (Receitas/Despesas)
- Barra superior: filtros (período, conta, categoria, centro de custo, status), campo de busca, botão "Novo lançamento", botões de importar/exportar;
- Tabela paginada com colunas: data, descrição, categoria, conta, centro de custo, valor, status;
- Linha com ações rápidas (editar, marcar como pago, excluir);
- Painel/modal lateral para criar/editar lançamento (formulário React Hook Form + Zod).

### Categorias / Contas bancárias / Centro de custo
- Padrão de lista simples com CRUD inline (modal), sem página dedicada de detalhe — mantendo a filosofia de simplicidade.

### Importação CSV
- Wizard de 3 passos: (1) upload do arquivo, (2) mapeamento de colunas para os campos do sistema, (3) pré-visualização com validações e confirmação.

### Perfil / Configurações
- Abas: "Meu perfil" (dados pessoais, senha, avatar), "Empresa" (nome, moeda, ano fiscal), "Usuários" (lista + convite, somente admin), "Preferências de alerta", "Aparência" (tema).

---

## 11. Modelo do banco de dados

### Entidades principais

```mermaid
erDiagram
    TENANT ||--o{ USER : possui
    TENANT ||--o{ BANK_ACCOUNT : possui
    TENANT ||--o{ CATEGORY : possui
    TENANT ||--o{ COST_CENTER : possui
    TENANT ||--o{ TRANSACTION : possui
    TENANT ||--o{ ALERT : possui
    BANK_ACCOUNT ||--o{ TRANSACTION : recebe
    CATEGORY ||--o{ TRANSACTION : classifica
    COST_CENTER ||--o{ TRANSACTION : aloca
    USER ||--o{ TRANSACTION : cria

    TENANT {
        uuid id PK
        string name
        string currency
        datetime created_at
    }
    USER {
        uuid id PK
        uuid tenant_id FK
        string name
        string email
        string password_hash
        string role
        string avatar_url
        boolean is_active
        datetime created_at
    }
    BANK_ACCOUNT {
        uuid id PK
        uuid tenant_id FK
        string name
        string bank_name
        string type
        decimal initial_balance
        boolean is_active
    }
    CATEGORY {
        uuid id PK
        uuid tenant_id FK
        uuid parent_id FK
        string name
        string type
        boolean is_active
    }
    COST_CENTER {
        uuid id PK
        uuid tenant_id FK
        string name
        boolean is_active
    }
    TRANSACTION {
        uuid id PK
        uuid tenant_id FK
        uuid bank_account_id FK
        uuid category_id FK
        uuid cost_center_id FK
        uuid created_by FK
        string type
        decimal amount
        string description
        string counterparty
        date due_date
        date paid_date
        string status
        string recurrence
        boolean deleted
        datetime created_at
    }
    ALERT {
        uuid id PK
        uuid tenant_id FK
        string type
        string reference_id
        string message
        boolean is_read
        datetime created_at
    }
```

### Notas de modelagem

- Todas as tabelas de domínio possuem `tenant_id` indexado (índice composto com os campos mais filtrados, ex: `(tenant_id, due_date)` em `transaction`);
- `Category.parent_id` permite hierarquia de categoria/subcategoria com um único nível recomendado no MVP;
- `Transaction.deleted` implementa soft delete (RN12); queries padrão sempre filtram `deleted = false`;
- `RefreshToken` (tabela auxiliar, não representada acima) armazena tokens de renovação com rotação e revogação;
- Estrutura usa UUID como chave primária para evitar enumeração de IDs entre tenants.

---

## 12. Endpoints da API

Prefixo base: `/api/v1`. Todas as rotas (exceto auth) exigem JWT válido; `tenant_id` é sempre extraído do token, nunca aceito via parâmetro do cliente.

### Auth & Tenant
- `POST /auth/signup` — cria tenant + usuário admin
- `POST /auth/login` — retorna access + refresh token
- `POST /auth/refresh` — renova access token
- `POST /auth/logout` — revoga refresh token

### Usuários
- `GET /users` — lista usuários do tenant
- `POST /users/invite` — convida novo usuário (admin)
- `PATCH /users/{id}` — atualiza papel/status (admin)
- `GET /users/me` / `PATCH /users/me` — perfil do usuário autenticado

### Contas bancárias
- `GET /accounts` · `POST /accounts` · `GET /accounts/{id}` · `PATCH /accounts/{id}` · `DELETE /accounts/{id}`

### Categorias
- `GET /categories` · `POST /categories` · `PATCH /categories/{id}` · `DELETE /categories/{id}` (soft delete se houver vínculo)

### Centros de custo
- `GET /cost-centers` · `POST /cost-centers` · `PATCH /cost-centers/{id}` · `DELETE /cost-centers/{id}`

### Lançamentos
- `GET /transactions` — filtros via query params (período, conta, categoria, centro de custo, status, busca, paginação)
- `POST /transactions` · `GET /transactions/{id}` · `PATCH /transactions/{id}` · `DELETE /transactions/{id}` (soft delete)
- `POST /transactions/import` — importação CSV (upload + mapeamento)
- `GET /transactions/export/excel` · `GET /transactions/export/pdf`

### Dashboard & Indicadores
- `GET /dashboard/summary` — saldo, receitas, despesas, lucro do período
- `GET /dashboard/cash-flow` — série temporal de fluxo de caixa
- `GET /dashboard/insights` — indicadores inteligentes (variação %, maior categoria/cliente/fornecedor)

### Alertas
- `GET /alerts` · `PATCH /alerts/{id}/read`

### Configurações
- `GET /settings/company` · `PATCH /settings/company`
- `GET /settings/alerts` · `PATCH /settings/alerts`

---

## 13. Cronograma de desenvolvimento por fases

| Fase | Escopo | Entregável verificável |
|---|---|---|
| **Fase 0 — Setup** | Estrutura de repositório, backend FastAPI + SQLAlchemy + Alembic, frontend Vite + React + Tailwind + shadcn/ui, CI básico (lint + testes) | Projeto roda localmente (`make dev` ou equivalente), pipeline verde |
| **Fase 1 — Fundação multi-tenant** | Modelo de tenant, auth JWT (signup/login/refresh), gestão de usuários/papéis, CRUD contas/categorias/centros de custo | Um usuário consegue criar empresa, logar e cadastrar cadastros básicos; testes de isolamento de tenant passando |
| **Fase 2 — Núcleo financeiro** | CRUD de lançamentos, filtros/busca/paginação, dashboard com indicadores básicos e gráfico de fluxo de caixa | Dashboard reflete corretamente lançamentos cadastrados para qualquer período |
| **Fase 3 — Diferenciais** | Indicadores inteligentes, alertas + e-mail, importação CSV, exportação Excel/PDF | Alertas gerados corretamente a partir de dados de teste; importação e exportação validadas ponta a ponta |
| **Fase 4 — Experiência e polimento** | Tema claro/escuro, responsividade, perfil/configurações, revisão visual geral | Interface validada em desktop/tablet/mobile; comparação qualitativa com referências visuais |
| **Fase 5 — Deploy e documentação** | Deploy em ambiente cloud, README, documentação de arquitetura, variáveis de ambiente, changelog, licença | Ambiente de produção acessível publicamente; documentação completa |
| **Fase 6 — Portfólio** | Case study, descrição GitHub/LinkedIn, roteiro de vídeo demonstrativo | Material pronto para divulgação (skill `portfolio-case-study`) |

Sem data-alvo fixa; cada fase só avança após a anterior estar testada e revisada — evita o risco de "scope creep" identificado na seção 7.

---

## Próximo passo

Este documento cobre os 13 itens solicitados. **Aguardando sua aprovação** (ou ajustes) antes de iniciar a implementação da Fase 0.
