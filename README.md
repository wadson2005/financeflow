# FinanceFlow

Sistema de gestão financeira para pequenas empresas, prestadores de serviço e autônomos. SaaS multi-tenant, focado em simplicidade, rapidez e boa experiência de uso.

> Documentação completa do produto (requisitos, personas, regras de negócio, arquitetura, modelo de dados, API e roadmap) em [`docs/01-discovery.md`](docs/01-discovery.md). Decisões técnicas complementares em [`docs/03-architecture-decisions.md`](docs/03-architecture-decisions.md).

## Stack

**Backend:** Python, FastAPI, SQLAlchemy 2.0, Alembic, SQLite (dev) / PostgreSQL (produção), JWT (PyJWT), Passlib, gerenciado com [uv](https://docs.astral.sh/uv/).

**Frontend:** React, TypeScript, Vite, Tailwind CSS v4, shadcn/ui, React Router, TanStack Query, React Hook Form, Zod, Recharts, gerenciado com [pnpm](https://pnpm.io/).

## Estrutura do repositório

```
FinanceFlow/
├── backend/    # API FastAPI (ver backend/app)
├── frontend/   # SPA React (ver frontend/src)
├── docs/       # Discovery, decisões de arquitetura, variáveis de ambiente
└── docker-compose.yml   # Postgres local (paridade com produção)
```

## Pré-requisitos

- Python 3.12+ e [uv](https://docs.astral.sh/uv/getting-started/installation/)
- Node.js 22+ e [pnpm](https://pnpm.io/installation)
- Docker (opcional — apenas para rodar Postgres localmente)

## Como rodar

### Backend

```bash
cd backend
cp .env.example .env
uv sync
uv run alembic upgrade head
uv run uvicorn app.main:app --reload
```

API disponível em `http://localhost:8000` (docs interativas em `/docs`, health check em `/health`).

Por padrão o backend usa **SQLite** (`DATABASE_URL` em `.env`), sem nenhuma dependência externa. Para rodar com **Postgres** (paridade com produção):

```bash
docker compose up -d postgres
# editar backend/.env: descomentar a linha DATABASE_URL do Postgres
cd backend
uv run alembic upgrade head
uv run uvicorn app.main:app --reload
```

Veja todas as variáveis de ambiente em [`docs/02-environment.md`](docs/02-environment.md).

### Frontend

```bash
cd frontend
cp .env.example .env
pnpm install
pnpm dev
```

Aplicação disponível em `http://localhost:5173`.

## Testes e qualidade

```bash
# Backend
cd backend
uv run ruff check .          # lint
uv run ruff format --check . # formatação
uv run pytest --cov=app      # testes + cobertura

# Frontend
cd frontend
pnpm lint         # oxlint
pnpm type-check   # tsc --noEmit
pnpm test         # vitest
pnpm build        # build de produção
```

O pipeline de CI (`.github/workflows/ci.yml`) roda todos os passos acima a cada push/PR, incluindo a validação de migrations do Alembic contra PostgreSQL (além de SQLite), para pegar cedo qualquer incompatibilidade entre os dois bancos.

## Arquitetura (resumo)

SaaS multi-tenant real: uma única instância atende múltiplas empresas, com isolamento de dados garantido estruturalmente na camada de repositório (`app/repositories/base.py::BaseTenantRepository`), não apenas por convenção nos endpoints. Detalhes completos em [`docs/01-discovery.md`](docs/01-discovery.md#9-arquitetura-proposta).

- **Backend em camadas:** Routers → Services (regras de negócio) → Repositories (único ponto de acesso ao banco, sempre tenant-scoped).
- **Frontend em camadas:** Pages → Features (módulo por domínio) → Components (shadcn/ui + próprios) → Hooks/Services (TanStack Query, React Hook Form + Zod).

## Roadmap

O cronograma completo por fases está em [`docs/01-discovery.md`](docs/01-discovery.md#13-cronograma-de-desenvolvimento-por-fases) e o histórico de mudanças em [`CHANGELOG.md`](CHANGELOG.md).

**Estado atual: Fases 0 a 3 concluídas** (setup, fundação multi-tenant, núcleo financeiro, e diferenciais — indicadores inteligentes, alertas com e-mail, importação CSV e exportação Excel/PDF). O desenvolvimento foi pausado neste ponto — Fases 4 a 6 (polimento visual, deploy e material de portfólio) permanecem como roadmap futuro, não implementadas.

## Sobre o desenvolvimento deste projeto

Este projeto foi desenvolvido com apoio de ferramentas de IA (Claude) como assistente de codificação. A IA foi usada para acelerar a escrita de código e sugerir implementações; cada sugestão foi pesquisada e validada por mim antes de ser aceita, da mesma forma como eu usaria documentação oficial ou Stack Overflow — como parte do processo de aprendizado, não como substituto do entendimento técnico. Entendo a arquitetura, as decisões de design e o funcionamento do código deste repositório, e estou apto a explicá-lo e estendê-lo.

## Licença

Distribuído sob a licença [Apache 2.0](LICENSE).
