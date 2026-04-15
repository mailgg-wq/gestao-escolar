from database import db

print("Dados carregados com sucesso!")
print(f"Alunos: {len(db.alunos)}")
print(f"Professores: {len(db.professores)}")
print(f"Turmas: {len(db.turmas)}")
print(f"Mensalidades: {len(db.mensalidades)}")
print(f"Lançamentos: {len(db.lancamentos)}")