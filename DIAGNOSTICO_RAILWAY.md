# Revisão do deploy Railway — 29/09/2026

## Causa confirmada

Os logs fornecidos do deploy `308e2163` mostram dois erros de esquema SQLite:

| Rotas | Erro | Origem |
|---|---|---|
| `/professores`, `/turmas` | `IndexError: No item with that key` ao ler `doc_rg` | `database.py`, `_row_to_professor()` |
| `/financeiro` | `sqlite3.OperationalError: no such table: fornecedores` | `app.py`, `dashboard_financeiro()` |

`gestutor.db` é ignorado pelo Git. O Railway cria outro banco usando `init_db()`,
que não incorporava as quatro colunas de documentos dos professores nem a tabela
de fornecedores das migrações locais. A reprodução em banco novo confirmou ambos
os erros. Não há integração com Supabase no código da aplicação.

## Correção aplicada

Somente `database.py` teve alteração de comportamento:

- `init_db()` cria `fornecedores` com a definição já existente em
  `scripts/migrar_fornecedores.py`.
- Adiciona `professores.doc_rg`, `doc_cpf`, `doc_diploma` e `doc_comprovante`
  apenas quando ausentes, com valor padrão vazio.
- Centraliza a verificação de `mensalidades.lancamento_id` na inicialização,
  removendo as duas tentativas anteriores que ocultavam qualquer exceção.
- Usa uma transação para serializar a verificação e adição das colunas;
  falhas reais passam a aparecer nos logs.

Não há exclusão ou substituição de registros. A correção atende tanto bancos novos
quanto o esquema incompleto já criado pelo deploy. Não execute os scripts antigos
em produção: `migrar_fornecedores.py`, por exemplo, tenta alterar `financeiro`,
enquanto a aplicação utiliza `lancamentos`.

Arquivos adicionais: `scripts/check_railway.py` (verificação isolada) e este relatório.
`app.py`, templates, interface, modelos e `requirements.txt` foram preservados.
O banco local real não foi aberto pela aplicação durante os testes.

## Login e configuração

- `garantir_admin_inicial()` executa ao importar `app.py`, após inicializar o banco.
- Cria o administrador somente se **não houver nenhum usuário**. O email padrão
  é `admin@elshadaisys.com`; `ADMIN_EMAIL` permite substituí-lo.
- `ADMIN_PASSWORD` define a senha inicial. Ela é armazenada como hash Werkzeug
  em `usuarios.senha_hash`; o login usa `check_password_hash` e exige usuário ativo.
- Alterar as variáveis não altera uma conta já cadastrada nem redefine sua senha.
- Configure uma `SECRET_KEY` privada, estável e não vazia no Railway, além das
  credenciais iniciais. O código possui valores de fallback; não são reproduzidos aqui.
- Mantenha `FLASK_DEBUG` desabilitado. Não foi possível inspecionar os valores reais
  das variáveis do serviço; os logs enviados não os contêm.
- O formulário de login inclui CSRF, e o teste autenticou com CSRF ativo.

## Dependências e comando de início

`requirements.txt` declara Flask 3.1.3, Flask-WTF 1.3.0, requests 2.33.1 e
gunicorn 25.3.0. As quatro versões coincidem com o ambiente virtual local.
Werkzeug e Jinja são dependências transitivas do Flask; SQLite integra o Python.
Não foi encontrada dependência Python de execução ausente nessa lista.
`pip check` no ambiente virtual não apontou conflitos.

`gunicorn app:app` é adequado: importa o módulo `app.py` e serve seu objeto Flask
`app`. O Gunicorn usa `0.0.0.0:$PORT` quando `PORT` está definido. O Railway já
responde publicamente, e os tracebacks demonstram execução das rotas.
Não há indicação de problema de porta ou necessidade de outro servidor.

Referências oficiais: [Flask no Railway](https://docs.railway.com/guides/flask) e
[porta e bind](https://docs.railway.com/networking/troubleshooting/application-failed-to-respond).

## Arquivos e persistência

- O banco usa o caminho relativo `gestutor.db`, dependente do diretório de execução;
  no deploy dos logs, o código está em `/app`.
- Uploads usam `uploads/`; o logo editável fica em `static/img/escola/`.
  Há arquivos dessas pastas versionados, mas arquivos criados após o deploy precisam
  de persistência própria. Caminhos gravados no Windows podem conter barras invertidas,
  relevantes se o banco local for copiado para Linux.
- A aplicação não lê `DATABASE_URL`, caminho SQLite por variável nem configuração
  de Supabase. Definir essas variáveis por si só não muda o banco utilizado.
- É necessário verificar os volumes do serviço antes de confiar na conservação dos
  dados entre deploys. O filesystem comum é efêmero; o código atual não direciona
  automaticamente banco e uploads a um volume. Não alterei caminhos nem movi dados.
  [Documentação de volumes](https://docs.railway.com/volumes).
- Templates usam serviços externos para CSS, fontes, avatares, CEP e CNPJ.
  Isso é separado das falhas SQLite confirmadas.

## Verificação

Não havia suíte de testes identificada; `python -m unittest discover -v` encontrou
zero testes. Foi acrescentado um verificador que usa banco e credenciais temporários.

```powershell
.\venv\Scripts\python.exe -B scripts/check_railway.py
.\venv\Scripts\python.exe -B scripts/check_railway.py --regression-only
```

- Antes: 53 rotas verificadas, 16 exceções.
- Depois: mesmas 53 rotas, 4 exceções preexistentes fora desta correção.
  As outras 49 responderam sem erro 500; isso inclui redirects e um HTTP 400
  esperado para a API de eventos sem parâmetros.
- Regressão específica: 14 rotas retornaram HTTP 200, incluindo as dos logs.
- Simulação de banco já existente: colunas e tabela ausentes foram restauradas;
  registros e hash do administrador foram preservados.
- Nova inicialização preservou integralmente o dump do banco temporário, incluindo
  documento de professor e fornecedor cadastrados no teste.
- Leitura, inclusão e atualização de professores e leitura de fornecedores passaram.
- Todos os templates existentes passaram na análise de sintaxe Jinja.
- `git diff --check` passou.

Os testes foram executados com Python 3.12 no Windows e o cliente de testes Flask.
O Railway informado usa Python 3.13.15/Linux. Não executei Gunicorn no Windows nem
publiquei a alteração; a confirmação final exige novo deploy e consulta aos logs.
As verificações não equivalem a testar todos os fluxos de escrita ou integrações externas.

## Problemas adicionais preservados para não ampliar o escopo

Quatro falhas reproduzidas antes e depois:

| Rota | Causa |
|---|---|
| `/relatorios/boletim` | Chama `db.get_aluno`, inexistente; também referencia `get_boletim` e template ausente |
| `/pedagogico/planejamento/aulas` | Template `pedagogico/planejamento/aulas.html` ausente |
| `/pedagogico/relatorios` | Template `pedagogico/relatorios/dashboard.html` ausente |
| `/relatorios/alunos-a4` | O template herda `relatorios/relatorio_a4.html`, ausente |

A inspeção também encontrou referências a templates ausentes:
`alunos/visualizar.html` (há um arquivo chamado `vizualizar.html`),
`relatorios/exportar.html`, `calendario/mes_detalhe.html` e
`pedagogico/planejamento/editar.html`. Existem funções de planejamento ainda com
TODO e métodos que referenciam uma tabela `planejamentos` não inicializada.
Essas inconsistências não foram introduzidas pelo Railway e não foram reconstruídas.

## Aplicação no Railway

As alterações estão somente no workspace. Após publicar esta versão pelo fluxo
normal do projeto, a importação de `app.py` executará a correção automaticamente.
Preserve um backup do SQLite existente antes de alterações de deploy ou volumes.
Valide login, `/professores`, `/turmas` e `/financeiro` e confira os novos logs.
Não é necessário redefinir a senha do administrador para corrigir estes erros.
