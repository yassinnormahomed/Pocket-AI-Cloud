# Auditoria Técnica Principal — Pocket AI Cloud

**Data:** 23 de Dezembro de 2026  
**Branch desta auditoria:** `audit/tecnica-principal-2026-12-23`  
**Base analisada:** `main`, HEAD observado `3736854c6b5e1d24338e66d29236d36fb63aabdd`  
**Âmbito:** proposta Free-First, plano de implementação, código Python, notebook Colab, testes, documentação, evidência de aceitação e histórico GitHub.

---

## 1. Veredicto executivo

**Resultado: APROVADO COM RESERVAS — MVP CPU funcional; ainda não pronto para declarar todas as capacidades planeadas como concluídas.**

O Pocket AI Cloud tem uma base técnica coerente e um MVP real, não apenas um protótipo visual. A separação entre notebook e pacote Python é adequada; a escolha de GGUF/llama.cpp é consistente com o objectivo de executar modelos localmente no runtime temporário; o catálogo e o download são explícitos; existem testes unitários para os principais módulos; e a documentação reconhece correctamente que o Colab gratuito não garante GPU nem continuidade.

A evidência registada em `docs/COLAB_ACCEPTANCE_TEST.md` sustenta a validação ponta a ponta do caminho CPU no Colab gratuito com Qwen2.5-0.5B Q4_K_M. O teste adicional com Qwen2.5-3B demonstra uma experiência mais exigente, mas continua a ser CPU na mesma sessão e não substitui testes repetidos ou em GPU.

**Aprovação limitada ao caminho CPU testado.** Há funcionalidades anunciadas ou previstas que não estão ligadas à experiência utilizável do notebook, sobretudo a restauração do estado e a aceleração GPU. Também há riscos de robustez e pequenas falhas de manutenção documental.

Não foi encontrada, nesta revisão estática, evidência directa de credenciais embutidas, execução de código remoto ou tentativa de contornar as restrições do Colab. Isto não equivale a uma auditoria dinâmica completa nem a uma garantia de segurança.

## 2. Estado observado

| Área | Estado observado | Avaliação |
|---|---|---|
| Repositório e Git | Público, branch principal `main`, PR #1 integrado | Conforme |
| Arquitectura | Notebook-first + pacote `src/pocket_ai_cloud` | Boa separação |
| Diagnóstico | CPU, RAM, disco e detecção NVIDIA | Adequado, limitado a NVIDIA |
| Catálogo | Consulta REST do Hugging Face e selecção explícita GGUF | Conforme |
| Download | Confirmação, parcial/retoma, tamanho e SHA-256 | Bom controlo |
| Inferência | llama-cpp-python 0.3.38 | CPU validado |
| Chat | Histórico em memória e interface notebook/fallback | Funcional, contexto sem limite |
| Benchmark | Métricas e condições registadas | Útil, metodologia pode melhorar |
| Exportação | JSON/Markdown; Drive opcional | Funcional no teste registado |
| Recuperação | Serialização e leitura de estado no pacote | Integração no notebook incompleta |
| GPU | Instalação CUDA prevista no código | Não demonstrada nem exposta no notebook |
| Testes | 71 testes unitários reportados no estado de implementação | Boa cobertura unitária; sem CI observado |
| Colab real | CPU, 0.5B, 2 turnos e exportação | Validado segundo evidência documentada |
| Móvel / GPU / Drive | Não testados | Não declarar compatibilidade |

## 3. Constatações positivas

1. **A arquitectura respeita o princípio Free-First.** O runtime é o Colab; o projecto não tenta convertê-lo num servidor externo. Não foram encontrados Gradio/Streamlit/FastAPI expostos, túneis, SSH, keep-alive ou rotação de contas no notebook analisado.
2. **O código está dividido por responsabilidade.** Diagnóstico, catálogo, pré-verificação, download, backend, chat, benchmark, exportação e recuperação estão em módulos separados, sem introduzir uma arquitectura de serviços desnecessária.
3. **O download tem controlos importantes.** Exige confirmação, valida o nome, verifica espaço, usa ficheiro parcial, suporta Range e verifica tamanho/hash quando o Hugging Face publica esses dados.
4. **O catálogo não executa código do repositório do modelo.** Consulta metadados e lista ficheiros GGUF; a selecção é explícita.
5. **O tratamento de incerteza é geralmente honesto.** Recursos desconhecidos não são apresentados como zero nem como garantia de compatibilidade.
6. **A evidência de aceitação regista falhas encontradas durante o uso real e as respectivas correcções.** Isto melhora a credibilidade do histórico técnico.
7. **A documentação não esconde as limitações principais.** O README distingue claramente CPU validado de GPU, uso móvel e Drive ainda não testados.

## 4. Achados prioritários

### F-01 — A restauração do estado não está integrada no notebook

**Prioridade: ALTA (P1)**  
**Área:** recuperação / experiência de utilização

O pacote implementa `load_state()` e os testes unitários verificam o ciclo de guardar/carregar, incluindo ficheiro corrompido e versão não suportada. Contudo, a secção 11 do notebook apenas chama `capture_state()` e `save_state()` e descarrega o JSON. Não existe uma célula de upload/importação que invoque `load_state()` e reponha a conversa e as escolhas na interface.

As instruções de recuperação dizem ao utilizador para restaurar o estado, mas o notebook não fornece esse fluxo. Assim, a capacidade de recuperação está parcialmente implementada: o formato e o leitor existem, mas a experiência principal não permite completar a operação sem escrever Python manualmente.

**Correcção recomendada:**
- acrescentar uma acção explícita “Restaurar estado” com upload do JSON no Colab;
- validar versão e estrutura antes de alterar o estado actual;
- repor configuração, repositório, ficheiro seleccionado e conversa;
- não descarregar nem carregar automaticamente o modelo;
- manter confirmação explícita para download e carga;
- acrescentar testes ao fluxo de notebook, não apenas ao módulo.

**Critério de fecho:** um utilizador consegue descarregar o estado, iniciar um runtime novo, carregá-lo no notebook e recuperar conversa/configuração sem escrever código.

### F-02 — O caminho GPU não está acessível pela interface actual

**Prioridade: ALTA (P1, se GPU continuar no âmbito funcional)**  
**Área:** backend / Colab

O backend aceita `n_gpu_layers`, e a função de instalação tem uma variante CUDA. Mas o notebook chama `ensure_backend_installed()` sem `gpu=True` e chama `backend.load_model(caminho_modelo, config)` sem definir `n_gpu_layers`; o valor por defeito é zero. Na prática, a utilização normal do notebook instala a variante CPU e carrega o modelo em CPU, mesmo que uma GPU esteja disponível.

Além disso, `ensure_backend_installed()` regressa imediatamente se conseguir importar qualquer `llama_cpp`, sem verificar se a versão/build instalada corresponde à variante CUDA pedida. O campo `device` do backend é inferido a partir de `n_gpu_layers`, não de uma confirmação independente de offload efectivo.

**Correcção recomendada:**
- decidir explicitamente se GPU pertence ao MVP ou a uma fase futura;
- se pertencer, apresentar opção CPU/GPU apenas após diagnóstico;
- verificar versão e capacidades reais do backend antes de afirmar aceleração;
- configurar camadas GPU de forma conservadora e permitir fallback CPU;
- confirmar utilização efectiva da GPU durante uma geração, não apenas presença de `nvidia-smi`;
- acrescentar teste real num runtime Colab com GPU.

**Critério de fecho:** a interface permite escolher GPU quando disponível e o relatório demonstra offload efectivo. Se não for prioridade, manter a limitação explícita no README e retirar a impressão de que a opção já pode ser activada pelo utilizador.

### F-03 — O histórico do chat cresce sem gestão do contexto

**Prioridade: ALTA (P1 para sessões de chat longas)**  
**Área:** chat / robustez

`ChatEngine.send()` envia `conversation.to_messages()` integralmente ao backend em cada turno. A conversa acumula todas as mensagens e não existe contagem de tokens, orçamento de contexto, truncagem controlada ou resumo. A configuração permite contextos até 32768, mas isso não garante que o modelo seleccionado suporte esse tamanho nem que a memória disponível o comporte.

Com uma conversa longa, o pedido pode exceder a janela real do modelo ou aumentar progressivamente o consumo e o tempo de geração. Os testes confirmam que o histórico completo é enviado, mas não testam o comportamento quando o limite é atingido.

**Correcção recomendada:**
- obter o limite de contexto conhecido do modelo quando disponível;
- reservar espaço para a resposta e para instruções de sistema;
- contar tokens com o tokenizer/template apropriado, ou declarar claramente uma estimativa se não for possível;
- aplicar uma política configurável de truncagem ou resumo, sem apagar silenciosamente mensagens;
- mostrar aviso antes de descartar contexto;
- testar conversas acima do limite.

**Critério de fecho:** uma conversa longa não falha silenciosamente por crescimento ilimitado do histórico e o utilizador sabe que contexto foi preservado.

### F-04 — O bootstrap pode reutilizar código importado sem confirmar a versão do repositório

**Prioridade: MÉDIA (P2)**  
**Área:** notebook / reprodutibilidade

Na primeira célula, se `import pocket_ai_cloud` funcionar, o notebook não verifica nem actualiza o clone Git, deixa `_repo_dir = None` e apresenta o commit como “desconhecido”. Isso pode reutilizar uma versão instalada ou previamente importada sem confirmar que corresponde ao branch configurado.

**Correcção recomendada:** distinguir “pacote já importado nesta sessão” de “código sincronizado com o branch”; apresentar a origem e o commit reais. Se o módulo já estiver carregado, não tentar actualizar código em memória de forma enganadora: explicar que é necessário reiniciar o runtime para aplicar uma nova versão.

**Critério de fecho:** o notebook nunca apresenta uma versão/branch como actualizada sem conseguir identificar o commit correspondente.

### F-05 — Conteúdo externo é interpolado directamente num widget HTML

**Prioridade: MÉDIA (P2 — endurecimento de segurança)**  
**Área:** UI / dados não confiáveis

`ui/colab.py` constrói o widget de estado com HTML e interpola o resultado de `engine.status_line()`. Essa linha inclui o caminho/nome do modelo. Os nomes de ficheiros vêm dos metadados do repositório Hugging Face e não são escapados para HTML antes de serem apresentados.

Não foi demonstrada uma exploração, mas dados externos não devem ser tratados como HTML confiável.

**Correcção recomendada:** escapar valores dinâmicos com `html.escape()` ou usar componentes de texto que não interpretem HTML; manter o HTML estático apenas para a formatação.

**Critério de fecho:** nomes de ficheiros e caminhos com caracteres HTML são apresentados como texto literal.

### F-06 — Documentação de testes e arquitectura ficou parcialmente desactualizada

**Prioridade: MÉDIA (P2)**  
**Área:** documentação

- `docs/ARCHITECTURE.md` ainda descreve a estrutura como “Fase 9”, apesar de o projecto já ter Fase 11 e de o notebook ter 12 secções.
- `docs/TEST_PLAN.md` ainda diz que o documento de aceitação da Fase 11 “ainda não existe”, embora `docs/COLAB_ACCEPTANCE_TEST.md` já esteja no repositório.
- O changelog contém uma descrição de fase ainda ligada ao branch de trabalho, embora o PR #1 já esteja integrado em `main`.

**Correcção recomendada:** alinhar estes documentos com o estado actual, apontar para a evidência de aceitação e distinguir testes executados de testes pendentes.

### F-07 — Não foi observado workflow de CI

**Prioridade: MÉDIA (P2)**  
**Área:** qualidade / manutenção

A lista de ficheiros do PR #1 não contém workflows em `.github/workflows/`. Os testes são executáveis manualmente por `python3 -m unittest discover -s tests/unit -v`, mas não há evidência de execução automática em cada PR/push.

**Correcção recomendada:** adicionar um workflow simples com Python 3.10 e uma versão actual suportada, instalação mínima e execução da suite unitária. Validar também JSON/estrutura do notebook e compilação das células Python. Não instalar llama-cpp-python nem descarregar modelos no CI.

**Critério de fecho:** PRs recebem resultado automático dos testes rápidos, sem depender de um teste manual no Colab.

### F-08 — A redacção de segredos protege nomes de campos, não conteúdo arbitrário

**Prioridade: MÉDIA (P2 — clarificação de privacidade)**  
**Área:** exportação / privacidade

A função `redact()` remove chaves que correspondem a padrões como `password`, `secret`, `api_key` e `*_token`. Isto é útil para estruturas de dados, mas não detecta credenciais escritas dentro do texto das mensagens do chat, prompts ou respostas. As conversas são exportadas como conteúdo.

**Correcção recomendada:** documentar claramente que a exportação inclui o texto da conversa e que a redacção não é um detector de segredos dentro de texto livre. Antes de exportar, mostrar um aviso e permitir pré-visualizar/cancelar. Não afirmar que o conteúdo está automaticamente anonimizado.

**Critério de fecho:** o utilizador compreende exactamente o que é filtrado e o que será exportado.

## 5. Conformidade com a proposta Free-First

| Regra da proposta | Evidência observada | Resultado |
|---|---|---|
| Colab gratuito como runtime temporário | README, notebook e teste de aceitação | Conforme |
| Sem API comercial paga para inferência | Backend llama.cpp local | Conforme |
| Sem servidor externo/túnel/SSH/keep-alive | Código e notebook revistos; SECURITY.md | Conforme na revisão estática |
| GPU não garantida; detectar ambiente real | Diagnóstico e avisos | Conforme, mas aceleração não integrada |
| CPU como caminho funcional | Teste real documentado | Validado |
| Modelos GGUF públicos e escolha explícita | Catálogo HF e secções 4–6 | Conforme |
| Licença do modelo visível e não inventada | Metadados + aviso | Parcial: é apresentada, mas a compatibilidade continua a cargo do utilizador |
| Download explícito e verificado | Confirmação, tamanho, SHA-256 | Conforme |
| Histórico/exportação sob controlo do utilizador | Secção 10 e módulo storage | Conforme |
| Recuperação após reinício | Guardar e ler estado no pacote; notebook só guarda | Parcial |
| Experiência utilizável no telefone | Fallback simples existe; teste móvel não realizado | Não validado |
| Sem dependência paga ou cartão | Dependências e arquitectura observadas | Conforme no desenho actual |

## 6. Testes e confiança da evidência

### Evidência que foi possível confirmar por documentação/código

- O estado de implementação reporta **71 testes unitários OK** após as correcções da validação Colab.
- Os testes cobrem configuração, diagnóstico, catálogo, pré-verificação/download, backend, chat, benchmark, exportação e recuperação.
- O documento de aceitação descreve uma sessão Colab real com CPU, modelo 0.5B, chat de dois turnos, benchmark, exportação e encerramento.
- O teste adicional do modelo 3B documenta cerca de 2,9 tokens/s nos dois cenários apresentados.

### Limites desta auditoria

- Foi feita revisão estática do código e notebook obtidos do GitHub e leitura dos relatórios de execução.
- **Não executei novamente** os 71 testes num clone local durante esta auditoria.
- **Não abri uma nova sessão Colab** para repetir o teste de aceitação.
- Não houve teste num runtime GPU, no browser móvel real, nem na montagem real do Drive.
- Não foi feita análise dinâmica de dependências, fuzzing, teste de carga ou verificação jurídica das licenças dos modelos.

Portanto, “71 testes OK” e “Colab CPU validado” são resultados documentados pelo projecto, não resultados que esta auditoria tenha reproduzido independentemente.

## 7. Plano de correcção recomendado

Ordem sugerida para Muse/implementação:

1. **P1 — Completar restauração de estado no notebook** e testar o fluxo de ponta a ponta.
2. **P1 — Resolver o âmbito GPU:** ou implementar o fluxo completo e validar numa GPU real, ou declarar formalmente GPU como fora do MVP.
3. **P1 — Implementar gestão de contexto no chat**, com comportamento explícito quando o histórico se aproxima do limite.
4. **P2 — Escapar HTML dinâmico** no widget de estado.
5. **P2 — Corrigir bootstrap e identificação de commit** para evitar código desactualizado silenciosamente.
6. **P2 — Adicionar CI leve** para testes unitários e validação estática do notebook.
7. **P2 — Actualizar arquitectura, plano de testes e changelog**.
8. **P2 — Clarificar limites da redacção e privacidade das exportações**.

Não recomendo reescrever a arquitectura, trocar o backend ou introduzir base de dados/microserviços. O desenho actual é suficientemente simples para o objectivo. O esforço deve concentrar-se em fechar os fluxos incompletos e tornar as limitações explícitas.

## 8. Decisão final

**Manter o MVP CPU em `main` como baseline funcional. Não o classificar como produto completo nem como suporte GPU/móvel.**

A fundação é boa e a validação CPU é uma conquista real. Os problemas encontrados são corrigíveis sem reestruturação profunda. A próxima entrega deve ser uma correcção focada, com prioridade para recuperação de estado, decisão GPU e gestão de contexto.

**Estado global recomendado:** `MVP_CPU_VALIDATED_WITH_ACTION_ITEMS`.

---

## Referências internas analisadas

- `README.md`
- `Pocket_AI_Cloud_Proposta_Free_First.md`
- `Pocket_AI_Cloud_Plano_Implementacao_Muse.md`
- `docs/IMPLEMENTATION_STATUS.md`
- `docs/COLAB_ACCEPTANCE_TEST.md`
- `docs/ARCHITECTURE.md`
- `docs/DECISIONS.md`
- `docs/TEST_PLAN.md`
- `docs/SECURITY.md`
- `notebooks/pocket_ai_cloud.ipynb`
- Código em `src/pocket_ai_cloud/` e testes em `tests/unit/`
- PR #1: https://github.com/yassinnormahomed/Pocket-AI-Cloud/pull/1
