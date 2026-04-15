import sqlite3

DB_NAME = "gestutor.db"

def verificar_estrutura():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    
    print("=== ESTRUTURA DA TABELA TURMAS ===\n")
    
    c.execute("PRAGMA table_info(turmas)")
    colunas = c.fetchall()
    
    print("Colunas da tabela turmas:")
    for col in colunas:
        print(f"  {col[1]} ({col[2]}) - Padrão: {col[4]}")
    
    print("\n=== DADOS ATUAIS ===\n")
    c.execute("SELECT * FROM turmas")
    turmas = c.fetchall()
    
    if turmas:
        # Pegar nomes das colunas
        col_nomes = [desc[1] for desc in c.description]
        print(" | ".join(col_nomes))
        print("-" * 80)
        for t in turmas:
            print(" | ".join(str(val) for val in t))
    else:
        print("Nenhuma turma cadastrada.")
    
    conn.close()

if __name__ == "__main__":
    verificar_estrutura()