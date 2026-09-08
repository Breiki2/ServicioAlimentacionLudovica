
from validador_numero import operando_es_valido
from multiplicacion import multiplicacion
from suma import suma
from division import division
from resta import resta

print ("Bienvenidos a la calculadora del grupo 23")


operando=""

while (operando.lower()!= "q"):
    print ("por favor ingrese una operación o ingrese la tecla 'Q' para salir ")
    print (""*5)
    print ("suma: +")
    print ("resta: -")
    print ("multiplicacion: *")
    print ("division: /")

    operando= input("")

    if operando.lower()== "q":
        break

    if operando not in ["+", "-", "*", "/"]:
        print("Operación no válida")
        continue


    operando_uno = input("ingrese el primer operando: \n")
    operando_dos = input("ingrese el segundo operando: \n")

    if not operando_es_valido(operando_uno):
        print (f"el operando {operando_uno} es invalido")
        continue
    if not operando_es_valido(operando_dos):
        print (f"el operando {operando_dos} es invalido")
        continue

    operando_uno= int(operando_uno)
    operando_dos = int(operando_dos)

    resultado=""

    if operando== "+":
        print ("iniciando modulo de suma")
        resultado=suma(operando_uno, operando_dos)
    elif operando== "-":
        print ("iniciando modulo de resta")
        resultado=resta(operando_uno, operando_dos)
    elif operando== "*":
        print ("iniciando modulo de multiplicacion")
        resultado=multiplicacion(operando_uno, operando_dos)
    else:
        print ("iniciando modulo de division")
        resultado=division(operando_uno, operando_dos)
    print (""*5)
    print (resultado)
print ("Gracias por usar la calculadora del grupo 23!")