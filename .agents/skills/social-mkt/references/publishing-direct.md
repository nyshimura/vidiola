# Publicação & Agendamento Direto (Sem Terceiros)

Priorize sempre **conexão direta com as APIs oficiais** (sem pagar intermediários como Blotato ou Posta), mantendo todas as credenciais exclusivamente em `.env` local (ignorado pelo Git).

## 1. Wizard de Configuração Inicial (Para Novos Clones)

Quando `.env` não existir ou estiver sem tokens:
1. Copie `.env.example` para `.env`.
2. Se o usuário **já tiver os tokens**: oriente a preencher `<EMPRESA>_META_ACCESS_TOKEN`, `<EMPRESA>_FB_PAGE_ID` (o `<EMPRESA>_IG_USER_ID` o próprio `meta_motor.py check` descobre automaticamente) e rode `python "<SK>/scripts/meta_motor.py" check --company <empresa>`.
3. Se o usuário **não tiver os dados**: conduza o Wizard no navegador (`browser` subagent):
   - Abrir `https://developers.facebook.com/apps/` → **Criar aplicativo** com casos de uso **Instagram**, **Página** e **Threads**.
   - Ativar permissões: `instagram_basic`, `instagram_content_publish`, `instagram_manage_insights`, `instagram_manage_comments`, `instagram_manage_messages`, `pages_show_list`, `pages_read_engagement`, `pages_manage_posts`, `pages_manage_engagement`, `read_insights` e `threads_*`.
   - **Portfólio próprio (Admin)**: criar Usuário do Sistema em `business.facebook.com/latest/settings/system_users`, atribuir App + Página + Instagram com Acesso Total e gerar token permanente (`Nunca`).
   - **Portfólio de terceiro (sem Admin de Configurações)**: abrir `https://developers.facebook.com/tools/explorer/`, selecionar o app e gerar Page Access Token selecionando a Página da empresa.
   - Validar com `meta_motor.py check --company <empresa>` e puxar primeiras métricas (`meta_motor.py metrics --company <empresa>`).

## 2. Fluxo Obrigatório de Segurança

1. **Sempre gerar prévia primeiro**: nunca publique ou agende sem mostrar mídia + legenda + data/hora e receber confirmação explícita do usuário.
2. **Credenciais isoladas**: tokens ficam em `<WORKSPACE>/.env` (nunca em `post.md`, `SKILL.md` ou logs).

## 2. Conexões Diretas Suportadas

### A. Meta Graph API (Instagram, Facebook e Threads) — Gratuita
- **Pré-requisitos**: Conta Instagram Profissional (Business/Creator) vinculada a uma Página do Facebook + App no **Meta for Developers** com permissões `instagram_basic`, `instagram_content_publish`, `instagram_manage_insights`, `pages_read_engagement`, `pages_manage_posts`.
- **Variáveis no `.env`**: `META_MASTER_ACCESS_TOKEN` (opcional, token único de Usuário do Sistema para múltiplos portfólios compartilhados como Parceiro) ou `<EMPRESA>_META_ACCESS_TOKEN`, `<EMPRESA>_IG_USER_ID`, `<EMPRESA>_FB_PAGE_ID`.
- **Como funciona**:
  1. **Facebook (`publish-fb`):** envia e agenda nativamente na Meta via `--schedule "YYYY-MM-DDTHH:MM:SS-03:00"`.
  2. **Instagram (`publish-ig`):** `POST /{ig-user-id}/media` (envia `video_url` ou `image_url` + `caption`, `media_type=REELS`) → aguarda status `FINISHED` → `POST /{ig-user-id}/media_publish` (agendado via fila local + agendador/automação ou cron em servidor próprio).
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
