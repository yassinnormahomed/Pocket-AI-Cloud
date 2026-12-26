# Ponte OpenCode ↔ Colab

Usa o modelo carregado no notebook `notebooks/pocket_coder_qwen27b.ipynb`
(branch `colab/coder-qwen27b`) como agente no OpenCode, no Windows.
Os 4 modelos do menu continuam disponíveis; escolhe-se um por sessão.

**URL e chave fixos:** a ponte usa o domínio ngrok fixo
`divisibly-from-robust.ngrok-free.dev` e a chave `POCKET_API_KEY` guardada
nos segredos do Colab. Configuras o OpenCode **uma vez**; nas sessões
seguintes é só executar as secções 1–4 e 8 do notebook, sem tocar na
configuração.

```text
Google Colab (GPU T4)
  modelo GGUF (secções 1–4) ──► servidor OpenAI-compatible (secção 8)
                                      │ 127.0.0.1:8080, chave fixa
                                      │ (segredo POCKET_API_KEY)
                               túnel ngrok, domínio fixo
                                      │ divisibly-from-robust.ngrok-free.dev
OpenCode (Windows) ──► baseURL fixo + /v1, apiKey = a tua POCKET_API_KEY
```

Um só modelo em memória: o servidor corre no mesmo processo do notebook e
reutiliza o objecto `llm` já carregado. Não se usa `llama_cpp.server` porque
ele carregaria uma segunda cópia do modelo e duplicaria a VRAM.

## Configuração única (fazer uma vez)

### 1. Segredos no Colab

No notebook, ícone da chave (**Segredos**) à esquerda, adiciona dois
segredos e activa **"Acesso ao bloco de notas"** nos dois:

| Segredo | Valor |
|---|---|
| `NGROK_AUTHTOKEN` | Authtoken da tua conta ngrok (dashboard.ngrok.com) |
| `POCKET_API_KEY` | Chave longa inventada por ti (frase sem espaços) |

Os valores vivem só nos segredos do Colab e na config do OpenCode no teu
PC. Nunca os coles no notebook, no GitHub nem em chats. A secção 8 lê-os
com `google.colab.userdata` e nunca os imprime.

### 2. Configuração no Windows (OpenCode)

Cola isto em `%USERPROFILE%\.config\opencode\opencode.json` (global) ou num
`opencode.json` na raiz do projecto, substituindo o marcador pela tua
`POCKET_API_KEY`. Se o ficheiro já existir, junta só o bloco
`provider` → `pocket` e o campo `model`; não apagues o resto.

```json
{
  "$schema": "https://opencode.ai/config.json",
  "provider": {
    "pocket": {
      "npm": "@ai-sdk/openai-compatible",
      "name": "Pocket AI Cloud (Colab)",
      "options": {
        "baseURL": "https://divisibly-from-robust.ngrok-free.dev/v1",
        "apiKey": "COLA_AQUI_A_TUA_POCKET_API_KEY"
      },
      "models": {
        "pocket-coder": {
          "name": "Pocket Coder (Colab)",
          "tool_call": true,
          "limit": { "context": 16384, "output": 4096 }
        }
      }
    }
  },
  "model": "pocket/pocket-coder"
}
```

O id do modelo é sempre `pocket-coder`, qualquer que seja o modelo
carregado, e o `baseURL`/`apiKey` já não mudam entre sessões. A secção 8
também imprime esta configuração (com o marcador, nunca com a chave real).

## Em cada sessão do Colab

1. Abre o notebook e executa as secções 1 a 4 (escolhe o modelo na secção 3).
2. Executa a secção 8 com os valores por defeito
   (`TUNEL = "ngrok-fixo"`). Ela lê os segredos, arranca o servidor local,
   verifica a autenticação (sem chave dá 401, com a chave fixa lista o
   modelo) e abre o túnel no domínio fixo.
3. No Windows, arranca o OpenCode e confirma com `/models` que
   `pocket/pocket-coder` aparece. Não há nada para copiar nem colar.
4. Para desligar: secção 9, ou termina o ambiente de execução. O domínio
   fica **offline** no ngrok até à próxima sessão — é normal; URL e chave
   continuam os mesmos quando religares.

O chat da secção 5 continua a funcionar. Não uses o chat e o OpenCode ao
mesmo tempo: é um modelo só e os pedidos da ponte são serializados.

Primeiro teste prudente: pede ao OpenCode para ler um ficheiro pequeno
antes de autorizar edições ou comandos.

### Modo antigo (fallback)

Se os segredos faltarem ou estiverem sem acesso ao notebook, a secção 8
diz exactamente o que falta (nome do segredo e o que corrigir) e, com
`CONTINUAR_SEM_SEGREDOS = True` (defeito), continua no modo antigo: chave
gerada na sessão + túnel Cloudflare, com URL e chave novos para colar no
OpenCode dessa vez. Com `CONTINUAR_SEM_SEGREDOS = False`, pára com erro
claro em vez de continuar. Também podes forçar o modo antigo com
`TUNEL = "cloudflare"` (sem conta, mas Quick Tunnels não suportam SSE: a
resposta pode chegar em bloco no fim) ou `TUNEL = "ngrok"` (authtoken
pedido na célula, URL temporário, streaming a sério).

## Tool calling por modelo

- **Qwen3.8-27B** (e abliterated): template nativo com ferramentas; as
  chamadas `<tool_call>{...}</tool_call>` são convertidas para
  `tool_calls` OpenAI pela ponte.
- **Devstral Small 2 24B**: template Mistral com ferramentas;
  `[TOOL_CALLS][...]` é convertido da mesma forma. É o desenhado para
  trabalho agêntico.
- **Dolphin Mistral 24B Venice**: sem suporte fiável a ferramentas no
  template; a ponte injecta as definições no system prompt e pede blocos
  `<tool_call>`. É o menos fiável como agente — melhor para conversa.

## Limites honestos

- **NOT_TESTED numa GPU real, com o túnel real nem com o OpenCode real.**
  A ponte foi testada localmente com um modelo falso (autenticação,
  `/v1/models`, chat com e sem streaming, parsing de tool calls
  Qwen/Mistral) e o fluxo de segredos/túnel fixo com `userdata` e ngrok
  simulados. O comportamento dos templates reais e o desempenho na T4
  estão por validar.
- Contexto de 8k/16k é pequeno para um agente: o OpenCode vai compactar
  muitas vezes e pedidos grandes podem falhar com erro de contexto.
- Um pedido de cada vez; a sessão do Colab pode terminar a qualquer
  momento (o domínio fica offline até religares, mas a config não muda).
- Quem tiver o URL e a chave usa a tua GPU: nunca partilhes a
  `POCKET_API_KEY` nem a guardes no GitHub. Ela é exigida em todos os
  pedidos (`Authorization: Bearer <chave>`). Se suspeitares que vazou,
  troca-a nos segredos do Colab **e** no `opencode.json`.
- Modelos quantizados a Q3/Q4 e com poucos filtros podem chamar
  ferramentas mal ou responder coisas erradas. Revê antes de autorizar
  edições e comandos no OpenCode.

## Problemas frequentes

- **Domínio offline no painel ngrok**: nenhum túnel está a correr. É o
  estado normal entre sessões; executa as secções 1–4 e 8 no Colab para
  religar. Se a secção 8 já correu e continua offline, vê o erro que ela
  imprimiu.
- **"SEGREDOS DO COLAB EM FALTA"**: falta `NGROK_AUTHTOKEN` e/ou
  `POCKET_API_KEY`, ou o acesso ao notebook não está activado. Ícone da
  chave à esquerda do Colab → confirma os dois nomes exactos → activa
  "Acesso ao bloco de notas" nos dois → executa a secção 8 outra vez.
  Entretanto a ponte continua no modo antigo (URL/chave temporários).
- **Domínio ocupado / túnel não arranca**: uma sessão anterior ainda tem a
  ponte ligada nesse domínio. Desliga-a lá (secção 9) ou termina esse
  ambiente de execução e executa a secção 8 outra vez. Confirma também
  que o `NGROK_AUTHTOKEN` é o da conta dona do domínio.
- **401 no OpenCode**: a `apiKey` do `opencode.json` não é igual à
  `POCKET_API_KEY` dos segredos do Colab (ou estás a usar uma chave
  temporária antiga). Iguala os dois lados e reinicia o OpenCode.
- **Modelo não aparece no OpenCode**: confirma o `baseURL` fixo com `/v1`
  no fim e sem barra final extra; reinicia o OpenCode depois de editar a
  config. E confirma que a ponte está ligada (domínio online).
- **Resposta só aparece no fim**: estás no modo antigo com Cloudflare
  (sem SSE). Corrige os segredos para voltar ao `ngrok-fixo`.
- **Erro de contexto / inferência**: reduz o pedido, ou recarrega o
  modelo com contexto maior se couber (secção 4 tenta 16k primeiro).
