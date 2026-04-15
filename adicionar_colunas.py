"""
Script de migração do banco gestutor.db
Rode UMA VEZ: python adicionar_colunas.py
"""
import sqlite3

DB_NAME = "gestutor.db"

def migrar():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()

    # ---------------------------
    # ALUNOS - documentos
    # ---------------------------
    c.execute("PRAGMA table_info(alunos)")
    existentes = {row[1] for row in c.fetchall()}

    for col, tipo in [
        ("doc_rg","TEXT DEFAULT ''"),
        ("doc_cpf","TEXT DEFAULT ''"),
        ("doc_comprovante","TEXT DEFAULT ''"),
        ("doc_certidao","TEXT DEFAULT ''")
    ]:
        if col not in existentes:
            c.execute(f"ALTER TABLE alunos ADD COLUMN {col} {tipo}")
            print(f"✓ alunos.{col} adicionada")
        else:
            print(f"  alunos.{col} já existe")

    # ---------------------------
    # ESCOLA - informações adicionais
    # ---------------------------
    c.execute("PRAGMA table_info(escola)")
    existentes = {row[1] for row in c.fetchall()}

    if "uf" not in existentes:
        c.execute("ALTER TABLE escola ADD COLUMN uf TEXT DEFAULT ''")
        print("✓ escola.uf adicionada")
    else:
        print("  escola.uf já existe")

    # ---------------------------
    # PROFESSORES - documentos
    # ---------------------------
    c.execute("PRAGMA table_info(professores)")
    existentes = {row[1] for row in c.fetchall()}

    for col, tipo in [
        ("doc_rg","TEXT DEFAULT ''"),
        ("doc_cpf","TEXT DEFAULT ''"),
        ("doc_diploma","TEXT DEFAULT ''"),
        ("doc_comprovante","TEXT DEFAULT ''")
    ]:
        if col not in existentes:
            c.execute(f"ALTER TABLE professores ADD COLUMN {col} {tipo}")
            print(f"✓ professores.{col} adicionada")
        else:
            print(f"  professores.{col} já existe")

    # ---------------------------
    # TABELA FERIADOS
    # ---------------------------
    c.execute("""
        CREATE TABLE IF NOT EXISTS feriados (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            data TEXT NOT NULL,
            nome TEXT NOT NULL,
            tipo TEXT NOT NULL,
            recorrente INTEGER DEFAULT 0,
            ano INTEGER NOT NULL
        )
    """)
    print("✓ Tabela feriados verificada/criada")

    # ---------------------------
    # TABELA RESPONSAVEIS
    # ---------------------------
    c.execute("""
        CREATE TABLE IF NOT EXISTS responsaveis (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            aluno_id INTEGER NOT NULL,
            nome TEXT NOT NULL,
            cpf TEXT DEFAULT '',
            rg TEXT DEFAULT '',
            tipo TEXT DEFAULT '',
            FOREIGN KEY (aluno_id) REFERENCES alunos(id)
        )
    """)
    print("✓ Tabela responsaveis verificada/criada")

    conn.commit()
    conn.close()
    print("\n✅ Migração concluída!")

if __name__ == "__main__":
    migrar()