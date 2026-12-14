from pathlib import Path
import xml.etree.ElementTree as ET

from automata import ALFABETO, ESTADOS, transiciones
from gramatica import PRODUCCIONES

BASE = Path(__file__).parent / "jflap"
# Nomenclatura canónica del documento actualizado. También se aceptan los
# nombres heredados T1/T2/T3 para comparar equivalencia matemática.
NORMALIZACION_VARIABLES = {
    "T": "T", "U": "U", "V": "V",
    "T1": "T", "T2": "U", "T3": "V",
}


def auditar_afd():
    # Compara el XML de JFLAP con la tabla implementada en Python.
    archivo = BASE / "Facturacion_Electronica_AFD.jff"
    root = ET.parse(archivo).getroot()
    estados = root.findall(".//automaton/state")
    transiciones_xml = root.findall(".//automaton/transition")
    nombres = {estado.attrib["id"]: estado.attrib["name"] for estado in estados}
    tabla = {
        (nombres[t.findtext("from")], t.findtext("read")): nombres[t.findtext("to")]
        for t in transiciones_xml
    }
    esperado = {
        (estado, evento): destino
        for estado, eventos in transiciones().items()
        for evento, destino in eventos.items()
    }
    return len(estados) == 7 and len(transiciones_xml) == 35 and tabla == esperado


def auditar_gramatica():
    # Extrae las producciones y las normaliza antes de compararlas.
    archivo = BASE / "factura_glc_fase5.jff"
    root = ET.parse(archivo).getroot()
    producciones = []
    for produccion in root.findall(".//production"):
        izquierda = produccion.findtext("left")
        derecha = produccion.findtext("right")
        izquierda = NORMALIZACION_VARIABLES.get(izquierda, izquierda)
        derecha = "".join(
            NORMALIZACION_VARIABLES.get(simbolo, simbolo)
            for simbolo in _simbolos_jflap(derecha)
        )
        producciones.append(f"{izquierda} → {derecha}")
    return tuple(producciones)


def _simbolos_jflap(cadena):
    # Reconoce primero los nombres de variable de más de un carácter.
    simbolos = ("T1", "T2", "T3", "T", "U", "V")
    resultado = []
    posicion = 0
    while posicion < len(cadena):
        encontrado = next(
            (simbolo for simbolo in simbolos if cadena.startswith(simbolo, posicion)),
            None,
        )
        if encontrado:
            resultado.append(encontrado)
            posicion += len(encontrado)
        else:
            resultado.append(cadena[posicion])
            posicion += 1
    return resultado


def main():
    print(f"AFD JFLAP: {'coincide' if auditar_afd() else 'no coincide'} "
          f"(estados={ESTADOS}, alfabeto={ALFABETO})")
    reales = auditar_gramatica()
    gramatica_coincide = reales == PRODUCCIONES
    print(f"GLC JFLAP normalizada: "
          f"{'equivalente' if gramatica_coincide else 'no equivalente'}")
    print("GLC JFLAP normalizada:", " | ".join(reales))
    print("GLC Python:", " | ".join(PRODUCCIONES))
    print("Normalización aplicada: T1→T, T2→U, T3→V; "
          "JFLAP actualizado usa T, U y V.")


if __name__ == "__main__":
    main()
