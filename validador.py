from datetime import datetime
import re

RUC_RE = r"[0-9]{10}001"
COMPROBANTE_RE = r"[0-9]{3}-[0-9]{3}-[0-9]{9}"
FECHA_RE = r"(0[1-9]|[12][0-9]|3[01])/(0[1-9]|1[0-2])/[0-9]{4}"
VALOR_RE = r"[0-9]{1,11}\.[0-9]{2}"
CLAVE_RE = (
    r"(0[1-9]|[12][0-9]|3[01])(0[1-9]|1[0-2])[0-9]{4}"
    r"0[134567][0-9]{10}001[12][0-9]{6}[0-9]{9}[0-9]{8}1[0-9]"
)

PATRONES = {
    "RUC": RUC_RE,
    "Número de comprobante": COMPROBANTE_RE,
    "Fecha de emisión": FECHA_RE,
    "Valor monetario": VALOR_RE,
    "Clave de acceso": CLAVE_RE,
}


def coincide(tipo: str, valor: str) -> bool:
    # Selecciona el patrón y exige coincidencia de toda la cadena.
    try:
        patron = PATRONES[tipo]
    except KeyError as exc:
        raise ValueError(f"Tipo de dato desconocido: {tipo}") from exc
    return re.fullmatch(patron, valor) is not None


def fecha_real(fecha: str) -> bool:
    # La ER revisa formato; datetime revisa el calendario.
    if not coincide("Fecha de emisión", fecha):
        return False
    try:
        datetime.strptime(fecha, "%d/%m/%Y")
        return True
    except ValueError:
        return False


def digito_verificador(clave_sin_digito: str) -> int:
    # El cálculo aplica factores desde el último dígito hacia atrás.
    if len(clave_sin_digito) != 48 or not clave_sin_digito.isdigit():
        raise ValueError("Se requieren exactamente 48 dígitos")
    factores = (2, 3, 4, 5, 6, 7)
    suma = sum(
        int(digito) * factores[posicion % len(factores)]
        for posicion, digito in enumerate(reversed(clave_sin_digito))
    )
    resultado = 11 - (suma % 11)
    return 0 if resultado == 11 else 1 if resultado == 10 else resultado


def modulo_11_valido(clave: str) -> bool:
    # Contrasta el dígito recibido con el resultado del módulo 11.
    return len(clave) == 49 and clave.isdigit() and (
        int(clave[-1]) == digito_verificador(clave[:-1])
    )


def clave_valida(clave: str) -> bool:
    # Orden de control: estructura, fecha válida y dígito verificador.
    if not coincide("Clave de acceso", clave):
        return False
    fecha = f"{clave[:2]}/{clave[2:4]}/{clave[4:8]}"
    return fecha_real(fecha) and modulo_11_valido(clave)


def clave_factura_valida(clave: str) -> bool:
    return clave_valida(clave) and clave[8:10] == "01"


def validar(tipo: str, valor: str, reglas_adicionales: bool = True) -> bool:
    # Entrada única para las validaciones léxicas.
    if tipo == "Fecha de emisión" and reglas_adicionales:
        return fecha_real(valor)
    if tipo == "Clave de acceso" and reglas_adicionales:
        return clave_valida(valor)
    return coincide(tipo, valor)
