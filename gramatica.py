from dataclasses import dataclass


PRODUCCIONES = (
    "S → aIFDb",
    "I → cTd",
    "F → eUf",
    "D → gLh",
    "L → LiVj",
    "L → iVj",
    "T → x",
    "U → y",
    "V → z",
)

# Nodo del árbol: símbolo y componentes derivados.
@dataclass
class Nodo:
    simbolo: str
    hijos: list["Nodo"]
    

    def __init__(self, simbolo, hijos=None):
        self.simbolo = simbolo
        self.hijos = hijos or []


def _consumir(cadena: str, posicion: int, terminal: str):
    # Consume el terminal solo si aparece en la posición esperada.
    if cadena.startswith(terminal, posicion):
        return posicion + len(terminal)
    return None


def _parsear(cadena: str):
    # Sigue la estructura de la producción inicial S.
    posicion = 0

    def terminal(simbolo):
        nonlocal posicion
        nueva = _consumir(cadena, posicion, simbolo)
        if nueva is None:
            raise ValueError
        posicion = nueva
        return Nodo(simbolo)

    def t():
        return Nodo("T", [terminal("x")])

    def u():
        return Nodo("U", [terminal("y")])

    def v():
        return Nodo("V", [terminal("z")])

    def bloque_i():
        return Nodo("I", [terminal("c"), t(), terminal("d")])

    def bloque_f():
        return Nodo("F", [terminal("e"), u(), terminal("f")])

    def lista_detalles():
        # L → iVj es la base. Luego se aplican cero o más veces
        # L → LiVj, construyendo el árbol asociativo por la izquierda.
        # El caso base garantiza al menos un detalle.
        lista = Nodo("L", [terminal("i"), v(), terminal("j")])
        while cadena.startswith("izj", posicion):
            lista = Nodo("L", [lista, terminal("i"), v(), terminal("j")])
        return lista

    def bloque_d():
        return Nodo("D", [terminal("g"), lista_detalles(), terminal("h")])

    raiz = Nodo("S", [
        terminal("a"), bloque_i(), bloque_f(), bloque_d(), terminal("b")
    ])
    if posicion != len(cadena):
        raise ValueError
    return raiz


def _rendimiento(nodo: Nodo) -> str:
    # Reconstruye la cadena leyendo las hojas del árbol.
    if not nodo.hijos:
        return nodo.simbolo
    return "".join(_rendimiento(hijo) for hijo in nodo.hijos)


def _forma(simbolos):
    return "".join(simbolos)


def _derivacion(cantidad: int):
    # Expande la lista y después convierte cada V en z.
    pasos = [
        "S", "aIFDb", "acTdFDb", "acxdFDb",
        "acxdeUfDb", "acxdeyfDb", "acxdeyfgLhb",
    ]
    simbolos = ["a", "c", "x", "d", "e", "y", "f", "g", "L", "h", "b"]
    for indice in range(cantidad):
        if indice < cantidad - 1:
            simbolos[8:9] = ["L", "i", "V", "j"]
        else:
            simbolos[8:9] = ["i", "V", "j"]
        pasos.append(_forma(simbolos))
    for _ in range(cantidad):
        posicion = simbolos.index("V")
        simbolos[posicion] = "z"
        pasos.append(_forma(simbolos))
    return pasos


def derivar(cadena: str):
    # Acepta solo si el árbol produce exactamente la entrada.
    if not isinstance(cadena, str) or not cadena:
        return False, ["S"], None
    try:
        arbol = _parsear(cadena)
    except ValueError:
        return False, ["S"], None
    rendimiento = _rendimiento(arbol)
    if rendimiento != cadena:
        return False, ["S"], None
    cantidad = rendimiento.count("izj")
    return True, _derivacion(cantidad), arbol


def rendimiento(nodo: Nodo) -> str:
    return _rendimiento(nodo)


def arbol_texto(nodo: Nodo, prefijo="", ultimo=True):
    lineas = [prefijo + ("└── " if ultimo else "├── ") + nodo.simbolo]
    nuevo = prefijo + ("    " if ultimo else "│   ")
    for indice, hijo in enumerate(nodo.hijos):
        lineas.extend(arbol_texto(hijo, nuevo, indice == len(nodo.hijos) - 1))
    return lineas
