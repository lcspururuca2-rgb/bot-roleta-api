from flask import Flask, request, jsonify

app = Flask(__name__)

historico = []
resultados = []
banca = 100

def setor(numero):
    if 1 <= numero <= 12:
        return "1-12"
    elif 13 <= numero <= 24:
        return "13-24"
    elif 25 <= numero <= 36:
        return "25-36"
    return "0"

def contar_setores():
    cont = {"1-12": 0, "13-24": 0, "25-36": 0}
    for n in historico[-10:]:
        s = setor(n)
        if s != "0":
            cont[s] += 1
    return cont

def setor_atrasado(cont):
    return min(cont, key=cont.get)

def sugestao_setor(s):
    if s == "1-12":
        return list(range(1,13))
    elif s == "13-24":
        return list(range(13,25))
    else:
        return list(range(25,37))

def sugestao_pro():
    ultimos = historico[-3:]
    numeros = set()

    for n in ultimos:
        if 1 <= n <= 12:
            numeros.update([5,8,10,11,12])
        elif 13 <= n <= 24:
            numeros.update([14,16,18,21,23])
        elif 25 <= n <= 36:
            numeros.update([26,28,31,34,35])

    while len(numeros) < 12:
        for i in range(1,37):
            numeros.add(i)
            if len(numeros) == 12:
                break

    return sorted(list(numeros))[:12]

def deve_entrar(cont):
    score = 0
    if max(cont.values()) >= 4:
        score += 3
    if len(set(historico[-3:])) == 3:
        score += 2
    return score >= 3

@app.route("/analisar", methods=["POST"])
def analisar():
    global banca

    data = request.json
    numero = int(data["numero"])

    historico.append(numero)

    cont = contar_setores()
    s_atrasado = setor_atrasado(cont)

    aposta = sugestao_setor(s_atrasado)
    pro = sugestao_pro()

    entrar = deve_entrar(cont)

    ganhou = numero in aposta or numero in pro or numero == 0

    if entrar:
        if ganhou:
            banca += 11
            resultados.append(True)
        else:
            banca -= 13
            resultados.append(False)

    return jsonify({
        "ultimos": historico[-10:],
        "setores": cont,
        "setor_sugerido": s_atrasado,
        "aposta": aposta,
        "pro": pro,
        "entrar": entrar,
        "banca": banca,
        "assertividade": round((sum(resultados)/len(resultados))*100,2) if resultados else 0
    })

if __name__ == "__main__":
    app.run(debug=True)