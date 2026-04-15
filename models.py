from datetime import datetime, date
from enum import Enum

class Mensalidade:
    def __init__(self, id, aluno_id, mes, ano, valor, data_vencimento, contrato_id=None):
        self.id = id
        self.aluno_id = aluno_id
        self.mes = mes
        self.ano = ano
        self.valor = valor
        self.data_vencimento = data_vencimento
        self.data_pagamento = None
        self.status = StatusMensalidade.PENDENTE
        self.valor_pago = 0
        self.contrato_id = contrato_id  # Vínculo com contrato
        self.data_lancamento = datetime.now().strftime("%Y-%m-%d")
        self.desconto = 0
        self.juros = 0
        self.observacao = ""

class ContratoMensalidade:
    def __init__(self, id, aluno_id, ano_letivo, valor_mensalidade, 
                 data_inicio, data_fim, status="Ativo"):
        self.id = id
        self.aluno_id = aluno_id
        self.ano_letivo = ano_letivo
        self.valor_mensalidade = valor_mensalidade
        self.data_inicio = data_inicio
        self.data_fim = data_fim
        self.status = status
        self.data_criacao = datetime.now().strftime("%Y-%m-%d")
        self.mensalidades_geradas = 0
        self.total_mensalidades = 12

class StatusMensalidade(Enum):
    PENDENTE = "Pendente"
    PAGO = "Pago"
    ATRASADO = "Atrasado"    

class LancamentoFinanceiro:
    def __init__(self,
                 id=None,
                 data=None,
                 tipo=None,
                 valor=0.0,
                 conta_id=None,
                 descricao="",
                 aluno_id=None,
                 professor_id=None,
                 fornecedor_id=None,
                 mensalidade_id=None,
                 forma_pagamento=None,
                 tipo_documento=None,
                 numero_documento="",
                 status="Pendente",
                 data_vencimento=None,
                 data_pagamento=None,
                 observacao="",
                 caminho_documento="",
                 data_cadastro=None):
        self.id               = id
        self.data             = data
        self.tipo             = tipo
        self.valor            = valor
        self.conta_id         = conta_id
        self.descricao        = descricao
        self.aluno_id         = aluno_id
        self.professor_id     = professor_id
        self.fornecedor_id    = fornecedor_id
        self.mensalidade_id   = mensalidade_id
        self.forma_pagamento  = forma_pagamento
        self.tipo_documento   = tipo_documento
        self.numero_documento = numero_documento
        self.status           = status
        self.data_vencimento  = data_vencimento
        self.data_pagamento   = data_pagamento
        self.observacao       = observacao
        self.caminho_documento = caminho_documento
        self.data_cadastro    = data_cadastro

class Aluno:
    def __init__(self, id, nome, cpf, data_nascimento, telefone, email, endereco, turma_id=None):
        self.id = id
        self.nome = nome
        self.cpf = cpf
        self.data_nascimento = data_nascimento
        self.telefone = telefone
        self.email = email
        self.endereco = endereco
        self.turma_id = turma_id
        self.data_cadastro = datetime.now().strftime("%d/%m/%Y")
        self.ativo = True
        
        # Novos campos
        self.rg = ""
        self.numero = ""
        self.complemento = ""
        self.bairro = ""
        self.cidade = ""
        self.cep = ""
        self.data_matricula = datetime.now().strftime("%Y-%m-%d")
        
        # Campos para arquivos
        self.foto = ""  # Caminho da foto
        self.documentos = {
            'rg': '',
            'cpf': '',
            'comprovante': '',
            'certidao': ''
        }

class Professor:
    def __init__(self, id, nome, cpf, telefone, email, especialidade, salario):
        self.id = id
        self.nome = nome
        self.cpf = cpf
        self.telefone = telefone
        self.email = email
        self.especialidade = especialidade
        self.salario = salario
        self.data_contratacao = datetime.now().strftime("%d/%m/%Y")
        self.ativo = True
        
        # Novos campos
        self.rg = ""
        self.data_nascimento = ""
        self.endereco = ""
        self.numero = ""
        self.complemento = ""
        self.bairro = ""
        self.cidade = ""
        self.cep = ""
        self.formacao = ""
        self.instituicao = ""
        self.ano_formacao = ""
        
        # Campos para arquivos
        self.foto = ""
        self.documentos = {
            'rg': '',
            'cpf': '',
            'diploma': '',
            'comprovante': ''
        }

class Turma:
    def __init__(self, id, nome, serie, turno, professor_id, capacidade=30, ano_letivo=None, status="ativo"):
        self.id = id
        self.nome = nome
        self.serie = serie
        self.turno = turno
        self.professor_id = professor_id
        self.capacidade = capacidade
        self.alunos_matriculados = []
        self.ano_letivo = ano_letivo or datetime.now().year
        self.status = status  # 'ativo' ou 'inativo'
        self.data_criacao = datetime.now().strftime("%d/%m/%Y")

class TipoLancamento(Enum):
    RECEITA = "Receita"
    DESPESA = "Despesa"

class FormaPagamento(Enum):
    DINHEIRO = "Dinheiro"
    PIX = "PIX"
    CARTAO = "Cartão"
    BOLETO = "Boleto"
    TRANSFERENCIA = "Transferência"

class StatusLancamento(Enum):
    PAGO = "Pago"
    PENDENTE = "Pendente"
    VENCIDO = "Vencido"
    CANCELADO = "Cancelado"

class TipoDocumento(Enum):
    NOTA_FISCAL = "Nota Fiscal"
    RECIBO = "Recibo"
    CONTRATO = "Contrato"
    BOLETO = "Boleto"
    OUTRO = "Outro"

class PlanoContas:
    def __init__(self, id, codigo, nome, tipo, categoria, pai_id=None):
        self.id = id
        self.codigo = codigo
        self.nome = nome
        self.tipo = tipo
        self.categoria = categoria
        self.pai_id = pai_id

# ==================== MODELOS PEDAGÓGICOS ====================

class Bimestre(Enum):
    PRIMEIRO = 1
    SEGUNDO = 2
    TERCEIRO = 3
    QUARTO = 4

class Disciplina:
    def __init__(self, id, nome, carga_horaria, serie, professor_id):
        self.id = id
        self.nome = nome
        self.carga_horaria = carga_horaria
        self.serie = serie
        self.professor_id = professor_id
        self.ativo = True

class Nota:
    def __init__(self, id, aluno_id, disciplina_id, bimestre, ano, nota, recuperacao=None):
        self.id = id
        self.aluno_id = aluno_id
        self.disciplina_id = disciplina_id
        self.bimestre = bimestre
        self.ano = ano
        self.nota = nota
        self.recuperacao = recuperacao
        self.data_lancamento = datetime.now().strftime("%Y-%m-%d")
        self.lancado_por = "Admin"

class Frequencia:
    def __init__(self, id, aluno_id, disciplina_id, data, presente, justificativa=""):
        self.id = id
        self.aluno_id = aluno_id
        self.disciplina_id = disciplina_id
        self.data = data
        self.presente = presente  # True = presente, False = falta
        self.justificativa = justificativa
        self.data_registro = datetime.now().strftime("%Y-%m-%d")

class Avaliacao:
    def __init__(self, id, disciplina_id, turma_id, titulo, tipo, data, valor, descricao=""):
        self.id = id
        self.disciplina_id = disciplina_id
        self.turma_id = turma_id
        self.titulo = titulo
        self.tipo = tipo  # Prova, Trabalho, Seminário, etc
        self.data = data
        self.valor = valor
        self.descricao = descricao
        self.criado_em = datetime.now().strftime("%Y-%m-%d")

class ConteudoProgramatico:
    def __init__(self, id, disciplina_id, bimestre, ano, titulo, descricao):
        self.id = id
        self.disciplina_id = disciplina_id
        self.bimestre = bimestre
        self.ano = ano
        self.titulo = titulo
        self.descricao = descricao
        self.data_criacao = datetime.now().strftime("%Y-%m-%d")

# ==================== CALENDÁRIO ESCOLAR ====================

class Feriado:
    def __init__(self, id, data, nome, tipo, recorrente=False, data_fim=None):
        self.id = id
        self.data = data  # formato YYYY-MM-DD (data início para intervalos)
        self.data_fim = data_fim  # formato YYYY-MM-DD (para intervalos)
        self.nome = nome
        self.tipo = tipo  # feriado, recesso, evento, reposicao
        self.recorrente = recorrente  # Se repete todo ano
        self.ano = int(data[:4]) if data else None
        self.intervalo = data_fim is not None  # Se é um intervalo

class DiaLetivo:
    def __init__(self, id, data, tipo, observacao=""):
        self.id = id
        self.data = data
        self.tipo = tipo  # Letivo, Não Letivo, Reposição, Evento
        self.observacao = observacao
        self.ano = int(data[:4])

class PeriodoLetivo:
    def __init__(self, id, ano, nome, data_inicio, data_fim, bimestre):
        self.id = id
        self.ano = ano
        self.nome = nome
        self.data_inicio = data_inicio
        self.data_fim = data_fim
        self.bimestre = bimestre  # 1,2,3,4

# ==================== PLANEJAMENTO DE AULAS ====================

class PlanejamentoAula:
    def __init__(self, id, turma_id, professor_id, ano, bimestre, campo_experiencia, 
                 direitos_aprendizagem, codigos_objetivos, objetivos_codigos,
                 orientacoes_didaticas, experiencias_propostas, desenvolvimento=None):
        self.id = id
        self.turma_id = turma_id
        self.professor_id = professor_id
        self.ano = ano
        self.bimestre = bimestre  # 1,2,3,4
        self.campo_experiencia = campo_experiencia
        self.direitos_aprendizagem = direitos_aprendizagem  # Lista ou texto
        self.codigos_objetivos = codigos_objetivos  # Lista de códigos
        self.objetivos_codigos = objetivos_codigos  # Texto descritivo
        self.orientacoes_didaticas = orientacoes_didaticas
        self.experiencias_propostas = experiencias_propostas
        self.desenvolvimento = desenvolvimento or {}  # Dict com bimestres: {1: {'I': True, 'A': False, 'C': False}}
        self.data_criacao = datetime.now().strftime("%Y-%m-%d")
        self.data_atualizacao = datetime.now().strftime("%Y-%m-%d")

class CampoExperienciaBNCC:
    """Campos de Experiência da BNCC para Educação Infantil"""
    CAMPOS = [
        {"id": 1, "nome": "O EU, O OUTRO E O NÓS", "sigla": "EO"},
        {"id": 2, "nome": "CORPO, GESTOS E MOVIMENTOS", "sigla": "CG"},
        {"id": 3, "nome": "TRAÇOS, SONS, CORES E FORMAS", "sigla": "TS"},
        {"id": 4, "nome": "ESCUTA, FALA, PENSAMENTO E IMAGINAÇÃO", "sigla": "EF"},
        {"id": 5, "nome": "ESPAÇOS, TEMPOS, QUANTIDADES, RELAÇÕES E TRANSFORMAÇÕES", "sigla": "ET"}
    ]
    
    @staticmethod
    def get_campos():
        return CampoExperienciaBNCC.CAMPOS

class DireitoAprendizagemBNCC:
    """Direitos de Aprendizagem da BNCC"""
    DIREITOS = [
        {"id": 1, "nome": "CONVIVER", "descricao": "com crianças e adultos em pequenos e grandes grupos, reconhecer e respeitar as diferentes identidades e pertencimento étnico-racial, de gênero e de religião."},
        {"id": 2, "nome": "BRINCAR", "descricao": "com diferentes parceiros, envolver-se em variadas brincadeiras e jogos de regras, reconhecer o sentido do singular, do coletivo, da autonomia e da solidariedade, constituindo as culturas infantis."},
        {"id": 3, "nome": "PARTICIPAR", "descricao": "das situações do cotidiano, tanto as ligadas ao cuidado de si e do ambiente, como às atividades propostas pelo professor, e de decisões relativas à escola, aprendendo a respeitar os ritmos, os interesses e os desejos das outras pessoas."},
        {"id": 4, "nome": "EXPLORAR", "descricao": "ambientes e situações, de diferentes formas, com pessoas e grupos sociais diversos, ampliando a noção de mundo e sua sensibilidade em relação aos outros."},
        {"id": 5, "nome": "EXPRESSAR", "descricao": "às outras crianças e/ou adultos suas necessidades, emoções, sentimentos, dúvidas, hipóteses, descobertas, opiniões, oposições, utilizando diferentes linguagens, de modo autônomo e criativo."},
        {"id": 6, "nome": "CONHECER-SE", "descricao": "nas interações e construir uma identidade pessoal e cultural, valorizar suas próprias características e as das outras crianças e adultos, constituindo uma confiança em si e uma atitude acolhedora e respeitosa em relação aos outros."}
    ]
    
    @staticmethod
    def get_direitos():
        return DireitoAprendizagemBNCC.DIREITOS
    