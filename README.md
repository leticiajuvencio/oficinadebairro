# Oficina de Bairro

**Centro Universitário SATC · Arquitetura de Software**  
Avaliação de Sistemas Distribuídos · Prof.ª Dra. Kajiana Nuernberg Sartor Vidotto  
**Grupo** — Camila da Rosa, Gabriele Moraes e Leticia Juvencio

## Documento de requisitos

### Propósito e usuários

Em um mutirão de consertos, a equipe precisa saber qual objeto chegou, quem assumiu o reparo e qual foi o resultado. O sistema acompanha esse percurso. A recepção cadastra os objetos e os voluntários, a coordenação abre as ordens e o voluntário registra o parecer técnico. Esses papéis descrevem os usuários previstos. A versão acadêmica opera sem autenticação e usa dados fictícios.

### Requisitos funcionais

| ID | O sistema deve permitir |
|---|---|
| RF01 | Cadastrar, listar, consultar, editar e arquivar voluntários com nome e especialidade. |
| RF02 | Cadastrar, listar, consultar, editar e arquivar objetos com nome e defeito relatado. |
| RF03 | Abrir uma ordem para um objeto e um voluntário. Ambos devem existir e estar ativos. |
| RF04 | Listar e consultar ordens, editar a descrição de uma ordem aberta e cancelar uma ordem aberta. |
| RF05 | Criar um único laudo por ordem aberta, consultar e listar laudos, revisar o parecer ou excluir o rascunho. |
| RF06 | Emitir o laudo e encerrar a ordem correspondente. Uma repetição da emissão deve produzir o mesmo resultado. |
| RF07 | Informar falhas nas integrações e permitir retomar uma emissão interrompida sem duplicar o laudo. |

## Descritivo técnico

A aplicação usa Python, Flask, Flask-SQLAlchemy e SQLite. Cada serviço tem processo, API e arquivo de banco próprios. Uma ordem armazena os identificadores do voluntário e do objeto. Um laudo armazena o identificador da ordem. As validações entre serviços passam por HTTP, com JSON e a biblioteca requests.

| Serviço | Porta local | Banco na pasta de cada serviço | Responsabilidade |
|---|---:|---|---|
| Voluntários | 5001 | instance/voluntarios.db | Cadastro de pessoas e especialidades. O arquivamento preserva o histórico. |
| Objetos | 5002 | instance/objetos.db | Ficha do objeto e defeito informado na recepção. |
| Ordens | 5003 | instance/ordens.db | Associação entre objeto e voluntário. Controla os estados aberta, cancelada e encerrada. |
| Laudos | 5004 | instance/laudos.db | Parecer do reparo e emissão. Controla os estados rascunho, pendente e emitido. |

Cada pasta de serviço contém app.py (inicialização), models.py (persistência), regras.py (regras de negócio) e rotas.py (contrato HTTP). Os módulos cadastros_helper.py e ordens_helper.py concentram as chamadas de cada domínio. Cada serviço inclui suas dependências em requirements.txt e suas validações em comum.py. Nos serviços que fazem chamadas, integracao.py configura os limites de conexão e leitura de 3 e 5 segundos.

### Integrações

| Ação | Chamada entre serviços | Efeito observado |
|---|---|---|
| Abrir uma ordem | Ordens → GET /voluntarios/{id} | Confere se o voluntário existe e está ativo. |
| Abrir a mesma ordem | Ordens → GET /objetos/{id} | Confere se o objeto existe e está ativo. A ordem só é gravada após as duas validações. |
| Criar um rascunho | Laudos → GET /ordens/{id} | Verifica se a ordem está aberta. |
| Emitir um laudo | Laudos → PUT /ordens/{id}/encerramento | Encerra a ordem. Laudos confirma a emissão após a resposta. |

### Falhas e consistência

Uma emissão começa marcando o laudo como pendente. Se Ordens recusar a operação porque a ordem foi cancelada ou desapareceu, Laudos desfaz a transição e recupera o rascunho. Se faltar resposta, o encerramento pode já ter ocorrido. Nesse caso o laudo permanece pendente, sem permitir edição ou exclusão. Repetir a emissão retoma a operação. Encerrar novamente a mesma ordem já encerrada retorna sucesso. A retomada depende de uma nova chamada do cliente. Os logs identificam serviço, método, rota, status e duração em milissegundos.

## Execução local no VS Code

Na pasta que contém este README, crie um ambiente com Python 3.12.

~~~sh
python -m venv .venv
~~~

Ative o ambiente em **cada terminal**. No Windows PowerShell, use `.\.venv\Scripts\Activate.ps1`. No Linux ou macOS, use `source .venv/bin/activate`. Instale as dependências uma vez com `python -m pip install -r requirements.txt`. No VS Code, abra a pasta do projeto, selecione o interpretador da .venv e use **Executar e Depurar → Iniciar os 4 serviços**. Outra opção no Windows é abrir iniciar_servicos.bat. Para iniciar um serviço isolado, entre na pasta dele e execute `python app.py`.

Consulte /api/health em cada porta. A resposta informa o nome do serviço e o status "no ar". Cada banco é criado automaticamente. As duas primeiras chamadas da demonstração cadastram os exemplos por HTTP, inclusive após uma perda de dados no ambiente publicado.

## Demonstração com Thunder Client

No VS Code, abra Thunder Client → Collections → Import e selecione **demonstracao/thunder-collection-oficina.json**. A pasta **Integrações** contém a sequência principal. As outras quatro pastas servem para explorar o CRUD individualmente.

Em bancos vazios, execute as requisições 01 a 07 em ordem. A coleção inclui dados de exemplo de uma luminária e de uma voluntária. Se já houver registros, use os IDs retornados na sua execução nos campos voluntario_id, objeto_id, ordem_id e nas URLs dos passos seguintes.

| Passos | Resultado esperado |
|---|---|
| 01 e 02 | HTTP 201. Guarde os IDs da voluntária e do objeto. |
| 03 | HTTP 201, ordem aberta. Os terminais de Voluntários e Objetos registram os dois GETs feitos por Ordens. |
| 04 | HTTP 201, laudo em rascunho. O terminal de Ordens registra a consulta. |
| 05 | HTTP 200, laudo emitido. Ordens registra o PUT recebido de Laudos. |
| 06 | HTTP 200, ordem encerrada. |
| 07 | HTTP 200, mesmo laudo emitido. |

**Para demonstrar a compensação**, crie outra ordem e o respectivo rascunho. Cancele essa ordem pelo DELETE antes de emitir. A emissão retorna 409 e o GET do laudo mostra rascunho.

**Para demonstrar indisponibilidade**, prepare uma ordem aberta com rascunho. Pare apenas Ordens e emita o laudo. A API responde 503. Consulte o laudo para ver o estado pendente. Religue Ordens e repita o PUT de emissão. Consulte a ordem para verificar o encerramento.

### Contrato do CRUD

Cada recurso aceita POST e GET na coleção e GET, PUT e DELETE em /{recurso}/{id}. A edição de cadastros recebe os mesmos campos de texto da criação. Em Ordens, o PUT altera a descrição. Em Laudos, altera o parecer. Os exemplos de JSON estão na coleção. O DELETE arquiva voluntários e objetos, cancela ordens abertas e remove laudos em rascunho. Cadastros arquivados continuam visíveis com ativo igual a false.

### Testes automatizados

Na raiz, com o ambiente ativo, execute:

~~~sh
python testes/teste_fluxo.py
~~~

A suíte inicia quatro processos Flask em portas locais disponíveis, cria bancos temporários e faz requisições HTTP reais. Verifica o CRUD, validação de referências, rejeição de cadastro arquivado, compensação, queda e reinício de Ordens e repetição de uma emissão. Os bancos da demonstração ficam preservados.

## Publicação no Render

O arquivo **render.yaml** descreve os quatro serviços web e seus comandos de inicialização. Suba o conteúdo desta pasta na raiz de um repositório GitHub. No Render, crie um Blueprint conectado a esse repositório. Use os nomes disponíveis na sua conta. Configure as seguintes variáveis com as **URLs públicas HTTPS reais**, sem caminho adicional. Se a interface exigir os valores antes de criar os serviços, atualize-os no painel assim que os domínios forem atribuídos e reimplante os serviços dependentes.

| Serviço no Render | Variável | Endereço esperado |
|---|---|---|
| Ordens | VOLUNTARIOS_URL | URL pública de Voluntários |
| Ordens | OBJETOS_URL | URL pública de Objetos |
| Laudos | ORDENS_URL | URL pública de Ordens |

Antes da apresentação, acesse /api/health nos quatro endereços para acordar os serviços. Duplique a coleção do Thunder Client e substitua as quatro bases locais pelas URLs correspondentes. Execute a pasta Integrações nessa cópia e confira o estado final da ordem. No plano com disco temporário, um reinício pode apagar cadastros. Nesse caso, refaça a sequência com os IDs retornados.


### Configuração manual indicada na aula

Crie um Web Service por pasta. Use o nome da pasta na opção **Root Directory**, `pip install -r requirements.txt` em **Build Command** e `gunicorn app:app` em **Start Command**. Mantenha todos os serviços na conta do grupo. Se houver solicitação de cartão para o serviço gratuito, siga o manual da disciplina e consulte a professora.

### Entrega

A ficha preenchida está em **Ficha_Rascunho_Oficina.pdf**. Os quatro serviços estão publicados no Render. A sequência 01 a 07 da pasta Integrações foi validada nesses endereços.

| Serviço | URL pública |
|---|---|
| Voluntários | https://oficina-bairro-voluntarios.onrender.com |
| Objetos | https://oficina-bairro-objetos.onrender.com |
| Ordens | https://oficina-bairro-ordens.onrender.com |
| Laudos | https://oficina-bairro-laudos.onrender.com |

Repositório: https://github.com/leticiajuvencio/oficinadebairro

Envie ao portal os links do GitHub e do Render junto com o ZIP dos fontes até 27/11/2026 às 23h59.
