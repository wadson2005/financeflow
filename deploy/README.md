# Deploy (VPS)

Produção roda numa VPS Ubuntu 24.04, atrás do nginx que já atende outros sites:

```
internet ─▶ nginx :443 (financeflow.wadson.studio)
              ├─ /            → /var/www/financeflow/current   (build estático do Vite)
              └─ /api, /health → 127.0.0.1:8001                 (uvicorn, systemd: financeflow-api)
                                   └─ PostgreSQL local (só localhost)
```

| Item | Onde |
|---|---|
| Código do backend (release ativa) | `/opt/financeflow/current` → `/opt/financeflow/releases/<data>-<sha>` |
| Variáveis de ambiente (segredos) | `/opt/financeflow/shared/backend.env` (600, gerado no servidor, nunca versionado) |
| Frontend | `/var/www/financeflow/current` |
| Backups do banco | `/opt/financeflow/backups` (diário às 03:15, 14 dias) |
| Logs da API | `journalctl -u financeflow-api -f` |

## Primeira instalação

```bash
scp -r deploy root@<vps>:/tmp/financeflow-deploy
ssh root@<vps> 'bash /tmp/financeflow-deploy/setup-server.sh'
bash deploy/deploy.sh root@<vps>
ssh root@<vps> 'certbot --nginx -d financeflow.wadson.studio'   # depois que o DNS apontar
```

## Deploys seguintes

```bash
bash deploy/deploy.sh            # publica o commit atual (HEAD)
```

O script recusa publicar com alterações não commitadas ou com a URL da API errada no build, gera o build do frontend localmente, roda as migrations e ativa a nova release. Se o `/health` não responder em 20 s, volta automaticamente para a release anterior (as migrations não são desfeitas).

## Rollback

```bash
ssh root@<vps>
ls -1t /opt/financeflow/releases               # escolha a anterior
ln -sfn /opt/financeflow/releases/<anterior> /opt/financeflow/current
ln -sfn /var/www/financeflow/releases/<anterior> /var/www/financeflow/current
systemctl restart financeflow-api
```

Atenção: o rollback não desfaz migrations. Se a release nova alterou o banco, rode `alembic downgrade` antes, a partir da release nova.

## E-mail de alertas

Desativado por padrão (os alertas aparecem no app e o e-mail vai só para o log). Para ativar, preencha `SMTP_*` em `/opt/financeflow/shared/backend.env` e rode `systemctl restart financeflow-api`.
