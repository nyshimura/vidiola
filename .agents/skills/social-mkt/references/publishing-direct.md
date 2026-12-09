# Publicação & Agendamento Direto (Sem Terceiros)

Priorize sempre **conexão direta com as APIs oficiais** (sem pagar intermediários como Blotato ou Posta), mantendo todas as credenciais exclusivamente em `.env` local (ignorado pelo Git).

## 1. Fluxo Obrigatório de Segurança

1. **Sempre gerar prévia primeiro**: nunca publique ou agende sem mostrar mídia + legenda + data/hora e receber confirmação explícita do usuário.
2. **Credenciais isoladas**: tokens ficam em `c:\xampp\htdocs\socialmidia\.env` (nunca em `post.md`, `SKILL.md` ou logs).

## 2. Conexões Diretas Suportadas

### A. Meta Graph API (Instagram, Facebook e Threads) — Gratuita
- **Pré-requisitos**: Conta Instagram Profissional (Business/Creator) vinculada a uma Página do Facebook + App no **Meta for Developers** com permissões `instagram_basic`, `instagram_content_publish`, `instagram_manage_insights`, `pages_read_engagement`.
- **Variáveis no `.env`**: `META_ACCESS_TOKEN`, `IG_USER_ID`, `FB_PAGE_ID`.
- **Como funciona**:
  1. `POST /{ig-user-id}/media` (envia `video_url` ou `image_url` + `caption`, `media_type=REELS`).
  2. Verifica status do container (`FINISHED`).
  3. `POST /{ig-user-id}/media_publish` (ou agenda via fila local / Windows Task Scheduler).
- **Métricas**: `GET /{ig-media-id}/insights?metric=reach,saved,shares,likes,comments,total_interactions`.

### B. YouTube Data API v3 + Analytics API — Gratuita
- **Pré-requisitos**: Projeto no Google Cloud com YouTube Data API v3 ativa + OAuth2 (`client_secret.json` local).
- **Como funciona**: upload via `videos.insert` com `status.publishAt` (ISO-8601) e `privacyStatus="private"` para agendamento nativo gratuito.

### C. Telegram Bot API — Gratuita
- **Variáveis no `.env`**: `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`.
- **Como funciona**: `POST https://api.telegram.org/bot<TOKEN>/sendVideo` ou `sendPhoto`.

### D. Opções Secundárias (Se o Usuário Preferir)
- **n8n self-hosted**: disparar webhook local com o JSON da postagem aprovada.
- **Blotato MCP / Posta API**: apenas se o usuário já possuir conta e optar por usar.
