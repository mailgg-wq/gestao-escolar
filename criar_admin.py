# criar_admin.py
from werkzeug.security import generate_password_hash
import sqlite3

conn = sqlite3.connect('gestutor.db')
c = conn.cursor()

# Verificar se tabela usuarios existe
c.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='usuarios'")
tabela = c.fetchone()

if not tabela:
    print("❌ Tabela 'usuarios' não existe!")
    print("Criando tabela...")
    c.execute("""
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
        )
    """)
    print("✅ Tabela criada!")

# Verificar se já existe admin
c.execute("SELECT * FROM usuarios WHERE email = 'admin@elshadaisys.com'")
admin = c.fetchone()

if not admin:
    # Criar senha hash
    senha = 'admin123'
    senha_hash = generate_password_hash(senha)
    
    # Inserir admin
    c.execute("""
        INSERT INTO usuarios (nome, email, senha_hash, perfil, ativo)
        VALUES (?, ?, ?, ?, ?)
    """, ('Administrador', 'admin@elshadaisys.com', senha_hash, 'admin', 1))
    
    print("✅ Usuário admin criado com sucesso!")
    print(f"   E-mail: admin@elshadaisys.com")
    print(f"   Senha: {senha}")
else:
    print("⚠️ Usuário admin já existe!")
    print(f"   ID: {admin[0]}")
    print(f"   E-mail: {admin[2]}")

conn.commit()
conn.close()