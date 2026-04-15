import sqlite3

conn = sqlite3.connect('gestutor.db')
conn.row_factory = sqlite3.Row
c = conn.cursor()

print("=" * 50)
print("DIAGNÓSTICO DO BANCO DE DADOS")
print("=" * 50)

# 1. Verifica colunas da tabela lancamentos
print("\n1. COLUNAS DA TABELA lancamentos:")
c.execute('PRAGMA table_info(lancamentos)')
cols = [r['name'] for r in c.fetchall()]
print(f"   Colunas: {cols}")

# 2. Verifica se tem fornecedor_id na tabela
if 'fornecedor_id' in cols:
    print("   ✅ Coluna 'fornecedor_id' existe")
else:
    print("   ❌ Coluna 'fornecedor_id' NÃO existe - precisa adicionar!")

# 3. Verifica se tabela fornecedores existe
print("\n2. TABELA fornecedores:")
c.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='fornecedores'")
tabela = c.fetchone()
if tabela:
    print("   ✅ Tabela 'fornecedores' existe")
    
    # Verifica as colunas da tabela fornecedores
    c.execute("PRAGMA table_info(fornecedores)")
    cols_forn = [r['name'] for r in c.fetchall()]
    print(f"   Colunas: {cols_forn}")
    
    # Mostra fornecedores cadastrados (usando colunas que existem)
    try:
        c.execute("SELECT id, nome FROM fornecedores LIMIT 5")
        fornecedores = c.fetchall()
        if fornecedores:
            print("   Fornecedores cadastrados:")
            for f in fornecedores:
                print(f"      ID: {f['id']} - {f['nome']}")
        else:
            print("   ⚠️ Nenhum fornecedor cadastrado")
    except Exception as e:
        print(f"   Erro ao buscar fornecedores: {e}")
else:
    print("   ❌ Tabela 'fornecedores' NÃO existe - precisa criar!")

# 4. Verifica últimos lançamentos
print("\n3. ÚLTIMOS 5 LANÇAMENTOS:")
c.execute("""
    SELECT id, tipo, descricao, aluno_id, professor_id, fornecedor_id 
    FROM lancamentos 
    ORDER BY id DESC 
    LIMIT 5
""")
for r in c.fetchall():
    print(f"   ID: {r['id']} - {r['tipo']} - {r['descricao'][:40]}...")
    print(f"      aluno_id: {r['aluno_id']}, professor_id: {r['professor_id']}, fornecedor_id: {r['fornecedor_id']}")

# 5. Verifica se a tabela professores tem os campos corretos
print("\n4. TABELA professores:")
c.execute("PRAGMA table_info(professores)")
cols_prof = [r['name'] for r in c.fetchall()]
print(f"   Colunas: {cols_prof}")

conn.close()

print("\n" + "=" * 50)
print("FIM DO DIAGNÓSTICO")
print("=" * 50)