import sqlite3

conn = sqlite3.connect('gestutor.db')
c = conn.cursor()

c.executescript("""
    CREATE TABLE IF NOT EXISTS fornecedores (
        id          INTEGER PRIMARY KEY AUTOINCREMENT,
        tipo        TEXT NOT NULL CHECK(tipo IN ('PF','PJ')),
        nome        TEXT NOT NULL,
        documento   TEXT,
        telefone    TEXT,
        email       TEXT,
        site        TEXT,
        endereco    TEXT,
        numero      TEXT,
        complemento TEXT,
        bairro      TEXT,
        cidade      TEXT,
        uf          TEXT,
        cep         TEXT,
        banco       TEXT,
        agencia     TEXT,
        conta       TEXT,
        tipo_conta  TEXT,
        pix         TEXT,
        observacao  TEXT,
        ativo       INTEGER DEFAULT 1,
        criado_em   TEXT DEFAULT (datetime('now'))
    );

    -- Adiciona fornecedor_id na tabela financeiro se não existir
    ALTER TABLE financeiro ADD COLUMN fornecedor_id INTEGER REFERENCES fornecedores(id);
""")

conn.commit()
conn.close()
print("Migração concluída.")