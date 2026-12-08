import os

password = '1234'


def x(datos):
    total = 0
    resultado = []
    for dato in datos:
        total = total + dato
        if dato > 10:
            resultado.append(dato * 2)
        else:
            resultado.append(dato)
    try:
        valor = int(total)
    except:
        pass
    media = total / len(datos)
    for r in resultado:
        print(r)
    print(valor, media)
    return resultado
