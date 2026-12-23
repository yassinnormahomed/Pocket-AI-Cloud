# Pocket AI Cloud — Plano de Implementação Detalhado para o Muse

**Documento:** Plano técnico e operacional de implementação  
**Versão:** 1.0  
**Data:** 23 de Dezembro de 2026  
**Destinatário principal:** Muse — agente responsável pela implementação directa no repositório GitHub  
**Revisores posteriores:** ChatGPT e Claude  
**Documento de referência obrigatório:** `Pocket_AI_Cloud_Proposta_Free_First.md`  
**Prioridade absoluta:** custo zero, compatibilidade com as regras do Google Colab gratuito e implementação verificável.

---

## 0. Instruções directas ao Muse

Este documento é uma ordem de execução técnica. Deves implementar o projecto no repositório GitHub onde estes documentos forem colocados. Não te limites a produzir sugestões, exemplos isolados ou um notebook demonstrativo: entrega uma primeira versão funcional, testável e documentada do Pocket AI Cloud.

### 0.1. Papel e autonomia

Actua como engenheiro responsável pela implementação. Toma decisões técnicas razoáveis sem interromper o utilizador por detalhes que possas resolver através da inspecção do repositório, de testes ou da documentação oficial.

Deves:

1. Inspeccionar o repositório antes de alterar ficheiros.
2. Ler integralmente a proposta Free-First e este plano.
3. Adaptar a estrutura indicada ao estado real do repositório, preservando trabalho existente.
4. Implementar por fases pequenas, com testes e critérios de aceitação.
5. Registar decisões técnicas, limitações, comandos executados e resultados.
6. Corrigir os problemas encontrados antes de avançar para a fase seguinte.
7. Deixar o projecto num estado em que outra pessoa consiga abrir o notebook no Google Colab e seguir as instruções sem precisar de conhecer o código interno.
8. Preparar documentação suficiente para uma auditoria independente por ChatGPT e Claude.

Não declares uma fase concluída apenas porque os ficheiros foram criados. Uma fase só está concluída quando os respectivos testes passam e as evidências são registadas.

### 0.2. Hierarquia dos requisitos

Em caso de conflito, aplica esta ordem:

1. Regras e limitações actuais do Google Colab gratuito.
2. Requisitos obrigatórios deste plano.
3. Decisões e princípios da `Pocket_AI_Cloud_Proposta_Free_First.md`.
4. Convenções já existentes no repositório, desde que não contrariem os pontos anteriores.
5. Preferências técnicas do implementador.

Não introduzas funcionalidades que dependam de pagamentos, créditos, alojamento externo ou serviços comerciais pagos.

### 0.3. Resultado esperado

No final, o repositório deve conter um MVP que permita:

- Abrir um notebook próprio no Colab a partir do GitHub.
- Preparar o código do Pocket AI Cloud dentro do runtime do notebook.
- Diagnosticar CPU, RAM, GPU/VRAM e espaço temporário disponíveis.
- Consultar modelos públicos do Hugging Face e seleccionar um ficheiro GGUF.
- Ver informações disponíveis sobre formato, tamanho e licença antes do download.
- Avaliar se o modelo parece caber nos recursos detectados, apresentando incertezas honestamente.
- Descarregar e carregar um modelo de teste compatível.
- Conversar com o modelo dentro do próprio notebook.
- Executar um benchmark básico.
- Exportar conversas e resultados a pedido do utilizador.
- Recuperar de uma sessão terminada sem depender dos ficheiros temporários da sessão anterior.

O MVP não precisa de garantir que o Qwen 35B A3B funciona. Esse modelo é um teste futuro e não pode bloquear a entrega de uma versão funcional com modelos menores.

---

## 1. Contexto do projecto e princípios inegociáveis

O Pocket AI Cloud é uma ferramenta pessoal para experimentar e executar modelos de IA disponíveis publicamente, usando a capacidade computacional temporária disponibilizada pelo Google Colab e acrescentando uma camada de funcionalidades desenvolvidas pelo projecto.

O Colab fornece o runtime e a interface Jupyter/Colab. O Pocket AI Cloud fornece o código, a organização, o gestor de modelos, o diagnóstico, o motor de inferência, o chat, os benchmarks e a exportação.

### 1.1. Free-first não significa apenas “ter uma opção gratuita”

O projecto tem de funcionar sem obrigar o utilizador a pagar por:

- Google Colab Pro, Pro+, Pay As You Go ou unidades de computação;
- GPU, CPU ou RAM de fornecedores externos;
- servidores, VPS, alojamento, domínios ou bases de dados;
- APIs comerciais de modelos de linguagem;
- subscrições de plataformas de IA;
- serviços de túnel ou proxy para expor um servidor;
- serviços externos de armazenamento obrigatório.

Serviços gratuitos opcionais só podem ser utilizados quando não forem uma dependência essencial, não exigirem pagamento para completar o fluxo normal e não violarem as condições do serviço.

### 1.2. Arquitectura notebook-first

A primeira versão deve ser utilizada principalmente dentro do notebook do Google Colab. O utilizador abre o notebook, executa as secções e interage com os controlos apresentados pelo próprio Colab.

A interface deve ser nossa no sentido funcional e visual possível dentro do notebook, mas não deve tentar transformar o runtime gratuito num servidor remoto permanente.

### 1.3. Proibições explícitas no MVP

Não implementar:

- Gradio, Streamlit ou uma aplicação Web externa como interface principal;
- FastAPI, Flask ou outro servidor HTTP exposto para servir o chat;
- ngrok, Cloudflare Tunnel, LocalTunnel ou túneis equivalentes;
- SSH, desktop remoto ou controlo remoto do runtime;
- scripts para manter a GPU ou a sessão artificialmente activa;
- rotação de contas ou qualquer mecanismo para contornar limites de utilização;
- distribuição de tarefas por runtimes/contas para contornar limites;
- API pública, endpoint de inferência permanente ou aplicação Android ligada ao runtime gratuito;
- armazenamento obrigatório dos pesos no Google Drive;
- serviços pagos ou dependências que exijam cartão de pagamento;
- mecanismos de ocultação de consumo, actividade ou processos.

Estas exclusões são parte do desenho do produto, não tarefas adiadas para uma implementação alternativa no MVP.

### 1.4. Não prometer recursos que o Colab não garante

A GPU pode não estar disponível. O tipo de GPU, a RAM, o disco temporário, os limites de uso e a duração da sessão podem variar. O sistema tem de detectar o ambiente real em cada sessão, e não assumir um tipo de hardware fixo.

O diagnóstico pode apresentar uma estimativa, nunca uma garantia de execução. Os testes devem distinguir claramente:

- verificação executada localmente no ambiente de desenvolvimento;
- teste de notebook estático;
- teste num runtime Colab real;
- teste com CPU;
- teste com GPU, indicando o modelo de GPU detectado.

---

## 2. Fase 0 — Inspecção do repositório e preparação

**Objectivo:** conhecer o estado real do GitHub antes de começar a implementar.

### 2.1. Inspecção obrigatória

Antes de editar qualquer ficheiro:

1. Confirmar o URL e o nome do repositório através do `origin` existente.
2. Verificar o branch actual, estado do working tree e commits recentes.
3. Listar a estrutura de pastas e identificar a linguagem, ferramentas e convenções já utilizadas.
4. Verificar `README.md`, `.gitignore`, licença, ficheiros de dependências e workflows existentes.
5. Procurar notebooks, código Python, testes e documentação que possam ser reutilizados.
6. Confirmar que os dois documentos de referência estão disponíveis no repositório.
7. Identificar alterações não relacionadas com esta tarefa e preservá-las.
8. Confirmar se já existe uma arquitectura ou implementação parcial do Pocket AI Cloud.

Não substituas o conteúdo de ficheiros existentes só para impor a estrutura sugerida neste plano.

### 2.2. Relatório inicial

Criar ou actualizar `docs/IMPLEMENTATION_STATUS.md` com:

- data da inspecção;
- branch de trabalho;
- estrutura existente relevante;
- componentes já existentes que serão reutilizados;
- riscos ou bloqueios detectados;
- plano de implementação adaptado ao repositório;
- lista inicial de fases e estado `PENDING`.

Se o repositório tiver convenções próprias, regista-as e segue-as.

### 2.3. Git e preservação do trabalho

- Criar um branch de trabalho com nome claro, por exemplo `feat/pocket-ai-cloud-mvp`, salvo se o repositório já tiver uma convenção diferente.
- Não fazer commits directamente em `main`/`master`, salvo se o ambiente de execução não permitir branches e isso for documentado.
- Não apagar branches, tags, issues ou ficheiros alheios à tarefa.
- Não fazer force-push.
- Fazer commits pequenos, com mensagens que indiquem a fase implementada.
- Se o ambiente permitir Pull Request, preparar um PR para revisão, sem o fundir automaticamente.

**Critério de aceitação da Fase 0:** existe um relatório inicial fiel ao estado real do repositório, um branch de trabalho seguro e um plano de execução adaptado sem perder alterações existentes.

---

## 3. Fase 1 — Definição da estrutura do projecto

**Objectivo:** separar o notebook de apresentação da lógica reutilizável do Pocket AI Core.

A estrutura abaixo é uma referência. Ajusta-a à estrutura existente, evitando pastas ou camadas vazias. Não cries módulos sem responsabilidade real.

```text
/
├── README.md
├── Pocket_AI_Cloud_Proposta_Free_First.md
├── Pocket_AI_Cloud_Plano_Implementacao_Muse.md
├── pyproject.toml                  # ou requirements.txt, conforme a solução escolhida
├── requirements-colab.txt          # apenas se a separação for necessária
├── .gitignore
├── notebooks/
│   └── pocket_ai_cloud.ipynb
├── src/
│   └── pocket_ai_cloud/
│       ├── __init__.py
│       ├── config.py
│       ├── diagnostics/
│       │   ├── __init__.py
│       │   ├── runtime.py
│       │   ├── memory.py
│       │   └── gpu.py
│       ├── models/
│       │   ├── __init__.py
│       │   ├── huggingface.py
│       │   ├── metadata.py
│       │   ├── files.py
│       │   └── preflight.py
│       ├── backends/
│       │   ├── __init__.py
│       │   ├── base.py
│       │   └── llama_cpp.py
│       ├── chat/
│       │   ├── __init__.py
│       │   ├── engine.py
│       │   └── conversation.py
│       ├── benchmarks/
│       │   ├── __init__.py
│       │   └── runner.py
│       ├── storage/
│       │   ├── __init__.py
│       │   └── exporters.py
│       ├── ui/
│       │   ├── __init__.py
│       │   └── colab.py
│       └── utils/
│           ├── __init__.py
│           ├── errors.py
│           └── logging.py
├── tests/
│   ├── unit/
│   ├── integration/
│   └── fixtures/
└── docs/
    ├── ARCHITECTURE.md
    ├── TEST_PLAN.md
    ├── DECISIONS.md
    └── IMPLEMENTATION_STATUS.md
```

### 3.1. Responsabilidades dos módulos

| Módulo | Responsabilidade | Não deve fazer |
|---|---|---|
| `config.py` | Valores por defeito, caminhos e configuração validada | Guardar tokens ou segredos |
| `diagnostics/` | Detectar runtime, CPU, RAM, GPU/VRAM e disco | Instalar dependências ou alterar o runtime |
| `models/huggingface.py` | Consultar repositórios e listar ficheiros | Executar código do repositório remoto |
| `models/metadata.py` | Normalizar metadados conhecidos | Inventar licenças ou formatos |
| `models/files.py` | Descarregar ficheiros seleccionados e verificar integridade disponível | Fazer downloads sem consentimento |
| `models/preflight.py` | Estimar requisitos e emitir avisos | Garantir compatibilidade sem teste |
| `backends/base.py` | Definir interface comum do backend | Conhecer detalhes da interface do notebook |
| `backends/llama_cpp.py` | Adaptar llama.cpp ao contrato comum | Gerir histórico ou interface visual |
| `chat/` | Preparar pedidos, manter conversa em memória e chamar backend | Expor uma API HTTP |
| `benchmarks/` | Medir tempos e métricas observáveis | Comparar execuções sem registar as condições |
| `storage/` | Exportar JSON/Markdown e configurações | Guardar credenciais |
| `ui/colab.py` | Construir controlos e apresentar estados no notebook | Iniciar servidor Web externo |
| `utils/` | Erros e logging sem segredos | Ocultar erros ou dados de diagnóstico |

### 3.2. Simplicidade obrigatória

- Não implementar arquitectura de microserviços.
- Não introduzir base de dados se JSON/Markdown forem suficientes para o MVP.
- Não criar sistema de plugins genérico antes de existir um segundo backend real.
- Não criar classes ou interfaces apenas por antecipação.
- Manter dependências pequenas e explicar cada dependência nova.
- Preferir funções simples e testáveis, com tipos e docstrings onde acrescentem clareza.

### 3.3. Configuração e importação em Colab

Como o notebook será aberto a partir do GitHub, o runtime precisa de acesso ao código Python do repositório.

Implementar uma célula inicial de bootstrap que:

1. Detecte se está a correr num ambiente Colab.
2. Defina o caminho de trabalho no runtime, sem assumir que existe de uma sessão anterior.
3. Obtenha o código do repositório de forma explícita e reproduzível, usando o URL real do `origin` ou uma configuração documentada.
4. Evite clonar repetidamente se o código já estiver presente na sessão e na versão esperada.
5. Coloque o pacote no caminho de importação ou instale-o em modo editável, consoante a solução escolhida.
6. Apresente a versão/commit do código carregado.
7. Falhe com uma mensagem accionável se não conseguir obter o código.

Não guardar tokens de GitHub no notebook. Para o MVP, assumir repositório público ou acessível pela sessão autenticada do próprio Colab. Se for privado e exigir um token manual, explicar a limitação e não persistir o segredo.

**Critério de aceitação da Fase 1:** o notebook importa o pacote a partir do repositório, a estrutura está documentada e os módulos têm responsabilidades distintas.

---

## 4. Fase 2 — Diagnóstico do runtime

**Objectivo:** saber com que recursos o Colab realmente iniciou antes de instalar um backend ou descarregar modelos.

### 4.1. Dados a detectar

Implementar uma função central, por exemplo `collect_runtime_diagnostics()`, que devolva um objecto estruturado com:

- estado de execução em Colab, quando detectável;
- sistema operativo e versão;
- versão de Python;
- arquitectura do processador;
- nome/modelo do CPU, se acessível;
- número de processadores lógicos;
- RAM total, disponível e utilizada, quando acessível;
- espaço total e livre no disco temporário;
- existência de GPU;
- nome e memória total/livre da GPU, quando acessível;
- versão CUDA/driver, quando detectável;
- disponibilidade de bibliotecas necessárias;
- avisos sobre informação não detectável.

### 4.2. Estratégia de detecção

Utilizar primeiro interfaces nativas e ferramentas já presentes no runtime. Bibliotecas opcionais, como `psutil`, podem complementar os dados, mas a ausência delas não deve fazer o diagnóstico falhar.

Para GPU NVIDIA:

- verificar se `nvidia-smi` existe e responde;
- consultar o dispositivo e a memória, se disponível;
- verificar CUDA através do mecanismo do backend apenas quando esse backend estiver instalado;
- não interpretar a presença de `nvidia-smi` como prova de que o llama.cpp está a usar GPU.

Para CPU e RAM:

- recorrer a `platform`, `os`, `shutil` e interfaces do sistema;
- usar `psutil` apenas se fizer sentido e estiver disponível;
- separar valor não detectado de valor igual a zero.

### 4.3. Estados normalizados

O diagnóstico deve devolver dados consumíveis pela UI, sem obrigar a interface a interpretar texto livre. Exemplos de estados:

- `GPU_DETECTED`;
- `GPU_NOT_AVAILABLE`;
- `GPU_INFORMATION_UNAVAILABLE`;
- `RAM_INFORMATION_UNAVAILABLE`;
- `DISK_SPACE_LOW`;
- `RUNTIME_NOT_COLAB`;
- `DIAGNOSTICS_PARTIAL`.

### 4.4. Não alterar o ambiente no diagnóstico

O botão **Verificar ambiente** deve ser seguro e não destrutivo. Não deve instalar pacotes, descarregar modelos, montar Drive ou alterar opções do runtime.

### 4.5. Testes

Criar testes com dados simulados para:

- runtime com CPU e sem GPU;
- runtime com GPU NVIDIA;
- falha de `nvidia-smi`;
- ausência de `psutil`;
- RAM parcialmente detectável;
- disco temporário insuficiente;
- sistema sem dados completos.

**Critério de aceitação da Fase 2:** o diagnóstico apresenta informação real disponível, sinaliza dados desconhecidos e nunca falha apenas porque não existe GPU.

---

## 5. Fase 3 — Catálogo e selecção de modelos do Hugging Face

**Objectivo:** permitir encontrar um modelo público e escolher o ficheiro certo antes de fazer download.

### 5.1. Âmbito inicial

O MVP deve privilegiar repositórios públicos que disponibilizem modelos GGUF. Não é necessário suportar todos os formatos de modelos na primeira versão.

O utilizador deve poder introduzir um identificador no formato `autor/nome-do-repositorio`. O sistema deve validar a estrutura e consultar os metadados através de uma biblioteca/API oficial do Hugging Face, ou método documentado equivalente.

### 5.2. Informação a apresentar

Quando os dados estiverem disponíveis, apresentar:

- identificador do repositório;
- nome do repositório;
- autor/organização;
- ficheiros GGUF disponíveis;
- tamanho de cada ficheiro;
- nome da quantização inferida do nome do ficheiro, claramente identificada como inferência;
- licença declarada pelo repositório/model card, ou `Não identificada`;
- data de modificação, se disponibilizada;
- ligação para a página original no Hugging Face;
- eventuais avisos de acesso, ficheiro gated ou metadados incompletos.

Não afirmar que a licença foi validada juridicamente. Mostrar a informação publicada no repositório e recomendar que o utilizador confirme os termos antes de utilizar ou redistribuir o modelo.

### 5.3. Selecção de ficheiros

- Listar os ficheiros encontrados e permitir selecção explícita.
- Não escolher automaticamente o maior ficheiro nem assumir que Q4 é sempre a melhor opção.
- Se existir apenas um ficheiro suportado, seleccioná-lo mas apresentar o nome e pedir confirmação antes do download.
- Rejeitar ficheiros que não correspondam ao formato suportado pelo backend activo.
- Não tentar interpretar ou executar ficheiros de código existentes no repositório.

### 5.4. Metadados incompletos

Repositórios comunitários podem não declarar licença, tamanho ou informação suficiente. O sistema deve mostrar `Desconhecido` em vez de preencher com suposições.

### 5.5. Testes

Cobrir:

- identificador válido;
- identificador malformado;
- repositório inexistente;
- repositório sem GGUF;
- repositório com múltiplos GGUF;
- ausência de licença;
- erro de rede/limite de pedidos;
- repositório que exige autenticação;
- ficheiro de grande dimensão.

Os testes unitários não devem depender de acesso à Internet. Usar fixtures/mocks. Manter um teste manual separado para consultar um repositório público real.

**Critério de aceitação da Fase 3:** o utilizador consegue pesquisar um repositório, ver os ficheiros/metadados e seleccionar um ficheiro sem começar automaticamente a descarregar.

---

## 6. Fase 4 — Pré-verificação de recursos e download controlado

**Objectivo:** prevenir downloads inúteis ou tentativas de carga claramente incompatíveis com o runtime actual.

### 6.1. Pré-verificação antes do download

Antes de descarregar, apresentar:

- nome do ficheiro seleccionado;
- tamanho publicado, quando disponível;
- espaço livre no disco temporário;
- RAM disponível;
- VRAM disponível, quando aplicável;
- backend que será utilizado;
- aviso de que o tamanho do ficheiro não é igual à memória total necessária durante a inferência;
- estimativa conservadora, se tecnicamente justificável, com explicação das incertezas.

A pré-verificação deve distinguir:

- `LIKELY_FITS` — recursos detectados parecem adequados, mas não garantem execução;
- `UNCERTAIN` — informação insuficiente ou recursos próximos do limite;
- `NOT_RECOMMENDED` — recursos claramente insuficientes para o caminho de execução escolhido.

Se a informação essencial não estiver disponível, usar `UNCERTAIN`, nunca `LIKELY_FITS` por defeito.

### 6.2. Estimativa de memória

Não usar apenas o número total de parâmetros nem os parâmetros activos por token para estimar a memória. Para GGUF, considerar pelo menos:

- tamanho do ficheiro de pesos;
- contexto solicitado;
- memória adicional do backend;
- cache KV e buffers, conforme os dados disponíveis;
- quantidade de pesos colocados na GPU, quando houver offload;
- memória já ocupada pelo runtime.

Se não existir modelo de cálculo suficientemente fiável, implementar verificações conservadoras e apresentar a estimativa como aproximada. A primeira versão não deve inventar uma fórmula universal de compatibilidade.

### 6.3. Download

O download só começa depois de o utilizador confirmar a selecção.

Requisitos:

- descarregar apenas o ficheiro escolhido;
- utilizar a cache do Hugging Face quando for apropriado;
- mostrar progresso ou estado do download;
- suportar retoma quando a biblioteca o permitir;
- verificar que o ficheiro existe e tem tamanho coerente com a informação remota, quando disponível;
- detectar interrupção, falta de espaço e falha de rede;
- não descarregar automaticamente ficheiros auxiliares ou repositórios inteiros;
- permitir cancelar antes de iniciar uma nova operação destrutiva;
- nunca imprimir tokens de autenticação ou cabeçalhos privados.

Por defeito, guardar os pesos no disco temporário do runtime, não no Google Drive. Informar que os pesos podem desaparecer quando o runtime for reiniciado.

### 6.4. Segurança no download

- Aceitar identificadores de repositório e caminhos de ficheiro validados, não comandos shell fornecidos pelo utilizador.
- Não interpolar input externo em comandos de shell.
- Preferir chamadas de biblioteca com argumentos estruturados.
- Se for necessário chamar subprocessos, usar listas de argumentos e `shell=False`.
- Não executar scripts de instalação ou código Python descarregado de repositórios de modelos.

### 6.5. Testes

Simular download concluído, interrupção, ficheiro parcial, falta de espaço, erro HTTP, repositório privado e metadados divergentes.

**Critério de aceitação da Fase 4:** o download é explícito, selectivo, validado e interrompe-se com mensagens úteis quando não existem recursos suficientes.

---

## 7. Fase 5 — Backend de inferência GGUF

**Objectivo:** executar um modelo dentro do runtime do Colab, sem serviços externos.

### 7.1. Contrato do backend

Definir uma interface pequena, por exemplo:

- `check_availability()` — indica se o backend e as dependências estão disponíveis;
- `load_model(path, config)` — carrega um ficheiro local;
- `generate(messages, generation_config)` — produz resposta ou chunks quando suportado;
- `unload_model()` — liberta referências e recursos;
- `get_runtime_info()` — apresenta dispositivo/modo detectado;
- `is_loaded()` — informa se existe modelo carregado.

A interface deve ser simples e suficiente para o MVP. Não criar um sistema genérico de plugins.

### 7.2. Backend inicial

Avaliar `llama.cpp` como primeira opção para GGUF. A escolha exacta entre binário/CLI, `llama-cpp-python` ou outra integração deve ser feita após uma prova de viabilidade no runtime Colab disponível.

A decisão deve considerar:

- compatibilidade com a versão Python do Colab;
- facilidade e reprodutibilidade de instalação;
- capacidade CPU;
- aceleração CUDA apenas se detectada e validada;
- tamanho e tempo de instalação;
- estabilidade da API;
- possibilidade de carregar e descarregar modelos;
- qualidade dos erros e diagnósticos.

Não assumir que instalar uma versão CUDA é simples ou que a GPU seleccionada será sempre NVIDIA de determinado modelo. Registar versão do driver, runtime, biblioteca e método de instalação que foram realmente testados.

### 7.3. Estratégia de instalação

- Implementar instalação sob demanda, apenas quando o utilizador escolher executar um GGUF.
- Não instalar dependências pesadas no arranque do notebook se o utilizador ainda só pretende consultar o catálogo.
- Preferir versões fixadas e reprodutíveis, verificando compatibilidade com o Python do Colab.
- Separar a instalação CPU da opção GPU, evitando instalar pacotes incompatíveis com o runtime detectado.
- Se a variante GPU falhar, explicar a falha e oferecer o caminho CPU quando este ainda for viável.
- Nunca apresentar CPU como fallback rápido garantido.

A compilação a partir do código-fonte só deve ser usada se não houver alternativa reproduzível e se o custo de tempo/RAM de compilação tiver sido medido. Não a introduzir sem necessidade.

### 7.4. Carregamento e descarga

Antes do carregamento:

- confirmar que o ficheiro foi descarregado e validado;
- verificar se outro modelo já está carregado;
- libertar o modelo anterior mediante confirmação, se necessário;
- validar parâmetros de contexto e geração;
- mostrar os avisos de pré-verificação.

Durante o carregamento:

- capturar erros de memória e incompatibilidade;
- não deixar o notebook numa situação em que aparenta estar pronto quando o modelo falhou;
- apresentar estado `LOADING`, `READY` ou `FAILED`.

Ao descarregar:

- libertar objectos e buffers do backend;
- executar recolha de lixo quando necessário;
- libertar cache CUDA apenas se suportado e seguro;
- actualizar o estado da interface;
- não apagar automaticamente o ficheiro de pesos, salvo opção explícita.

### 7.5. Prova CPU e GPU

A primeira prova deve validar o backend CPU com um modelo pequeno e público, compatível com os recursos detectados. Depois, se existir GPU no runtime, executar uma prova separada de aceleração e confirmar pelo backend/monitorização que a GPU está realmente a ser usada.

Um runtime GPU sem utilização efectiva da GPU não conta como teste GPU concluído.

### 7.6. Testes

- backend indisponível;
- dependência incompatível;
- ficheiro GGUF inválido;
- modelo que excede a memória;
- erro durante o carregamento;
- geração normal;
- geração com contexto curto e longo dentro de limites testáveis;
- descarga seguida de novo carregamento;
- execução sem GPU;
- execução com GPU detectada, se disponível.

**Critério de aceitação da Fase 5:** pelo menos um modelo GGUF pequeno carrega e gera texto no Colab real, sem API externa ou servidor Web. O relatório deve dizer expressamente se o teste foi CPU ou GPU.

---

## 8. Fase 6 — Chat integrado no notebook

**Objectivo:** oferecer uma experiência de conversa utilizável, sem obrigar o utilizador a escrever código.

### 8.1. Interface

A interface deve usar os controlos suportados pelo próprio Colab/Jupyter, privilegiando formulários Colab e os widgets Jupyter fundamentais que forem confirmados como compatíveis.

Componentes mínimos:

- indicador do estado do runtime;
- modelo actualmente carregado;
- área para escrever uma mensagem;
- controlo para enviar;
- área de resposta;
- botão/opção para limpar a conversa actual;
- parâmetros básicos de geração com valores por defeito seguros;
- opção para descarregar/exportar a conversa;
- mensagens claras para modelo não carregado ou runtime interrompido.

### 8.2. Compatibilidade móvel

O utilizador pode abrir o notebook através do navegador Android. Por isso:

- evitar layouts com muitas colunas;
- usar rótulos curtos e claros;
- preferir uma coluna em ecrãs estreitos;
- não depender de arrastar elementos;
- garantir que os campos principais são utilizáveis por toque;
- não usar fontes ou elementos tão pequenos que impeçam a leitura;
- oferecer um modo simples com `input()`/células padrão caso um widget não funcione no browser móvel.

Não declarar compatibilidade móvel perfeita sem teste num dispositivo real. Registar exactamente o que foi testado.

### 8.3. Fluxo de uma conversa

1. O utilizador carrega o modelo.
2. A UI confirma que o backend está `READY`.
3. O utilizador escreve uma pergunta.
4. O sistema valida que a mensagem não está vazia.
5. O motor recebe o histórico da conversa e a mensagem actual.
6. A resposta é apresentada no output do notebook.
7. O tempo e as métricas observáveis são registados na sessão.
8. O histórico é mantido em memória enquanto o runtime existir.

### 8.4. Parâmetros

Expor inicialmente apenas os parâmetros realmente suportados pelo backend, por exemplo:

- temperatura;
- máximo de tokens de saída;
- tamanho de contexto, definido antes do carregamento;
- top-p ou outro parâmetro apenas se a integração o suportar.

Não mostrar controlos que não façam efeito. Validar valores e limitar intervalos. Explicar que os parâmetros podem ter comportamento diferente consoante o modelo.

### 8.5. Estado da conversa

Manter o histórico em memória de forma clara. Separar mensagens de sistema, utilizador e assistente se o backend aceitar esse formato. Não inventar mensagens de sistema silenciosas nem alterar o conteúdo original da pergunta.

O botão limpar conversa deve limpar o estado da conversa, não descarregar o modelo. A descarga do modelo deve ser uma acção separada.

### 8.6. Testes

- tentativa de enviar sem modelo;
- mensagem vazia;
- resposta normal;
- erro de geração;
- limpar conversa;
- exportar conversa;
- UI depois de descarregar o modelo;
- execução de células fora de ordem;
- fallback sem widgets.

**Critério de aceitação da Fase 6:** o utilizador consegue seleccionar, carregar, conversar e limpar a conversa dentro do notebook, sem escrever comandos Python.

---

## 9. Fase 7 — Benchmark e medição de desempenho

**Objectivo:** produzir números úteis sem criar comparações enganosas.

### 9.1. Métricas do MVP

Medir quando tecnicamente possível:

- tempo de download;
- tempo de carregamento do modelo;
- tempo até ao primeiro token, se o backend expuser a métrica;
- tempo total de geração;
- número de tokens gerados, se disponível;
- tokens por segundo, quando o cálculo for suportado;
- RAM antes/depois da carga e depois da geração;
- VRAM antes/depois, quando detectável;
- estado de CPU/GPU e backend utilizado.

### 9.2. Condições de teste

Cada execução deve guardar:

- modelo e ficheiro exacto;
- quantização, se identificável;
- backend e versão;
- CPU/GPU detectada;
- contexto e parâmetros de geração;
- prompt de teste ou identificador do cenário;
- timestamp;
- resultado e avisos;
- indicação de falha, interrupção ou conclusão.

Não comparar resultados de hardware diferente como se fossem equivalentes. Não afirmar uma velocidade média universal com base numa única execução.

### 9.3. Cenários de benchmark

Criar um cenário curto e repetível com prompt fixo. Se possível, adicionar um segundo cenário um pouco maior. Evitar prompts com dados pessoais.

### 9.4. Exportação

Permitir exportar resultados em JSON e CSV ou Markdown. Manter apenas campos necessários; não incluir tokens, credenciais ou valores de ambiente que possam revelar segredos.

**Critério de aceitação da Fase 7:** é possível executar um benchmark repetível e exportar o resultado com informação suficiente para interpretar as condições do teste.

---

## 10. Fase 8 — Histórico, configurações e persistência opcional

**Objectivo:** preservar o que é importante sem depender da vida útil da VM.

### 10.1. Dados a guardar

- identificador do repositório e nome do ficheiro do modelo;
- configurações de carregamento e geração;
- conversas que o utilizador escolher exportar;
- resultados de benchmark;
- versão do Pocket AI Cloud usada no teste.

### 10.2. Dados que não devem ser guardados

- tokens de Colab ou Hugging Face;
- cookies de sessão;
- credenciais Google;
- cabeçalhos de autorização;
- palavras-passe;
- conteúdo privado sem pedido explícito do utilizador.

### 10.3. Exportação inicial

Implementar primeiro exportação directa para ficheiros:

- conversa `.md`;
- conversa `.json`;
- resultados `.json` e, se simples, `.csv`;
- configuração do modelo `.json`.

O utilizador escolhe quando exportar. A exportação deve indicar claramente onde o ficheiro foi criado e como descarregá-lo.

### 10.4. Google Drive opcional

A montagem de Drive não é necessária para o MVP. Se for implementada, tem de:

- ser iniciada apenas após acção explícita do utilizador;
- explicar os acessos solicitados;
- guardar apenas configurações e exportações pequenas por defeito;
- nunca guardar tokens de acesso no repositório ou nos logs;
- não armazenar pesos automaticamente;
- funcionar sem Drive quando o utilizador recusar.

Não fazer do Drive uma dependência obrigatória.

**Critério de aceitação da Fase 8:** configurações e resultados podem ser exportados, e uma nova sessão pode recomeçar sem tentar recuperar a RAM ou o disco temporário da sessão anterior.

---

## 11. Fase 9 — Robustez, segurança e recuperação

**Objectivo:** tratar as falhas previsíveis e proteger os dados do utilizador.

### 11.1. Erros que devem ter tratamento específico

- Colab sem GPU;
- indisponibilidade temporária de GPU;
- pouca RAM;
- pouco espaço em disco;
- falta de rede;
- Hugging Face fora de serviço ou a limitar pedidos;
- repositório inexistente;
- ficheiro removido ou alterado;
- modelo incompatível;
- instalação do backend falhada;
- modelo demasiado grande;
- runtime reiniciado;
- célula executada fora de ordem;
- tentativa de usar chat sem modelo carregado.

Cada mensagem de erro deve dizer:

1. O que aconteceu.
2. Em que etapa.
3. Se os dados ou ficheiros existentes foram preservados.
4. Qual é a acção segura seguinte.

Não mostrar tracebacks completos ao utilizador normal, mas permitir modo de diagnóstico para exportar informação técnica sem segredos.

### 11.2. Segurança de dependências e execução

- Fixar versões de dependências críticas depois de testadas.
- Evitar pacotes desnecessários ou abandonados.
- Não executar código obtido de model cards ou repositórios de modelos.
- Não aceitar comandos shell livres na interface.
- Validar caminhos e nomes de ficheiros.
- Usar `subprocess` com `shell=False` e argumentos separados quando necessário.
- Redigir logs para não incluir tokens, cookies ou cabeçalhos sensíveis.
- Não guardar segredos em `.ipynb`, README, ficheiros de teste ou screenshots.
- Actualizar `.gitignore` para caches, modelos, ficheiros exportados locais e credenciais.

### 11.3. Recuperação de sessão

Ao começar uma nova sessão:

- detectar que não existe modelo em memória;
- voltar a executar o diagnóstico;
- verificar se o código do projecto está disponível;
- explicar que os pesos temporários podem ter desaparecido;
- apresentar configurações guardadas/exportadas, se o utilizador as fornecer;
- nunca fingir que a sessão anterior está activa.

### 11.4. Testes de falha

Criar uma checklist de testes manuais para interrupção do runtime, falha de download, falta de espaço, modelo incompatível e indisponibilidade de GPU.

**Critério de aceitação da Fase 9:** falhas previsíveis produzem estados claros e não deixam o sistema a indicar falsamente que está pronto.

---

## 12. Fase 10 — Notebook final e experiência de utilização

**Objectivo:** fazer com que o notebook seja a porta de entrada simples do projecto.

### 12.1. Ordem recomendada das secções do notebook

O notebook deve conter secções curtas e numeradas:

1. **Bem-vindo ao Pocket AI Cloud** — propósito, limitações e regras de utilização.
2. **Preparar o projecto** — obter o código e verificar dependências mínimas.
3. **Diagnóstico do runtime** — CPU, RAM, GPU e disco.
4. **Escolher modelo** — repositório, ficheiro, licença e tamanho.
5. **Verificar compatibilidade** — estimativa e avisos.
6. **Instalar/preparar motor** — apenas depois de escolher um modelo.
7. **Carregar modelo** — estado e mensagens de erro.
8. **Conversar** — chat dentro do notebook.
9. **Benchmark** — executar teste opcional.
10. **Exportar** — conversa, configuração e resultados.
11. **Descarregar/encerrar** — libertar o modelo e explicar o fim da sessão.
12. **Ajuda e resolução de problemas** — erros comuns e recuperação.

### 12.2. Requisitos de qualidade do notebook

- Títulos claros em português.
- Separar explicações de células executáveis.
- Não deixar saídas de testes ou tokens no notebook versionado.
- Não exigir que o utilizador edite variáveis em várias células para uma tarefa normal.
- Ter um fluxo recomendado do início ao fim.
- Permitir executar secções opcionais sem executar benchmarks.
- Indicar quando uma célula demora ou descarrega ficheiros grandes.
- Incluir avisos antes de downloads significativos.
- Manter compatibilidade com o formato `.ipynb` válido.
- Validar o JSON interno do notebook e executar testes estáticos nas células Python quando possível.

### 12.3. Acesso através do GitHub

Actualizar o README com:

- descrição curta;
- badge/link **Open in Colab**, construído a partir do URL real do repositório e do caminho real do notebook;
- instruções para abrir e executar;
- aviso de que a GPU é variável e não garantida;
- aviso de que o runtime é temporário;
- ligação para a proposta e o plano de implementação;
- estado real do projecto (MVP, experimental ou validado).

Não publicar links com proprietário, branch ou nome de ficheiro inventados. Confirmar todos os destinos antes de os adicionar.

**Critério de aceitação da Fase 10:** um novo utilizador consegue abrir o notebook a partir do README, compreender as limitações e seguir o fluxo principal sem precisar de consultar o código-fonte.

---

## 13. Fase 11 — Testes finais e validação no Colab

**Objectivo:** produzir uma evidência verificável de que o MVP funciona no ambiente alvo.

### 13.1. Testes locais / automatizados

Executar, conforme as ferramentas existentes:

- testes unitários;
- testes de integração com dependências simuladas;
- lint e verificação de formato, se configurados;
- validação do notebook `.ipynb`;
- importação do pacote;
- verificação de dependências e conflitos;
- pesquisa por segredos acidentais;
- verificação de links internos e de documentação.

Os testes locais não substituem o teste real no Colab.

### 13.2. Testes manuais no Colab

Criar `docs/COLAB_ACCEPTANCE_TEST.md` com passos exactos para o utilizador executar. O teste manual deve abranger:

1. Abrir o notebook através do README/GitHub.
2. Confirmar que o runtime inicia.
3. Executar bootstrap do projecto.
4. Executar diagnóstico.
5. Registar se o runtime tem CPU ou GPU e os recursos observados.
6. Consultar um repositório público de modelo de teste.
7. Seleccionar um ficheiro GGUF pequeno.
8. Confirmar tamanho, licença publicada e espaço livre.
9. Fazer download.
10. Instalar/preparar o backend.
11. Carregar o modelo.
12. Enviar uma pergunta simples.
13. Confirmar resposta e métricas.
14. Descarregar o modelo.
15. Exportar a conversa ou benchmark.
16. Reiniciar o runtime e confirmar que o notebook explica correctamente a recuperação.

Não fixar o teste a uma GPU específica. Se não existir GPU, concluir o teste CPU e registar que a parte GPU ficou `NOT_TESTED`.

### 13.3. Estados de validação

Cada caso deve ter um de quatro estados:

- `PASS` — executado e passou;
- `FAIL` — executado e falhou;
- `NOT_TESTED` — não foi executado;
- `BLOCKED` — não pôde ser executado por motivo externo identificável.

Nunca marcar `NOT_TESTED` como `PASS`.

### 13.4. Critérios globais do MVP

O MVP só pode ser declarado entregue quando:

- o notebook abre e é válido;
- a importação do Pocket AI Core funciona;
- o diagnóstico funciona com e sem GPU;
- a consulta e selecção de modelos funciona;
- o sistema mostra tamanho/licença/limitações quando disponíveis;
- há pré-verificação antes de download e carregamento;
- um modelo GGUF pequeno gera uma resposta num Colab real;
- o chat permanece dentro do notebook;
- benchmark e exportação funcionam;
- falhas comuns são tratadas;
- a documentação está actualizada;
- não existem serviços pagos ou mecanismos proibidos no caminho normal.

Se a validação real no Colab não for possível durante a implementação, entregar o código e testes locais, mas declarar o MVP como `IMPLEMENTED — COLAB VALIDATION PENDING`, não como totalmente validado.

---

## 14. Fases posteriores — Não bloquear o MVP

As seguintes possibilidades podem ser investigadas depois de o MVP estar funcional. Não devem atrasar a primeira entrega.

### 14.1. API oficial do Colab

A Google disponibiliza uma API para gerir runtimes Colab, incluindo operações de criação, listagem, consulta e eliminação, além de informações de ligação ao runtime. A documentação descreve dados de ligação com token de proxy temporário e prazo de expiração.

No entanto, a existência dessa API não significa que a utilização de uma aplicação externa como interface principal seja autorizada no Colab gratuito. Antes de qualquer integração, verificar:

- elegibilidade real da conta e do tipo de runtime;
- permissões e autenticação requeridas;
- condições aplicáveis ao plano gratuito;
- validade e tratamento seguro dos tokens temporários;
- se o padrão de utilização continua dentro das regras da Google.

Não usar a API no MVP. Não guardar `connectionInfo.token`, URL autenticado ou credenciais em ficheiros, outputs, logs ou commits.

### 14.2. Outros fornecedores gratuitos

Uma arquitectura de backend extensível pode, no futuro, permitir comparar outros ambientes gratuitos. Só implementar um fornecedor depois de verificar os seus termos, limites, método de autenticação e custos. Não incluir contas múltiplas ou rotação para ultrapassar quotas.

### 14.3. Aplicação Android ou interface externa

Uma aplicação independente poderá ser considerada apenas quando existir um backend que autorize explicitamente esse padrão de uso. Não usar o Colab gratuito como servidor oculto ou permanente para a aplicação.

### 14.4. Modelos maiores

Modelos como Qwen 35B A3B podem ser investigados posteriormente. Primeiro recolher dados de hardware, tamanho real do GGUF, quantização, memória total necessária e resultados de testes. Os parâmetros activos por token não representam o total de pesos que precisam de estar residentes ou acessíveis.

---

## 15. Documentação obrigatória no repositório

O Muse deve manter estes documentos actualizados durante a implementação:

| Ficheiro | Conteúdo obrigatório |
|---|---|
| `README.md` | Apresentação, estado, link Colab, instalação/uso, limitações e suporte |
| `docs/ARCHITECTURE.md` | Diagrama e responsabilidade dos módulos reais |
| `docs/DECISIONS.md` | Decisões técnicas, alternativas consideradas e motivos |
| `docs/TEST_PLAN.md` | Testes automatizados e manuais |
| `docs/COLAB_ACCEPTANCE_TEST.md` | Passos para validar no Colab real |
| `docs/IMPLEMENTATION_STATUS.md` | Progresso por fase, bloqueios, evidências e estado real |
| `CHANGELOG.md` | Alterações visíveis por versão/fase, se o projecto usar changelog |

Não criar documentos vazios. Cada ficheiro tem de conter informação real e manter correspondência com o código implementado.

### 15.1. Registo de decisões

Para cada decisão com impacto, registar:

- problema;
- decisão adoptada;
- alternativas consideradas;
- razão da escolha;
- limitações conhecidas;
- data e fase.

Exemplos: escolha do backend GGUF, método de instalação CUDA, mecanismo de descoberta de ficheiros Hugging Face, uso ou não de `ipywidgets`, persistência opcional no Drive.

---

## 16. Gestão de progresso e commits

Usar os estados seguintes em `docs/IMPLEMENTATION_STATUS.md`:

- `PENDING` — ainda não iniciada;
- `IN_PROGRESS` — em execução;
- `BLOCKED` — impedida por um bloqueio identificado;
- `IMPLEMENTED` — código concluído, ainda sem todas as validações;
- `VALIDATED` — critérios e testes correspondentes passaram;
- `NOT_APPLICABLE` — justificação registada.

Actualizar o estado após cada fase. Cada actualização deve indicar:

- o que foi implementado;
- ficheiros alterados;
- comandos de teste executados;
- resultados reais;
- o que não foi possível testar;
- riscos que permanecem;
- próximo passo.

Sugestão de commits:

1. `docs: add Pocket AI Cloud implementation baseline`
2. `feat: add Colab runtime diagnostics`
3. `feat: add Hugging Face GGUF model discovery`
4. `feat: add model preflight and controlled download`
5. `feat: add GGUF inference backend`
6. `feat: add notebook chat interface`
7. `feat: add benchmark and export tools`
8. `test: add Colab acceptance and recovery coverage`
9. `docs: finalize Pocket AI Cloud MVP guide`

Ajustar as mensagens ao padrão do repositório. Não criar commits apenas para gerar actividade; cada commit deve representar uma unidade coerente.

---

## 17. Relatório final obrigatório do Muse

Quando terminares, actualizar `docs/IMPLEMENTATION_STATUS.md` e entregar um relatório final com estas secções:

### A. Resumo da implementação

- O que ficou funcional.
- O que ficou parcialmente funcional.
- O que não foi implementado e porquê.

### B. Arquitectura entregue

- Estrutura real das pastas.
- Componentes implementados.
- Backend de inferência escolhido.
- Como o notebook obtém o código do repositório.

### C. Testes e evidências

Tabela com:

| Teste | Ambiente | Resultado | Evidência |
|---|---|---|---|
| Testes unitários | Local/CI | PASS/FAIL | comando e resumo |
| Notebook válido | Local | PASS/FAIL | validador utilizado |
| Runtime diagnóstico | Colab | PASS/FAIL/NOT_TESTED | dados observados |
| Modelo GGUF CPU | Colab | PASS/FAIL/NOT_TESTED | modelo e configuração |
| Modelo GGUF GPU | Colab | PASS/FAIL/NOT_TESTED | GPU real e resultado |
| Chat | Colab | PASS/FAIL/NOT_TESTED | cenário executado |
| Exportação | Colab | PASS/FAIL/NOT_TESTED | formato e ficheiro |

### D. Limitações conhecidas

Listar limitações reais, sem minimizar falhas ou transformar itens não testados em garantias.

### E. Como executar

Explicar o caminho mínimo para abrir o notebook e fazer o primeiro teste.

### F. Estado de entrega

Escolher exactamente um:

- `MVP VALIDATED` — critérios essenciais testados no Colab real;
- `IMPLEMENTED — COLAB VALIDATION PENDING` — código e testes locais concluídos, faltando teste real;
- `PARTIALLY IMPLEMENTED` — faltam componentes essenciais;
- `BLOCKED` — bloqueio externo impede a conclusão.

Incluir branch, commits e Pull Request, se existirem.

---

## 18. O que os revisores vão auditar depois

ChatGPT e Claude vão analisar a implementação terminada. Para facilitar uma revisão rigorosa, não escondas decisões nem dificuldades.

A auditoria posterior verificará:

1. Fidelidade à proposta Free-First.
2. Conformidade com as restrições do Colab gratuito.
3. Ausência de serviços pagos e de dependências obrigatórias externas.
4. Correcção do diagnóstico de CPU/RAM/GPU/disco.
5. Segurança da consulta e do download de modelos.
6. Correcção da pré-verificação de memória.
7. Qualidade e reprodutibilidade do backend GGUF.
8. Confirmação de utilização real da GPU quando alegada.
9. Funcionamento do chat no notebook.
10. Exportação e recuperação após perda do runtime.
11. Qualidade dos testes, mensagens de erro e documentação.
12. Ausência de segredos, tokens ou dados pessoais no repositório.

Não optimizes a implementação para parecer completa numa revisão superficial. Optimiza-a para ser simples, verdadeira, funcional e fácil de manter.

---

## 19. Checklist de arranque para o Muse

Antes de escrever código, confirma todos os pontos:

- [ ] Li integralmente `Pocket_AI_Cloud_Proposta_Free_First.md`.
- [ ] Li integralmente este plano.
- [ ] Inspeccionei a estrutura e o estado Git do repositório.
- [ ] Identifiquei e preservei alterações anteriores.
- [ ] Confirmei o branch de trabalho.
- [ ] Criei/actualizei `docs/IMPLEMENTATION_STATUS.md`.
- [ ] Registei os riscos e adaptações necessários.
- [ ] Confirmei que o MVP é notebook-first.
- [ ] Confirmei que não haverá servidor externo, túnel ou endpoint remoto no Colab gratuito.
- [ ] Defini como será feita a prova de viabilidade do backend GGUF.

## 20. Checklist de conclusão do MVP

- [ ] Notebook Colab válido e ligado ao repositório.
- [ ] Bootstrap reproduzível do código.
- [ ] Diagnóstico de runtime funcional.
- [ ] Catálogo/consulta de modelos públicos funcional.
- [ ] Selecção explícita de ficheiro GGUF.
- [ ] Metadados e licença apresentados sem inventar informação.
- [ ] Pré-verificação antes do download.
- [ ] Download controlado e verificável.
- [ ] Backend GGUF funcional para pelo menos um modelo pequeno.
- [ ] Chat dentro do próprio notebook.
- [ ] Benchmark básico.
- [ ] Exportação de conversa e resultados.
- [ ] Tratamento de falhas comuns.
- [ ] Testes automatizados executados.
- [ ] Testes Colab marcados com estados verdadeiros.
- [ ] README actualizado com link Open in Colab correcto.
- [ ] Documentação e decisões actualizadas.
- [ ] Relatório final do Muse entregue.

---

## 21. Referências técnicas oficiais

As referências abaixo devem ser consultadas novamente pelo Muse durante a implementação, porque as condições e APIs podem evoluir.

1. Google Colab — FAQ, recursos, limites e actividades restringidas:  
   https://research.google.com/colaboratory/faq.html
2. Google Colab — Formulários e widgets do notebook:  
   https://colab.research.google.com/notebooks/forms.ipynb
3. Google Colab API — referência REST:  
   https://developers.google.com/colab/api/reference/rest
4. Google Colab API — recurso Runtime e informações de ligação:  
   https://developers.google.com/colab/api/reference/rest/v1beta/runtimes
5. Google Colab — abrir notebooks a partir do GitHub:  
   https://colab.research.google.com/
6. Hugging Face Hub — documentação oficial:  
   https://huggingface.co/docs/huggingface_hub/index
7. llama.cpp — repositório e documentação do projecto:  
   https://github.com/ggml-org/llama.cpp
8. llama-cpp-python — documentação e instalação, caso seja a integração escolhida:  
   https://github.com/abetlen/llama-cpp-python

---

## Decisão final

A primeira entrega deve privilegiar um fluxo pequeno, completo e comprovado: **abrir o Colab → diagnosticar o runtime → seleccionar um GGUF pequeno → verificar recursos → descarregar → carregar → conversar → exportar**.

Não construir primeiro uma plataforma complexa. Não perseguir o Qwen 35B A3B antes de provar o backend com um modelo pequeno. Não implementar uma interface externa que transforme o Colab gratuito num servidor. A melhor primeira versão é aquela que o utilizador consegue realmente executar, sem pagar e sem depender de promessas sobre hardware que o Colab não garante.
