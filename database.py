import sqlite3
from models import Aluno, Professor, Turma, Mensalidade, StatusMensalidade, LancamentoFinanceiro
from datetime import datetime

DB_NAME = "gestutor.db"

def get_conn():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Criar todas as tabelas se não existirem"""
    conn = get_conn()
    c = conn.cursor()

    c.executescript("""
        CREATE TABLE IF NOT EXISTS professores (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            cpf TEXT,
            telefone TEXT,
            email TEXT,
            especialidade TEXT,
            salario REAL,
            data_contratacao TEXT,
            ativo INTEGER DEFAULT 1,
            rg TEXT DEFAULT '',
            data_nascimento TEXT DEFAULT '',
            endereco TEXT DEFAULT '',
            numero TEXT DEFAULT '',
            complemento TEXT DEFAULT '',
            bairro TEXT DEFAULT '',
            cidade TEXT DEFAULT '',
            cep TEXT DEFAULT '',
            formacao TEXT DEFAULT '',
            instituicao TEXT DEFAULT '',
            ano_formacao TEXT DEFAULT '',
            foto TEXT DEFAULT ''
        );

        CREATE TABLE IF NOT EXISTS turmas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            serie TEXT,
            turno TEXT,
            professor_id INTEGER,
            capacidade INTEGER DEFAULT 30,
            ano_letivo INTEGER DEFAULT 2025,
            status TEXT DEFAULT 'ativo',
            data_criacao TEXT,
            FOREIGN KEY (professor_id) REFERENCES professores(id)
         );

        CREATE TABLE IF NOT EXISTS alunos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            cpf TEXT,
            data_nascimento TEXT,
            telefone TEXT,
            email TEXT,
            endereco TEXT,
            turma_id INTEGER,
            data_cadastro TEXT,
            ativo INTEGER DEFAULT 1,
            rg TEXT DEFAULT '',
            numero TEXT DEFAULT '',
            complemento TEXT DEFAULT '',
            bairro TEXT DEFAULT '',
            cidade TEXT DEFAULT '',
            cep TEXT DEFAULT '',
            data_matricula TEXT DEFAULT '',
            ano_letivo_matricula INTEGER,
            foto TEXT DEFAULT '',
            doc_rg TEXT DEFAULT '',
            doc_cpf TEXT DEFAULT '',
            doc_comprovante TEXT DEFAULT '',
            doc_certidao TEXT DEFAULT '',
            FOREIGN KEY (turma_id) REFERENCES turmas(id)
        );
        
        CREATE TABLE IF NOT EXISTS responsaveis (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            aluno_id INTEGER NOT NULL,
            nome TEXT NOT NULL,
            cpf TEXT DEFAULT '',
            rg TEXT DEFAULT '',
            tipo TEXT DEFAULT '',
            FOREIGN KEY (aluno_id) REFERENCES alunos(id)
        );

        CREATE TABLE IF NOT EXISTS mensalidades (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            aluno_id INTEGER NOT NULL,
            mes INTEGER NOT NULL,
            ano INTEGER NOT NULL,
            valor REAL NOT NULL,
            data_vencimento TEXT,
            data_pagamento TEXT,
            status TEXT DEFAULT 'Pendente',
            valor_pago REAL DEFAULT 0,
            contrato_id INTEGER,
            data_lancamento TEXT,
            desconto REAL DEFAULT 0,
            juros REAL DEFAULT 0,
            observacao TEXT DEFAULT '',
            FOREIGN KEY (aluno_id) REFERENCES alunos(id)
        );
                    
        CREATE TABLE IF NOT EXISTS feriados (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            data TEXT NOT NULL,
            nome TEXT NOT NULL,
            tipo TEXT NOT NULL,
            recorrente INTEGER DEFAULT 0,
            ano INTEGER NOT NULL
        );

        CREATE TABLE IF NOT EXISTS fornecedores (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tipo TEXT NOT NULL CHECK(tipo IN ('PF','PJ')),
            nome TEXT NOT NULL,
            documento TEXT,
            telefone TEXT,
            email TEXT,
            site TEXT,
            endereco TEXT,
            numero TEXT,
            complemento TEXT,
            bairro TEXT,
            cidade TEXT,
            uf TEXT,
            cep TEXT,
            banco TEXT,
            agencia TEXT,
            conta TEXT,
            tipo_conta TEXT,
            pix TEXT,
            observacao TEXT,
            ativo INTEGER DEFAULT 1,
            criado_em TEXT DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS lancamentos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            data TEXT NOT NULL,
            tipo TEXT NOT NULL,
            valor REAL NOT NULL,
            conta_id INTEGER,
            aluno_id INTEGER,
            professor_id INTEGER,
            fornecedor_id INTEGER REFERENCES fornecedores(id),
            mensalidade_id INTEGER REFERENCES mensalidades(id),
            descricao TEXT DEFAULT '',
            forma_pagamento TEXT DEFAULT '',
            tipo_documento TEXT DEFAULT '',
            numero_documento TEXT DEFAULT '',
            status TEXT DEFAULT 'Pendente',
            data_vencimento TEXT,
            data_pagamento TEXT,
            observacao TEXT DEFAULT '',
            caminho_documento TEXT DEFAULT '',
            data_cadastro TEXT
        );

        CREATE TABLE IF NOT EXISTS plano_contas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            codigo TEXT NOT NULL,
            nome TEXT NOT NULL,
            tipo TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS turma_alunos (
            turma_id INTEGER,
            aluno_id INTEGER,
            PRIMARY KEY (turma_id, aluno_id),
            FOREIGN KEY (turma_id) REFERENCES turmas(id),
            FOREIGN KEY (aluno_id) REFERENCES alunos(id)
        );

        CREATE TABLE IF NOT EXISTS escola (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nome TEXT NOT NULL DEFAULT '',
        cnpj TEXT DEFAULT '',
        telefone TEXT DEFAULT '',
        email TEXT DEFAULT '',
        site TEXT DEFAULT '',
        endereco TEXT DEFAULT '',
        numero TEXT DEFAULT '',
        complemento TEXT DEFAULT '',
        bairro TEXT DEFAULT '',
        cidade TEXT DEFAULT '',
        uf TEXT DEFAULT '',
        cep TEXT DEFAULT '',
        informacoes_adicionais TEXT DEFAULT '',
        logo TEXT DEFAULT ''
        );

        CREATE TABLE IF NOT EXISTS contas_bancarias (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            banco TEXT NOT NULL,
            agencia TEXT DEFAULT '',
            conta TEXT DEFAULT '',
            tipo TEXT DEFAULT 'Corrente',
            titular TEXT DEFAULT '',
            pix TEXT DEFAULT '',
            ativo INTEGER DEFAULT 1
        );

        CREATE TABLE IF NOT EXISTS diretores (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            cpf TEXT DEFAULT '',
            rg TEXT DEFAULT '',
            data_nascimento TEXT DEFAULT '',
            telefone TEXT DEFAULT '',
            email TEXT NOT NULL DEFAULT '',
            senha_hash TEXT DEFAULT '',
            cargo TEXT DEFAULT 'Diretor',
            especialidade TEXT DEFAULT '',
            formacao TEXT DEFAULT '',
            instituicao TEXT DEFAULT '',
            endereco TEXT DEFAULT '',
            numero TEXT DEFAULT '',
            complemento TEXT DEFAULT '',
            bairro TEXT DEFAULT '',
            cidade TEXT DEFAULT '',
            cep TEXT DEFAULT '',
            foto TEXT DEFAULT '',
            ativo INTEGER DEFAULT 1,
            data_cadastro TEXT DEFAULT ''
        );                    
        
        CREATE TABLE IF NOT EXISTS planos_aula_diario (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            data TEXT NOT NULL,
            turma_id INTEGER NOT NULL,
            tema TEXT NOT NULL,
            campo_experiencia TEXT NOT NULL,
            objetivos_aprendizagem TEXT,
            atividades TEXT,
            recursos_didaticos TEXT,
            avaliacao TEXT,
            status TEXT DEFAULT 'Ativo',
            criado_em TEXT,
            FOREIGN KEY (turma_id) REFERENCES turmas(id)
        );
    

        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            senha_hash TEXT NOT NULL,
            perfil TEXT DEFAULT 'padrao',
            diretor_id INTEGER,
            ativo INTEGER DEFAULT 1,
            ultimo_acesso TEXT DEFAULT '',
            FOREIGN KEY (diretor_id) REFERENCES diretores(id)
            );
        
        CREATE TABLE IF NOT EXISTS disciplinas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            sigla TEXT,
            ativo INTEGER DEFAULT 1
        );
        
        CREATE TABLE IF NOT EXISTS notas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            aluno_id INTEGER NOT NULL,
            disciplina_id INTEGER NOT NULL,
            bimestre INTEGER NOT NULL,
            ano INTEGER NOT NULL,
            nota REAL,
            recuperacao REAL,
            data_lancamento TEXT,
            lancado_por TEXT,
            FOREIGN KEY (aluno_id) REFERENCES alunos(id),
            FOREIGN KEY (disciplina_id) REFERENCES disciplinas(id)
        );
        
        INSERT OR IGNORE INTO disciplinas (id, nome, sigla) VALUES
            (1, 'Matemática', 'MAT'),
            (2, 'Português', 'POR'),
            (3, 'Ciências', 'CIE'),
            (4, 'História', 'HIS'),
            (5, 'Geografia', 'GEO'),
            (6, 'Inglês', 'ING'),
            (7, 'Artes', 'ART'),
            (8, 'Educação Física', 'EDF');
    """)
    # Completar bancos novos e bancos criados antes das migrações locais.
    # A transação serializa a verificação/adição entre workers do Gunicorn.
    try:
        c.execute("BEGIN IMMEDIATE")
        for tabela, colunas in {
            'professores': {
                'doc_rg': "TEXT DEFAULT ''",
                'doc_cpf': "TEXT DEFAULT ''",
                'doc_diploma': "TEXT DEFAULT ''",
                'doc_comprovante': "TEXT DEFAULT ''",
            },
            'mensalidades': {'lancamento_id': 'INTEGER'},
        }.items():
            existentes = {row['name'] for row in c.execute(f'PRAGMA table_info({tabela})')}
            for coluna, tipo in colunas.items():
                if coluna not in existentes:
                    c.execute(f'ALTER TABLE {tabela} ADD COLUMN {coluna} {tipo}')
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


class Database:
    def __init__(self):
        # Inicializar banco de dados e carregar dados
        init_db()
        self._garantir_plano_contas()
        if not self._tem_dados():
            self._carregar_dados_exemplo()
        
        # Inicializar listas em memória (para cache)
        self.alunos = []
        self.professores = []
        self.turmas = []
        self.mensalidades = []
        
        # Contadores
        self.next_aluno_id = 1
        self.next_professor_id = 1
        self.next_turma_id = 1
        self.next_mensalidade_id = 1
        
        # Financeiro
        self.lancamentos = []
        self.next_lancamento_id = 1
                
        # Carregar feriados automáticos
        try:
            self.carregar_feriados_automaticos(2025)
            self.carregar_feriados_automaticos(2026)
            self.carregar_feriados_automaticos(2027)
            self.carregar_feriados_automaticos(2028)
        except Exception as e:
            print(f"Erro ao carregar feriados: {e}")

    def _carregar_todos_feriados(self):
        """Carrega feriados para todos os anos"""
        anos = [2025, 2026, 2027, 2028]
        for ano in anos:
            self.carregar_feriados_automaticos(ano)
        
        # Exibir quantos feriados foram carregados
        print(f"✅ {len(self.feriados)} feriados carregados com sucesso!")
        
    # ==================== PLANO DE CONTAS ====================

    def _garantir_plano_contas(self):
        conn = get_conn()
        c = conn.cursor()
        c.execute("SELECT COUNT(*) FROM plano_contas")
        if c.fetchone()[0] == 0:
            contas = [
                ("1.01", "Mensalidades", "Receita"),
                ("1.02", "Matrículas", "Receita"),
                ("1.03", "Material Escolar", "Receita"),
                ("1.04", "Atividades Extras", "Receita"),
                ("1.05", "Doações", "Receita"),
                ("1.06", "Eventos", "Receita"),
                ("2.01", "Salários", "Despesa"),
                ("2.02", "Encargos Sociais", "Despesa"),
                ("2.03", "Material de Limpeza", "Despesa"),
                ("2.04", "Material Escolar", "Despesa"),
                ("2.05", "Água/Esgoto", "Despesa"),
                ("2.06", "Energia Elétrica", "Despesa"),
                ("2.07", "Internet/Telefone", "Despesa"),
                ("2.08", "Manutenção", "Despesa"),
                ("2.09", "Marketing", "Despesa"),
                ("2.10", "Impostos", "Despesa"),
                ("2.11", "Aluguel", "Despesa"),
                ("2.12", "Transporte", "Despesa"),
                ("2.13", "Alimentação", "Despesa"),
            ]
            c.executemany("INSERT INTO plano_contas (codigo, nome, tipo) VALUES (?,?,?)", contas)
            conn.commit()
        conn.close()

    @property
    def plano_contas(self):
        conn = get_conn()
        c = conn.cursor()
        c.execute("SELECT * FROM plano_contas")
        rows = c.fetchall()
        conn.close()
        return [dict(r) for r in rows]

    def listar_contas_por_tipo(self, tipo):
        conn = get_conn()
        c = conn.cursor()
        c.execute("SELECT * FROM plano_contas WHERE tipo=?", (tipo,))
        rows = c.fetchall()
        conn.close()
        return [dict(r) for r in rows]

    def listar_todas_contas(self):
        return self.plano_contas

    # ==================== DADOS DE EXEMPLO ====================

    def _tem_dados(self):
        conn = get_conn()
        c = conn.cursor()
        c.execute("SELECT COUNT(*) FROM professores")
        total = c.fetchone()[0]
        conn.close()
        return total > 0

    def _carregar_dados_exemplo(self):
        # Professores
        profs = [
            ("Dr. João Silva", "123.456.789-00", "(11) 99999-1111", "joao.silva@escola.com",
             "Matemática", 5500.00, "Licenciatura em Matemática", "USP", "2010",
             "1985-05-15", "Rua dos Professores, 100", "Centro", "São Paulo", "01000-000"),
            ("Ma. Maria Santos", "987.654.321-00", "(11) 98888-2222", "maria.santos@escola.com",
             "Português", 5200.00, "Letras - Português", "UNICAMP", "2012",
             "1988-08-20", "Rua das Letras, 200", "Vila Mariana", "São Paulo", "04000-000"),
            ("Dr. Pedro Oliveira", "456.789.123-00", "(11) 97777-3333", "pedro.oliveira@escola.com",
             "Ciências", 5300.00, "Ciências Biológicas", "UFMG", "2011",
             "1983-03-10", "Rua da Ciência, 300", "Butantã", "São Paulo", "05000-000"),
        ]
        conn = get_conn()
        c = conn.cursor()
        for p in profs:
            c.execute("""INSERT INTO professores 
                (nome, cpf, telefone, email, especialidade, salario, formacao, instituicao,
                 ano_formacao, data_nascimento, endereco, bairro, cidade, cep, data_contratacao)
                VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                (*p, datetime.now().strftime("%d/%m/%Y")))

        # Turmas
        turmas = [
            ("6º Ano A", "6º Ano do Ensino Fundamental", "Manhã", 1, 30, 2025),
            ("7º Ano B", "7º Ano do Ensino Fundamental", "Tarde", 2, 28, 2025),
            ("8º Ano A", "8º Ano do Ensino Fundamental", "Manhã", 3, 32, 2025),
            ("9º Ano B", "9º Ano do Ensino Fundamental", "Noite", 1, 25, 2025),
        ]
        for t in turmas:
            c.execute("""INSERT INTO turmas (nome, serie, turno, professor_id, capacidade, ano_letivo)
                         VALUES (?,?,?,?,?,?)""", t)

        # Alunos
        alunos_data = [
            ("Ana Paula Silva", "111.222.333-44", "2010-05-15", "(11) 99999-1234", "ana.silva@email.com",
             "Rua das Flores, 100", 1, "1234567-8", "Apto 101", "Jardim das Flores", "São Paulo", "01234-567"),
            ("Bruno Costa", "222.333.444-55", "2010-08-22", "(11) 98888-2345", "bruno.costa@email.com",
             "Rua dos Pinheiros, 200", 1, "8765432-1", "", "Pinheiros", "São Paulo", "02345-678"),
            ("Carla Mendes", "333.444.555-66", "2011-03-10", "(11) 97777-3456", "carla.mendes@email.com",
             "Av. Paulista, 1000", 2, "2345678-9", "Apto 202", "Bela Vista", "São Paulo", "03456-789"),
            ("Daniel Oliveira", "444.555.666-77", "2010-11-28", "(11) 96666-4567", "daniel.oliveira@email.com",
             "Rua Augusta, 500", 2, "3456789-0", "", "Consolação", "São Paulo", "04567-890"),
            ("Fernanda Lima", "555.666.777-88", "2011-07-15", "(11) 95555-5678", "fernanda.lima@email.com",
             "Rua da Consolação, 300", 3, "4567890-1", "Casa 2", "Consolação", "São Paulo", "05678-901"),
            ("Gabriel Souza", "666.777.888-99", "2010-12-01", "(11) 94444-6789", "gabriel.souza@email.com",
             "Rua da Liberdade, 150", 3, "5678901-2", "", "Liberdade", "São Paulo", "06789-012"),
            ("Helena Rocha", "777.888.999-00", "2011-04-18", "(11) 93333-7890", "helena.rocha@email.com",
             "Av. Brasil, 800", 4, "6789012-3", "Bloco B", "Jardim América", "São Paulo", "07890-123"),
            ("Igor Nunes", "888.999.000-11", "2010-09-30", "(11) 92222-8901", "igor.nunes@email.com",
             "Rua da Paz, 50", 4, "7890123-4", "", "Perdizes", "São Paulo", "08901-234"),
        ]
        aluno_ids = []
        for a in alunos_data:
            c.execute("""INSERT INTO alunos 
                (nome, cpf, data_nascimento, telefone, email, endereco, turma_id,
                 rg, complemento, bairro, cidade, cep, ano_letivo_matricula, data_matricula, data_cadastro)
                VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                (*a, 2025, "2025-01-15", datetime.now().strftime("%d/%m/%Y")))
            aluno_id = c.lastrowid
            aluno_ids.append((aluno_id, a[6]))  # (aluno_id, turma_id)
            c.execute("INSERT INTO turma_alunos (turma_id, aluno_id) VALUES (?,?)", (a[6], aluno_id))

        # Mensalidades
        for aluno_id, _ in aluno_ids:
            for mes in range(1, 13):
                data_venc = f"10/{mes:02d}/2025"
                if mes <= 3:
                    status = "Pago"
                    data_pag = f"05/{mes:02d}/2025"
                    valor_pago = 500.00
                elif mes == 4:
                    status = "Pendente"
                    data_pag = None
                    valor_pago = 0
                else:
                    status = "Atrasado"
                    data_pag = None
                    valor_pago = 0
                c.execute("""INSERT INTO mensalidades 
                    (aluno_id, mes, ano, valor, data_vencimento, status, data_pagamento, valor_pago, data_lancamento)
                    VALUES (?,?,?,?,?,?,?,?,?)""",
                    (aluno_id, mes, 2025, 500.00, data_venc, status, data_pag, valor_pago,
                     datetime.now().strftime("%Y-%m-%d")))

        # Lançamentos financeiros
        receitas = [
            ("2025-01-10", "Receita", 3500.00, 1, "Mensalidades - Janeiro/2025", "PIX", "Pago", "2025-01-10"),
            ("2025-02-10", "Receita", 3500.00, 1, "Mensalidades - Fevereiro/2025", "PIX", "Pago", "2025-02-10"),
            ("2025-03-10", "Receita", 3500.00, 1, "Mensalidades - Março/2025", "PIX", "Pago", "2025-03-10"),
            ("2025-01-15", "Receita", 2000.00, 2, "Matrículas - 1º Semestre", "PIX", "Pago", "2025-01-15"),
            ("2025-02-20", "Receita", 1500.00, 3, "Material Escolar", "PIX", "Pago", "2025-02-20"),
        ]
        despesas = [
            ("2025-01-05", "Despesa", 15000.00, 7, "Salários - Janeiro/2025", "Transferência", "Pago", "2025-01-05"),
            ("2025-02-05", "Despesa", 15000.00, 7, "Salários - Fevereiro/2025", "Transferência", "Pago", "2025-02-05"),
            ("2025-03-05", "Despesa", 15000.00, 7, "Salários - Março/2025", "Transferência", "Pago", "2025-03-05"),
            ("2025-01-20", "Despesa", 800.00, 9, "Material de Limpeza", "Transferência", "Pago", "2025-01-20"),
            ("2025-01-25", "Despesa", 1200.00, 11, "Água/Esgoto - Janeiro", "Transferência", "Pago", "2025-01-25"),
            ("2025-01-25", "Despesa", 2500.00, 12, "Energia Elétrica - Janeiro", "Transferência", "Pago", "2025-01-25"),
            ("2025-02-20", "Despesa", 800.00, 9, "Material de Limpeza", "Transferência", "Pago", "2025-02-20"),
            ("2025-02-25", "Despesa", 1200.00, 11, "Água/Esgoto - Fevereiro", "Transferência", "Pago", "2025-02-25"),
            ("2025-02-25", "Despesa", 2500.00, 12, "Energia Elétrica - Fevereiro", "Transferência", "Pago", "2025-02-25"),
        ]
        for l in receitas + despesas:
            c.execute("""INSERT INTO lancamentos 
                (data, tipo, valor, conta_id, descricao, forma_pagamento, status, data_pagamento, data_cadastro)
                VALUES (?,?,?,?,?,?,?,?,?)""",
                (*l, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))

        conn.commit()
        conn.close()

    # ==================== ALUNOS ====================

    def _row_to_aluno(self, row):
        if not row:
            return None
        a = Aluno(
            id=row["id"],
            nome=row["nome"],
            cpf=row["cpf"],
            data_nascimento=row["data_nascimento"],
            telefone=row["telefone"],
            email=row["email"],
            endereco=row["endereco"],
            turma_id=row["turma_id"]
        )
        a.data_cadastro = row["data_cadastro"] or ""
        a.ativo = bool(row["ativo"])
        a.rg = row["rg"] or ""
        a.numero = row["numero"] or ""
        a.complemento = row["complemento"] or ""
        a.bairro = row["bairro"] or ""
        a.cidade = row["cidade"] or ""
        a.cep = row["cep"] or ""
        a.data_matricula = row["data_matricula"] or ""
        a.ano_letivo_matricula = row["ano_letivo_matricula"]
        a.foto = row["foto"] or ""

        # Carregar documentos das colunas do banco
        a.documentos = {
            'rg':          row["doc_rg"]          or "",
            'cpf':         row["doc_cpf"]         or "",
            'comprovante': row["doc_comprovante"] or "",
            'certidao':    row["doc_certidao"]    or "",
        }
        return a


    def adicionar_aluno(self, aluno):
        conn = get_conn()
        c = conn.cursor()
        c.execute("""INSERT INTO alunos
            (nome, cpf, data_nascimento, telefone, email, endereco, turma_id,
                data_cadastro, ativo, rg, numero, complemento, bairro, cidade, cep,
                data_matricula, ano_letivo_matricula, foto,
                doc_rg, doc_cpf, doc_comprovante, doc_certidao)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""", (
            aluno.nome, aluno.cpf, aluno.data_nascimento, aluno.telefone,
            aluno.email, aluno.endereco, aluno.turma_id,
            aluno.data_cadastro, 1 if aluno.ativo else 0,
            getattr(aluno, 'rg', ''),
            getattr(aluno, 'numero', ''),
            getattr(aluno, 'complemento', ''),
            getattr(aluno, 'bairro', ''),
            getattr(aluno, 'cidade', ''),
            getattr(aluno, 'cep', ''),
            getattr(aluno, 'data_matricula', ''),
            getattr(aluno, 'ano_letivo_matricula', None),
            getattr(aluno, 'foto', ''),
            aluno.documentos.get('rg', '')          if hasattr(aluno, 'documentos') else '',
            aluno.documentos.get('cpf', '')         if hasattr(aluno, 'documentos') else '',
            aluno.documentos.get('comprovante', '') if hasattr(aluno, 'documentos') else '',
            aluno.documentos.get('certidao', '')    if hasattr(aluno, 'documentos') else '',
        ))
        aluno.id = c.lastrowid
        conn.commit()
        conn.close()
        return aluno.id


    def atualizar_aluno(self, aluno):
        conn = get_conn()
        c = conn.cursor()
        c.execute("""UPDATE alunos SET
            nome=?, cpf=?, data_nascimento=?, telefone=?, email=?, endereco=?,
            turma_id=?, ativo=?, rg=?, numero=?, complemento=?, bairro=?,
            cidade=?, cep=?, data_matricula=?, ano_letivo_matricula=?, foto=?,
            doc_rg=?, doc_cpf=?, doc_comprovante=?, doc_certidao=?
            WHERE id=?""", (
            aluno.nome, aluno.cpf, aluno.data_nascimento, aluno.telefone,
            aluno.email, aluno.endereco, aluno.turma_id,
            1 if aluno.ativo else 0,
            getattr(aluno, 'rg', ''),
            getattr(aluno, 'numero', ''),
            getattr(aluno, 'complemento', ''),
            getattr(aluno, 'bairro', ''),
            getattr(aluno, 'cidade', ''),
            getattr(aluno, 'cep', ''),
            getattr(aluno, 'data_matricula', ''),
            getattr(aluno, 'ano_letivo_matricula', None),
            getattr(aluno, 'foto', ''),
            aluno.documentos.get('rg', '')          if hasattr(aluno, 'documentos') else '',
            aluno.documentos.get('cpf', '')         if hasattr(aluno, 'documentos') else '',
            aluno.documentos.get('comprovante', '') if hasattr(aluno, 'documentos') else '',
            aluno.documentos.get('certidao', '')    if hasattr(aluno, 'documentos') else '',
            aluno.id
        ))
        conn.commit()
        conn.close()
        return True    
    
    def listar_alunos(self, filtro="ativo"):    
        conn = get_conn()
        c = conn.cursor()
        
        if filtro == "ativo":
            c.execute("SELECT * FROM alunos WHERE ativo = 1 ORDER BY nome")
        elif filtro == "inativo":
            c.execute("SELECT * FROM alunos WHERE ativo = 0 ORDER BY nome")
        else:
            c.execute("SELECT * FROM alunos ORDER BY nome")
        
        rows = c.fetchall()
        conn.close()
        return [self._row_to_aluno(r) for r in rows]

    def buscar_aluno(self, id):
        conn = get_conn()
        c = conn.cursor()
        c.execute("SELECT * FROM alunos WHERE id=?", (id,))
        row = c.fetchone()
        conn.close()
        return self._row_to_aluno(row)

    def adicionar_responsavel(self, responsavel: dict):
        """Salvar responsável no banco"""
        conn = get_conn()
        c = conn.cursor()
        c.execute("""INSERT INTO responsaveis (aluno_id, nome, cpf, rg, tipo)
                    VALUES (?,?,?,?,?)""", (
            responsavel['aluno_id'],
            responsavel['nome'],
            responsavel.get('cpf', ''),
            responsavel.get('rg', ''),
            responsavel.get('tipo', '')
        ))
        conn.commit()
        conn.close()
        return c.lastrowid
    
    def listar_responsaveis(self, aluno_id):
        """Listar responsáveis de um aluno"""
        conn = get_conn()
        c = conn.cursor()
        c.execute("SELECT * FROM responsaveis WHERE aluno_id=? ORDER BY id", (aluno_id,))
        rows = c.fetchall()
        conn.close()
        return [dict(r) for r in rows]
    
    def atualizar_responsavel(self, responsavel: dict):
        """Atualizar responsável existente"""
        conn = get_conn()
        c = conn.cursor()
        c.execute("""UPDATE responsaveis SET nome=?, cpf=?, rg=?, tipo=?
                    WHERE id=?""", (
            responsavel['nome'],
            responsavel.get('cpf', ''),
            responsavel.get('rg', ''),
            responsavel.get('tipo', ''),
            responsavel['id']
        ))
        conn.commit()
        conn.close()
    
    def excluir_responsaveis_aluno(self, aluno_id):
        """Remover todos os responsáveis de um aluno (usar antes de re-salvar)"""
        conn = get_conn()
        c = conn.cursor()
        c.execute("DELETE FROM responsaveis WHERE aluno_id=?", (aluno_id,))
        conn.commit()
        conn.close()

    def excluir_aluno(self, id):
        conn = get_conn()
        c = conn.cursor()
        c.execute("DELETE FROM responsaveis WHERE aluno_id=?", (id,))
        c.execute("DELETE FROM turma_alunos WHERE aluno_id=?", (id,))
        c.execute("DELETE FROM mensalidades WHERE aluno_id=?", (id,))
        c.execute("DELETE FROM alunos WHERE id=?", (id,))
        conn.commit()
        conn.close()

    # ==================== PROFESSORES ====================

    def _row_to_professor(self, row):
        if not row:
            return None
        p = Professor(
            id=row["id"],
            nome=row["nome"],
            cpf=row["cpf"],
            telefone=row["telefone"],
            email=row["email"],
            especialidade=row["especialidade"],
            salario=row["salario"]
        )
        p.data_contratacao = row["data_contratacao"] or ""
        p.ativo = bool(row["ativo"])
        p.rg = row["rg"] or ""
        p.data_nascimento = row["data_nascimento"] or ""
        p.endereco = row["endereco"] or ""
        p.numero = row["numero"] or ""
        p.complemento = row["complemento"] or ""
        p.bairro = row["bairro"] or ""
        p.cidade = row["cidade"] or ""
        p.cep = row["cep"] or ""
        p.formacao = row["formacao"] or ""
        p.instituicao = row["instituicao"] or ""
        p.ano_formacao = row["ano_formacao"] or ""
        p.foto = row["foto"] or ""

        # Documentos das colunas do banco
        p.documentos = {
            'rg':          row["doc_rg"]          or "",
            'cpf':         row["doc_cpf"]         or "",
            'diploma':     row["doc_diploma"]     or "",
            'comprovante': row["doc_comprovante"] or "",
        }
        return p

    def adicionar_professor(self, professor):
        conn = get_conn()
        c = conn.cursor()
        c.execute("""INSERT INTO professores
            (nome, cpf, telefone, email, especialidade, salario, data_contratacao, ativo,
            rg, data_nascimento, endereco, numero, complemento, bairro, cidade, cep,
            formacao, instituicao, ano_formacao, foto,
            doc_rg, doc_cpf, doc_diploma, doc_comprovante)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""", (
            professor.nome, professor.cpf, professor.telefone, professor.email,
            professor.especialidade, professor.salario, professor.data_contratacao,
            1 if professor.ativo else 0,
            getattr(professor, 'rg', ''),
            getattr(professor, 'data_nascimento', ''),
            getattr(professor, 'endereco', ''),
            getattr(professor, 'numero', ''),
            getattr(professor, 'complemento', ''),
            getattr(professor, 'bairro', ''),
            getattr(professor, 'cidade', ''),
            getattr(professor, 'cep', ''),
            getattr(professor, 'formacao', ''),
            getattr(professor, 'instituicao', ''),
            getattr(professor, 'ano_formacao', ''),
            getattr(professor, 'foto', ''),
            professor.documentos.get('rg', '')          if hasattr(professor, 'documentos') else '',
            professor.documentos.get('cpf', '')         if hasattr(professor, 'documentos') else '',
            professor.documentos.get('diploma', '')     if hasattr(professor, 'documentos') else '',
            professor.documentos.get('comprovante', '') if hasattr(professor, 'documentos') else '',
        ))
        professor.id = c.lastrowid
        conn.commit()
        conn.close()
        return professor.id

    def atualizar_professor(self, professor):
        conn = get_conn()
        c = conn.cursor()
        c.execute("""UPDATE professores SET
            nome=?, cpf=?, telefone=?, email=?, especialidade=?, salario=?,
            ativo=?, rg=?, data_nascimento=?, endereco=?, numero=?, complemento=?,
            bairro=?, cidade=?, cep=?, formacao=?, instituicao=?, ano_formacao=?, foto=?,
            doc_rg=?, doc_cpf=?, doc_diploma=?, doc_comprovante=?
            WHERE id=?""", (
            professor.nome, professor.cpf, professor.telefone, professor.email,
            professor.especialidade, professor.salario,
            1 if professor.ativo else 0,
            getattr(professor, 'rg', ''),
            getattr(professor, 'data_nascimento', ''),
            getattr(professor, 'endereco', ''),
            getattr(professor, 'numero', ''),
            getattr(professor, 'complemento', ''),
            getattr(professor, 'bairro', ''),
            getattr(professor, 'cidade', ''),
            getattr(professor, 'cep', ''),
            getattr(professor, 'formacao', ''),
            getattr(professor, 'instituicao', ''),
            getattr(professor, 'ano_formacao', ''),
            getattr(professor, 'foto', ''),
            professor.documentos.get('rg', '')          if hasattr(professor, 'documentos') else '',
            professor.documentos.get('cpf', '')         if hasattr(professor, 'documentos') else '',
            professor.documentos.get('diploma', '')     if hasattr(professor, 'documentos') else '',
            professor.documentos.get('comprovante', '') if hasattr(professor, 'documentos') else '',
            professor.id
        ))
        conn.commit()
        conn.close()
        return True

    def listar_professores(self):
        conn = get_conn()
        c = conn.cursor()
        c.execute("SELECT * FROM professores ORDER BY nome")
        rows = c.fetchall()
        conn.close()
        return [self._row_to_professor(r) for r in rows]

    def buscar_professor(self, id):
        conn = get_conn()
        c = conn.cursor()
        c.execute("SELECT * FROM professores WHERE id=?", (id,))
        row = c.fetchone()
        conn.close()
        return self._row_to_professor(row)
    
    def excluir_professor(self, id):
        conn = get_conn()
        c = conn.cursor()
        c.execute("UPDATE turmas SET professor_id = NULL WHERE professor_id=?", (id,))
        c.execute("DELETE FROM professores WHERE id=?", (id,))
        conn.commit()
        conn.close()

    # ==================== TURMAS ====================

    def _row_to_turma(self, row):
        if not row:
            return None
        from models import Turma
        
        row_dict = {key: row[key] for key in row.keys()}
        
        t = Turma(
            id=row_dict.get('id'),
            nome=row_dict.get('nome', ''),
            serie=row_dict.get('serie', ''),
            turno=row_dict.get('turno', ''),
            professor_id=row_dict.get('professor_id'),
            capacidade=row_dict.get('capacidade', 30),
            ano_letivo=row_dict.get('ano_letivo', 2025),
            status=row_dict.get('status', 'ativo')
        )
        t.data_criacao = row_dict.get('data_criacao', '')
        
        # Carregar alunos matriculados
        conn = get_conn()
        c = conn.cursor()
        c.execute("SELECT aluno_id FROM turma_alunos WHERE turma_id=?", (t.id,))
        t.alunos_matriculados = [r['aluno_id'] for r in c.fetchall()]
        conn.close()
        return t
        
    def adicionar_turma(self, turma):
        conn = get_conn()
        c = conn.cursor()
        c.execute("""INSERT INTO turmas 
            (nome, serie, turno, professor_id, capacidade, ano_letivo, status, data_criacao)
            VALUES (?,?,?,?,?,?,?,?)""", (
            turma.nome, 
            turma.serie, 
            turma.turno, 
            turma.professor_id,
            turma.capacidade, 
            getattr(turma, 'ano_letivo', datetime.now().year),
            getattr(turma, 'status', 'ativo'),
            datetime.now().strftime("%d/%m/%Y")
        ))
        turma.id = c.lastrowid
        conn.commit()
        conn.close()
        return turma.id
    
    def remover_aluno_da_turma(self, turma_id, aluno_id):
        """Remove um aluno de uma turma"""
        conn = get_conn()
        c = conn.cursor()
        
        try:
            # Remover da tabela de relacionamento
            c.execute("DELETE FROM turma_alunos WHERE turma_id=? AND aluno_id=?", (turma_id, aluno_id))
            
            # Atualizar o campo turma_id do aluno
            c.execute("UPDATE alunos SET turma_id = NULL WHERE id=?", (aluno_id,))
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Erro ao remover aluno da turma: {e}")
            conn.close()
            return False

    def listar_turmas(self):
        conn = get_conn()
        c = conn.cursor()
        c.execute("SELECT * FROM turmas ORDER BY nome")
        rows = c.fetchall()
        conn.close()
        return [self._row_to_turma(r) for r in rows]

    def buscar_turma(self, id):
        conn = get_conn()
        c = conn.cursor()
        c.execute("SELECT * FROM turmas WHERE id=?", (id,))
        row = c.fetchone()
        conn.close()
        return self._row_to_turma(row)

    def atualizar_turma(self, turma):
        conn = get_conn()
        c = conn.cursor()
        c.execute("""UPDATE turmas SET 
            nome=?, 
            serie=?, 
            turno=?, 
            professor_id=?, 
            capacidade=?, 
            ano_letivo=?, 
            status=?
            WHERE id=?""", (
            turma.nome, 
            turma.serie, 
            turma.turno, 
            turma.professor_id,
            turma.capacidade, 
            turma.ano_letivo,
            turma.status,
            turma.id
        ))
        conn.commit()
        conn.close()
        return True
    
    def excluir_turma(self, turma_id):
        """Excluir uma turma (apenas se não tiver alunos)"""
        conn = get_conn()
        c = conn.cursor()
        
        try:
            # Verificar se tem alunos na turma
            c.execute("SELECT COUNT(*) FROM turma_alunos WHERE turma_id=?", (turma_id,))
            count = c.fetchone()[0]
            
            if count > 0:
                conn.close()
                return False
            
            # Remover da tabela turmas
            c.execute("DELETE FROM turmas WHERE id=?", (turma_id,))
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Erro ao excluir turma: {e}")
            conn.close()
            return False

    def matricular_aluno(self, turma_id, aluno_id):
        turma = self.buscar_turma(turma_id)
        if turma and len(turma.alunos_matriculados) < turma.capacidade:
            if aluno_id not in turma.alunos_matriculados:
                conn = get_conn()
                c = conn.cursor()
                c.execute("INSERT OR IGNORE INTO turma_alunos (turma_id, aluno_id) VALUES (?,?)",
                          (turma_id, aluno_id))
                c.execute("UPDATE alunos SET turma_id=? WHERE id=?", (turma_id, aluno_id))
                conn.commit()
                conn.close()
                return True
        return False


        # ==================== NOTAS E BOLETIM ====================

    def listar_disciplinas(self):
        """Listar todas as disciplinas"""
        conn = get_conn()
        c = conn.cursor()
        c.execute("SELECT * FROM disciplinas WHERE ativo = 1 ORDER BY nome")
        rows = c.fetchall()
        conn.close()
        return [dict(r) for r in rows]

    def salvar_nota(self, aluno_id, disciplina_id, bimestre, ano, nota, recuperacao=None):
        """Salvar nota do aluno"""
        conn = get_conn()
        c = conn.cursor()
        
        # Verificar se já existe nota
        c.execute("""
            SELECT id FROM notas 
            WHERE aluno_id = ? AND disciplina_id = ? AND bimestre = ? AND ano = ?
        """, (aluno_id, disciplina_id, bimestre, ano))
        
        existe = c.fetchone()
        
        if existe:
            c.execute("""
                UPDATE notas SET nota = ?, recuperacao = ?, data_lancamento = ?
                WHERE aluno_id = ? AND disciplina_id = ? AND bimestre = ? AND ano = ?
            """, (nota, recuperacao, datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                aluno_id, disciplina_id, bimestre, ano))
        else:
            c.execute("""
                INSERT INTO notas (aluno_id, disciplina_id, bimestre, ano, nota, recuperacao, data_lancamento)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (aluno_id, disciplina_id, bimestre, ano, nota, recuperacao, 
                datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
        
        conn.commit()
        conn.close()
        return True

    def buscar_notas_aluno(self, aluno_id, ano):
        """Buscar todas as notas de um aluno por ano"""
        conn = get_conn()
        c = conn.cursor()
        
        c.execute("""
            SELECT n.*, d.nome as disciplina_nome, d.sigla
            FROM notas n
            JOIN disciplinas d ON n.disciplina_id = d.id
            WHERE n.aluno_id = ? AND n.ano = ?
            ORDER BY d.nome, n.bimestre
        """, (aluno_id, ano))
        
        rows = c.fetchall()
        conn.close()
        
        # Organizar notas por disciplina
        resultado = {}
        for row in rows:
            row_dict = dict(row)
            disc_id = row_dict['disciplina_id']
            if disc_id not in resultado:
                resultado[disc_id] = {
                    'id': disc_id,
                    'nome': row_dict['disciplina_nome'],
                    'sigla': row_dict['sigla'],
                    'notas': {1: None, 2: None, 3: None, 4: None},
                    'recuperacao': {1: None, 2: None, 3: None, 4: None}
                }
            bim = row_dict['bimestre']
            resultado[disc_id]['notas'][bim] = row_dict['nota']
            resultado[disc_id]['recuperacao'][bim] = row_dict.get('recuperacao')
        
        # Calcular médias
        for disc_id in resultado:
            notas = [n for n in resultado[disc_id]['notas'].values() if n is not None]
            if notas:
                resultado[disc_id]['media'] = sum(notas) / len(notas)
            else:
                resultado[disc_id]['media'] = 0
        
        return list(resultado.values())

    def calcular_media_geral(self, aluno_id, ano):
        """Calcular média geral do aluno"""
        disciplinas = self.buscar_notas_aluno(aluno_id, ano)
        if not disciplinas:
            return 0
        
        medias = [d['media'] for d in disciplinas if d['media'] > 0]
        if not medias:
            return 0
        
        return sum(medias) / len(medias)

    def buscar_frequencia_aluno(self, aluno_id, ano):
        """Buscar frequência do aluno"""
        # TODO: Implementar tabela de frequência
        return {
            'total_aulas': 160,
            'presencas': 148,
            'frequencia': 92.5
        }
        
    # ==================== MENSALIDADES ====================

    def _row_to_mensalidade(self, row):
        if not row:
            return None
        m = Mensalidade(
            id=row["id"],
            aluno_id=row["aluno_id"],
            mes=row["mes"],
            ano=row["ano"],
            valor=row["valor"],
            data_vencimento=row["data_vencimento"]
        )
        m.data_pagamento = row["data_pagamento"]
        m.status = StatusMensalidade(row["status"])
        m.valor_pago = row["valor_pago"] or 0
        m.desconto = row["desconto"] or 0
        m.juros = row["juros"] or 0
        m.observacao = row["observacao"] or ""
        return m

    def listar_mensalidades(self, aluno_id=None):
        conn = get_conn()
        c = conn.cursor()
        if aluno_id:
            c.execute("SELECT * FROM mensalidades WHERE aluno_id=? ORDER BY ano, mes", (aluno_id,))
        else:
            c.execute("SELECT * FROM mensalidades ORDER BY ano, mes")
        rows = c.fetchall()
        conn.close()
        return [self._row_to_mensalidade(r) for r in rows]

    def listar_mensalidades_por_aluno(self, aluno_id, ano=None):
        conn = get_conn()
        c = conn.cursor()
        if ano:
            c.execute("SELECT * FROM mensalidades WHERE aluno_id=? AND ano=? ORDER BY mes",
                      (aluno_id, ano))
        else:
            c.execute("SELECT * FROM mensalidades WHERE aluno_id=? ORDER BY ano, mes", (aluno_id,))
        rows = c.fetchall()
        conn.close()
        return [self._row_to_mensalidade(r) for r in rows]
    
    def listar_mensalidades_com_financeiro(self, aluno_id=None):
        """Listar mensalidades e seus status financeiros"""
        conn = get_conn()
        c = conn.cursor()
        
        if aluno_id:
            c.execute("""
                SELECT m.*, a.nome as aluno_nome, 
                    (SELECT status FROM lancamentos 
                        WHERE descricao LIKE '%' || a.nome || '%' 
                        AND data_pagamento IS NOT NULL 
                        LIMIT 1) as financeiro_status
                FROM mensalidades m
                JOIN alunos a ON m.aluno_id = a.id
                WHERE m.aluno_id = ?
                ORDER BY m.ano, m.mes
            """, (aluno_id,))
        else:
            c.execute("""
                SELECT m.*, a.nome as aluno_nome,
                    (SELECT status FROM lancamentos 
                        WHERE descricao LIKE '%' || a.nome || '%' 
                        AND data_pagamento IS NOT NULL 
                        LIMIT 1) as financeiro_status
                FROM mensalidades m
                JOIN alunos a ON m.aluno_id = a.id
                ORDER BY m.ano, m.mes
            """)
        
        rows = c.fetchall()
        conn.close()
        return [dict(r) for r in rows]

    def adicionar_mensalidade(self, mensalidade):
        conn = get_conn()
        c = conn.cursor()
        c.execute("""INSERT INTO mensalidades
            (aluno_id, mes, ano, valor, data_vencimento, status, data_pagamento,
            valor_pago, data_lancamento, desconto, juros, observacao)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""", (
            mensalidade.aluno_id, mensalidade.mes, mensalidade.ano,
            mensalidade.valor, mensalidade.data_vencimento,
            mensalidade.status.value if hasattr(mensalidade.status, 'value') else mensalidade.status,
            mensalidade.data_pagamento, mensalidade.valor_pago,
            datetime.now().strftime("%Y-%m-%d"),
            getattr(mensalidade, 'desconto', 0),
            getattr(mensalidade, 'juros', 0),
            getattr(mensalidade, 'observacao', '')
        ))
        mensalidade.id = c.lastrowid

        # Busca conta de Mensalidades no plano de contas (codigo 1.01)
        c.execute("SELECT id FROM plano_contas WHERE codigo='1.01'")
        conta_row = c.fetchone()
        conta_id = conta_row['id'] if conta_row else 1

        # Cria lançamento financeiro como Receita Pendente
        MESES = ['','Janeiro','Fevereiro','Março','Abril','Maio','Junho',
                'Julho','Agosto','Setembro','Outubro','Novembro','Dezembro']
        descricao = f"Mensalidade {MESES[mensalidade.mes]}/{mensalidade.ano}"
        
        # Busca nome do aluno para enriquecer a descrição
        c.execute("SELECT nome FROM alunos WHERE id=?", (mensalidade.aluno_id,))
        aluno_row = c.fetchone()
        if aluno_row:
            descricao += f" — {aluno_row['nome']}"

        c.execute("""INSERT INTO lancamentos
            (data, tipo, valor, conta_id, aluno_id, descricao, status,
            data_vencimento, data_cadastro)
            VALUES (?,?,?,?,?,?,?,?,?)""", (
            datetime.now().strftime("%Y-%m-%d"),
            'Receita',
            mensalidade.valor,
            conta_id,
            mensalidade.aluno_id,
            descricao,
            'Pendente',
            mensalidade.data_vencimento,
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ))
        lancamento_id = c.lastrowid

        # Vincula mensalidade ao lançamento
        c.execute("UPDATE mensalidades SET lancamento_id=? WHERE id=?",
                (lancamento_id, mensalidade.id))

        conn.commit()
        conn.close()
        return mensalidade.id

    def registrar_pagamento(self, mensalidade_id, valor_pago):
        """Registrar pagamento de mensalidade e criar lançamento financeiro"""
        conn = get_conn()
        c = conn.cursor()
        
        # Buscar dados da mensalidade
        c.execute("SELECT * FROM mensalidades WHERE id=?", (mensalidade_id,))
        mensalidade = c.fetchone()
        
        if not mensalidade:
            conn.close()
            return False
        
        # Atualizar mensalidade
        data_pag = datetime.now().strftime("%d/%m/%Y")
        data_pag_iso = datetime.now().strftime("%Y-%m-%d")
        status = StatusMensalidade.PAGO.value if valor_pago >= mensalidade['valor'] else StatusMensalidade.PENDENTE.value
        
        c.execute("""UPDATE mensalidades SET 
            valor_pago=?, data_pagamento=?, status=?
            WHERE id=?""", 
            (valor_pago, data_pag, status, mensalidade_id))
        
        # Criar lançamento financeiro (Receita)
        if status == StatusMensalidade.PAGO.value:
            # Buscar aluno para descrição
            c.execute("SELECT nome FROM alunos WHERE id=?", (mensalidade['aluno_id'],))
            aluno = c.fetchone()
            aluno_nome = aluno['nome'] if aluno else 'Aluno'
            
            # Criar lançamento no financeiro
            c.execute("""
                INSERT INTO lancamentos (
                    data, tipo, valor, conta_id, aluno_id, descricao, 
                    forma_pagamento, status, data_pagamento, data_cadastro
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                data_pag_iso,
                'Receita',
                valor_pago,
                1,  # ID da conta "Mensalidades" no plano de contas
                mensalidade['aluno_id'],
                f"Mensalidade - {aluno_nome} - {mensalidade['mes']}/{mensalidade['ano']}",
                'Dinheiro',  # Pode ser parametrizado depois
                'Pago',
                data_pag_iso,
                datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            ))
        
        conn.commit()
        conn.close()
        return True
    
    def lancar_mensalidade(self, mensalidade):
        return self.adicionar_mensalidade(mensalidade)

    # ==================== LANÇAMENTOS FINANCEIROS ====================

    def _row_to_lancamento(self, row):
        if not row:
            return None
        l = LancamentoFinanceiro(
            id=row["id"],
            data=row["data"],
            tipo=row["tipo"],
            valor=row["valor"],
            conta_id=row["conta_id"],
            aluno_id=row["aluno_id"],
            descricao=row["descricao"] or "",
            forma_pagamento=row["forma_pagamento"],
            tipo_documento=row["tipo_documento"],
            numero_documento=row["numero_documento"] or "",
            status=row["status"],
            data_vencimento=row["data_vencimento"],
            data_pagamento=row["data_pagamento"],
            observacao=row["observacao"] or "",
            caminho_documento=row["caminho_documento"] or ""
        )
        return l

    def adicionar_lancamento(self, lancamento):
        conn = get_conn()
        c = conn.cursor()
        c.execute("""INSERT INTO lancamentos
            (data, tipo, valor, conta_id, aluno_id, descricao, forma_pagamento,
             tipo_documento, numero_documento, status, data_vencimento, data_pagamento,
             observacao, caminho_documento, data_cadastro)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""", (
            lancamento.data, lancamento.tipo, lancamento.valor, lancamento.conta_id,
            lancamento.aluno_id, lancamento.descricao, lancamento.forma_pagamento,
            lancamento.tipo_documento, lancamento.numero_documento, lancamento.status,
            lancamento.data_vencimento, lancamento.data_pagamento,
            lancamento.observacao, lancamento.caminho_documento,
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ))
        lancamento.id = c.lastrowid
        conn.commit()
        conn.close()
        return lancamento.id

    def listar_lancamentos(self, tipo=None, status=None):
        conn = get_conn()
        c = conn.cursor()
        query = "SELECT * FROM lancamentos WHERE 1=1"
        params = []
        if tipo:
            query += " AND tipo=?"
            params.append(tipo)
        if status:
            query += " AND status=?"
            params.append(status)
        query += " ORDER BY data DESC"
        c.execute(query, params)
        rows = c.fetchall()
        conn.close()
        return [self._row_to_lancamento(r) for r in rows]
    
    def buscar_lancamento(self, id):
        conn = get_conn()
        c = conn.cursor()
        c.execute("SELECT * FROM lancamentos WHERE id=?", (id,))
        row = c.fetchone()
        conn.close()
        return self._row_to_lancamento(row)

    def atualizar_lancamento(self, lancamento):
        conn = get_conn()
        c = conn.cursor()
        c.execute("""UPDATE lancamentos SET
            data=?, tipo=?, valor=?, conta_id=?, aluno_id=?, descricao=?,
            forma_pagamento=?, tipo_documento=?, numero_documento=?, status=?,
            data_vencimento=?, data_pagamento=?, observacao=?, caminho_documento=?
            WHERE id=?""", (
            lancamento.data, lancamento.tipo, lancamento.valor, lancamento.conta_id,
            lancamento.aluno_id, lancamento.descricao, lancamento.forma_pagamento,
            lancamento.tipo_documento, lancamento.numero_documento, lancamento.status,
            lancamento.data_vencimento, lancamento.data_pagamento,
            lancamento.observacao, lancamento.caminho_documento,
            lancamento.id
        ))
        conn.commit()
        conn.close()
        
    def excluir_lancamento(self, id):
        conn = get_conn()
        c = conn.cursor()
        
        # Exclui mensalidade vinculada se existir
        c.execute("SELECT id FROM mensalidades WHERE lancamento_id=?", (id,))
        mens_row = c.fetchone()
        if mens_row:
            c.execute("DELETE FROM mensalidades WHERE id=?", (mens_row['id'],))

        # Exclui o lançamento
        c.execute("DELETE FROM lancamentos WHERE id=?", (id,))
        conn.commit()
        conn.close()

    def get_resumo_financeiro(self):
        conn = get_conn()
        c = conn.cursor()
        c.execute("SELECT COALESCE(SUM(valor),0) FROM lancamentos WHERE tipo='Receita' AND status='Pago'")
        total_receitas = c.fetchone()[0]
        c.execute("SELECT COALESCE(SUM(valor),0) FROM lancamentos WHERE tipo='Despesa' AND status='Pago'")
        total_despesas = c.fetchone()[0]
        conn.close()
        return {
            'total_receitas': total_receitas,
            'total_despesas': total_despesas,
            'saldo': total_receitas - total_despesas
        }

    # ==================== ESTATÍSTICAS ====================

    def get_estatisticas(self):
        conn = get_conn()
        c = conn.cursor()
        c.execute("SELECT COUNT(*) FROM alunos WHERE ativo=1")
        total_alunos = c.fetchone()[0]
        c.execute("SELECT COUNT(*) FROM professores WHERE ativo=1")
        total_professores = c.fetchone()[0]
        c.execute("SELECT COUNT(*) FROM turmas")
        total_turmas = c.fetchone()[0]
        c.execute("SELECT COUNT(*) FROM mensalidades WHERE status='Pendente'")
        mensalidades_pendentes = c.fetchone()[0]
        c.execute("SELECT COUNT(*) FROM mensalidades WHERE status='Pago'")
        mensalidades_pagas = c.fetchone()[0]
        c.execute("SELECT COALESCE(SUM(valor_pago),0) FROM mensalidades WHERE status='Pago'")
        total_recebido = c.fetchone()[0]
        conn.close()
        return {
            'total_alunos': total_alunos,
            'total_professores': total_professores,
            'total_turmas': total_turmas,
            'mensalidades_pendentes': mensalidades_pendentes,
            'mensalidades_pagas': mensalidades_pagas,
            'total_recebido': total_recebido
        }
   
    # ==================== FERIADOS ====================

    @property
    def feriados(self):
        """Lista todos os feriados do banco"""
        conn = get_conn()
        c = conn.cursor()
        c.execute("SELECT * FROM feriados ORDER BY data")
        rows = c.fetchall()
        conn.close()
        return [self._row_to_feriado(r) for r in rows]
    
    def _row_to_feriado(self, row):
        from models import Feriado
        if not row:
            return None
        f = Feriado(
            id=row["id"],
            data=row["data"],
            nome=row["nome"],
            tipo=row["tipo"],
            recorrente=bool(row["recorrente"])
        )
        return f
    
    def adicionar_feriado(self, feriado):
        """Adiciona novo feriado no banco"""
        conn = get_conn()
        c = conn.cursor()
        c.execute("""INSERT INTO feriados (data, nome, tipo, recorrente, ano)
                    VALUES (?,?,?,?,?)""", (
            feriado.data,
            feriado.nome,
            feriado.tipo,
            1 if feriado.recorrente else 0,
            int(feriado.data[:4])
        ))
        feriado.id = c.lastrowid
        conn.commit()
        conn.close()
        return feriado.id
    
    def remover_feriado(self, feriado_id):
        """Remove um feriado"""
        conn = get_conn()
        c = conn.cursor()
        c.execute("DELETE FROM feriados WHERE id=?", (feriado_id,))
        conn.commit()
        conn.close()
    
    def atualizar_feriado(self, feriado):
        """Atualiza feriado existente"""
        conn = get_conn()
        c = conn.cursor()
        c.execute("""UPDATE feriados SET data=?, nome=?, tipo=?, recorrente=?, ano=?
                    WHERE id=?""", (
            feriado.data,
            feriado.nome,
            feriado.tipo,
            1 if feriado.recorrente else 0,
            int(feriado.data[:4]),
            feriado.id
        ))
        conn.commit()
        conn.close()
    
    def listar_feriados_por_mes(self, ano, mes):
        """Lista feriados de um mês específico"""
        conn = get_conn()
        c = conn.cursor()
        c.execute("SELECT * FROM feriados WHERE ano=? AND substr(data,6,2)=? ORDER BY data",
                (ano, f"{mes:02d}"))
        rows = c.fetchall()
        conn.close()
        return [self._row_to_feriado(r) for r in rows]
    
    def carregar_feriados_automaticos(self, ano):
        """Carrega automaticamente os feriados para um ano no banco"""
        from feriados_data import obter_feriados_ano
        from models import Feriado
    
        # Verificar se já tem feriados para este ano
        conn = get_conn()
        c = conn.cursor()
        c.execute("SELECT COUNT(*) FROM feriados WHERE ano=?", (ano,))
        total = c.fetchone()[0]
        conn.close()
    
        if total > 0:
            print(f"Feriados para {ano} já carregados ({total} feriados)")
            return 0
    
        feriados_ano = obter_feriados_ano(ano)
        feriados_carregados = 0
    
        conn = get_conn()
        c = conn.cursor()
        for fd in feriados_ano:
            # Verificar se já existe exatamente esta data
            c.execute("SELECT COUNT(*) FROM feriados WHERE data=?", (fd['data'],))
            if c.fetchone()[0] == 0:
                c.execute("""INSERT INTO feriados (data, nome, tipo, recorrente, ano)
                            VALUES (?,?,?,?,?)""", (
                    fd['data'], fd['nome'], fd['tipo'], 0, ano
                ))
                feriados_carregados += 1
    
        conn.commit()
        conn.close()
        print(f"✅ {feriados_carregados} feriados carregados para {ano}")
        return feriados_carregados
    
    def calcular_dias_letivos_mes(self, ano, mes):
        """Calcula dias letivos de um mês descontando fins de semana e feriados"""
        import calendar
        from datetime import datetime
    
        conn = get_conn()
        c = conn.cursor()
        c.execute("SELECT data FROM feriados WHERE ano=? AND substr(data,6,2)=?",
                (ano, f"{mes:02d}"))
        dias_feriados = {int(row["data"][8:10]) for row in c.fetchall()}
        conn.close()
    
        num_dias = calendar.monthrange(ano, mes)[1]
        dias_letivos = 0
    
        for dia in range(1, num_dias + 1):
            data = datetime(ano, mes, dia)
            if data.weekday() >= 5:   # sábado ou domingo
                continue
            if dia in dias_feriados:  # feriado
                continue
            dias_letivos += 1
    
        return dias_letivos
    

    def calcular_dias_letivos_mes_com_ferias(self, ano, mes, ferias_ini=None, ferias_fim=None):
        """
        Calcula dias letivos de um mês descontando:
        - Fins de semana
        - Feriados cadastrados no banco
        - Período de férias informado (ferias_ini e ferias_fim são objetos date)
        """
        import calendar
        from datetime import datetime, date

        conn = get_conn()
        c = conn.cursor()
        c.execute("SELECT data FROM feriados WHERE ano=? AND substr(data,6,2)=?",
                (ano, f"{mes:02d}"))
        datas_feriados = {row["data"] for row in c.fetchall()}
        conn.close()

        num_dias = calendar.monthrange(ano, mes)[1]
        dias_letivos = 0

        for dia in range(1, num_dias + 1):
            d = date(ano, mes, dia)

            # Fim de semana
            if d.weekday() >= 5:
                continue

            # Feriado
            if d.strftime('%Y-%m-%d') in datas_feriados:
                continue

            # Período de férias
            if ferias_ini and ferias_fim and ferias_ini <= d <= ferias_fim:
                continue

            dias_letivos += 1

        return dias_letivos
    

    # ==================== PLANEJAMENTO DE AULAS ====================

    def adicionar_planejamento(self, dados):
        """Adicionar novo planejamento"""
        conn = get_conn()
        c = conn.cursor()
        
        c.execute("""
            INSERT INTO planejamentos (
                turma_id, ano, bimestre, campo_experiencia, direitos_aprendizagem,
                objetivos_codigos, orientacoes_didaticas, experiencias_propostas,
                dev_1_I, dev_1_A, dev_1_C,
                dev_2_I, dev_2_A, dev_2_C,
                dev_3_I, dev_3_A, dev_3_C,
                dev_4_I, dev_4_A, dev_4_C,
                data_criacao, data_atualizacao
            ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
        """, (
            dados['turma_id'], dados['ano'], dados['bimestre'], dados['campo_experiencia'],
            dados['direitos_aprendizagem'], dados['objetivos_codigos'],
            dados['orientacoes_didaticas'], dados['experiencias_propostas'],
            1 if dados.get('dev_1_I') else 0, 1 if dados.get('dev_1_A') else 0, 1 if dados.get('dev_1_C') else 0,
            1 if dados.get('dev_2_I') else 0, 1 if dados.get('dev_2_A') else 0, 1 if dados.get('dev_2_C') else 0,
            1 if dados.get('dev_3_I') else 0, 1 if dados.get('dev_3_A') else 0, 1 if dados.get('dev_3_C') else 0,
            1 if dados.get('dev_4_I') else 0, 1 if dados.get('dev_4_A') else 0, 1 if dados.get('dev_4_C') else 0,
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ))
        
        planejamento_id = c.lastrowid
        conn.commit()
        conn.close()
        return planejamento_id

    def listar_planejamentos(self, turma_id=None, ano=None, bimestre=None):
        """Listar planejamentos com filtros"""
        conn = get_conn()
        c = conn.cursor()
        
        query = "SELECT * FROM planejamentos WHERE 1=1"
        params = []
        
        if turma_id:
            query += " AND turma_id = ?"
            params.append(turma_id)
        if ano:
            query += " AND ano = ?"
            params.append(ano)
        if bimestre:
            query += " AND bimestre = ?"
            params.append(bimestre)
        
        query += " ORDER BY ano DESC, bimestre, campo_experiencia"
        
        c.execute(query, params)
        rows = c.fetchall()
        conn.close()
        return [dict(row) for row in rows]

    def buscar_planejamento(self, id):
        """Buscar planejamento por ID"""
        conn = get_conn()
        c = conn.cursor()
        c.execute("SELECT * FROM planejamentos WHERE id = ?", (id,))
        row = c.fetchone()
        conn.close()
        return dict(row) if row else None

    def atualizar_planejamento(self, id, dados):
        """Atualizar planejamento"""
        conn = get_conn()
        c = conn.cursor()
        
        c.execute("""
            UPDATE planejamentos SET
                turma_id = ?, ano = ?, bimestre = ?, campo_experiencia = ?,
                direitos_aprendizagem = ?, objetivos_codigos = ?,
                orientacoes_didaticas = ?, experiencias_propostas = ?,
                dev_1_I = ?, dev_1_A = ?, dev_1_C = ?,
                dev_2_I = ?, dev_2_A = ?, dev_2_C = ?,
                dev_3_I = ?, dev_3_A = ?, dev_3_C = ?,
                dev_4_I = ?, dev_4_A = ?, dev_4_C = ?,
                data_atualizacao = ?
            WHERE id = ?
        """, (
            dados['turma_id'], dados['ano'], dados['bimestre'], dados['campo_experiencia'],
            dados['direitos_aprendizagem'], dados['objetivos_codigos'],
            dados['orientacoes_didaticas'], dados['experiencias_propostas'],
            1 if dados.get('dev_1_I') else 0, 1 if dados.get('dev_1_A') else 0, 1 if dados.get('dev_1_C') else 0,
            1 if dados.get('dev_2_I') else 0, 1 if dados.get('dev_2_A') else 0, 1 if dados.get('dev_2_C') else 0,
            1 if dados.get('dev_3_I') else 0, 1 if dados.get('dev_3_A') else 0, 1 if dados.get('dev_3_C') else 0,
            1 if dados.get('dev_4_I') else 0, 1 if dados.get('dev_4_A') else 0, 1 if dados.get('dev_4_C') else 0,
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            id
        ))
        
        conn.commit()
        conn.close()
        return True

    def excluir_planejamento(self, id):
        """Excluir planejamento"""
        conn = get_conn()
        c = conn.cursor()
        c.execute("DELETE FROM planejamentos WHERE id = ?", (id,))
        conn.commit()
        conn.close()
        return True

        
    # ── ESCOLA ──────────────────────────────────────────────────
    def get_escola(self):
        conn = get_conn()
        c = conn.cursor()
        c.execute("SELECT * FROM escola LIMIT 1")
        row = c.fetchone()
        conn.close()
        return dict(row) if row else {}

    def salvar_escola(self, dados):
        conn = get_conn()
        c = conn.cursor()
        c.execute("SELECT id FROM escola LIMIT 1")
        existe = c.fetchone()
        if existe:
            c.execute("""UPDATE escola SET nome=?,cnpj=?,telefone=?,email=?,site=?,
                        endereco=?,numero=?,complemento=?,bairro=?,cidade=?,uf=?,cep=?,
                        logo=?,informacoes_adicionais=?
                        WHERE id=?""",
                    (dados['nome'], dados['cnpj'], dados['telefone'], dados['email'],
                    dados['site'], dados['endereco'], dados['numero'], dados['complemento'],
                    dados['bairro'], dados['cidade'], dados.get('uf',''),dados['cep'],
                    dados.get('logo',''), dados.get('informacoes_adicionais',''),
                    existe['id']))
        else:
            c.execute("""INSERT INTO escola (nome,cnpj,telefone,email,site,endereco,
                        numero,complemento,bairro,cidade,uf,cep,logo,informacoes_adicionais)
                        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                    (dados['nome'], dados['cnpj'], dados['telefone'], dados['email'],
                    dados['site'], dados['endereco'], dados['numero'], dados['complemento'],
                    dados['bairro'], dados['cidade'], dados.get('uf',''), dados['cep'],
                    dados.get('logo',''), dados.get('informacoes_adicionais','')))
        conn.commit()
        conn.close()


    # ── CONTAS BANCÁRIAS ─────────────────────────────────────────
    def listar_contas_bancarias(self):
        conn = get_conn()
        c = conn.cursor()
        c.execute("SELECT * FROM contas_bancarias ORDER BY banco")
        rows = c.fetchall()
        conn.close()
        return [dict(r) for r in rows]

    def salvar_conta_bancaria(self, dados):
        conn = get_conn()
        c = conn.cursor()
        if dados.get('id'):
            c.execute("""UPDATE contas_bancarias SET banco=?,agencia=?,conta=?,tipo=?,
                        titular=?,pix=?,ativo=? WHERE id=?""",
                    (dados['banco'], dados['agencia'], dados['conta'], dados['tipo'],
                    dados['titular'], dados['pix'], dados.get('ativo',1), dados['id']))
        else:
            c.execute("""INSERT INTO contas_bancarias (banco,agencia,conta,tipo,titular,pix)
                        VALUES (?,?,?,?,?,?)""",
                    (dados['banco'], dados['agencia'], dados['conta'],
                    dados['tipo'], dados['titular'], dados['pix']))
        conn.commit()
        conn.close()

    def excluir_conta_bancaria(self, id):
        conn = get_conn()
        c = conn.cursor()
        c.execute("DELETE FROM contas_bancarias WHERE id=?", (id,))
        conn.commit()
        conn.close()

    # ── DIRETORES ────────────────────────────────────────────────
    def listar_diretores(self):
        conn = get_conn()
        c = conn.cursor()
        c.execute("SELECT * FROM diretores ORDER BY nome")
        rows = c.fetchall()
        conn.close()
        return [dict(r) for r in rows]

    def buscar_diretor(self, id):
        conn = get_conn()
        c = conn.cursor()
        c.execute("SELECT * FROM diretores WHERE id=?", (id,))
        row = c.fetchone()
        conn.close()
        return dict(row) if row else None

    def salvar_diretor(self, dados):
        conn = get_conn()
        c = conn.cursor()
        if dados.get('id'):
            c.execute("""UPDATE diretores SET nome=?,cpf=?,rg=?,data_nascimento=?,
                        telefone=?,email=?,cargo=?,especialidade=?,formacao=?,instituicao=?,
                        endereco=?,numero=?,complemento=?,bairro=?,cidade=?,cep=?,ativo=?
                        WHERE id=?""",
                    (dados['nome'], dados['cpf'], dados['rg'], dados['data_nascimento'],
                    dados['telefone'], dados['email'], dados['cargo'], dados['especialidade'],
                    dados['formacao'], dados['instituicao'], dados['endereco'], dados['numero'],
                    dados['complemento'], dados['bairro'], dados['cidade'], dados['cep'],
                    dados.get('ativo', 1), dados['id']))
        else:
            c.execute("""INSERT INTO diretores (nome,cpf,rg,data_nascimento,telefone,email,
                        cargo,especialidade,formacao,instituicao,endereco,numero,complemento,
                        bairro,cidade,cep,data_cadastro)
                        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                    (dados['nome'], dados['cpf'], dados['rg'], dados['data_nascimento'],
                    dados['telefone'], dados['email'], dados['cargo'], dados['especialidade'],
                    dados['formacao'], dados['instituicao'], dados['endereco'], dados['numero'],
                    dados['complemento'], dados['bairro'], dados['cidade'], dados['cep'],
                    datetime.now().strftime("%Y-%m-%d")))
        conn.commit()
        conn.close()

    def excluir_diretor(self, id):
        conn = get_conn()
        c = conn.cursor()
        c.execute("DELETE FROM diretores WHERE id=?", (id,))
        conn.commit()
        conn.close()

    # ── AUTENTICAÇÃO ─────────────────────────────────────────────
    def buscar_usuario_por_email(self, email):
        conn = get_conn()
        c = conn.cursor()
        c.execute("SELECT * FROM usuarios WHERE email=? AND ativo=1", (email,))
        row = c.fetchone()
        conn.close()
        return dict(row) if row else None

    def criar_usuario(self, nome, email, senha_hash, perfil='padrao', diretor_id=None):
        conn = get_conn()
        c = conn.cursor()
        c.execute("""INSERT INTO usuarios (nome,email,senha_hash,perfil,diretor_id)
                    VALUES (?,?,?,?,?)""",
                (nome, email, senha_hash, perfil, diretor_id))
        conn.commit()
        conn.close()

    def atualizar_ultimo_acesso(self, usuario_id):
        conn = get_conn()
        c = conn.cursor()
        c.execute("UPDATE usuarios SET ultimo_acesso=? WHERE id=?",
                (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), usuario_id))
        conn.commit()
        conn.close()

    # ─── FORNECEDORES ────────────────────────────────────────────

    def listar_fornecedores(self):
        """Listar todos os fornecedores ativos"""
        conn = get_conn()
        c = conn.cursor()
        c.execute("SELECT * FROM fornecedores WHERE ativo = 1 ORDER BY nome")
        rows = c.fetchall()
        conn.close()
        return [dict(r) for r in rows]

    def get_fornecedor(self, fornecedor_id):
        conn = get_conn()
        c = conn.cursor()
        c.execute("SELECT * FROM fornecedores WHERE id=?", (fornecedor_id,))
        row = c.fetchone()
        conn.close()
        return dict(row) if row else None

    def salvar_fornecedor(self, dados):
        conn = get_conn()
        c = conn.cursor()
        c.execute("""
            INSERT INTO fornecedores
                (tipo, nome, documento, telefone, email, site,
                endereco, numero, complemento, bairro, cidade, uf, cep,
                banco, agencia, conta, tipo_conta, pix, observacao)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
        """, (
            dados['tipo'], dados['nome'], dados.get('documento',''),
            dados.get('telefone',''), dados.get('email',''), dados.get('site',''),
            dados.get('endereco',''), dados.get('numero',''), dados.get('complemento',''),
            dados.get('bairro',''), dados.get('cidade',''), dados.get('uf',''),
            dados.get('cep',''), dados.get('banco',''), dados.get('agencia',''),
            dados.get('conta',''), dados.get('tipo_conta',''), dados.get('pix',''),
            dados.get('observacao','')
        ))
        conn.commit()
        conn.close()

    def atualizar_fornecedor(self, fornecedor_id, dados):
        conn = get_conn()
        c = conn.cursor()
        c.execute("""
            UPDATE fornecedores SET
                tipo=?, nome=?, documento=?, telefone=?, email=?, site=?,
                endereco=?, numero=?, complemento=?, bairro=?, cidade=?, uf=?, cep=?,
                banco=?, agencia=?, conta=?, tipo_conta=?, pix=?, observacao=?
            WHERE id=?
        """, (
            dados['tipo'], dados['nome'], dados.get('documento',''),
            dados.get('telefone',''), dados.get('email',''), dados.get('site',''),
            dados.get('endereco',''), dados.get('numero',''), dados.get('complemento',''),
            dados.get('bairro',''), dados.get('cidade',''), dados.get('uf',''),
            dados.get('cep',''), dados.get('banco',''), dados.get('agencia',''),
            dados.get('conta',''), dados.get('tipo_conta',''), dados.get('pix',''),
            dados.get('observacao',''), fornecedor_id
        ))
        conn.commit()
        conn.close()

    def desativar_fornecedor(self, fornecedor_id):
        conn = get_conn()
        c = conn.cursor()
        c.execute("UPDATE fornecedores SET ativo=0 WHERE id=?", (fornecedor_id,))
        conn.commit()
        conn.close()

    def buscar_fornecedor(self, id):
        """Buscar fornecedor por ID"""
        conn = get_conn()
        c = conn.cursor()
        c.execute("SELECT * FROM fornecedores WHERE id = ?", (id,))
        row = c.fetchone()
        conn.close()
        return dict(row) if row else None
       
    # ─── LANÇAMENTOS ────────────────────────────────────────────

    def _row_to_lancamento(self, row):
        if not row:
            return None
        l = LancamentoFinanceiro(
            id=row["id"],
            data=row["data"],
            tipo=row["tipo"],
            valor=row["valor"],
            conta_id=row["conta_id"],
            aluno_id=row["aluno_id"],
            descricao=row["descricao"] or "",
            forma_pagamento=row["forma_pagamento"],
            tipo_documento=row["tipo_documento"],
            numero_documento=row["numero_documento"] or "",
            status=row["status"],
            data_vencimento=row["data_vencimento"],
            data_pagamento=row["data_pagamento"],
            observacao=row["observacao"] or "",
            caminho_documento=row["caminho_documento"] or ""
        )
        # Novos campos — com fallback pois podem não existir em registros antigos
        l.professor_id   = row["professor_id"]   if "professor_id"   in row.keys() else None
        l.fornecedor_id  = row["fornecedor_id"]  if "fornecedor_id"  in row.keys() else None
        l.mensalidade_id = row["mensalidade_id"] if "mensalidade_id" in row.keys() else None
        l.data_cadastro  = row["data_cadastro"]  if "data_cadastro"  in row.keys() else None
        return l
    
    def buscar_lancamento(self, id):
        """Buscar lançamento por ID"""
        conn = get_conn()
        c = conn.cursor()
        c.execute("SELECT * FROM lancamentos WHERE id = ?", (id,))
        row = c.fetchone()
        conn.close()
        
        if row:
            # Converter para objeto LancamentoFinanceiro
            from models import LancamentoFinanceiro
            return LancamentoFinanceiro(
                id=row['id'],
                data=row['data'],
                tipo=row['tipo'],
                valor=row['valor'],
                conta_id=row['conta_id'],
                aluno_id=row['aluno_id'],
                descricao=row['descricao'],
                forma_pagamento=row['forma_pagamento'],
                tipo_documento=row['tipo_documento'],
                numero_documento=row['numero_documento'],
                status=row['status'],
                data_vencimento=row['data_vencimento'],
                data_pagamento=row['data_pagamento'],
                observacao=row['observacao'],
                caminho_documento=row['caminho_documento']
            )
        return None

    def atualizar_lancamento(self, lancamento):
        conn = get_conn()
        c = conn.cursor()
        c.execute("""UPDATE lancamentos SET
            data=?, tipo=?, valor=?, conta_id=?, aluno_id=?, professor_id=?,
            fornecedor_id=?, mensalidade_id=?, descricao=?, forma_pagamento=?,
            tipo_documento=?, numero_documento=?, status=?, data_vencimento=?,
            data_pagamento=?, observacao=?, caminho_documento=?
            WHERE id=?""", (
            lancamento.data, lancamento.tipo, lancamento.valor, lancamento.conta_id,
            lancamento.aluno_id,
            getattr(lancamento, 'professor_id',   None),
            getattr(lancamento, 'fornecedor_id',  None),
            getattr(lancamento, 'mensalidade_id', None),
            lancamento.descricao, lancamento.forma_pagamento,
            lancamento.tipo_documento, lancamento.numero_documento, lancamento.status,
            lancamento.data_vencimento, lancamento.data_pagamento,
            lancamento.observacao,
            getattr(lancamento, 'caminho_documento', ''),
            lancamento.id
        ))
        conn.commit()
        conn.close()

    # ==================== PLANO DE AULA DIÁRIO ====================

    def adicionar_plano_aula(self, dados):
        """Adicionar novo plano de aula"""
        conn = get_conn()
        c = conn.cursor()
        
        c.execute("""
            INSERT INTO planos_aula_diario (
                data, turma_id, tema, campo_experiencia, objetivos_aprendizagem,
                atividades, recursos_didaticos, avaliacao, criado_em
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            dados['data'], dados['turma_id'], dados['tema'], dados['campo_experiencia'],
            dados['objetivos_aprendizagem'], dados['atividades'], dados['recursos_didaticos'],
            dados['avaliacao'], datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ))
        
        plano_id = c.lastrowid
        conn.commit()
        conn.close()
        return plano_id

    def listar_planos_aula(self, turma_id=None):
        """Listar planos de aula"""
        conn = get_conn()
        c = conn.cursor()
        
        if turma_id:
            c.execute("""
                SELECT p.*, t.nome as turma_nome 
                FROM planos_aula_diario p
                JOIN turmas t ON p.turma_id = t.id
                WHERE p.turma_id = ?
                ORDER BY p.data DESC
            """, (turma_id,))
        else:
            c.execute("""
                SELECT p.*, t.nome as turma_nome 
                FROM planos_aula_diario p
                JOIN turmas t ON p.turma_id = t.id
                ORDER BY p.data DESC
            """)
        
        rows = c.fetchall()
        conn.close()
        return [dict(r) for r in rows]

    def buscar_plano_aula(self, id):
        """Buscar plano de aula por ID"""
        conn = get_conn()
        c = conn.cursor()
        c.execute("""
            SELECT p.*, t.nome as turma_nome, t.serie, t.turno
            FROM planos_aula_diario p
            JOIN turmas t ON p.turma_id = t.id
            WHERE p.id = ?
        """, (id,))
        row = c.fetchone()
        conn.close()
        return dict(row) if row else None

    def atualizar_plano_aula(self, id, dados):
        """Atualizar plano de aula"""
        conn = get_conn()
        c = conn.cursor()
        
        c.execute("""
            UPDATE planos_aula_diario SET
                data = ?, turma_id = ?, tema = ?, campo_experiencia = ?,
                objetivos_aprendizagem = ?, atividades = ?, recursos_didaticos = ?,
                avaliacao = ?
            WHERE id = ?
        """, (
            dados['data'], dados['turma_id'], dados['tema'], dados['campo_experiencia'],
            dados['objetivos_aprendizagem'], dados['atividades'], dados['recursos_didaticos'],
            dados['avaliacao'], id
        ))
        
        conn.commit()
        conn.close()
        return True

    def excluir_plano_aula(self, id):
        """Excluir plano de aula"""
        conn = get_conn()
        c = conn.cursor()
        c.execute("DELETE FROM planos_aula_diario WHERE id = ?", (id,))
        conn.commit()
        conn.close()
        return True

# Instância global
db = Database()
