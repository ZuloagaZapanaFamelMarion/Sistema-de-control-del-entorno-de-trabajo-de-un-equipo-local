"""Carga el estado del entorno desde un archivo. No calcula ni decide reglas."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Optional

from funcional.calculos import Entorno, Equipo

RAIZ = Path(__file__).resolve().parents[1]
DATOS = RAIZ / "datos"


def ruta_caso(nombre: str) -> Path:
    clave = nombre.strip().lower()
    if clave not in {"a", "b"}:
        raise ValueError("El caso debe ser A o B.")
    return DATOS / f"caso_{clave}.json"


def cargar_archivo(ruta: Path) -> Entorno:
    contenido = json.loads(ruta.read_text(encoding="utf-8"))
    return _entorno_desde_dict(contenido)


def cargar_caso(nombre: str) -> Entorno:
    return cargar_archivo(ruta_caso(nombre))


def _texto_opcional(valor: Any) -> Optional[str]:
    if valor is None:
        return None
    texto = str(valor).strip()
    return texto or None


def _entorno_desde_dict(contenido: dict) -> Entorno:
    equipos = tuple(_equipo_desde_dict(item) for item in contenido["equipos"])
    identificadores = [equipo.id for equipo in equipos]
    if len(identificadores) != len(set(identificadores)):
        raise ValueError("Hay dos equipos con el mismo identificador.")
    return Entorno(
        nombre=str(contenido["nombre"]),
        cupo_servidor_gb=float(contenido["cupo_servidor_gb"]),
        equipos=equipos,
    )


def _equipo_desde_dict(item: dict) -> Equipo:
    return Equipo(
        id=str(item["id"]),
        cuenta=_texto_opcional(item.get("cuenta")),
        rol=_texto_opcional(item.get("rol")),
        usado_gb=float(item["usado_gb"]),
        cupo_gb=float(item["cupo_gb"]),
    )
