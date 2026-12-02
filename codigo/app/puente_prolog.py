"""Puente con Prolog.

Python entrega los hechos ya calculados y lee la respuesta de las reglas.
La clasificación y el permiso de préstamo se deciden en logico/reglas.pl.
"""

from __future__ import annotations

import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Dict, NamedTuple, Optional, Sequence, Tuple

from funcional.calculos import EntornoCalculado, EquipoCalculado, ServidorCalculado

RAIZ = Path(__file__).resolve().parents[1]
REGLAS = RAIZ / "logico" / "reglas.pl"
SIN_CUENTA = "sin_cuenta"


class Fila(NamedTuple):
    id: str
    cuenta: Optional[str]
    rol: Optional[str]
    usado_gb: float
    cupo_gb: float
    porcentaje: float
    libre_gb: float
    estado: str


class ServidorClasificado(NamedTuple):
    cupo_gb: float
    usado_gb: float
    libre_gb: float
    porcentaje: float
    estado: str


class Vista(NamedTuple):
    nombre: str
    filas: Tuple[Fila, ...]
    servidor: ServidorClasificado


class Permiso(NamedTuple):
    aceptado: bool
    razones: Tuple[str, ...]


MENSAJES_RECHAZO = {
    "equipo_ocupado": "El equipo ya está asignado a otra cuenta.",
    "ya_tiene_equipo": "La persona ya tiene un equipo asignado.",
    "servidor_en_alerta_critica": "El servidor está en alerta crítica y no se asignan equipos nuevos.",
}


def clasificar(calculado: EntornoCalculado) -> Vista:
    """Consulta el estado de cada cuenta y del servidor."""
    salida = _ejecutar(calculado, "mostrar_estados")
    estados = _leer_estados(salida)
    estado_servidor = _leer_estado_servidor(salida)
    filas = tuple(
        Fila(
            id=equipo.id,
            cuenta=equipo.cuenta,
            rol=equipo.rol,
            usado_gb=equipo.usado_gb,
            cupo_gb=equipo.cupo_gb,
            porcentaje=equipo.porcentaje,
            libre_gb=equipo.libre_gb,
            estado=estados[equipo.id],
        )
        for equipo in calculado.equipos
    )
    return Vista(
        nombre=calculado.nombre,
        filas=filas,
        servidor=ServidorClasificado(
            cupo_gb=calculado.servidor.cupo_gb,
            usado_gb=calculado.servidor.usado_gb,
            libre_gb=calculado.servidor.libre_gb,
            porcentaje=calculado.servidor.porcentaje,
            estado=estado_servidor,
        ),
    )


def consultar_permiso(calculado: EntornoCalculado, persona: str, equipo_id: str) -> Permiso:
    """Pregunta a Prolog si esa persona puede recibir ese equipo."""
    persona_limpia = persona.strip()
    equipo_limpio = equipo_id.strip()
    if not persona_limpia or not equipo_limpio:
        raise ValueError("Indica la persona y el equipo.")
    consulta = (
        f"consultar_permiso({_atomo(persona_limpia)}, {_atomo(equipo_limpio)})"
    )
    salida = _ejecutar(calculado, consulta)
    aceptado = None
    razones = []
    for linea in salida.splitlines():
        partes = linea.split("|")
        if partes[0] == "PERMISO" and len(partes) == 2:
            aceptado = partes[1] == "si"
        elif partes[0] == "RAZON" and len(partes) == 2:
            razones.append(partes[1])
    if aceptado is None:
        raise RuntimeError(f"Prolog no respondió el permiso.\n{salida}")
    return Permiso(aceptado=aceptado, razones=tuple(razones))


def mensaje_permiso(permiso: Permiso) -> str:
    if permiso.aceptado:
        return "Sí puede recibir el equipo."
    textos = [MENSAJES_RECHAZO.get(razon, razon) for razon in permiso.razones]
    if not textos:
        return "No puede recibir el equipo."
    return " ".join(textos)


def _ejecutar(calculado: EntornoCalculado, meta: str) -> str:
    swipl = shutil.which("swipl")
    if swipl is None:
        raise RuntimeError(
            "No se encontró SWI-Prolog (swipl). Instálalo con: brew install swi-prolog"
        )
    programa = _programa(calculado, meta)
    with tempfile.TemporaryDirectory() as carpeta:
        ruta = Path(carpeta) / "consulta.pl"
        ruta.write_text(programa, encoding="utf-8")
        proceso = subprocess.run(
            [swipl, "-q", "-s", str(ruta), "-g", "main", "-t", "halt"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
        )
    if proceso.returncode != 0:
        detalle = (proceso.stderr or proceso.stdout or "").strip()
        raise RuntimeError(f"Prolog no pudo evaluar las reglas.\n{detalle}")
    return proceso.stdout


def _programa(calculado: EntornoCalculado, meta: str) -> str:
    hechos = ",\n    ".join(_hechos(calculado))
    ruta_reglas = str(REGLAS).replace("\\", "\\\\").replace("'", "\\'")
    return f""":- set_prolog_flag(encoding, utf8).
:- consult('{ruta_reglas}').

cargar :-
    {hechos}.

main :-
    cargar,
    {meta},
    halt(0).
main :-
    writeln('ERROR|evaluacion'),
    halt(1).
"""


def _hechos(calculado: EntornoCalculado) -> Sequence[str]:
    lineas = [_hecho_equipo(equipo) for equipo in calculado.equipos]
    lineas.append(_hecho_servidor(calculado.servidor))
    return lineas


def _hecho_equipo(equipo: EquipoCalculado) -> str:
    cuenta = equipo.cuenta or SIN_CUENTA
    rol = equipo.rol or "sin_rol"
    return (
        "assertz(equipo("
        f"{_atomo(equipo.id)}, {_atomo(cuenta)}, {_atomo(rol)}, "
        f"{_numero(equipo.usado_gb)}, {_numero(equipo.cupo_gb)}, "
        f"{_numero(equipo.porcentaje)}, {_numero(equipo.libre_gb)}))"
    )


def _hecho_servidor(servidor: ServidorCalculado) -> str:
    return (
        "assertz(servidor("
        f"{_numero(servidor.cupo_gb)}, {_numero(servidor.usado_gb)}, "
        f"{_numero(servidor.libre_gb)}, {_numero(servidor.porcentaje)}))"
    )


def _atomo(texto: str) -> str:
    escapado = texto.replace("\\", "\\\\").replace("'", "\\'")
    return f"'{escapado}'"


def _numero(valor: float) -> str:
    if float(valor).is_integer():
        return str(int(valor))
    return f"{valor:.10f}".rstrip("0")


def _leer_estados(salida: str) -> Dict[str, str]:
    estados = {}
    for linea in salida.splitlines():
        partes = linea.split("|")
        if partes[0] == "ESTADO_CUENTA" and len(partes) == 3:
            estados[partes[1]] = partes[2]
    return estados


def _leer_estado_servidor(salida: str) -> str:
    for linea in salida.splitlines():
        partes = linea.split("|")
        if partes[0] == "ESTADO_SERVIDOR" and len(partes) == 2:
            return partes[1]
    raise RuntimeError(f"Prolog no devolvió el estado del servidor.\n{salida}")
