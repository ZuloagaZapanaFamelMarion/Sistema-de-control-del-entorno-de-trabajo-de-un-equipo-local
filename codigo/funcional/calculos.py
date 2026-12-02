"""Cálculos puros de ocupación.

Esta parte es el paradigma funcional. Recibe los datos de los equipos y
devuelve porcentajes, espacio libre y el total del servidor. No clasifica
alertas, no decide préstamos y no lee archivos.
"""

from __future__ import annotations

from typing import NamedTuple, Optional, Sequence, Tuple


class Equipo(NamedTuple):
    id: str
    cuenta: Optional[str]
    rol: Optional[str]
    usado_gb: float
    cupo_gb: float


class EquipoCalculado(NamedTuple):
    id: str
    cuenta: Optional[str]
    rol: Optional[str]
    usado_gb: float
    cupo_gb: float
    porcentaje: float
    libre_gb: float


class ServidorCalculado(NamedTuple):
    cupo_gb: float
    usado_gb: float
    libre_gb: float
    porcentaje: float


class Entorno(NamedTuple):
    nombre: str
    cupo_servidor_gb: float
    equipos: Tuple[Equipo, ...]


class EntornoCalculado(NamedTuple):
    nombre: str
    equipos: Tuple[EquipoCalculado, ...]
    servidor: ServidorCalculado


def porcentaje(usado_gb: float, cupo_gb: float) -> float:
    """Porcentaje de ocupación. El mismo par de datos produce siempre el mismo resultado."""
    if cupo_gb <= 0:
        raise ValueError("El cupo debe ser mayor que cero.")
    return (usado_gb / cupo_gb) * 100


def espacio_libre(usado_gb: float, cupo_gb: float) -> float:
    """GB que todavía caben en el cupo."""
    return cupo_gb - usado_gb


def calcular_equipo(equipo: Equipo) -> EquipoCalculado:
    """Devuelve un equipo nuevo, con porcentaje y espacio libre. No modifica el original."""
    return EquipoCalculado(
        id=equipo.id,
        cuenta=equipo.cuenta,
        rol=equipo.rol,
        usado_gb=equipo.usado_gb,
        cupo_gb=equipo.cupo_gb,
        porcentaje=porcentaje(equipo.usado_gb, equipo.cupo_gb),
        libre_gb=espacio_libre(equipo.usado_gb, equipo.cupo_gb),
    )


def calcular_equipos(equipos: Sequence[Equipo]) -> Tuple[EquipoCalculado, ...]:
    """Recorre la lista y devuelve otra lista. La lista de entrada queda igual."""
    return tuple(map(calcular_equipo, equipos))


def sumar_usado(equipos: Sequence[Equipo]) -> float:
    """Suma el espacio usado de todos los equipos."""
    return sum(equipo.usado_gb for equipo in equipos)


def calcular_servidor(equipos: Sequence[Equipo], cupo_servidor_gb: float) -> ServidorCalculado:
    """Compone la suma, el espacio libre y el porcentaje del servidor."""
    usado = sumar_usado(equipos)
    return ServidorCalculado(
        cupo_gb=cupo_servidor_gb,
        usado_gb=usado,
        libre_gb=espacio_libre(usado, cupo_servidor_gb),
        porcentaje=porcentaje(usado, cupo_servidor_gb),
    )


def calcular_entorno(entorno: Entorno) -> EntornoCalculado:
    """Punto de entrada del módulo funcional."""
    return EntornoCalculado(
        nombre=entorno.nombre,
        equipos=calcular_equipos(entorno.equipos),
        servidor=calcular_servidor(entorno.equipos, entorno.cupo_servidor_gb),
    )
