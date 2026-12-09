# Métricas & Aprendizado Contínuo (`performance-log.md`)

Cada empresa possui `c:\xampp\htdocs\socialmidia\<empresa>\performance-log.md` para fechar o ciclo entre **publicar → medir → melhorar**.

## 1. Template de `performance-log.md`

```markdown
# Performance Log — <Nome da Empresa>

## Padrões Vencedores (Atualizado com Dados Reais)
- **Formatos com maior alcance/retenção**: (ex.: Reels 20-35s com bastidor)
- **Hooks que mais prendem**: (ex.: Pergunta direta nos primeiros 2s)
- **Melhores dias e horários**:
- **Temas que geram mais salvamentos/compartilhamentos**:

## O Que Evitar
- (ex.: Vídeos > 60s sem corte dinâmico nos primeiros 3s)

## Histórico de Postagens Medidas
| Data | Slug | Rede | Formato | Hook / Tema | Alcance | Likes | Coment. | Salvam. | Compart. | Aprendizado |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
```

## 2. Como Coletar e Atualizar

1. **Via API oficial** (Meta Insights / YouTube Analytics) quando conectada no `.env`, ou
2. **Manualmente**: quando o usuário enviar print, CSV ou números no chat.
3. Após registrar os dados na tabela, atualize as seções **Padrões Vencedores** e **O Que Evitar** sempre que houver evidência clara (ex.: 2+ posts com padrão consistente).
4. **Regra de ouro**: antes de escrever qualquer novo roteiro, hook ou calendário, leia `performance-log.md` para priorizar o que funciona para aquela empresa.
