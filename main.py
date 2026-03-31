from service import procesar_consulta


if __name__ == "__main__":
    while True:
        user_input = input("Tu: ")
        resultado = procesar_consulta(user_input)
        print("Respuesta:", resultado["respuesta"])
