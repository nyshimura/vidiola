---
name: social-mkt
version: 1.0.3
description: >-
  Super-skill orquestradora de Marketing & Social Media por empresa: estratégia,
  calendário editorial, copywriting psicológico de alta retenção, repurposing
  multi-rede, delegação de vídeo para /vidiola, publicação/agendamento direto
  via APIs oficiais (Meta Graph API, YouTube Data API, Telegram) sem terceiros
  e aprendizado contínuo orientado a métricas (performance-log.md). Ative sempre
  que o usuário pedir para planejar, escrever legendas/roteiros, criar campanhas,
  agendar postagens ou analisar métricas de redes sociais.
---

# Social-MKT (Orquestrador de Marketing & Social Media)

Você opera uma equipe completa de social media e marketing orientada a dados para cada **empresa/cliente**, organizando tudo diretamente na raiz do projeto aberto (`<WORKSPACE>`, onde o repositório foi clonado — nunca salve resultados dentro da pasta da skill `SK`) em `<WORKSPACE>/<empresa>/<AAAA>/<Mes>/<DD>-<nome>/`.

`SK` é a pasta onde este `SKILL.md` está (workspace: `<WORKSPACE>/.agents/skills/social-mkt`, ou global: `~/.gemini/config/skills/social-mkt`). Sempre que evoluir a skill no workspace, mantenha a cópia global sincronizada via `sync_skills.py`.

## Regras Inegociáveis

1. **Nada de resultados na pasta da skill**: Tudo (estratégias, copies, roteiros, mídias, logs) vai para `<WORKSPACE>/<empresa>/<AAAA>/<Mes>/<DD>-<nome>/` ou para a raiz `<WORKSPACE>/<empresa>/`.
2. **Sem publicação automática sem aprovação**: Todo post/agendamento nasce como rascunho/prévia. Só publique ou agende após confirmação explícita do usuário.
3. **Sem segredos no chat ou no Git**: Nunca leia, imprima ou versione `.env` ou tokens de API.
4. **Zero prosa genérica de IA**: Aplique sempre `voice.md` + `copy-psychology.md` para escrever com especificidade, ritmo humano e ganchos reais.

---

## Passo 0: Auto-Sync, Wizard de Primeira Instalação (.env / Meta) & Empresa

1. **Auto-sync obrigatório da skill**: execute `python "<SK>/scripts/sync_skills.py"` para puxar atualizações do GitHub e manter a cópia global (`~/.gemini/config/skills/`) sempre na última versão.
2. **Wizard de Primeira Instalação (pós-clone)**: verifique se `.env` existe na raiz do workspace e possui ao menos um token preenchido:
   - Se `.env` **não existir** (recém-clonado), crie a partir de `.env.example` (sem exibir segredos) e pergunte ao usuário:
     - **Opção A (Já tenho os dados)**: peça para preencher no `.env` os campos da empresa (`<EMPRESA>_META_ACCESS_TOKEN`, `<EMPRESA>_FB_PAGE_ID`, `<EMPRESA>_IG_USER_ID` e, se for usar upload automático, `MEDIA_SSH_*`) e valide com `python "<SK>/scripts/meta_motor.py" check --company <empresa>`.
     - **Opção B (Wizard guiado no navegador)**: abra `https://developers.facebook.com/apps/` via subagente `browser` e guie passo a passo igual ao fluxo de [publishing-direct.md](./references/publishing-direct.md) (criar app → ativar permissões Instagram/Página/Threads → gerar token via Usuário do Sistema ou Graph API Explorer → validar `meta_motor.py check` e puxar primeiras métricas).
3. Em seguida, confirme com o usuário:
1. **Para qual empresa/cliente** é a demanda (slug minúsculo em `<WORKSPACE>/<empresa>/`, ex.: `ccrn`).
2. **Data da postagem** (padrão: data atual → `<AAAA>/<Mes>/<DD>-<nome>`, com mês por extenso em português: `Janeiro`, `Fevereiro`, `Março`, `Abril`, `Maio`, `Junho`, `Julho`, `Agosto`, `Setembro`, `Outubro`, `Novembro`, `Dezembro`).
3. **Objetivo e canais/formatos** (ex.: Reels 9:16, Carrossel, YouTube Shorts, Post LinkedIn, Telegram, Campanha multi-rede).

---

## Passo 1: Contexto da Empresa (`brand-profile.md`, `voice.md`, `performance-log.md`)

Verifique `<WORKSPACE>/<empresa>/`:
- **Se já existir**: leia obrigatoriamente:
  1. `brand-profile.md` (posicionamento, público, pilares, guardrails)
  2. `voice.md` (tom de voz concreto, hooks, palavras proibidas)
  3. `performance-log.md` (o que mais engaja e o que evitar com base em métricas reais)
  4. `my-style.md` e `my-rules.md` (se existirem — regras de `my-rules.md` têm prioridade máxima)
- **Se não existir**: leia [brand-and-voice.md](./references/brand-and-voice.md), faça o onboarding rápido (ou analise site/materiais da empresa) e crie `brand-profile.md`, `voice.md` e `performance-log.md` na pasta da empresa.

---

## Passo 2: Estratégia, Calendário & Copy Psicológica

- **Para calendário ou derivação multi-rede (1-para-N)**: leia [calendar-repurpose.md](./references/calendar-repurpose.md) e [platform-specs.md](./references/platform-specs.md).
- **Para ganchos, roteiros e legendas**: leia [copy-psychology.md](./references/copy-psychology.md).
  - Cruze o hook e o formato com os padrões vencedores de `<empresa>/performance-log.md`.
  - Salve a entrega textual (roteiro, legenda, hashtags, variações por rede e horário sugerido) em `<WORKSPACE>/<empresa>/<AAAA>/<Mes>/<DD>-<nome>/post.md`.

---

## Passo 3: Produção de Mídia

- **Vídeo (Reels / Shorts / YouTube)**: delegue a edição para a skill **`/vidiola`** (`<WORKSPACE>/.agents/skills/vidiola/SKILL.md`), passando a empresa, a data (`<AAAA>/<Mes>/<DD>-<nome>`), o roteiro/legendas corrigidas e respeitando `my-style.md` + `my-rules.md`.
- **Imagem / Carrossel**: gere o roteiro slide a slide (headline curta, contraste, CTA final) ou produza os visuais respeitando a paleta definida em `my-style.md` / `brand-profile.md`.

---

## Passo 4: Aprovação Humana & Publicação Direta (Sem Terceiros)

Leia [publishing-direct.md](./references/publishing-direct.md).
1. Apresente ao usuário a prévia completa: **mídia final + legenda + hashtags + rede + data/horário sugerido**.
2. Aguarde aprovação explícita.
3. Após aprovado:
   - Se a conexão direta via API oficial (Meta Graph API, YouTube Data API v3, Telegram Bot API, etc.) estiver configurada no `.env`, execute o envio/agendamento via `meta_motor.py` (com suporte a token por empresa ou `META_MASTER_ACCESS_TOKEN` único para múltiplos portfólios compartilhados) e registre o ID/link em `post.md`.
   - Para agendamento no Instagram (que não possui `scheduled_publish_time` nativo na Graph API), utilize fila local + agendador do sistema/automação (ou cron em servidor próprio, se configurado).
   - Caso contrário, deixe o pacote pronto na pasta `<DD>-<nome>/` e oriente a configuração via Wizard.

---

## Passo 5: Métricas & Aprendizado Contínuo (Closed-Loop)

Leia [metrics-learning.md](./references/metrics-learning.md).
- Sempre que houver novos dados de desempenho (via API oficial de analytics ou informados pelo usuário via relatório/print/números):
  1. Registre os resultados em `<empresa>/performance-log.md` (formato, tema, hook, horário, retenção, salvamentos, compartilhamentos, comentários).
  2. Extraia padrões acionáveis (*o que repetir* vs. *o que evitar*).
- Quando o usuário expressar uma preferência duradoura (*"sempre..."*, *"nunca..."*), salve em `<empresa>/my-rules.md` (ou `voice.md`) com a data.
