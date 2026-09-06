from validador_numero import operando_es_valido
import multiplicacion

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


    operando_uno = input("ingrese el primer operando")
    operando_dos = input("ingrese el segundo operando")

    if not operando_es_valido(operando_uno):
        print (f"el operando {operando_uno} es invalido")
        continue
    if not operando_es_valido(operando_dos):
        print (f"el operando {operando_dos} es invalido")
        continue

    operando_uno= int(operando_uno)
    operando_dos = int(operando_dos)


    if operando== "+":
        print ("iniciando modulo de suma")
        suma (operando, operando_uno, operando_dos)
    elif operando== "-":
        print ("iniciando modulo de resta")
        resta(operando, operando_uno, operando_dos)
    elif operando== "*":
        print ("iniciando modulo de multiplicacion")
        multiplicacion(operando, operando_uno, operando_dos)
    else:
        print ("iniciando modulo de division")
        division (operando, operando_uno, operando_dos)


print ("Gracias por usar la calculadora del grupo 23!")