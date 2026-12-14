ESTADOS = ("q0", "q1", "q2", "q3", "q4", "q5", "q6")
ALFABETO = ("g", "f", "e", "a", "d")
ACEPTACION = {"q4"}

# Tabla completa: una entrada por estado y evento.
_TRANSICIONES = {
    "q0": {"g": "q1", "f": "q6", "e": "q6", "a": "q6", "d": "q6"},
    "q1": {"g": "q6", "f": "q2", "e": "q6", "a": "q6", "d": "q6"},
    "q2": {"g": "q6", "f": "q6", "e": "q3", "a": "q6", "d": "q6"},
    "q3": {"g": "q6", "f": "q6", "e": "q6", "a": "q4", "d": "q5"},
    "q4": {"g": "q6", "f": "q6", "e": "q6", "a": "q6", "d": "q6"},
    "q5": {"g": "q1", "f": "q6", "e": "q6", "a": "q6", "d": "q6"},
    "q6": {"g": "q6", "f": "q6", "e": "q6", "a": "q6", "d": "q6"},
}


def transiciones():
    # Devuelve una copia para proteger la tabla original.
    return {estado: dict(eventos) for estado, eventos in _TRANSICIONES.items()}


def simular(secuencia: str) -> tuple[str, list[tuple[str, str, str]], bool]:
    # Recorre los eventos y conserva la traza del recorrido.
    estado = "q0"
    traza = [(estado, "—", estado)]
    for evento in secuencia:
        # Todo símbolo fuera del alfabeto se trata como error.
        siguiente = _TRANSICIONES[estado].get(evento, "q6")
        traza.append((estado, evento, siguiente))
        estado = siguiente
    return estado, traza, estado in ACEPTACION


def clasificar(estado: str) -> str:
    # q4 acepta; q6 absorbe los errores; los demás siguen pendientes.
    if estado in ACEPTACION:
        return "ACEPTADA"
    if estado == "q6":
        return "RECHAZADA (estado trampa)"
    return "INCOMPLETA"


def formato_traza(traza):
    # Presenta los pasos en una sola cadena legible.
    if not traza:
        return ""
    inicio = f"{traza[0][0]} (inicio)"
    pasos = " -> ".join(
        f"{origen} --{evento}--> {destino}"
        for origen, evento, destino in traza[1:]
    )
    return inicio if not pasos else inicio + " -> " + pasos
