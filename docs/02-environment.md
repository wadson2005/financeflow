# FinanceFlow — Variáveis de Ambiente

Cada pacote (`backend/`, `frontend/`) tem seu próprio `.env.example`. Copie para `.env` e ajuste conforme o ambiente. Nenhum `.env` real é versionado (ver `.gitignore`).

## Backend (`backend/.env`)

| Variável | Exemplo (dev) | Descrição | Em produção |
|---|---|---|---|
| `ENVIRONMENT` | `development` | Nome do ambiente, usado em logs/diagnóstico | `production` |
| `DATABASE_URL` | `sqlite:///./financeflow.db` | String de conexão SQLAlchemy | `postgresql+psycopg://usuario:senha@host:5432/financeflow` (Postgres gerenciado) |
| `SECRET_KEY` | `change-me-in-production` | Chave usada para assinar tokens JWT | Gerar valor aleatório forte, ex.: `openssl rand -hex 32`; nunca reaproveitar o valor de dev |
| `JWT_ALGORITHM` | `HS256` | Algoritmo de assinatura do JWT | Mesmo valor, salvo decisão explícita de trocar para assimétrico (RS256) |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `15` | Validade do access token | Mesmo valor recomendado; reduzir aumenta segurança, aumenta requisições de refresh |
| `REFRESH_TOKEN_EXPIRE_DAYS` | `7` | Validade do refresh token | Ajustar conforme política de sessão desejada |
| `CORS_ORIGINS` | `http://localhost:5173` | Origens permitidas (separadas por vírgula) | Domínio real do frontend em produção |
| `LOG_LEVEL` | `INFO` | Nível de log | `INFO` ou `WARNING`; evitar `DEBUG` em produção (risco de vazar dados sensíveis em log) |
| `SMTP_HOST` | *(vazio)* | Servidor SMTP para e-mail de alertas (RF13) | Host do provedor transacional (ex.: Resend, SendGrid); vazio = envio desabilitado, apenas loga |
| `SMTP_PORT` | `587` | Porta SMTP (STARTTLS) | Conforme o provedor |
| `SMTP_USER` / `SMTP_PASSWORD` | *(vazio)* | Credenciais SMTP | Credenciais do provedor transacional |
| `EMAIL_FROM` | `no-reply@financeflow.local` | Remetente dos e-mails de alerta | Domínio verificado no provedor |

Com `ENVIRONMENT=production`, o backend se recusa a iniciar se `SECRET_KEY` estiver ausente, com o valor padrão ou com menos de 32 caracteres.

**Nunca** commitar `SECRET_KEY`, credenciais de banco ou credenciais SMTP reais.

## Frontend (`frontend/.env`)

| Variável | Exemplo (dev) | Descrição | Em produção |
|---|---|---|---|
| `VITE_API_BASE_URL` | `http://localhost:8000/api/v1` | URL base da API consumida pelo frontend | URL pública do backend implantado |

## Modos de execução do backend

- **Modo rápido (padrão)**: `DATABASE_URL` aponta para SQLite, nenhuma dependência externa. Ideal para o dia a dia de desenvolvimento.
- **Modo paridade com produção**: subir Postgres local via `docker compose up -d postgres` (raiz do repositório) e trocar `DATABASE_URL` no `.env` do backend para a string comentada do Postgres. Rodar `alembic upgrade head` novamente antes de usar a API nesse modo.

Antes de mergear qualquer alteração de model/migration, rode `alembic upgrade head` nos dois bancos (SQLite e Postgres via Docker) para pegar cedo qualquer incompatibilidade de dialeto — o CI também faz essa verificação automaticamente.
