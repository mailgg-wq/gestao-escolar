from datetime import datetime, timedelta

def calcular_pascoa(ano):
    a = ano % 19; b = ano // 100; c = ano % 100
    d = b // 4; e = b % 4; f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i = c // 4; k = c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    mes = (h + l - 7 * m + 114) // 31
    dia = ((h + l - 7 * m + 114) % 31) + 1
    return datetime(ano, mes, dia)

def gerar_feriados_ano(ano):
    feriados = []
    fixos = [
        ("01-01","Ano Novo"),("21-04","Tiradentes"),("01-05","Dia do Trabalho"),
        ("07-09","Independência do Brasil"),("12-10","Nossa Senhora Aparecida"),
        ("24-10","Lançamento da Pedra Fundamental de Goiânia"),
        ("28-10","Dia do Servidor Público"),("02-11","Finados"),
        ("15-11","Proclamação da República do Brasil"),
        ("20-11","Dia Nacional de Zumbi e da Consciência Negra"),("25-12","Natal"),
    ]
    for dd_mm, nome in fixos:
        feriados.append({"data": f"{ano}-{dd_mm[3:]}-{dd_mm[:2]}", "nome": nome, "tipo": "feriado"})
    pascoa = calcular_pascoa(ano)
    feriados += [
        {"data": (pascoa-timedelta(days=47)).strftime("%Y-%m-%d"), "nome": "Carnaval",          "tipo": "feriado"},
        {"data": (pascoa-timedelta(days=2)).strftime("%Y-%m-%d"),  "nome": "Sexta-Feira Santa", "tipo": "feriado"},
        {"data": pascoa.strftime("%Y-%m-%d"),                      "nome": "Páscoa",            "tipo": "feriado"},
        {"data": (pascoa+timedelta(days=60)).strftime("%Y-%m-%d"), "nome": "Corpus Christi",    "tipo": "feriado"},
    ]
    return feriados

FERIADOS_2026 = [
    {"data":"2026-01-01","nome":"Ano Novo","tipo":"feriado"},
    {"data":"2026-02-17","nome":"Carnaval","tipo":"feriado"},
    {"data":"2026-04-03","nome":"Sexta-Feira Santa","tipo":"feriado"},
    {"data":"2026-04-05","nome":"Páscoa","tipo":"feriado"},
    {"data":"2026-04-21","nome":"Tiradentes","tipo":"feriado"},
    {"data":"2026-05-01","nome":"Dia do Trabalho","tipo":"feriado"},
    {"data":"2026-06-04","nome":"Corpus Christi","tipo":"feriado"},
    {"data":"2026-09-07","nome":"Independência do Brasil","tipo":"feriado"},
    {"data":"2026-10-12","nome":"Nossa Senhora Aparecida","tipo":"feriado"},
    {"data":"2026-10-24","nome":"Lançamento da Pedra Fundamental de Goiânia","tipo":"feriado"},
    {"data":"2026-10-28","nome":"Dia do Servidor Público","tipo":"feriado"},
    {"data":"2026-11-02","nome":"Finados","tipo":"feriado"},
    {"data":"2026-11-15","nome":"Proclamação da República do Brasil","tipo":"feriado"},
    {"data":"2026-11-20","nome":"Dia Nacional de Zumbi e da Consciência Negra","tipo":"feriado"},
    {"data":"2026-12-25","nome":"Natal","tipo":"feriado"},
]

def obter_feriados_ano(ano):
    if ano == 2026:
        return FERIADOS_2026
    return gerar_feriados_ano(ano)