"""Une la carga, el cálculo funcional y las reglas lógicas."""

from __future__ import annotations

from app.puente_prolog import Permiso, Vista, clasificar, consultar_permiso
from funcional.calculos import Entorno, calcular_entorno


def evaluar(entorno: Entorno) -> Vista:
    """Calcula la ocupación y después consulta las reglas."""
    return clasificar(calcular_entorno(entorno))


def pedir_permiso(entorno: Entorno, persona: str, equipo_id: str) -> Permiso:
    """Vuelve a calcular y pregunta a Prolog si el préstamo procede."""
    return consultar_permiso(calcular_entorno(entorno), persona, equipo_id)
