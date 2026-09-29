"""Reproduz o deploy com SQLite temporário, sem acessar o banco real."""
import ast
import contextlib
import io
import os
from pathlib import Path
import re
import secrets
import sys
import tempfile
import traceback

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def main():
    failures = []
    original = Path.cwd()
    with tempfile.TemporaryDirectory(prefix='gestao-railway-') as temporary:
        os.chdir(temporary)
        os.environ['ADMIN_EMAIL'] = 'admin@elshadaisys.com'
        os.environ['ADMIN_PASSWORD'] = secrets.token_urlsafe(32)
        os.environ['SECRET_KEY'] = secrets.token_urlsafe(32)
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                import app as module
            app = module.app
            app.config['TESTING'] = True
            client = app.test_client()
            login = client.get('/login')
            assert login.status_code == 200
            token = re.search(r'name="csrf_token"[^>]*value="([^"]+)"', login.text)
            assert token, 'Token CSRF ausente no login'
            response = client.post('/login', data={
                'email': os.environ['ADMIN_EMAIL'],
                'senha': os.environ['ADMIN_PASSWORD'],
                'csrf_token': token.group(1),
            })
            assert response.status_code == 302
            print('PASS login com CSRF e credencial temporaria')
            if '--regression-only' in sys.argv:
                import database
                from werkzeug.security import check_password_hash

                # Simular exatamente o esquema incompleto do deploy anterior.
                conn = database.get_conn()
                admin_before = tuple(conn.execute('SELECT * FROM usuarios').fetchone())
                professor_before = tuple(conn.execute(
                    'SELECT id, nome, cpf, foto FROM professores WHERE id=1').fetchone())
                for column in ('doc_rg', 'doc_cpf', 'doc_diploma', 'doc_comprovante'):
                    conn.execute(f'ALTER TABLE professores DROP COLUMN {column}')
                conn.execute('DROP TABLE fornecedores')
                conn.commit()
                conn.close()
                database.init_db()
                conn = database.get_conn()
                assert tuple(conn.execute('SELECT * FROM usuarios').fetchone()) == admin_before
                assert tuple(conn.execute(
                    'SELECT id, nome, cpf, foto FROM professores WHERE id=1').fetchone()) == professor_before
                conn.execute("UPDATE professores SET doc_rg='arquivo-preservado.pdf' WHERE id=1")
                conn.execute("INSERT INTO fornecedores(tipo, nome) VALUES ('PJ', 'Fornecedor de teste')")
                conn.commit()
                snapshot = '\n'.join(conn.iterdump())
                conn.close()
                database.init_db()
                module.garantir_admin_inicial()
                conn = database.get_conn()
                assert '\n'.join(conn.iterdump()) == snapshot
                assert check_password_hash(conn.execute('SELECT senha_hash FROM usuarios').fetchone()[0],
                                           os.environ['ADMIN_PASSWORD'])
                conn.close()
                professor = database.db.buscar_professor(1)
                database.db.atualizar_professor(professor)
                assert database.db.buscar_professor(1).documentos['rg'] == 'arquivo-preservado.pdf'
                professor.id = None
                new_id = database.db.adicionar_professor(professor)
                assert database.db.buscar_professor(new_id).documentos['rg'] == 'arquivo-preservado.pdf'
                assert database.db.listar_fornecedores()[0]['nome'] == 'Fornecedor de teste'
                print('PASS migracao de banco existente, repeticao sem alterar dados, admin e escrita de professores')
            paths = []
            for rule in app.url_map.iter_rules():
                if 'GET' not in rule.methods or rule.arguments:
                    continue
                if any(word in rule.rule for word in ('excluir', 'logout', 'carregar', 'exportar')):
                    continue
                paths.append(rule.rule)
            paths += ['/alunos/ficha/1', '/alunos/editar/1', '/professores/ficha/1',
                      '/professores/editar/1', '/turmas/ficha/1', '/turmas/editar/1',
                      '/financeiro/lancamento/1', '/financeiro/editar/1',
                      '/mensalidades/contrato/1/2025', '/pedagogico/boletim/imprimir/1/2025']
            if '--regression-only' in sys.argv:
                paths = ['/login', '/', '/professores', '/turmas', '/financeiro',
                         '/turmas/cadastrar', '/financeiro/cadastrar', '/relatorios/turmas',
                         '/financeiro/fornecedores', '/professores/ficha/1',
                         '/professores/editar/1', '/turmas/ficha/1', '/turmas/editar/1',
                         '/financeiro/editar/1']
            for path in paths:
                try:
                    response = client.get(path)
                    if '--regression-only' in sys.argv:
                        assert response.status_code == 200, response.status_code
                    else:
                        assert response.status_code < 500, response.status_code
                    print(f'PASS {path} {response.status_code}')
                except Exception as exc:
                    frame = traceback.extract_tb(exc.__traceback__)[-1]
                    detail = f'{type(exc).__name__}: {exc} ({Path(frame.filename).name}:{frame.lineno})'
                    print(f'FAIL {path}: {detail}')
                    failures.append(path)
            missing = []
            for node in ast.walk(ast.parse((ROOT / 'app.py').read_text(encoding='utf-8'))):
                if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == 'render_template':
                    if node.args and isinstance(node.args[0], ast.Constant):
                        name = node.args[0].value
                        if not (ROOT / 'templates' / name).is_file():
                            missing.append(name)
            print('Templates referenciados ausentes:', ', '.join(missing))
            for path in sorted((ROOT / 'templates').rglob('*.html')):
                app.jinja_env.parse(path.read_text(encoding='utf-8'))
            print('PASS sintaxe de todos os templates')
            print(f'RESUMO: {len(paths)} rotas, {len(failures)} falhas')
        finally:
            os.chdir(original)
    return bool(failures)


if __name__ == '__main__':
    sys.exit(main())
