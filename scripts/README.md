# Scripts auxiliares

Nenhum destes arquivos faz parte da aplicação: o app em produção usa apenas
`app.py`, `database.py`, `models.py` e `feriados_data.py`, na raiz do projeto.

Todos assumem que o banco `gestutor.db` está na raiz, então **rode a partir da
raiz do projeto**, não de dentro desta pasta:

```
python scripts/diagnostico.py
```

## Migrações já aplicadas (histórico)

Foram feitas para rodar uma única vez e já foram aplicadas ao banco. Ficam aqui
como registro de como o esquema evoluiu — não devem ser rodadas de novo.

- `adicionar_colunas.py` — adicionou colunas em alunos/professores
- `migrar_turmas.py` — adicionou colunas em turmas
- `migrar_fornecedores.py` — criou a tabela de fornecedores
- `migrar_lancamentos.py` — vinculou lançamentos a professor/fornecedor/mensalidade

Se um dia o projeto precisar de migrações de verdade, o caminho é adotar
Alembic/Flask-Migrate em vez de continuar criando scripts avulsos.

## Diagnóstico

- `diagnostico.py` — lista tabelas e amostras de dados
- `verificar_db.py` — confere a estrutura do banco

## Obsoletos

- `criar_admin.py` — substituído por `garantir_admin_inicial()` em `app.py`,
  que cria o admin automaticamente quando o banco nasce vazio
- `populate_db.py` — apenas imprime contadores; `database.py` já semeia os
  dados de exemplo sozinho na primeira execução
