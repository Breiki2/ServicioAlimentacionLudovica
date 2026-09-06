import string


def operando_es_invalido (operando = string):
    if operando.isnumeric():
        return False
    return True