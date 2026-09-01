import sqlite3

DB_NAME = "gestutor.db"

def adicionar_colunas():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    
    print("🔧 Verificando e adicionando colunas na tabela turmas...\n")
    
    # Verificar colunas existentes
    c.execute("PRAGMA table_info(turmas)")
    colunas = [col[1] for col in c.fetchall()]
    
    print(f"Colunas atuais: {colunas}")
    
    # Lista de colunas a adicionar
    novas_colunas = [
        ('ano_letivo', 'INTEGER DEFAULT 2025'),
        ('status', 'TEXT DEFAULT "ativo"'),
        ('data_criacao', 'TEXT DEFAULT ""')
    ]
    
    colunas_adicionadas = []
    
    for coluna, tipo in novas_colunas:
        if coluna not in colunas:
            print(f"📅 Adicionando coluna {coluna}...")
            try:
                c.execute(f"ALTER TABLE turmas ADD COLUMN {coluna} {tipo}")
                colunas_adicionadas.append(coluna)
            except Exception as e:
                print(f"   Erro ao adicionar {coluna}: {e}")
        else:
            print(f"✅ Coluna {coluna} já existe")
    
    # Atualizar valores padrão
    if 'ano_letivo' in colunas_adicionadas or 'ano_letivo' in colunas:
        c.execute("UPDATE turmas SET ano_letivo = 2025 WHERE ano_letivo IS NULL")
    
    if 'status' in colunas_adicionadas or 'status' in colunas:
        c.execute("UPDATE turmas SET status = 'ativo' WHERE status IS NULL")
    
    if 'data_criacao' in colunas_adicionadas or 'data_criacao' in colunas:
        from datetime import datetime
        c.execute("UPDATE turmas SET data_criacao = ? WHERE data_criacao IS NULL OR data_criacao = ''", 
                  (datetime.now().strftime("%d/%m/%Y"),))
    
    conn.commit()
    
    # Verificar resultado
    print("\n=== ESTRUTURA APÓS ATUALIZAÇÃO ===")
    c.execute("PRAGMA table_info(turmas)")
    colunas_finais = c.fetchall()
    for col in colunas_finais:
        print(f"  {col[1]} ({col[2]}) - Padrão: {col[4] if col[4] else 'None'}")
    
    print(f"\n✅ {len(colunas_adicionadas)} coluna(s) adicionada(s) com sucesso!")
    
    # Mostrar dados existentes
    c.execute("SELECT id, nome, ano_letivo, status FROM turmas")
    turmas = c.fetchall()
    print(f"\n📊 Turmas no banco:")
    for t in turmas:
        print(f"   ID {t[0]}: {t[1]} - Ano: {t[2]} - Status: {t[3]}")
    
    conn.close()

if __name__ == "__main__":
    adicionar_colunas()