# migrar_lancamentos.py
import sqlite3
conn = sqlite3.connect('gestutor.db')
c = conn.cursor()
for col in ['professor_id INTEGER', 'fornecedor_id INTEGER', 'mensalidade_id INTEGER']:
    try:
        c.execute(f"ALTER TABLE lancamentos ADD COLUMN {col}")
        print(f"Coluna {col.split()[0]} adicionada.")
    except:
        print(f"Coluna {col.split()[0]} já existe.")
conn.commit()
conn.close()