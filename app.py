import calendar
import os
import requests
import json
from flask import Flask, render_template, request, redirect, url_for, flash, session, send_from_directory, jsonify
from models import Aluno, Professor, Turma, Mensalidade, StatusMensalidade, LancamentoFinanceiro
from database import db, get_conn
from datetime import datetime, date
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from flask import session
from functools import wraps
from flask import session, redirect, url_for, flash


app = Flask(__name__)
app.secret_key = 'sua_chave_secreta_escolar_2024'

@app.context_processor
def inject_escola():
    from database import db  # ou como você importa a classe
    return {'escola': db.get_escola()}

# ==================== DECORATORS DE AUTENTICAÇÃO ====================

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'usuario_id' not in session:
            flash('Por favor, faça login para acessar o sistema.', 'error')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'usuario_id' not in session:
            flash('Por favor, faça login para acessar o sistema.', 'error')
            return redirect(url_for('login'))
        if session.get('perfil') != 'admin':
            flash('Acesso negado. Você não tem permissão para acessar esta área.', 'error')
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated_function

# ==================== ROTAS LOGIN ====================

@app.route('/logout')
def logout():
    """Sair do sistema"""
    session.clear()
    flash('Você saiu do sistema.', 'info')
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Página de login"""
    if request.method == 'POST':
        email = request.form['email']
        senha = request.form['senha']
        
        # Buscar usuário no banco
        conn = get_conn()
        c = conn.cursor()
        c.execute("SELECT id, nome, email, senha_hash, perfil, ativo FROM usuarios WHERE email = ?", (email,))
        usuario = c.fetchone()
        conn.close()
        
        if usuario and usuario[5] == 1:  # Verifica se está ativo
            # Verificar senha
            if check_password_hash(usuario[3], senha):
                session['usuario_id'] = usuario[0]
                session['usuario_nome'] = usuario[1]
                session['usuario_email'] = usuario[2]
                session['perfil'] = usuario[4]
                
                # Atualizar último acesso
                conn = get_conn()
                c = conn.cursor()
                c.execute("UPDATE usuarios SET ultimo_acesso = ? WHERE id = ?", 
                         (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), usuario[0]))
                conn.commit()
                conn.close()
                
                flash(f'Bem-vindo, {usuario[1]}!', 'success')
                
                # Redirecionar para página anterior ou dashboard
                next_page = request.args.get('next')
                if next_page:
                    return redirect(next_page)
                return redirect(url_for('index'))
            else:
                flash('Senha incorreta!', 'error')
        else:
            flash('Usuário não encontrado ou inativo!', 'error')
    
    return render_template('login.html')

@app.route('/perfil/alterar-senha', methods=['POST'])
@login_required
def alterar_senha():
    senha_atual = request.form['senha_atual']
    nova_senha = request.form['nova_senha']
    confirmar_senha = request.form['confirmar_senha']
    
    if nova_senha != confirmar_senha:
        flash('As senhas não conferem!', 'error')
        return redirect(url_for('perfil'))
    
    # Verificar senha atual
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT senha_hash FROM usuarios WHERE id = %s", (session['usuario_id'],))
    usuario = c.fetchone()
    
    if not check_password_hash(usuario[0], senha_atual):
        flash('Senha atual incorreta!', 'error')
        return redirect(url_for('perfil'))
    
    # Atualizar senha
    nova_hash = generate_password_hash(nova_senha)
    c.execute("UPDATE usuarios SET senha_hash = %s WHERE id = %s", (nova_hash, session['usuario_id']))
    conn.commit()
    conn.close()
    
    flash('Senha alterada com sucesso!', 'success')
    return redirect(url_for('perfil'))

# ==================== ROTAS BUSCAR CNPJ ====================

@app.route('/api/buscar-cnpj/<cnpj>')
@login_required
def api_buscar_cnpj(cnpj):
    """Buscar dados do CNPJ via backend"""
    # Limpar CNPJ
    cnpj_limpo = cnpj.replace('.', '').replace('/', '').replace('-', '')
    
    if len(cnpj_limpo) != 14:
        return jsonify({'error': 'CNPJ inválido'}), 400
    
    try:
        # Tentar BrasilAPI
        response = requests.get(f'https://brasilapi.com.br/api/cnpj/v1/{cnpj_limpo}', timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            return jsonify({
                'success': True,
                'razao_social': data.get('razao_social', ''),
                'nome_fantasia': data.get('nome_fantasia', ''),
                'inscricao_estadual': data.get('inscricao_estadual', ''),
                'telefone': data.get('ddd_telefone_1', ''),
                'email': data.get('email', ''),
                'logradouro': data.get('logradouro', ''),
                'numero': data.get('numero', ''),
                'complemento': data.get('complemento', ''),
                'bairro': data.get('bairro', ''),
                'municipio': data.get('municipio', ''),
                'uf': data.get('uf', ''),
                'cep': data.get('cep', '')
            })
        
        # Tentar ReceitaWS
        response = requests.get(f'https://receitaws.com.br/v1/cnpj/{cnpj_limpo}', timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            if data.get('status') != 'ERROR':
                return jsonify({
                    'success': True,
                    'razao_social': data.get('nome', ''),
                    'nome_fantasia': data.get('fantasia', ''),
                    'telefone': data.get('telefone', ''),
                    'email': data.get('email', ''),
                    'logradouro': data.get('logradouro', ''),
                    'numero': data.get('numero', ''),
                    'complemento': data.get('complemento', ''),
                    'bairro': data.get('bairro', ''),
                    'municipio': data.get('municipio', ''),
                    'uf': data.get('uf', ''),
                    'cep': data.get('cep', '')
                })
        
        return jsonify({'error': 'CNPJ não encontrado'}), 404
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    
# ==================== GESTÃO DE USUÁRIOS ====================

@app.route('/configuracoes/usuarios')
@login_required
@admin_required
def usuarios_listar():
    """Lista de usuários do sistema"""
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT id, nome, email, perfil, ativo, ultimo_acesso FROM usuarios ORDER BY id")
    usuarios = c.fetchall()
    conn.close()
    
    usuarios_list = []
    for u in usuarios:
        usuarios_list.append({
            'id': u[0],
            'nome': u[1],
            'email': u[2],
            'perfil': u[3],
            'ativo': u[4],
            'ultimo_acesso': u[5]
        })
    
    return render_template('configuracoes/usuarios.html', usuarios=usuarios_list)

@app.route('/api/usuario/<int:id>')
@login_required
@admin_required
def api_usuario(id):
    """Buscar dados de um usuário"""
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT id, nome, email, perfil, ativo FROM usuarios WHERE id = ?", (id,))
    usuario = c.fetchone()
    conn.close()
    
    if usuario:
        return jsonify({
            'id': usuario[0],
            'nome': usuario[1],
            'email': usuario[2],
            'perfil': usuario[3],
            'ativo': usuario[4]
        })
    return jsonify({'error': 'Usuário não encontrado'}), 404

@app.route('/usuarios/criar', methods=['POST'])
@login_required
@admin_required
def criar_usuario():
    """Criar novo usuário"""
    from werkzeug.security import generate_password_hash
    
    nome = request.form['nome']
    email = request.form['email']
    perfil = request.form['perfil']
    senha = request.form['senha']
    confirmar = request.form['confirmar_senha']
    
    if senha != confirmar:
        flash('As senhas não conferem!', 'error')
        return redirect(url_for('usuarios_listar'))
    
    if len(senha) < 6:
        flash('A senha deve ter no mínimo 6 caracteres!', 'error')
        return redirect(url_for('usuarios_listar'))
    
    senha_hash = generate_password_hash(senha)
    
    conn = get_conn()
    c = conn.cursor()
    try:
        c.execute("""
            INSERT INTO usuarios (nome, email, senha_hash, perfil, ativo)
            VALUES (?, ?, ?, ?, 1)
        """, (nome, email, senha_hash, perfil))
        conn.commit()
        flash('Usuário criado com sucesso!', 'success')
    except Exception as e:
        flash(f'Erro ao criar usuário: {str(e)}', 'error')
    finally:
        conn.close()
    
    return redirect(url_for('usuarios_listar'))

@app.route('/usuarios/editar', methods=['POST'])
@login_required
@admin_required
def editar_usuario():
    """Editar usuário"""
    usuario_id = request.form['usuario_id']
    nome = request.form['nome']
    email = request.form['email']
    perfil = request.form['perfil']
    ativo = request.form['ativo']
    
    conn = get_conn()
    c = conn.cursor()
    c.execute("""
        UPDATE usuarios 
        SET nome = ?, email = ?, perfil = ?, ativo = ?
        WHERE id = ?
    """, (nome, email, perfil, ativo, usuario_id))
    conn.commit()
    conn.close()
    
    flash('Usuário atualizado com sucesso!', 'success')
    return redirect(url_for('usuarios_listar'))

@app.route('/usuarios/resetar-senha', methods=['POST'])
@login_required
@admin_required
def resetar_senha():
    """Resetar senha de usuário"""
    from werkzeug.security import generate_password_hash
    
    usuario_id = request.form['usuario_id']
    nova_senha = request.form['nova_senha']
    confirmar = request.form['confirmar_senha']
    
    if nova_senha != confirmar:
        flash('As senhas não conferem!', 'error')
        return redirect(url_for('usuarios_listar'))
    
    if len(nova_senha) < 6:
        flash('A senha deve ter no mínimo 6 caracteres!', 'error')
        return redirect(url_for('usuarios_listar'))
    
    senha_hash = generate_password_hash(nova_senha)
    
    conn = get_conn()
    c = conn.cursor()
    c.execute("UPDATE usuarios SET senha_hash = ? WHERE id = ?", (senha_hash, usuario_id))
    conn.commit()
    conn.close()
    
    flash('Senha resetada com sucesso!', 'success')
    return redirect(url_for('usuarios_listar'))

@app.route('/usuarios/toggle-status/<int:id>')
@login_required
@admin_required
def toggle_usuario_status(id):
    """Ativar/Inativar usuário"""
    if id == session['usuario_id']:
        flash('Você não pode inativar seu próprio usuário!', 'error')
        return redirect(url_for('usuarios_listar'))
    
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT ativo FROM usuarios WHERE id = ?", (id,))
    usuario = c.fetchone()
    
    if usuario:
        novo_status = 0 if usuario[0] == 1 else 1
        c.execute("UPDATE usuarios SET ativo = ? WHERE id = ?", (novo_status, id))
        conn.commit()
        flash(f'Usuário {"ativado" if novo_status == 1 else "inativado"} com sucesso!', 'success')
    
    conn.close()
    return redirect(url_for('usuarios_listar'))

# ==================== ROTAS FILTRO ====================

# Filtro para formatar moeda no padrão brasileiro
@app.template_filter('br_moeda')
def br_moeda(value):
    """Formata valor para moeda brasileira (R$ 15.860,00)"""
    if value is None:
        return "R$ 0,00"
    try:
        return f"R$ {float(value):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    except (ValueError, TypeError):
        return "R$ 0,00"

# Filtro para formatar número decimal no padrão brasileiro
@app.template_filter('br_numero')
def br_numero(value):
    """Formata número decimal para padrão brasileiro (15.860,00)"""
    if value is None:
        return "0,00"
    try:
        return f"{float(value):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    except (ValueError, TypeError):
        return "0,00"

# Filtro para formatar data no padrão brasileiro
@app.template_filter('br_data')
def br_data(value):
    """Formata data para padrão brasileiro (06/04/2026)"""
    if not value:
        return "-"
    try:
        if isinstance(value, str):
            # Tenta converter string para date
            if 'T' in value:
                value = value.split('T')[0]
            data = datetime.strptime(value, '%Y-%m-%d')
        elif hasattr(value, 'strftime'):
            data = value
        else:
            return str(value)
        return data.strftime('%d/%m/%Y')
    except (ValueError, TypeError):
        return str(value)

# Filtro para formatar data e hora
@app.template_filter('br_datetime')
def br_datetime(value):
    """Formata data e hora para padrão brasileiro (06/04/2026 14:30)"""
    if not value:
        return "-"
    try:
        if isinstance(value, str):
            if 'T' in value:
                value = value.replace('T', ' ')
            if ' ' in value:
                data_str, hora_str = value.split(' ')
                data = datetime.strptime(data_str, '%Y-%m-%d')
                return f"{data.strftime('%d/%m/%Y')} {hora_str[:5]}"
            else:
                data = datetime.strptime(value, '%Y-%m-%d')
                return data.strftime('%d/%m/%Y')
        elif hasattr(value, 'strftime'):
            return value.strftime('%d/%m/%Y %H:%M')
        else:
            return str(value)
    except (ValueError, TypeError):
        return str(value)    

# ==================== ROTAS PRINCIPAIS ====================
@app.route('/')
@login_required
def index():
    """Dashboard principal"""
    estatisticas = db.get_estatisticas()
    
    # Data atual
    hoje = datetime.now().date()
    ano_atual = hoje.year
    mes_atual = hoje.month
    
    # Buscar eventos de hoje
    data_hoje = hoje.strftime("%Y-%m-%d")
    eventos_hoje = [f for f in db.feriados if f.data == data_hoje]
    
    # Buscar próximos eventos (próximos 30 dias)
    from datetime import timedelta
    proximos_eventos = []
    for f in db.feriados:
        data_evento = datetime.strptime(f.data, "%Y-%m-%d").date()
        if data_evento >= hoje and data_evento <= hoje + timedelta(days=30):
            proximos_eventos.append(f)
    
    # Ordenar por data
    proximos_eventos.sort(key=lambda x: x.data)
    
    # Nome do mês
    meses_nomes = ['Janeiro', 'Fevereiro', 'Março', 'Abril', 'Maio', 'Junho',
                   'Julho', 'Agosto', 'Setembro', 'Outubro', 'Novembro', 'Dezembro']
    nome_mes = meses_nomes[mes_atual - 1]
    
    return render_template('index.html', 
                          estatisticas=estatisticas, 
                          datetime=datetime,
                          eventos_hoje=eventos_hoje,
                          proximos_eventos=proximos_eventos,
                          ano_atual=ano_atual,
                          nome_mes=nome_mes)

@app.route('/uploads/<path:filename>')
def uploaded_file(filename):
    """Servir arquivos de upload"""
    return send_from_directory('uploads', filename)

# ==================== ROTAS DE ALUNOS ====================

def salvar_arquivo(file, subpasta, aluno_id, tipo):
    
    if file and file.filename and allowed_file(file.filename):
        # Criar pasta do aluno
        aluno_folder = os.path.join(UPLOAD_FOLDER, 'alunos', str(aluno_id))
        if not os.path.exists(aluno_folder):
            os.makedirs(aluno_folder)
        
        # Gerar nome único
        aluno_folder = os.path.join('uploads', 'alunos', str(aluno_id))
        os.makedirs(aluno_folder, exist_ok=True)
        caminho = os.path.join(aluno_folder, f'documento_rg.pdf')
      
        # Salvar arquivo
        file.save(caminho)
        return caminho

# Configurações de upload
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'pdf'}

# Criar pasta de uploads se não existir
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/alunos')
def listar_alunos():
    filtro = request.args.get('status', '')
    alunos = db.listar_alunos(filtro=filtro)
    turmas = db.listar_turmas()
    return render_template('alunos/listar.html', alunos=alunos, turmas=turmas) 

def listar_alunos(self, filtro=""):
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

@app.route('/alunos/cadastrar', methods=['GET', 'POST'])
def cadastrar_aluno():
    if request.method == 'POST':
        aluno = Aluno(
            id=None,
            nome=request.form['nome'],
            cpf=request.form['cpf'],
            data_nascimento=request.form['data_nascimento'],
            telefone=request.form['telefone'],
            email=request.form['email'],
            endereco=request.form.get('endereco', ''),
            turma_id=request.form.get('turma_id') or None
        )
        aluno.rg = request.form.get('rg', '')
        aluno.numero = request.form.get('numero', '')
        aluno.complemento = request.form.get('complemento', '')
        aluno.bairro = request.form.get('bairro', '')
        aluno.cidade = request.form.get('cidade', '')
        aluno.cep = request.form.get('cep', '')
        aluno.data_matricula = request.form.get('data_matricula', datetime.now().strftime('%Y-%m-%d'))

        # Salvar aluno para obter ID
        aluno_id = db.adicionar_aluno(aluno)

        # Pasta do aluno
        aluno_folder = os.path.join('uploads', 'alunos', str(aluno_id))
        os.makedirs(aluno_folder, exist_ok=True)

        # Foto
        foto = request.files.get('foto')
        if foto and foto.filename:
            ext = foto.filename.rsplit('.', 1)[-1].lower()
            if ext in ALLOWED_EXTENSIONS:
                caminho = os.path.join(aluno_folder, f'foto.{ext}')
                foto.save(caminho)
                aluno = db.buscar_aluno(aluno_id)
                aluno.foto = caminho
                db.atualizar_aluno(aluno)

        # Documentos — salva qualquer extensão
        docs_campos = ['documento_rg', 'documento_cpf', 'documento_comprovante', 'documento_certidao']
        aluno = db.buscar_aluno(aluno_id)
        for campo in docs_campos:
            arquivo = request.files.get(campo)
            if arquivo and arquivo.filename:
                ext = arquivo.filename.rsplit('.', 1)[-1].lower()
                nome_arquivo = f"{campo}.{ext}"
                caminho = os.path.join(aluno_folder, nome_arquivo)
                arquivo.save(caminho)
                tipo = campo.replace('documento_', '')
                aluno.documentos[tipo] = caminho
        db.atualizar_aluno(aluno)

        # Responsáveis
        nomes = request.form.getlist('resp_nome[]')
        cpfs = request.form.getlist('resp_cpf[]')
        rgs = request.form.getlist('resp_rg[]')
        tipos = request.form.getlist('resp_tipo[]')

        for i, nome in enumerate(nomes):
            if nome.strip():  # só salva se tiver nome
                responsavel = {
                    'aluno_id': aluno_id,
                    'nome': nome.strip(),
                    'cpf': cpfs[i] if i < len(cpfs) else '',
                    'rg': rgs[i] if i < len(rgs) else '',
                    'tipo': tipos[i] if i < len(tipos) else ''
                }
                db.adicionar_responsavel(responsavel)

        flash('Aluno cadastrado com sucesso!', 'success')
        return redirect(url_for('listar_alunos'))

    turmas = db.listar_turmas()
    return render_template('alunos/cadastrar.html', turmas=turmas, datetime=datetime)

@app.route('/alunos/editar/<int:id>', methods=['GET', 'POST'])
def editar_aluno(id):
    aluno = db.buscar_aluno(id)
    if not aluno:
        flash('Aluno não encontrado!', 'error')
        return redirect(url_for('listar_alunos'))

    if request.method == 'POST':
        aluno.nome = request.form['nome']
        aluno.cpf = request.form['cpf']
        aluno.data_nascimento = request.form['data_nascimento']
        aluno.telefone = request.form['telefone']
        aluno.email = request.form['email']
        aluno.endereco = request.form.get('endereco', '')
        aluno.turma_id = request.form.get('turma_id') or None
        aluno.rg = request.form.get('rg', '')
        aluno.numero = request.form.get('numero', '')
        aluno.complemento = request.form.get('complemento', '')
        aluno.bairro = request.form.get('bairro', '')
        aluno.cidade = request.form.get('cidade', '')
        aluno.cep = request.form.get('cep', '')
        aluno.data_matricula = request.form.get('data_matricula', '')

        # Pasta do aluno
        aluno_folder = os.path.join('uploads', 'alunos', str(aluno.id))
        os.makedirs(aluno_folder, exist_ok=True)

        # Foto nova (só substitui se enviada)
        foto = request.files.get('foto')
        if foto and foto.filename:
            ext = foto.filename.rsplit('.', 1)[-1].lower()
            if ext in ALLOWED_EXTENSIONS:
                caminho = os.path.join(aluno_folder, f'foto.{ext}')
                foto.save(caminho)
                aluno.foto = caminho

        # Documentos (só substitui se enviado)
        docs_campos = ['documento_rg', 'documento_cpf', 'documento_comprovante', 'documento_certidao']
        for campo in docs_campos:
            arquivo = request.files.get(campo)
            if arquivo and arquivo.filename:
                ext = arquivo.filename.rsplit('.', 1)[-1].lower()
                nome_arquivo = f"{campo}.{ext}"
                caminho = os.path.join(aluno_folder, nome_arquivo)
                arquivo.save(caminho)
                tipo = campo.replace('documento_', '')
                aluno.documentos[tipo] = caminho

        db.atualizar_aluno(aluno)

        # Responsáveis — apaga os existentes e re-salva
        db.excluir_responsaveis_aluno(aluno.id)
        nomes = request.form.getlist('resp_nome[]')
        cpfs  = request.form.getlist('resp_cpf[]')
        rgs   = request.form.getlist('resp_rg[]')
        tipos = request.form.getlist('resp_tipo[]')

        for i, nome in enumerate(nomes):
            if nome.strip():
                db.adicionar_responsavel({
                    'aluno_id': aluno.id,
                    'nome': nome.strip(),
                    'cpf':  cpfs[i]  if i < len(cpfs)  else '',
                    'rg':   rgs[i]   if i < len(rgs)   else '',
                    'tipo': tipos[i] if i < len(tipos)  else ''
                })

        flash('Aluno atualizado com sucesso!', 'success')
        return redirect(url_for('listar_alunos'))

    turmas = db.listar_turmas()
    responsaveis = db.listar_responsaveis(id)
    return render_template('alunos/editar.html',
                           aluno=aluno,
                           turmas=turmas,
                           responsaveis=responsaveis,
                           datetime=datetime)

@app.route('/alunos/ficha/<int:id>')
def ficha_aluno(id):
    aluno = db.buscar_aluno(id)
    if not aluno:
        flash('Aluno não encontrado!', 'error')
        return redirect(url_for('listar_alunos'))

    turmas = db.listar_turmas()
    mensalidades = db.listar_mensalidades()
    responsaveis = db.listar_responsaveis(id)

    return render_template('alunos/ficha.html',
                           aluno=aluno,
                           turmas=turmas,
                           mensalidades=mensalidades,
                           responsaveis=responsaveis,
                           calcular_idade=calcular_idade,
                           StatusMensalidade=StatusMensalidade)

@app.route('/alunos/inativar/<int:id>')
def inativar_aluno(id):
    """Inativar aluno (não excluir, apenas desativar)"""
    aluno = db.buscar_aluno(id)
    if not aluno:
        flash('Aluno não encontrado!', 'error')
        return redirect(url_for('listar_alunos'))
    
    if aluno.ativo:
        aluno.ativo = False
        db.atualizar_aluno(aluno)
        flash(f'Aluno "{aluno.nome}" foi inativado. Ele não poderá mais ser matriculado em novas turmas.', 'warning')
    else:
        aluno.ativo = True
        db.atualizar_aluno(aluno)
        flash(f'Aluno "{aluno.nome}" foi reativado.', 'success')
    
    return redirect(request.referrer or url_for('ficha_aluno', id=id))

@app.route('/alunos/reativar/<int:id>')
def reativar_aluno(id):
    """Reativar aluno inativo"""
    return inativar_aluno(id)  # Reutiliza a mesma função

@app.route('/alunos/excluir/<int:id>')
def excluir_aluno(id):
    """Excluir aluno"""
    db.excluir_aluno(id)
    flash('Aluno excluído com sucesso!', 'success')
    return redirect(url_for('listar_alunos'))

@app.route('/alunos/documentos/<int:id>')
def visualizar_documentos(id):
    """Visualizar documentos do aluno"""
    aluno = db.buscar_aluno(id)
    if not aluno:
        flash('Aluno não encontrado!', 'error')
        return redirect(url_for('listar_alunos'))
    return render_template('alunos/visualizar.html', aluno=aluno)

def calcular_idade(data_nascimento_str):
    """Calcula a idade com base na data de nascimento"""
    try:
        data_nasc = datetime.strptime(data_nascimento_str, '%Y-%m-%d')
        hoje = datetime.now()
        idade = hoje.year - data_nasc.year - ((hoje.month, hoje.day) < (data_nasc.month, data_nasc.day))
        return idade
    except:
        return '?'

# ==================== ROTAS DE PROFESSORES ====================

@app.route('/professores')
@login_required
def listar_professores():
    professores = db.listar_professores()
    return render_template('professores/listar.html', professores=professores)

@app.route('/professores/cadastrar', methods=['GET', 'POST'])
def cadastrar_professor():
    if request.method == 'POST':
        professor = Professor(
            id=None,
            nome=request.form['nome'],
            cpf=request.form['cpf'],
            telefone=request.form['telefone'],
            email=request.form['email'],
            especialidade=request.form['especialidade'],
            salario=float(request.form['salario'])
        )
        professor.rg = request.form.get('rg', '')
        professor.data_nascimento = request.form.get('data_nascimento', '')
        professor.endereco = request.form.get('endereco', '')
        professor.numero = request.form.get('numero', '')
        professor.complemento = request.form.get('complemento', '')
        professor.bairro = request.form.get('bairro', '')
        professor.cidade = request.form.get('cidade', '')
        professor.cep = request.form.get('cep', '')
        professor.formacao = request.form.get('formacao', '')
        professor.instituicao = request.form.get('instituicao', '')
        professor.ano_formacao = request.form.get('ano_formacao', '')
        professor.ativo = True

        # Salvar professor para obter ID
        professor_id = db.adicionar_professor(professor)

        # Pasta do professor
        prof_folder = os.path.join('uploads', 'professores', str(professor_id))
        os.makedirs(prof_folder, exist_ok=True)

        # Foto
        foto = request.files.get('foto')
        if foto and foto.filename:
            ext = foto.filename.rsplit('.', 1)[-1].lower()
            if ext in ALLOWED_EXTENSIONS:
                caminho = os.path.join(prof_folder, f'foto.{ext}')
                foto.save(caminho)
                professor = db.buscar_professor(professor_id)
                professor.foto = caminho
                db.atualizar_professor(professor)

        # Documentos
        docs_campos = ['documento_rg', 'documento_cpf', 'documento_diploma', 'documento_comprovante']
        professor = db.buscar_professor(professor_id)
        for campo in docs_campos:
            arquivo = request.files.get(campo)
            if arquivo and arquivo.filename:
                ext = arquivo.filename.rsplit('.', 1)[-1].lower()
                caminho = os.path.join(prof_folder, f'{campo}.{ext}')
                arquivo.save(caminho)
                tipo = campo.replace('documento_', '')
                professor.documentos[tipo] = caminho
        db.atualizar_professor(professor)

        flash('Professor cadastrado com sucesso!', 'success')
        return redirect(url_for('listar_professores'))

    return render_template('professores/cadastrar.html')


@app.route('/professores/editar/<int:id>', methods=['GET', 'POST'])
def editar_professor(id):
    professor = db.buscar_professor(id)
    if not professor:
        flash('Professor não encontrado!', 'error')
        return redirect(url_for('listar_professores'))

    if request.method == 'POST':
        professor.nome = request.form['nome']
        professor.cpf = request.form['cpf']
        professor.telefone = request.form['telefone']
        professor.email = request.form['email']
        professor.especialidade = request.form['especialidade']
        professor.salario = float(request.form['salario'])
        professor.rg = request.form.get('rg', '')
        professor.data_nascimento = request.form.get('data_nascimento', '')
        professor.endereco = request.form.get('endereco', '')
        professor.numero = request.form.get('numero', '')
        professor.complemento = request.form.get('complemento', '')
        professor.bairro = request.form.get('bairro', '')
        professor.cidade = request.form.get('cidade', '')
        professor.cep = request.form.get('cep', '')
        professor.formacao = request.form.get('formacao', '')
        professor.instituicao = request.form.get('instituicao', '')
        professor.ano_formacao = request.form.get('ano_formacao', '')

        # Toggle ativo — checkbox envia '1' se marcado, nada se desmarcado
        professor.ativo = request.form.get('ativo') == '1'

        # Pasta do professor
        prof_folder = os.path.join('uploads', 'professores', str(professor.id))
        os.makedirs(prof_folder, exist_ok=True)

        # Foto nova (só substitui se enviada)
        foto = request.files.get('foto')
        if foto and foto.filename:
            ext = foto.filename.rsplit('.', 1)[-1].lower()
            if ext in ALLOWED_EXTENSIONS:
                caminho = os.path.join(prof_folder, f'foto.{ext}')
                foto.save(caminho)
                professor.foto = caminho

        # Documentos (só substitui se enviado)
        docs_campos = ['documento_rg', 'documento_cpf', 'documento_diploma', 'documento_comprovante']
        for campo in docs_campos:
            arquivo = request.files.get(campo)
            if arquivo and arquivo.filename:
                ext = arquivo.filename.rsplit('.', 1)[-1].lower()
                caminho = os.path.join(prof_folder, f'{campo}.{ext}')
                arquivo.save(caminho)
                tipo = campo.replace('documento_', '')
                professor.documentos[tipo] = caminho

        db.atualizar_professor(professor)
        flash('Professor atualizado com sucesso!', 'success')
        return redirect(url_for('listar_professores'))

    return render_template('professores/editar.html', professor=professor)

@app.route('/professores/ficha/<int:id>')
def ficha_professor(id):
    """Visualizar ficha completa do professor"""
    professor = db.buscar_professor(id)
    if not professor:
        flash('Professor não encontrado!', 'error')
        return redirect(url_for('listar_professores'))
    
    turmas = db.listar_turmas()
    return render_template('professores/ficha.html', professor=professor, turmas=turmas)

@app.route('/professores/excluir/<int:id>')
def excluir_professor(id):
    db.excluir_professor(id)
    flash('Professor excluído com sucesso!', 'success')
    return redirect(url_for('listar_professores'))

# ==================== ROTAS DE TURMAS ====================

@app.route('/turmas')
@login_required
def listar_turmas():
    turmas = db.listar_turmas()
    professores = db.listar_professores()
    return render_template('turmas/listar.html', turmas=turmas, professores=professores)

@app.route('/turmas/excluir/<int:id>')
def excluir_turma(id):
    """Excluir turma"""
    turma = db.buscar_turma(id)
    if not turma:
        flash('Turma não encontrada!', 'error')
        return redirect(url_for('listar_turmas'))
    
    # Verificar se a turma tem alunos
    if turma.alunos_matriculados:
        flash(f'Não é possível excluir a turma "{turma.nome}" pois ela possui {len(turma.alunos_matriculados)} alunos matriculados. Remova os alunos primeiro.', 'error')
        return redirect(url_for('ficha_turma', id=id))
    
    # Excluir turma
    if db.excluir_turma(id):
        flash(f'Turma "{turma.nome}" excluída com sucesso!', 'success')
    else:
        flash('Erro ao excluir turma!', 'error')
    
    return redirect(url_for('listar_turmas'))

@app.route('/turmas/matricular/<int:turma_id>', methods=['GET', 'POST'])
def matricular_aluno(turma_id):
    """Matricular aluno em turma"""
    turma = db.buscar_turma(turma_id)
    if request.method == 'POST':
        aluno_id = int(request.form['aluno_id'])
        if db.matricular_aluno(turma_id, aluno_id):
            flash('Aluno matriculado com sucesso!', 'success')
        else:
            flash('Não foi possível matricular. Turma lotada ou aluno inválido.', 'error')
        return redirect(url_for('listar_turmas'))
    
    # Mostrar apenas alunos ATIVOS e sem turma
    alunos_disponiveis = [a for a in db.listar_alunos() if a.ativo and (a.turma_id is None or a.turma_id == '')]
    return render_template('turmas/matricular.html', turma=turma, alunos=alunos_disponiveis)

@app.route('/turmas/remover-aluno/<int:turma_id>/<int:aluno_id>')
def remover_aluno_turma(turma_id, aluno_id):
    """Remover aluno de uma turma"""
    if db.remover_aluno_da_turma(turma_id, aluno_id):
        flash('Aluno removido da turma com sucesso!', 'success')
    else:
        flash('Erro ao remover aluno da turma!', 'error')
    
    # Redirecionar de volta para a página anterior
    return redirect(request.referrer or url_for('ficha_turma', id=turma_id))

@app.route('/turmas/cadastrar', methods=['GET', 'POST'])
def cadastrar_turma():
    """Cadastrar nova turma"""
    if request.method == 'POST':
        turma = Turma(
            id=None,
            nome=request.form['nome'],
            serie=request.form['serie'],
            turno=request.form['turno'],
            professor_id=int(request.form['professor_id']),
            capacidade=int(request.form['capacidade']),
            ano_letivo=int(request.form['ano_letivo']),
            status=request.form['status']
        )
        db.adicionar_turma(turma)
        flash('Turma cadastrada com sucesso!', 'success')
        return redirect(url_for('listar_turmas'))
    
    professores = db.listar_professores()
    return render_template('turmas/cadastrar.html', professores=professores, datetime=datetime)

@app.route('/turmas/ficha/<int:id>')
def ficha_turma(id):
    turma = db.buscar_turma(id)
    if not turma:
        flash('Turma não encontrada!', 'error')
        return redirect(url_for('listar_turmas'))
    
    professores = db.listar_professores()
    alunos = db.listar_alunos()
    return render_template('turmas/ficha.html', turma=turma, professores=professores, alunos=alunos)

@app.route('/turmas/editar/<int:id>', methods=['GET', 'POST'])
def editar_turma(id):
    turma = db.buscar_turma(id)
    if not turma:
        flash('Turma não encontrada!', 'error')
        return redirect(url_for('listar_turmas'))
    
    if request.method == 'POST':
        turma.nome = request.form['nome']
        turma.serie = request.form['serie']
        turma.turno = request.form['turno']
        turma.professor_id = int(request.form['professor_id'])
        turma.capacidade = int(request.form['capacidade'])
        
        db.atualizar_turma(turma)
        flash('Turma atualizada com sucesso!', 'success')
        return redirect(url_for('listar_turmas'))
    
    professores = db.listar_professores()
    return render_template('turmas/editar.html', turma=turma, professores=professores)

# ==================== ROTAS PEDAGÓGICAS ====================

@app.route('/pedagogico')
@login_required
def pedagogico_dashboard():
    """Dashboard pedagógico"""
    return render_template('pedagogico/dashboard.html')

@app.route('/pedagogico/notas/lancar')
def lancar_notas():
    """Lançar notas"""
    turmas = db.listar_turmas()
    disciplinas = [
        {"id": 1, "nome": "Matemática"},
        {"id": 2, "nome": "Português"},
        {"id": 3, "nome": "Ciências"},
        {"id": 4, "nome": "História"},
        {"id": 5, "nome": "Geografia"},
    ]
    
    turma_id = request.args.get('turma_id', type=int)
    disciplina_id = request.args.get('disciplina_id', type=int)
    bimestre = request.args.get('bimestre', type=int)
    ano = request.args.get('ano', type=int, default=2025)
    
    alunos = []
    notas = {}
    
    if turma_id:
        alunos = [a for a in db.listar_alunos() if a.turma_id == turma_id]
    
    return render_template('pedagogico/notas/lancar.html',
                          turmas=turmas,
                          disciplinas=disciplinas,
                          alunos=alunos,
                          notas=notas)

@app.route('/pedagogico/notas/salvar', methods=['POST'])
def salvar_notas():
    """Salvar notas dos alunos"""
    turma_id = request.form.get('turma_id', type=int)
    disciplina_id = request.form.get('disciplina_id', type=int)
    bimestre = request.form.get('bimestre', type=int)
    ano = request.form.get('ano', type=int)
    
    # Buscar alunos da turma
    alunos = [a for a in db.listar_alunos() if a.turma_id == turma_id]
    
    for aluno in alunos:
        nota = request.form.get(f'nota_{aluno.id}', type=float)
        recuperacao = request.form.get(f'recuperacao_{aluno.id}', type=float)
        
        if nota is not None:
            db.salvar_nota(aluno.id, disciplina_id, bimestre, ano, nota, recuperacao)
    
    flash('Notas salvas com sucesso!', 'success')
    return redirect(url_for('lancar_notas'))

@app.route('/pedagogico/frequencia/lancar')
def lancar_frequencia():
    """Lançar frequência"""
    turmas = db.listar_turmas()
    turma_id = request.args.get('turma_id', type=int)
    data = request.args.get('data')
    
    alunos = []
    frequencias = {}
    
    if turma_id:
        alunos = [a for a in db.listar_alunos() if a.turma_id == turma_id]
    
    return render_template('pedagogico/frequencia/lancar.html',
                          turmas=turmas,
                          alunos=alunos,
                          frequencias=frequencias,
                          datetime=datetime)

@app.route('/pedagogico/frequencia/salvar', methods=['POST'])
def salvar_frequencia():
    """Salvar frequência"""
    flash('Frequência registrada com sucesso!', 'success')
    return redirect(request.referrer or url_for('lancar_frequencia'))

@app.route('/relatorios/boletim')
def relatorio_boletim():
    aluno_id = request.args.get('aluno_id', type=int)
    ano = request.args.get('ano', 2026)
    
    aluno = db.get_aluno(aluno_id)
    boletim = db.get_boletim(aluno_id, ano)
    
    return render_template('relatorios/boletim.html',
        titulo='Boletim Escolar',
        aluno=aluno,
        boletim=boletim,
        ano=ano,
        data_emissao=datetime.now().strftime('%d/%m/%Y %H:%M')
    )

@app.route('/pedagogico/boletim')
def boletim_geral():
    """Boletim escolar"""
    alunos = db.listar_alunos()
    aluno_id = request.args.get('aluno_id', type=int)
    ano = request.args.get('ano', type=int, default=datetime.now().year)
    
    boletim = None
    aluno = None
    
    if aluno_id:
        aluno = db.buscar_aluno(aluno_id)
        if aluno:
            turma = db.buscar_turma(aluno.turma_id) if aluno.turma_id else None
            aluno.turma_nome = turma.nome if turma else 'Não matriculado'
            
            # Buscar notas reais do banco
            disciplinas = db.buscar_notas_aluno(aluno_id, ano)
            
            # Buscar frequência
            frequencia = db.buscar_frequencia_aluno(aluno_id, ano)
            
            # Calcular média geral
            media_geral = db.calcular_media_geral(aluno_id, ano)
            
            boletim = {
                'disciplinas': disciplinas,
                'media_geral': media_geral,
                'total_aulas': frequencia['total_aulas'],
                'frequencia': frequencia['frequencia']
            }
    
    return render_template('pedagogico/notas/boletim.html',
                          alunos=alunos,
                          aluno=aluno,
                          boletim=boletim,
                          ano=ano,
                          datetime=datetime)

@app.route('/pedagogico/planejamento/aulas')
def planejar_aulas():
    """Planejamento de aulas"""
    return render_template('pedagogico/planejamento/aulas.html')

@app.route('/pedagogico/relatorios')
def relatorios_pedagogicos():
    """Relatórios pedagógicos"""
    return render_template('pedagogico/relatorios/dashboard.html')

@app.route('/relatorios/modelo')
def relatorio_modelo():
    """Modelo de relatório para impressão"""
    return render_template('relatorios/modelo.html', datetime=datetime)

@app.route('/pedagogico/boletim/imprimir/<int:aluno_id>/<int:ano>')
def boletim_imprimir(aluno_id, ano):
    """Versão do boletim para impressão em A5"""
    from datetime import datetime
    
    aluno = db.buscar_aluno(aluno_id)
    if not aluno:
        flash('Aluno não encontrado!', 'error')
        return redirect(url_for('boletim_geral'))
    
    # Buscar turma do aluno
    turma = db.buscar_turma(aluno.turma_id) if aluno.turma_id else None
    aluno.turma_nome = turma.nome if turma else 'Não matriculado'
    
    # Buscar notas reais do banco
    disciplinas = db.buscar_notas_aluno(aluno_id, ano)
    
    # Buscar frequência
    frequencia = db.buscar_frequencia_aluno(aluno_id, ano)
    
    # Calcular média geral
    media_geral = db.calcular_media_geral(aluno_id, ano)
    
    boletim = {
        'disciplinas': disciplinas,
        'media_geral': media_geral,
        'total_aulas': frequencia['total_aulas'],
        'frequencia': frequencia['frequencia']
    }
    
    # Dados da escola
    escola = db.get_escola()
    
    return render_template('pedagogico/notas/boletim_imprimir.html',
                          aluno=aluno,
                          boletim=boletim,
                          ano=ano,
                          escola=escola,
                          datetime=datetime)

@app.route('/relatorios/alunos-a4')
def relatorio_alunos_a4():
    """Relatório de alunos em formato A4"""
    alunos = db.listar_alunos()
    
    # Buscar nome das turmas
    for aluno in alunos:
        turma = db.buscar_turma(aluno.turma_id) if aluno.turma_id else None
        aluno.turma_nome = turma.nome if turma else 'Não matriculado'
    
    total_ativos = len([a for a in alunos if a.ativo])
    total_inativos = len([a for a in alunos if not a.ativo])
    
    # Calcular média de idade aproximada
    from datetime import datetime
    idades = []
    for aluno in alunos:
        if aluno.data_nascimento:
            try:
                nasc = datetime.strptime(aluno.data_nascimento, '%Y-%m-%d')
                idade = datetime.now().year - nasc.year
                idades.append(idade)
            except:
                pass
    media_idade = int(sum(idades) / len(idades)) if idades else 0
    
    return render_template('relatorios/alunos_a4.html', 
                          alunos=alunos,
                          total_alunos=len(alunos),
                          total_turmas=len(db.listar_turmas()),
                          total_ativos=total_ativos,
                          total_inativos=total_inativos,
                          media_idade=media_idade,
                          taxa_ocupacao=85,
                          turma_mais_alunos='6º Ano A',
                          ano_letivo=2025,
                          nome_escola='ESCOLA MUNICIPAL EXEMPLO',
                          endereco_escola='Rua das Flores, 123 - Centro | São Paulo - SP',
                          cnpj_escola='12.345.678/0001-90',
                          telefone_escola='(11) 3456-7890',
                          tipo_relatorio='RELATÓRIO DE ALUNOS',
                          subtitulo='Relação de Alunos Matriculados',
                          datetime=datetime)

# ==================== ROTAS DE MENSALIDADES ====================

@app.route('/mensalidades/contrato/<int:aluno_id>/<int:ano>')
def contrato_mensalidades(aluno_id, ano):
    """Visualizar contrato de mensalidades do aluno"""
    aluno = db.buscar_aluno(aluno_id)
    mensalidades = [m for m in db.mensalidades if m.aluno_id == aluno_id and m.ano == ano]
    
    if not mensalidades:
        flash('Nenhuma mensalidade encontrada para este ano!', 'error')
        return redirect(url_for('ficha_aluno', id=aluno_id))
    
    total_ano = sum(m.valor for m in mensalidades)
    pago_ano = sum(m.valor_pago for m in mensalidades if m.status == StatusMensalidade.PAGO)
    pendente_ano = total_ano - pago_ano
    
    return render_template('mensalidades/contratos.html', 
                          aluno=aluno, 
                          mensalidades=mensalidades,
                          ano=ano,
                          total_ano=total_ano,
                          pago_ano=pago_ano,
                          pendente_ano=pendente_ano,
                          datetime=datetime)

@app.route('/mensalidades/pagar/<int:id>', methods=['POST'])
def pagar_mensalidade(id):
    """Registrar pagamento de mensalidade"""
    valor_pago = float(request.form['valor_pago'])
    
    if db.registrar_pagamento(id, valor_pago):
        flash('Pagamento registrado com sucesso! O lançamento foi adicionado ao financeiro.', 'success')
    else:
        flash('Erro ao registrar pagamento!', 'error')
    
    return redirect(request.referrer or url_for('listar_mensalidades'))

@app.route('/mensalidades')
@login_required
def listar_mensalidades():
    mensalidades = db.listar_mensalidades()
    alunos = db.listar_alunos(filtro='')  # todos
    alunos_dict = {a.id: a.nome for a in alunos} 
    mensalidades = db.listar_mensalidades_com_financeiro()
    return render_template('mensalidades/listar.html', mensalidades=mensalidades, alunos_dict=alunos_dict, datetime=datetime)

@app.route('/mensalidades/lancar', methods=['GET', 'POST'])
def lancar_mensalidade():
    """Lançar mensalidade individual"""
    if request.method == 'POST':
        mensalidade = Mensalidade(
            id=None,
            aluno_id=int(request.form['aluno_id']),
            mes=int(request.form['mes']),
            ano=int(request.form['ano']),
            valor=float(request.form['valor']),
            data_vencimento=request.form['data_vencimento']
        )
        db.adicionar_mensalidade(mensalidade)
        flash('Mensalidade lançada com sucesso!', 'success')
        return redirect(url_for('listar_mensalidades'))
    
    alunos = db.listar_alunos()
    return render_template('mensalidades/lancar.html', alunos=alunos, datetime=datetime)

@app.route('/mensalidades/gerar-anuais', methods=['GET', 'POST'])
def gerar_mensalidades_anuais():
    """Gerar mensalidades anuais para alunos selecionados"""
    if request.method == 'POST':
        ano_letivo = int(request.form['ano_letivo'])
        valor_mensalidade = float(request.form['valor_mensalidade'])
        dia_vencimento = int(request.form['dia_vencimento'])
        alunos_ids = request.form.getlist('alunos_ids')
        
        total_geradas = 0
        
        for aluno_id in alunos_ids:
            # Verificar se já existem mensalidades para este ano
            existentes = [m for m in db.mensalidades 
                         if m.aluno_id == int(aluno_id) and m.ano == ano_letivo]
            
            if not existentes:
                # Gerar 12 mensalidades
                for mes in range(1, 13):
                    data_vencimento = f"{dia_vencimento:02d}/{mes:02d}/{ano_letivo}"
                    mensalidade = Mensalidade(
                        id=None,
                        aluno_id=int(aluno_id),
                        mes=mes,
                        ano=ano_letivo,
                        valor=valor_mensalidade,
                        data_vencimento=data_vencimento
                    )
                    db.adicionar_mensalidade(mensalidade)
                    total_geradas += 1
        
        flash(f'{total_geradas} mensalidades geradas com sucesso para o ano {ano_letivo}!', 'success')
        return redirect(url_for('listar_mensalidades'))
    
    alunos = db.listar_alunos()
    return render_template('mensalidades/gerar_anuais.html', alunos=alunos, datetime=datetime)

@app.route('/api/aluno/<int:aluno_id>/mensalidades-abertas')
def api_mensalidades_abertas(aluno_id):
    conn = get_conn()
    c = conn.cursor()
    c.execute("""
        SELECT id, mes, ano, valor, data_vencimento, status
        FROM mensalidades
        WHERE aluno_id=? AND status != 'Pago'
        ORDER BY ano, mes
    """, (aluno_id,))
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return jsonify(rows)

# ==================== ROTAS FINANCEIRAS ====================

@app.route('/financeiro')
@login_required
def dashboard_financeiro():
    from datetime import datetime
    
    # Filtros
    data_inicio = request.args.get('data_inicio', '')
    data_fim    = request.args.get('data_fim', '')
    descricao   = request.args.get('descricao', '')
    conta_id    = request.args.get('conta_id', '')

    conn = get_conn()
    c = conn.cursor()

    # Query com JOIN para resolver nomes de conta e relacionamento
    query = """
        SELECT
            l.*,
            pc.nome  AS conta_nome,
            pc.codigo AS conta_codigo,
            -- Relacionamento: prioridade aluno > fornecedor > professor
            CASE
                WHEN l.aluno_id     IS NOT NULL THEN a.nome
                WHEN l.fornecedor_id IS NOT NULL THEN f.nome
                WHEN l.professor_id  IS NOT NULL THEN p.nome
                ELSE NULL
            END AS relacionamento_nome,
            CASE
                WHEN l.aluno_id      IS NOT NULL THEN 'aluno'
                WHEN l.fornecedor_id IS NOT NULL THEN 'fornecedor'
                WHEN l.professor_id  IS NOT NULL THEN 'professor'
                ELSE NULL
            END AS relacionamento_tipo
        FROM lancamentos l
        LEFT JOIN plano_contas pc ON l.conta_id = pc.id
        LEFT JOIN alunos       a  ON l.aluno_id = a.id
        LEFT JOIN fornecedores f  ON l.fornecedor_id = f.id
        LEFT JOIN professores  p  ON l.professor_id = p.id
        WHERE 1=1
    """
    params = []

    if data_inicio:
        try:
            d = datetime.strptime(data_inicio, '%d/%m/%Y').strftime('%Y-%m-%d')
            query += " AND l.data >= ?"
            params.append(d)
        except: pass

    if data_fim:
        try:
            d = datetime.strptime(data_fim, '%d/%m/%Y').strftime('%Y-%m-%d')
            query += " AND l.data <= ?"
            params.append(d)
        except: pass

    if descricao:
        query += " AND l.descricao LIKE ?"
        params.append(f'%{descricao}%')

    if conta_id:
        query += " AND l.conta_id = ?"
        params.append(conta_id)

    query += " ORDER BY l.data DESC, l.id DESC"
    c.execute(query, params)
    todos = [dict(r) for r in c.fetchall()]

    # Resumo do mês vigente
    hoje = datetime.now()
    mes_ini = hoje.strftime('%Y-%m-01')
    mes_fim = hoje.strftime(f'%Y-%m-{__import__("calendar").monthrange(hoje.year, hoje.month)[1]}')

    c.execute("""SELECT COALESCE(SUM(valor),0) FROM lancamentos
                 WHERE tipo='Receita' AND status='Pago'
                 AND data >= ? AND data <= ?""", (mes_ini, mes_fim))
    total_receitas = c.fetchone()[0]

    c.execute("""SELECT COALESCE(SUM(valor),0) FROM lancamentos
                 WHERE tipo='Despesa' AND status='Pago'
                 AND data >= ? AND data <= ?""", (mes_ini, mes_fim))
    total_despesas = c.fetchone()[0]

    c.execute("SELECT * FROM plano_contas ORDER BY codigo")
    contas = [dict(r) for r in c.fetchall()]
    conn.close()

    resumo_mes = {
        'total_receitas': total_receitas,
        'total_despesas': total_despesas,
        'saldo': total_receitas - total_despesas
    }

    return render_template('financeiro/dashboard.html',
        ultimos_lancamentos=todos,
        resumo_mes=resumo_mes,
        contas=contas,
        mes_vigente=hoje.strftime('%B/%Y').capitalize(),
    )

# ─────────────────────────────────────────────────────────────
# CADASTRAR LANÇAMENTO
# ─────────────────────────────────────────────────────────────
@app.route('/financeiro/cadastrar', methods=['GET', 'POST'])
def cadastrar_lancamento():
    if request.method == 'POST':
        tipo = request.form['tipo']

        # Descrição varia por tipo
        if tipo == 'Receita':
            descricao = request.form.get('descricao', '')
        else:
            descricao = request.form.get('descricao_despesa', '')

        # IDs de relacionamento
        aluno_id      = request.form.get('aluno_id')      or None
        professor_id  = request.form.get('professor_id')  or None
        fornecedor_id = request.form.get('fornecedor_id') or None
        mensalidade_id = request.form.get('mensalidade_id') or None

        lancamento = LancamentoFinanceiro(
            id=None,
            data=request.form['data'],
            tipo=tipo,
            valor=float(request.form['valor']),
            conta_id=int(request.form['conta_id']),
            descricao=descricao,
            aluno_id=int(aluno_id)           if aluno_id      else None,
            professor_id=int(professor_id)   if professor_id  else None,
            fornecedor_id=int(fornecedor_id) if fornecedor_id else None,
            mensalidade_id=int(mensalidade_id) if mensalidade_id else None,
            forma_pagamento=request.form.get('forma_pagamento')  or None,
            tipo_documento=request.form.get('tipo_documento')    or None,
            numero_documento=request.form.get('numero_documento', ''),
            status=request.form['status'],
            data_vencimento=request.form.get('data_vencimento')  or None,
            data_pagamento=request.form.get('data_pagamento')    or None,
            observacao=request.form.get('observacao', ''),
        )

        # Upload de documento opcional
        documento = request.files.get('documento')
        if documento and documento.filename:
            caminho = salvar_arquivo(
                documento, 'financeiro', 0,
                f'doc_{datetime.now().strftime("%Y%m%d_%H%M%S")}'
            )
            if caminho:
                lancamento.caminho_documento = caminho

        db.adicionar_lancamento(lancamento)

        # Se veio de uma mensalidade, atualiza o status dela para Pago
        if mensalidade_id and request.form['status'] == 'Pago':
            conn = get_conn()
            c = conn.cursor()
            c.execute("""
                UPDATE mensalidades
                SET status='Pago',
                    data_pagamento=?,
                    valor_pago=?
                WHERE id=?
            """, (
                request.form.get('data_pagamento') or request.form['data'],
                float(request.form['valor']),
                int(mensalidade_id)
            ))
            conn.commit()
            conn.close()

        flash('Lançamento cadastrado com sucesso!', 'success')
        return redirect(url_for('dashboard_financeiro'))

    # GET — monta o contexto
    return render_template('financeiro/cadastrar.html',
        plano_contas=db.plano_contas,
        alunos=db.listar_alunos(),
        professores=db.listar_professores(),
        fornecedores=db.listar_fornecedores(),
        aluno_id_pre=request.args.get('aluno_id', ''),
        professor_id_pre=request.args.get('professor_id', ''),
        datetime=datetime,
    )

@app.route('/financeiro/editar/<int:id>', methods=['GET', 'POST'])
def editar_lancamento(id):
    lancamento = db.buscar_lancamento(id)
    if not lancamento:
        flash('Lançamento não encontrado!', 'error')
        return redirect(url_for('dashboard_financeiro'))
    
    if request.method == 'POST':
        # Atualizar dados
        lancamento.data = request.form['data']
        lancamento.tipo = request.form['tipo']
        lancamento.valor = float(request.form['valor'])
        lancamento.conta_id = int(request.form['conta_id'])
        lancamento.descricao = request.form['descricao']
        lancamento.forma_pagamento = request.form.get('forma_pagamento')
        lancamento.tipo_documento = request.form.get('tipo_documento')
        lancamento.numero_documento = request.form.get('numero_documento', '')
        lancamento.status = request.form['status']
        lancamento.data_vencimento = request.form.get('data_vencimento')
        lancamento.data_pagamento = request.form.get('data_pagamento')
        lancamento.observacao = request.form.get('observacao', '')
        
        # Relacionamentos
        lancamento.aluno_id = request.form.get('aluno_id') or None
        lancamento.fornecedor_id = request.form.get('fornecedor_id') or None
        lancamento.professor_id = request.form.get('professor_id') or None
        
        # Upload de novo documento
        documento = request.files.get('documento')
        if documento and documento.filename:
            from werkzeug.utils import secure_filename
            import os
            pasta = os.path.join('uploads', 'financeiro')
            os.makedirs(pasta, exist_ok=True)
            nome_arquivo = f"lancamento_{id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
            documento.save(os.path.join(pasta, nome_arquivo))
            lancamento.caminho_documento = f"financeiro/{nome_arquivo}"
        
        db.atualizar_lancamento(lancamento)
        flash('Lançamento atualizado com sucesso!', 'success')
        return redirect(url_for('detalhar_lancamento', id=id))
    
    # GET - Buscar dados para os selects
    plano_contas = db.listar_todas_contas()
    alunos = db.listar_alunos()
    professores = db.listar_professores()
    fornecedores = db.listar_fornecedores()
    
    return render_template('financeiro/editar.html',
                          lancamento=lancamento,
                          plano_contas=plano_contas,
                          alunos=alunos,
                          professores=professores,
                          fornecedores=fornecedores,
                          datetime=datetime)

@app.route('/financeiro/lancamento/<int:id>')
def detalhar_lancamento(id):
    """Exibe detalhes completos de um lançamento"""
    lancamento = db.buscar_lancamento(id)
    if not lancamento:
        flash('Lançamento não encontrado.', 'error')
        return redirect(url_for('dashboard_financeiro'))

    # ── Aluno vinculado ──────────────────────────────────────
    aluno = None
    mensalidades_aluno = []
    if lancamento.aluno_id:
        aluno = db.buscar_aluno(lancamento.aluno_id)
        if aluno:
            todas_mens = db.listar_mensalidades()
            mensalidades_aluno = [
                m for m in todas_mens
                if str(m.aluno_id) == str(lancamento.aluno_id)
            ]
            mensalidades_aluno.sort(
                key=lambda m: (m.ano, m.mes), reverse=True
            )

    # ── Professor vinculado ──────────────────────────────────
    professor = None
    if lancamento.professor_id:
        professor = db.buscar_professor(lancamento.professor_id)

    # ── FORNECEDOR vinculado ─────────────────────────────────
    fornecedor = None
    if lancamento.fornecedor_id:
        fornecedor = db.buscar_fornecedor(lancamento.fornecedor_id)

    # ── Conta do plano de contas ─────────────────────────────
    conta = None
    for c in db.plano_contas:
        if c['id'] == lancamento.conta_id:
            conta = c
            break

    return render_template(
        'financeiro/detalhar.html',
        lancamento=lancamento,
        aluno=aluno,
        mensalidades_aluno=mensalidades_aluno,
        professor=professor,
        fornecedor=fornecedor,
        conta=conta,
    )
    
def atualizar_lancamento(self, lancamento):
    """Atualizar lançamento financeiro"""
    conn = get_conn()
    c = conn.cursor()
    c.execute("""
        UPDATE lancamentos SET
            data = ?, tipo = ?, valor = ?, conta_id = ?, descricao = ?,
            forma_pagamento = ?, tipo_documento = ?, numero_documento = ?,
            status = ?, data_vencimento = ?, data_pagamento = ?,
            observacao = ?, caminho_documento = ?,
            aluno_id = ?, fornecedor_id = ?, professor_id = ?
        WHERE id = ?
    """, (
        lancamento.data, lancamento.tipo, lancamento.valor, lancamento.conta_id,
        lancamento.descricao, lancamento.forma_pagamento, lancamento.tipo_documento,
        lancamento.numero_documento, lancamento.status, lancamento.data_vencimento,
        lancamento.data_pagamento, lancamento.observacao, lancamento.caminho_documento,
        lancamento.aluno_id, lancamento.fornecedor_id, lancamento.professor_id,
        lancamento.id
    ))
    conn.commit()
    conn.close()
    return True

    # ── Aluno vinculado ──────────────────────────────────────
    aluno = None
    mensalidades_aluno = []
    if lancamento.aluno_id:
        aluno = db.buscar_aluno(lancamento.aluno_id)
        if aluno:
            # Todas as mensalidades do aluno para consulta rápida
            todas_mens = db.listar_mensalidades()
            mensalidades_aluno = [
                m for m in todas_mens
                if str(m.aluno_id) == str(lancamento.aluno_id)
            ]
            mensalidades_aluno.sort(
                key=lambda m: (m.ano, m.mes), reverse=True
            )

    professor = None
    salarios_professor = []
    todos_lancs = db.listar_lancamentos()

    # Detecta se é salário de professor pelo plano de contas ou descrição
    eh_salario = (
        lancamento.tipo == 'Despesa' and
        any(p in (lancamento.descricao or '').lower()
            for p in ['salário', 'salario', 'professor', 'funcionário', 'funcionario'])
    )

    if eh_salario:
        # Busca lançamentos similares (mesmo conta_id = folha de pagamento)
        salarios_professor = [
            l for l in todos_lancs
            if l.conta_id == lancamento.conta_id and l.tipo == 'Despesa'
        ]
        salarios_professor.sort(key=lambda l: l.data, reverse=True)

    # ── Conta do plano de contas ─────────────────────────────
    conta = next(
    (c for c in db.plano_contas if c['id'] == lancamento.conta_id),
    None
    )

    return render_template(
        'financeiro/detalhar.html',
        lancamento         = lancamento,
        aluno              = aluno,
        mensalidades_aluno = mensalidades_aluno,
        professor          = professor,
        salarios_professor = salarios_professor,
        eh_salario         = eh_salario,
        conta              = conta,
    )

@app.route('/financeiro/excluir/<int:id>', methods=['POST'])
def excluir_lancamento(id):
    """Exclui um lançamento financeiro"""
    lancamento = db.buscar_lancamento(id)
    if not lancamento:
        flash('Lançamento não encontrado.', 'error')
        return redirect(url_for('dashboard_financeiro'))

    db.excluir_lancamento(id)
    flash('Lançamento excluído com sucesso.', 'success')
    return redirect(url_for('dashboard_financeiro'))



# ==================== ROTAS DE RELATÓRIOS ====================

@app.route('/relatorios/financeiro')
def relatorio_financeiro():
    """Relatório financeiro geral com totais por conta"""
    from datetime import datetime
    
    # Buscar todos os lançamentos
    lancamentos = db.listar_lancamentos()
    
    # Processar dados para o relatório
    total_receitas = 0
    total_despesas = 0
    
    # Dicionários para acumular por conta
    receitas_por_conta = {}
    despesas_por_conta = {}
    
    # Buscar plano de contas para mapeamento
    plano_contas = db.listar_todas_contas() if hasattr(db, 'listar_todas_contas') else []
    plano_dict = {c['id']: c for c in plano_contas}
    
    # Lista para detalhamento
    lancamentos_detalhe = []
    
    for lanc in lancamentos:
        valor = lanc.valor if hasattr(lanc, 'valor') else lanc.get('valor', 0)
        tipo = lanc.tipo if hasattr(lanc, 'tipo') else lanc.get('tipo')
        conta_id = lanc.conta_id if hasattr(lanc, 'conta_id') else lanc.get('conta_id')
        
        # Buscar dados da conta
        conta = plano_dict.get(conta_id, {})
        conta_codigo = conta.get('codigo', '')
        conta_nome = conta.get('nome', '')
        
        # Calcular totais
        if tipo == 'Receita':
            total_receitas += valor
            if conta_id not in receitas_por_conta:
                receitas_por_conta[conta_id] = {'codigo': conta_codigo, 'nome': conta_nome, 'total': 0}
            receitas_por_conta[conta_id]['total'] += valor
        elif tipo == 'Despesa':
            total_despesas += valor
            if conta_id not in despesas_por_conta:
                despesas_por_conta[conta_id] = {'codigo': conta_codigo, 'nome': conta_nome, 'total': 0}
            despesas_por_conta[conta_id]['total'] += valor
        
        # Buscar nome do aluno
        aluno_nome = None
        aluno_id = lanc.aluno_id if hasattr(lanc, 'aluno_id') else lanc.get('aluno_id')
        if aluno_id:
            aluno = db.buscar_aluno(aluno_id)
            aluno_nome = aluno.nome if aluno else None
        
        lancamentos_detalhe.append({
            'data': lanc.data if hasattr(lanc, 'data') else lanc.get('data'),
            'tipo': tipo,
            'conta_codigo': conta_codigo,
            'conta_nome': conta_nome,
            'descricao': lanc.descricao if hasattr(lanc, 'descricao') else lanc.get('descricao', ''),
            'aluno_nome': aluno_nome,
            'valor': valor,
            'status': lanc.status if hasattr(lanc, 'status') else lanc.get('status', 'Pendente')
        })
    
    # Ordenar lançamentos por data (mais recentes primeiro)
    lancamentos_detalhe.sort(key=lambda x: x['data'] or '', reverse=True)
    
    # Calcular percentuais
    for conta in receitas_por_conta.values():
        conta['percentual'] = (conta['total'] / total_receitas * 100) if total_receitas > 0 else 0
    
    for conta in despesas_por_conta.values():
        conta['percentual'] = (conta['total'] / total_despesas * 100) if total_despesas > 0 else 0
    
    # Ordenar por total (maior primeiro)
    resumo_receitas = sorted(receitas_por_conta.values(), key=lambda x: x['total'], reverse=True)
    resumo_despesas = sorted(despesas_por_conta.values(), key=lambda x: x['total'], reverse=True)
    
    # Dados da escola
    dados_escola = {
        'nome_escola': 'ESCOLA ELSHADAI',
        'endereco_escola': 'Rua das Flores, 123 - Centro | Goiânia - GO | CEP: 74000-000',
        'cnpj_escola': '12.345.678/0001-90',
        'telefone_escola': '(62) 3456-7890'
    }
    
    return render_template('relatorios/financeiro.html',
                          lancamentos=lancamentos_detalhe,
                          total_receitas=total_receitas,
                          total_despesas=total_despesas,
                          saldo=total_receitas - total_despesas,
                          total_lancamentos=len(lancamentos_detalhe),
                          resumo_receitas=resumo_receitas,
                          resumo_despesas=resumo_despesas,
                          datetime=datetime,
                          **dados_escola)

@app.route('/relatorios')
@login_required
def relatorio_dashboard():
    """Central de relatórios"""
    return render_template('relatorios/dashboard.html')

@app.route('/relatorios/exportar')
def relatorio_exportar():
    """Exportar dados"""
    return render_template('relatorios/exportar.html')

@app.route('/relatorios/alunos')
def relatorio_alunos():
    from datetime import datetime
    
    turmas = db.listar_turmas()
    alunos = db.listar_alunos()
    
    for aluno in alunos:
        turma = db.buscar_turma(aluno.turma_id) if aluno.turma_id else None
        aluno.turma_nome = turma.nome if turma else '-'
    
    return render_template('relatorios/alunos.html',
                          titulo='RELATÓRIO DE ALUNOS',
                          nome_escola='ESCOLA ELSHADAI',
                          endereco_escola='Rua das Flores, 123 - Goiânia - GO',
                          data_emissao=datetime.now().strftime("%d/%m/%Y às %H:%M:%S"),
                          alunos=alunos,
                          total_alunos=len(alunos),
                          matriculados=len([a for a in alunos if a.turma_id]),
                          nao_matriculados=len([a for a in alunos if not a.turma_id]),
                          total_turmas=len(turmas),
                          turma_selecionada=None,
                          ano_selecionado=None,
                          status_selecionado=None)

@app.route('/relatorios/turmas')
def relatorio_turmas():
    from datetime import datetime
    
    turmas = db.listar_turmas()
    professores = db.listar_professores()
    
    for turma in turmas:
        prof = db.buscar_professor(turma.professor_id) if turma.professor_id else None
        turma.professor_nome = prof.nome if prof else '-'
    
    total_alunos = sum(len(t.alunos_matriculados) for t in turmas)
    total_vagas = sum(t.capacidade for t in turmas)
    
    return render_template('relatorios/turmas.html',
                          titulo='RELATÓRIO DE TURMAS',
                          nome_escola='ESCOLA ELSHADAI',
                          endereco_escola='Rua das Flores, 123 - Goiânia - GO',
                          data_emissao=datetime.now().strftime("%d/%m/%Y às %H:%M:%S"),
                          turmas=turmas,
                          total_turmas=len(turmas),
                          total_alunos=total_alunos,
                          vagas_disponiveis=total_vagas - total_alunos,
                          media_ocupacao=int((total_alunos / total_vagas * 100)) if total_vagas > 0 else 0)

@app.route('/relatorios/mensalidades')
def relatorio_mensalidades():
    from datetime import datetime
    from models import StatusMensalidade
    
    mensalidades = db.listar_mensalidades()
    alunos = {a.id: a for a in db.listar_alunos()}
    
    total_previsto = sum(m.valor for m in mensalidades)
    total_recebido = sum(m.valor_pago for m in mensalidades if m.status == StatusMensalidade.PAGO)
    total_pendente = total_previsto - total_recebido
    
    for m in mensalidades:
        aluno = alunos.get(m.aluno_id)
        m.aluno_nome = aluno.nome if aluno else '-'
        m.status = m.status.value
    
    return render_template('relatorios/mensalidades.html',
                          titulo='RELATÓRIO DE MENSALIDADES',
                          nome_escola='ESCOLA ELSHADAI',
                          endereco_escola='Rua das Flores, 123 - Goiânia - GO',
                          data_emissao=datetime.now().strftime("%d/%m/%Y às %H:%M:%S"),
                          mensalidades=mensalidades,
                          total_previsto=total_previsto,
                          total_recebido=total_recebido,
                          total_pendente=total_pendente,
                          inadimplencia=int((total_pendente / total_previsto * 100)) if total_previsto > 0 else 0,
                          ano=2025,
                          status='Todos')

@app.route('/relatorios/inadimplencia')
def relatorio_inadimplencia():
    from datetime import datetime
    from models import StatusMensalidade
    
    ano = 2025
    alunos = db.listar_alunos()
    mensalidades = db.listar_mensalidades()
    
    mensalidades_atrasadas = [m for m in mensalidades if m.status == StatusMensalidade.ATRASADO and m.ano == ano]
    
    inadimplentes = []
    total_debito = 0
    
    for aluno in alunos:
        debitos = [m for m in mensalidades_atrasadas if m.aluno_id == aluno.id]
        if debitos:
            total_aluno = sum(m.valor - m.valor_pago for m in debitos)
            total_debito += total_aluno
            pagamentos = [m.data_pagamento for m in debitos if m.data_pagamento]
            inadimplentes.append({
                'aluno': aluno,
                'turma_nome': db.buscar_turma(aluno.turma_id).nome if aluno.turma_id else None,
                'meses_atraso': len(debitos),
                'total_debito': total_aluno,
                'ultimo_pagamento': max(pagamentos) if pagamentos else None
            })
    
    inadimplentes.sort(key=lambda x: x['total_debito'], reverse=True)
    
    return render_template('relatorios/inadimplencia.html',
                          titulo='RELATÓRIO DE INADIMPLÊNCIA',
                          nome_escola='ESCOLA ELSHADAI',
                          endereco_escola='Rua das Flores, 123 - Goiânia - GO',
                          data_emissao=datetime.now().strftime("%d/%m/%Y às %H:%M:%S"),
                          inadimplentes=inadimplentes,
                          mensalidades_atrasadas=mensalidades_atrasadas,
                          total_debito=total_debito,
                          ticket_medio=total_debito / len(inadimplentes) if inadimplentes else 0,
                          ano=ano,
                          turma_nome='Todas')

# ==================== ROTAS DE CALENDÁRIO ========================#

@app.route('/calendario')
@login_required
def calendario_escolar():
    import calendar as cal_mod
    from datetime import date

    ano           = request.args.get('ano',    type=int, default=datetime.now().year)
    inicio_letivo = request.args.get('inicio', f'{ano}-01-19')
    fim_letivo    = request.args.get('fim',    f'{ano}-12-18')
    ferias_inicio = request.args.get('ferias_inicio', f'{ano}-07-01')
    ferias_fim    = request.args.get('ferias_fim',    f'{ano}-07-30')
    # Total informado manualmente (opcional — se vazio usa o calculado)
    total_manual  = request.args.get('total_manual', type=int, default=None)

    cal = cal_mod.Calendar(firstweekday=6)
    meses_nomes = ['Janeiro','Fevereiro','Março','Abril','Maio','Junho',
                   'Julho','Agosto','Setembro','Outubro','Novembro','Dezembro']

    # Converter datas de férias para objetos date
    try:
        ferias_ini_date = date.fromisoformat(ferias_inicio)
        ferias_fim_date = date.fromisoformat(ferias_fim)
    except Exception:
        ferias_ini_date = ferias_fim_date = None

    total_dias_letivos = 0
    meses = []

    for i, nome in enumerate(meses_nomes, 1):
        semanas = cal.monthdatescalendar(ano, i)
        dias_mes = []

        for semana in semanas:
            for date_obj in semana:
                if date_obj.month != i:
                    dias_mes.append({'dia': None, 'tipo': None, 'feriado_nome': None})
                else:
                    data_str = date_obj.strftime('%Y-%m-%d')
                    feriado = next((f for f in db.feriados if f.data == data_str), None)

                    # Marcar período de férias como recesso
                    if ferias_ini_date and ferias_ini_date <= date_obj <= ferias_fim_date and not feriado:
                        dias_mes.append({
                            'dia': date_obj.day,
                            'tipo': 'recesso',
                            'feriado_nome': 'Férias Escolares'
                        })
                    else:
                        dias_mes.append({
                            'dia': date_obj.day,
                            'tipo': feriado.tipo.lower() if feriado else None,
                            'feriado_nome': feriado.nome if feriado else None
                        })

        feriados_mes = [f for f in db.feriados
                        if f.ano == ano and int(f.data[5:7]) == i]
        dias_letivos_mes = db.calcular_dias_letivos_mes_com_ferias(
            ano, i, ferias_ini_date, ferias_fim_date
        )
        total_dias_letivos += dias_letivos_mes

        meses.append({
            'numero': i,
            'nome': nome,
            'dias': dias_mes,
            'resumo': {
                'dias_letivos': dias_letivos_mes,
                'feriados':   len([f for f in feriados_mes if f.tipo.lower() == 'feriado']),
                'recessos':   len([f for f in feriados_mes if f.tipo.lower() == 'recesso']),
                'eventos':    len([f for f in feriados_mes if f.tipo.lower() == 'evento']),
                'reposicoes': len([f for f in feriados_mes if f.tipo.lower() == 'reposicao']),
            }
        })

    # Usar total manual se informado, senão o calculado
    total_exibido = total_manual if total_manual else total_dias_letivos

    return render_template('calendario/gerenciar.html',
                           meses=meses,
                           ano_selecionado=ano,
                           inicio_letivo=inicio_letivo,
                           fim_letivo=fim_letivo,
                           ferias_inicio=ferias_inicio,
                           ferias_fim=ferias_fim,
                           total_dias_letivos=total_exibido,
                           total_calculado=total_dias_letivos,
                           total_manual=total_manual)

@app.route('/calendario/carregar-automatico', methods=['POST'])
def carregar_feriados_automaticos():
    """Carrega feriados automáticos para todos os anos"""
    anos = [2025, 2026, 2027, 2028]
    total_carregados = 0
    
    for ano in anos:
        carregados = db.carregar_feriados_automaticos(ano)
        total_carregados += carregados
    
    flash(f'{total_carregados} feriados carregados automaticamente para os anos 2025-2028!', 'success')
    return redirect(url_for('calendario_escolar'))

@app.route('/calendario/adicionar', methods=['GET', 'POST'])
def adicionar_feriado():
    """Adicionar novo evento no calendário"""
    if request.method == 'POST':
        from models import Feriado
        from datetime import datetime, timedelta
        
        tipo = request.form['tipo']
        nome = request.form['nome']
        recorrente = request.form.get('recorrente') == 'sim'
        tipo_data = request.form.get('tipo_data', 'unica')
        
        if tipo_data == 'intervalo':
            # Criar eventos para cada dia do intervalo
            data_inicio = datetime.strptime(request.form['data_inicio'], '%Y-%m-%d')
            data_fim = datetime.strptime(request.form['data_fim'], '%Y-%m-%d')
            
            data_atual = data_inicio
            eventos_criados = 0
            
            while data_atual <= data_fim:
                # Verificar se já existe evento nesta data
                existe = any(f for f in db.feriados if f.data == data_atual.strftime('%Y-%m-%d'))
                
                if not existe:
                    feriado = Feriado(
                        id=None,
                        data=data_atual.strftime('%Y-%m-%d'),
                        nome=nome,
                        tipo=tipo,
                        recorrente=recorrente
                    )
                    db.adicionar_feriado(feriado)
                    eventos_criados += 1
                
                data_atual += timedelta(days=1)
            
            flash(f'{eventos_criados} dias de {nome} adicionados com sucesso!', 'success')
            
        else:
            # Data única
            data = request.form['data']
            
            # Verificar se já existe evento nesta data
            existe = any(f for f in db.feriados if f.data == data)
            
            if existe:
                flash('Já existe um evento nesta data!', 'error')
            else:
                feriado = Feriado(
                    id=None,
                    data=data,
                    nome=nome,
                    tipo=tipo,
                    recorrente=recorrente
                )
                db.adicionar_feriado(feriado)
                flash(f'{nome} adicionado com sucesso!', 'success')
        
        return redirect(url_for('calendario_escolar'))
    
    return render_template('calendario/editar.html', titulo="Adicionar Evento", evento=None)

@app.route('/calendario/editar/<int:id>', methods=['GET', 'POST'])
def editar_feriado(id):
    """Editar feriado existente"""
    feriado = next((f for f in db.feriados if f.id == id), None)
    
    if not feriado:
        flash('Evento não encontrado!', 'error')
        return redirect(url_for('calendario_escolar'))
    
    if request.method == 'POST':
        feriado.data = request.form['data']
        feriado.nome = request.form['nome']
        feriado.tipo = request.form['tipo']
        feriado.recorrente = request.form.get('recorrente') == 'sim'
        
        # Atualizar no banco (se você tiver método para isso)
        # db.atualizar_feriado(feriado)
        
        flash('Evento atualizado com sucesso!', 'success')
        return redirect(url_for('calendario_escolar'))
    
    return render_template('calendario/editar.html', titulo="Editar Evento", evento=feriado)

@app.route('/api/eventos/mes')
def api_eventos_mes():
    """API para buscar eventos de um mês específico"""
    ano = request.args.get('ano', type=int)
    mes = request.args.get('mes', type=int)
    
    if not ano or not mes:
        return jsonify({'error': 'Parâmetros inválidos'}), 400
    
    eventos_mes = [f for f in db.feriados if f.ano == ano and int(f.data[5:7]) == mes]
    
    eventos = []
    for e in eventos_mes:
        eventos.append({
            'id': e.id,
            'data': e.data,
            'nome': e.nome,
            'tipo': e.tipo,
            'intervalo': e.intervalo
        })
    return jsonify({'eventos': eventos})

@app.route('/calendario/excluir/<int:id>')
def excluir_feriado(id):
    """Excluir feriado"""
    db.remover_feriado(id)
    flash('Evento excluído com sucesso!', 'success')
    return redirect(url_for('calendario_escolar'))

@app.route('/calendario/mes')
def ver_mes_calendario():
    """Visualizar detalhes do mês"""
    mes = request.args.get('mes', type=int)
    ano = request.args.get('ano', type=int)
    
    if not mes or not ano:
        return redirect(url_for('calendario_escolar'))
    
    # Buscar feriados do mês
    feriados_mes = [f for f in db.feriados if f.ano == ano and int(f.data[5:7]) == mes]
    
    return render_template('calendario/mes_detalhe.html', 
                          mes=mes, 
                          ano=ano, 
                          feriados=feriados_mes)

# ==================== API BNCC ====================

@app.route('/api/bncc/campos')
@login_required
def api_bncc_campos():
    """Retorna os campos de experiência da BNCC"""
    from models import CampoExperienciaBNCC
    return jsonify(CampoExperienciaBNCC.get_campos())

@app.route('/api/bncc/direitos')
def api_bncc_direitos():
    """Retorna os direitos de aprendizagem da BNCC"""
    from models import DireitoAprendizagemBNCC
    return jsonify(DireitoAprendizagemBNCC.get_direitos())

@app.route('/api/bncc/objetivos/<campo_sigla>/<faixa_etaria>')
def api_bncc_objetivos(campo_sigla, faixa_etaria):
    """
    Retorna os objetivos de aprendizagem por campo e faixa etária
    faixa_etaria: 0-1, 2-3, 4-5 (anos)
    """
    # Mapeamento de códigos BNCC baseado no PDF
    objetivos = {
        "EO": {  # O EU, O OUTRO E O NÓS
            "2-3": [
                {"codigo": "EI02EO01", "descricao": "Demonstrar atitudes de respeito, de cuidado e de solidariedade na interação com crianças e adultos."},
                {"codigo": "EI02EO02", "descricao": "Demonstrar imagem positiva de si e confiança em sua capacidade para enfrentar dificuldades e desafios."},
                {"codigo": "EI02EO03", "descricao": "Compartilhar os objetos e os espaços com crianças da mesma faixa etária e com os adultos."},
                {"codigo": "EI02EO04", "descricao": "Comunicar-se com os colegas e os adultos, buscando compreendê-los e fazendo-se compreender."},
                {"codigo": "EI02EO05", "descricao": "Perceber que as pessoas têm características físicas diferentes, respeitando essas diferenças."},
                {"codigo": "EI02EO06", "descricao": "Resolver conflitos nas interações e brincadeiras, com a orientação de um adulto."}
            ]
        },
        "CG": {  # CORPO, GESTOS E MOVIMENTOS
            "2-3": [
                {"codigo": "EI02CG01", "descricao": "Apropriar-se de gestos e movimentos de sua cultura no cuidado de si e nos jogos e brincadeiras."},
                {"codigo": "EI02CG02", "descricao": "Deslocar seu corpo no espaço, orientando-se por noções como em frente, atrás, no alto, embaixo, dentro, fora etc."},
                {"codigo": "EI02CG03", "descricao": "Explorar formas de deslocamento no espaço (pular, saltar, dançar), combinando movimentos e seguindo orientações."},
                {"codigo": "EI02CG04", "descricao": "Demonstrar progressiva independência no cuidado do seu corpo."},
                {"codigo": "EI02CG05", "descricao": "Desenvolver progressivamente as habilidades manuais, adquirindo controle para desenhar, pintar, rasgar, folhear, entre outros."}
            ]
        },
        "TS": {  # TRAÇOS, SONS, CORES E FORMAS
            "2-3": [
                {"codigo": "EI02TS01", "descricao": "Criar sons com materiais, objetos e instrumentos musicais, para acompanhar diversos ritmos de música."},
                {"codigo": "EI02TS02", "descricao": "Utilizar materiais variados com possibilidades de manipulação (argila, massinha), explorando cores, texturas, superfícies, planos, formas e volumes."},
                {"codigo": "EI02TS03", "descricao": "Utilizar diferentes fontes sonoras disponíveis no ambiente em brincadeiras cantadas, canções, músicas e melodias."}
            ]
        },
        "EF": {  # ESCUTA, FALA, PENSAMENTO E IMAGINAÇÃO
            "2-3": [
                {"codigo": "EI02EF01", "descricao": "Dialogar com crianças e adultos, expressando seus desejos, necessidades, sentimentos e opiniões."},
                {"codigo": "EI02EF02", "descricao": "Identificar e criar diferentes sons e reconhecer rimas e aliterações em cantigas de roda e textos poéticos."},
                {"codigo": "EI02EF03", "descricao": "Demonstrar interesse e atenção ao ouvir a leitura de histórias e outros textos, diferenciando escrita de ilustrações."},
                {"codigo": "EI02EF04", "descricao": "Formular e responder perguntas sobre fatos da história narrada, identificando cenários, personagens e principais acontecimentos."},
                {"codigo": "EI02EF05", "descricao": "Relatar experiências e fatos acontecidos, histórias ouvidas, filmes ou peças teatrais, etc."},
                {"codigo": "EI02EF06", "descricao": "Criar e contar histórias oralmente, com base em imagens ou temas."}
            ]
        },
        "ET": {  # ESPAÇOS, TEMPOS, QUANTIDADES, RELAÇÕES E TRANSFORMAÇÕES
            "2-3": [
                {"codigo": "EI02ET01", "descricao": "Explorar e descrever semelhanças e diferenças entre as características e propriedades dos objetos (textura, massa, tamanho)."},
                {"codigo": "EI02ET02", "descricao": "Observar, relatar e descrever incidentes do cotidiano e fenômenos naturais (luz solar, vento, chuva etc.)."},
                {"codigo": "EI02ET03", "descricao": "Compartilhar com outras crianças e adultos situações de cuidado de plantas e animais nos espaços da instituição e fora dela."},
                {"codigo": "EI02ET04", "descricao": "Identificar relações espaciais (dentro e fora, em cima, embaixo, acima, abaixo, entre e do lado) e temporais (antes, durante e depois)."},
                {"codigo": "EI02ET05", "descricao": "Classificar objetos, considerando determinado atributo (tamanho, peso, cor, forma etc.)."},
                {"codigo": "EI02ET06", "descricao": "Utilizar conceitos básicos de tempo (agora, antes, depois, ontem, hoje, amanhã, lento, rápido, depressa, devagar)."}
            ]
        }
    }
    
    if campo_sigla in objetivos and faixa_etaria in objetivos[campo_sigla]:
        return jsonify(objetivos[campo_sigla][faixa_etaria])
    return jsonify([])


# ==================== ROTAS DE PLANEJAMENTO ====================

@app.route('/planejamento')
@login_required
def planejamento_listar():
    """Lista de planejamentos de aulas"""
    # Buscar planejamentos do banco (quando implementado)
    planejamentos = []
    
    # Por enquanto, retornar lista vazia
    return render_template('pedagogico/planejamento/dashboard.html', planejamentos=planejamentos)

@app.route('/planejamento/criar', methods=['GET', 'POST'])
def planejamento_criar():
    """Criar novo planejamento"""
    if request.method == 'POST':
        # TODO: salvar planejamento
        flash('Planejamento criado com sucesso!', 'success')
        return redirect(url_for('planejamento_listar'))
    
    # Buscar turmas para o formulário
    turmas = db.listar_turmas() if hasattr(db, 'listar_turmas') else []
    
    # Dados BNCC para o formulário
    campos_bncc = [
        {"id": 1, "nome": "O EU, O OUTRO E O NÓS", "sigla": "EO"},
        {"id": 2, "nome": "CORPO, GESTOS E MOVIMENTOS", "sigla": "CG"},
        {"id": 3, "nome": "TRAÇOS, SONS, CORES E FORMAS", "sigla": "TS"},
        {"id": 4, "nome": "ESCUTA, FALA, PENSAMENTO E IMAGINAÇÃO", "sigla": "EF"},
        {"id": 5, "nome": "ESPAÇOS, TEMPOS, QUANTIDADES, RELAÇÕES E TRANSFORMAÇÕES", "sigla": "ET"}
    ]
    
    direitos_bncc = [
        {"id": 1, "nome": "CONVIVER"},
        {"id": 2, "nome": "BRINCAR"},
        {"id": 3, "nome": "PARTICIPAR"},
        {"id": 4, "nome": "EXPLORAR"},
        {"id": 5, "nome": "EXPRESSAR"},
        {"id": 6, "nome": "CONHECER-SE"}
    ]
    
    return render_template('pedagogico/planejamento/criar.html',
                          turmas=turmas,
                          campos_bncc=campos_bncc,
                          direitos_bncc=direitos_bncc,
                          datetime=datetime)

@app.route('/planejamento/visualizar/<int:id>')
def planejamento_visualizar(id):
    """Visualizar planejamento específico"""
    # TODO: buscar planejamento pelo ID
    planejamento = None
    
    if not planejamento:
        flash('Planejamento não encontrado!', 'error')
        return redirect(url_for('planejamento_listar'))
    
    return render_template('pedagogico/planejamento/visualizar.html',
                          planejamento=planejamento,
                          datetime=datetime)

@app.route('/planejamento/editar/<int:id>', methods=['GET', 'POST'])
def planejamento_editar(id):
    """Editar planejamento"""
    if request.method == 'POST':
        flash('Planejamento atualizado com sucesso!', 'success')
        return redirect(url_for('planejamento_listar'))
    
    return render_template('pedagogico/planejamento/editar.html', id=id)

@app.route('/planejamento/excluir/<int:id>')
def planejamento_excluir(id):
    """Excluir planejamento"""
    flash('Planejamento excluído com sucesso!', 'success')
    return redirect(url_for('planejamento_listar'))


# ── CONFIGURAÇÕES ────────────────────────────────────────────
@app.route('/configuracoes')
@login_required
def configuracoes():
    escola          = db.get_escola()
    contas_bancarias= db.listar_contas_bancarias()
    diretores       = db.listar_diretores()
    return render_template('configuracoes/index.html',
                           escola=escola,
                           contas_bancarias=contas_bancarias,
                           diretores=diretores)

import os
from werkzeug.utils import secure_filename

@app.route('/configuracoes/escola', methods=['POST'])
def salvar_config_escola():
    dados = {
        'nome':        request.form.get('nome',''),
        'cnpj':        request.form.get('cnpj',''),
        'telefone':    request.form.get('telefone',''),
        'email':       request.form.get('email',''),
        'site':        request.form.get('site',''),
        'endereco':    request.form.get('endereco',''),
        'numero':      request.form.get('numero',''),
        'complemento': request.form.get('complemento',''),
        'bairro':      request.form.get('bairro',''),
        'cidade':      request.form.get('cidade',''),
        'uf':          request.form.get('uf', ''),
        'cep':         request.form.get('cep',''),
        'informacoes_adicionais': request.form.get('informacoes_adicionais', ''),
    }
    
    logo = request.files.get('logo')
    if logo and logo.filename:
        pasta = os.path.join(app.root_path, 'static', 'img', 'escola')
        os.makedirs(pasta, exist_ok=True)
        ext = logo.filename.rsplit('.', 1)[-1].lower()
        nome_arquivo = f"logo.{ext}"
        logo.save(os.path.join(pasta, nome_arquivo))
        dados['logo'] = nome_arquivo  # salva só o nome no banco

    db.salvar_escola(dados)
    flash('Dados da escola salvos com sucesso!', 'success')
    return redirect(url_for('configuracoes') + '#escola')

@app.route('/configuracoes/conta-bancaria', methods=['POST'])
def salvar_conta_bancaria():
    dados = {
        'id':       request.form.get('id') or None,
        'banco':    request.form.get('banco',''),
        'agencia':  request.form.get('agencia',''),
        'conta':    request.form.get('conta',''),
        'tipo':     request.form.get('tipo','Corrente'),
        'titular':  request.form.get('titular',''),
        'pix':      request.form.get('pix',''),
    }
    db.salvar_conta_bancaria(dados)
    flash('Conta bancária salva!', 'success')
    return redirect(url_for('configuracoes') + '#bancario')

@app.route('/configuracoes/conta-bancaria/excluir/<int:id>', methods=['POST'])
def excluir_conta_bancaria(id):
    db.excluir_conta_bancaria(id)
    flash('Conta bancária removida.', 'success')
    return redirect(url_for('configuracoes') + '#bancario')

@app.route('/configuracoes/diretor/salvar', methods=['POST'])
def salvar_diretor():
    dados = {
        'id':              request.form.get('id') or None,
        'nome':            request.form.get('nome',''),
        'cpf':             request.form.get('cpf',''),
        'rg':              request.form.get('rg',''),
        'data_nascimento': request.form.get('data_nascimento',''),
        'telefone':        request.form.get('telefone',''),
        'email':           request.form.get('email',''),
        'cargo':           request.form.get('cargo','Diretor'),
        'especialidade':   request.form.get('especialidade',''),
        'formacao':        request.form.get('formacao',''),
        'instituicao':     request.form.get('instituicao',''),
        'endereco':        request.form.get('endereco',''),
        'numero':          request.form.get('numero',''),
        'complemento':     request.form.get('complemento',''),
        'bairro':          request.form.get('bairro',''),
        'cidade':          request.form.get('cidade',''),
        'cep':             request.form.get('cep',''),
    }
    db.salvar_diretor(dados)

    # Cria usuário se email ainda não existe e senha foi fornecida
    senha = request.form.get('senha','').strip()
    if senha and not db.buscar_usuario_por_email(dados['email']):
        db.criar_usuario(
            nome       = dados['nome'],
            email      = dados['email'],
            senha_hash = generate_password_hash(senha),
            perfil     = 'diretor'
        )
    flash('Diretor salvo com sucesso!', 'success')
    return redirect(url_for('configuracoes') + '#diretores')

@app.route('/configuracoes/diretor/excluir/<int:id>', methods=['POST'])
def excluir_diretor(id):
    db.excluir_diretor(id)
    flash('Diretor removido.', 'success')
    return redirect(url_for('configuracoes') + '#diretores')

# ==================== ROTAS FILTRO DATAS ====================

# Filtro para formatar moeda no padrão brasileiro
@app.template_filter('br_moeda')
def br_moeda(value):
    """Formata valor para moeda brasileira (R$ 15.860,00)"""
    if value is None:
        return "R$ 0,00"
    try:
        return f"R$ {float(value):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    except (ValueError, TypeError):
        return "R$ 0,00"

# Filtro para formatar número decimal no padrão brasileiro
@app.template_filter('br_numero')
def br_numero(value):
    """Formata número decimal para padrão brasileiro (15.860,00)"""
    if value is None:
        return "0,00"
    try:
        return f"{float(value):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    except (ValueError, TypeError):
        return "0,00"

# Filtro para formatar data no padrão brasileiro
@app.template_filter('br_data')
def br_data(value):
    """Formata data para padrão brasileiro (06/04/2026)"""
    if not value:
        return "-"
    try:
        if isinstance(value, str):
            # Tenta converter string para date
            if 'T' in value:
                value = value.split('T')[0]
            data = datetime.strptime(value, '%Y-%m-%d')
        elif hasattr(value, 'strftime'):
            data = value
        else:
            return str(value)
        return data.strftime('%d/%m/%Y')
    except (ValueError, TypeError):
        return str(value)

# Filtro para formatar data e hora
@app.template_filter('br_datetime')
def br_datetime(value):
    """Formata data e hora para padrão brasileiro (06/04/2026 14:30)"""
    if not value:
        return "-"
    try:
        if isinstance(value, str):
            if 'T' in value:
                value = value.replace('T', ' ')
            if ' ' in value:
                data_str, hora_str = value.split(' ')
                data = datetime.strptime(data_str, '%Y-%m-%d')
                return f"{data.strftime('%d/%m/%Y')} {hora_str[:5]}"
            else:
                data = datetime.strptime(value, '%Y-%m-%d')
                return data.strftime('%d/%m/%Y')
        elif hasattr(value, 'strftime'):
            return value.strftime('%d/%m/%Y %H:%M')
        else:
            return str(value)
    except (ValueError, TypeError):
        return str(value)

@app.template_filter('datetimeformat')
def datetimeformat(value, format='%d/%m/%Y'):
    """Filtro para formatar datas"""
    if isinstance(value, str):
        try:
            value = datetime.strptime(value, '%Y-%m-%d')
        except:
            return value
    return value.strftime(format)

from datetime import datetime

# ─── FORNECEDORES ────────────────────────────────────────────
@app.route('/financeiro/fornecedores')
def listar_fornecedores():
    """Lista de fornecedores"""
    fornecedores = db.listar_fornecedores()
    return render_template('financeiro/fornecedores/listar.html', fornecedores=fornecedores)

@app.route('/financeiro/fornecedor/cadastrar', methods=['GET', 'POST'])
def cadastrar_fornecedor():
    """Cadastrar novo fornecedor"""
    if request.method == 'POST':
        try:
            dados = {
                'tipo': request.form.get('tipo', 'PJ'),
                'nome': request.form.get('nome', ''),
                'documento': request.form.get('documento', ''),
                'telefone': request.form.get('telefone', ''),
                'email': request.form.get('email', ''),
                'endereco': request.form.get('endereco', ''),
                'cidade': request.form.get('cidade', ''),
                'uf': request.form.get('uf', ''),
                'ativo': 1
            }
            
            db.salvar_fornecedor(dados)
            flash('Fornecedor cadastrado com sucesso!', 'success')
            return redirect(url_for('listar_fornecedores'))
            
        except Exception as e:
            flash(f'Erro ao cadastrar fornecedor: {str(e)}', 'error')
            return redirect(url_for('cadastrar_fornecedor'))
    
    return render_template('financeiro/fornecedores/cadastrar.html')

@app.route('/financeiro/fornecedores/<int:id>/editar', methods=['GET','POST'])
def editar_fornecedor(id):
    fornecedor = db.get_fornecedor(id)
    if not fornecedor:
        flash('Fornecedor não encontrado.', 'error')
        return redirect(url_for('listar_fornecedores'))
    if request.method == 'POST':
        db.atualizar_fornecedor(id, request.form)
        flash('Fornecedor atualizado com sucesso!', 'success')
        return redirect(url_for('listar_fornecedores'))
    return render_template('financeiro/fornecedores/editar.html',
                           fornecedor=fornecedor)

@app.route('/financeiro/fornecedores/<int:id>/desativar', methods=['POST'])
def desativar_fornecedor(id):
    db.desativar_fornecedor(id)
    flash('Fornecedor desativado.', 'success')
    return redirect(url_for('listar_fornecedores'))

# ==================== FILTROS PERSONALIZADOS ====================

@app.template_filter('br_moeda')
def br_moeda(value):
    """Formata valor para moeda brasileira (R$ 15.860,00)"""
    if value is None:
        return "R$ 0,00"
    try:
        valor = float(value)
        return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    except (ValueError, TypeError):
        return "R$ 0,00"

@app.template_filter('br_numero')
def br_numero(value):
    """Formata número decimal para padrão brasileiro (15.860,00)"""
    if value is None:
        return "0,00"
    try:
        valor = float(value)
        return f"{valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    except (ValueError, TypeError):
        return "0,00"

@app.template_filter('br_data')
def br_data(value):
    """Formata data para padrão brasileiro (06/04/2026)"""
    if not value:
        return "-"
    try:
        if isinstance(value, str):
            if 'T' in value:
                value = value.split('T')[0]
            data = datetime.strptime(value, '%Y-%m-%d')
        elif hasattr(value, 'strftime'):
            data = value
        else:
            return str(value)
        return data.strftime('%d/%m/%Y')
    except (ValueError, TypeError):
        return str(value)

@app.template_filter('br_datetime')
def br_datetime(value):
    """Formata data e hora para padrão brasileiro (06/04/2026 14:30)"""
    if not value:
        return "-"
    try:
        if isinstance(value, str):
            if 'T' in value:
                value = value.replace('T', ' ')
            if ' ' in value:
                data_str, hora_str = value.split(' ')
                data = datetime.strptime(data_str, '%Y-%m-%d')
                return f"{data.strftime('%d/%m/%Y')} {hora_str[:5]}"
            else:
                data = datetime.strptime(value, '%Y-%m-%d')
                return data.strftime('%d/%m/%Y')
        elif hasattr(value, 'strftime'):
            return value.strftime('%d/%m/%Y %H:%M')
        else:
            return str(value)
    except (ValueError, TypeError):
        return str(value)

# ==================== PLANO DE AULA DIÁRIO ====================

@app.route('/pedagogico/plano-aula')
def plano_aula_listar():
    """Lista de planos de aula"""
    planos = db.listar_planos_aula()
    return render_template('pedagogico/plano_aula/listar.html', planos=planos)

@app.route('/pedagogico/plano-aula/criar', methods=['GET', 'POST'])
def plano_aula_criar():
    """Criar novo plano de aula"""
    from models import CampoExperienciaBNCC
    
    if request.method == 'POST':
        import json
        
        # Processar objetivos
        objetivos_raw = request.form.getlist('objetivos')
        objetivos_json = []
        for obj in objetivos_raw:
            if '|' in obj:
                codigo, descricao = obj.split('|', 1)
                objetivos_json.append({'codigo': codigo, 'descricao': descricao})
        
        dados = {
            'data': request.form['data'],
            'turma_id': int(request.form['turma_id']),
            'tema': request.form['tema'],
            'campo_experiencia': request.form['campo_experiencia'],
            'objetivos_aprendizagem': json.dumps(objetivos_json, ensure_ascii=False),
            'atividades': request.form['atividades'],
            'recursos_didaticos': request.form.get('recursos_didaticos', ''),
            'avaliacao': request.form.get('avaliacao', '')
        }
        
        db.adicionar_plano_aula(dados)
        flash('Plano de aula criado com sucesso!', 'success')
        return redirect(url_for('plano_aula_listar'))
    
    turmas = db.listar_turmas()
    campos_bncc = CampoExperienciaBNCC.get_campos()
    
    return render_template('pedagogico/plano_aula/criar.html',
                          turmas=turmas,
                          campos_bncc=campos_bncc,
                          datetime=datetime)

@app.route('/pedagogico/plano-aula/visualizar/<int:id>')
def plano_aula_visualizar(id):
    """Visualizar plano de aula para impressão"""
    import json
    
    plano_aula = db.buscar_plano_aula(id)
    if not plano_aula:
        flash('Plano de aula não encontrado!', 'error')
        return redirect(url_for('plano_aula_listar'))
    
    turma = db.buscar_turma(plano_aula['turma_id'])
    professor = db.buscar_professor(turma.professor_id) if turma else None
    escola = db.get_escola()
    
    # Carregar objetivos
    objetivos = []
    if plano_aula.get('objetivos_aprendizagem'):
        try:
            objetivos = json.loads(plano_aula['objetivos_aprendizagem'])
        except:
            objetivos = []
    
    return render_template('pedagogico/plano_aula/relatorio.html',
                          plano_aula=plano_aula,
                          turma=turma,
                          professor=professor,
                          escola=escola,
                          objetivos=objetivos,
                          datetime=datetime)

@app.route('/pedagogico/plano-aula/excluir/<int:id>')
def plano_aula_excluir(id):
    """Excluir plano de aula"""
    db.excluir_plano_aula(id)
    flash('Plano de aula excluído com sucesso!', 'success')
    return redirect(url_for('plano_aula_listar'))

@app.route('/pedagogico/plano-aula/editar/<int:id>', methods=['GET', 'POST'])
def plano_aula_editar(id):
    """Editar plano de aula"""
    plano = db.buscar_plano_aula(id)
    if not plano:
        flash('Plano de aula não encontrado!', 'error')
        return redirect(url_for('plano_aula_listar'))
    
    if request.method == 'POST':
        import json
        
        objetivos_raw = request.form.getlist('objetivos')
        objetivos_json = []
        for obj in objetivos_raw:
            if '|' in obj:
                codigo, descricao = obj.split('|', 1)
                objetivos_json.append({'codigo': codigo, 'descricao': descricao})
        
        dados = {
            'data': request.form['data'],
            'turma_id': int(request.form['turma_id']),
            'tema': request.form['tema'],
            'campo_experiencia': request.form['campo_experiencia'],
            'objetivos_aprendizagem': json.dumps(objetivos_json, ensure_ascii=False),
            'atividades': request.form['atividades'],
            'recursos_didaticos': request.form.get('recursos_didaticos', ''),
            'avaliacao': request.form.get('avaliacao', '')
        }
        
        db.atualizar_plano_aula(id, dados)
        flash('Plano de aula atualizado com sucesso!', 'success')
        return redirect(url_for('plano_aula_listar'))
    
    from models import CampoExperienciaBNCC
    turmas = db.listar_turmas()
    campos_bncc = CampoExperienciaBNCC.get_campos()
    
    # Carregar objetivos já selecionados
    import json
    objetivos_selecionados = []
    if plano.get('objetivos_aprendizagem'):
        try:
            objetivos_selecionados = json.loads(plano['objetivos_aprendizagem'])
        except:
            objetivos_selecionados = []
    
    return render_template('pedagogico/plano_aula/editar.html',
                          plano=plano,
                          turmas=turmas,
                          campos_bncc=campos_bncc,
                          objetivos_selecionados=objetivos_selecionados,
                          datetime=datetime)

@app.route('/pedagogico/avaliacao/provas')
def agendar_provas():
        """Calendário de provas e eventos"""
        from datetime import datetime, timedelta
        
        hoje = datetime.now().date()
        ano_atual = hoje.year
        mes_atual = hoje.month
        meses_nomes = ['Janeiro', 'Fevereiro', 'Março', 'Abril', 'Maio', 'Junho',
                    'Julho', 'Agosto', 'Setembro', 'Outubro', 'Novembro', 'Dezembro']
        
        # Buscar próximos eventos (próximos 30 dias)
        proximos_eventos = []
        for f in db.feriados:
            data_evento = datetime.strptime(f.data, "%Y-%m-%d").date()
            if data_evento >= hoje and data_evento <= hoje + timedelta(days=30):
                proximos_eventos.append(f)
        proximos_eventos.sort(key=lambda x: x.data)
        
        return render_template('pedagogico/avaliacao/provas.html',
                            nome_mes=meses_nomes[mes_atual - 1],
                            ano_atual=ano_atual,
                            proximos_eventos=proximos_eventos,
                            hoje=hoje.strftime("%Y-%m-%d"),
                            datetime=datetime)

if __name__ == '__main__':
    app.run(debug=True, port=5000)