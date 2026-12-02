"""Textos que ve el administrador o una persona del equipo."""

from __future__ import annotations

from typing import Optional

from app.puente_prolog import Fila, Vista, mensaje_permiso, Permiso

ETIQUETAS = {
    "normal": "normal",
    "aviso": "aviso",
    "alerta_critica": "alerta crítica",
    "libre": "libre",
}


def etiqueta(estado: str) -> str:
    return ETIQUETAS.get(estado, estado)


def porcentaje_visible(valor: float) -> str:
    return f"{round(valor)} %"


def numero_visible(valor: float) -> str:
    if float(valor).is_integer():
        return str(int(valor))
    return f"{valor:.1f}"


def cuenta_visible(cuenta: Optional[str]) -> str:
    return cuenta or "sin cuenta"


def rol_visible(rol: Optional[str]) -> str:
    return rol or "—"


def buscar_fila(vista: Vista, cuenta: str) -> Optional[Fila]:
    buscada = cuenta.strip().lower()
    for fila in vista.filas:
        if fila.cuenta and fila.cuenta.lower() == buscada:
            return fila
    return None


def texto_tablero(vista: Vista) -> str:
    encabezado = (
        f"{'Equipo':<8}{'Cuenta':<16}{'Rol':<24}"
        f"{'Usado':>8}{'Cupo':>8}{'Libre':>8}{'Ocupación':>12}  Estado"
    )
    filas = [vista.nombre, "", encabezado, "-" * len(encabezado)]
    for fila in vista.filas:
        filas.append(
            f"{fila.id:<8}{cuenta_visible(fila.cuenta):<16}{rol_visible(fila.rol):<24}"
            f"{numero_visible(fila.usado_gb):>8}{numero_visible(fila.cupo_gb):>8}"
            f"{numero_visible(fila.libre_gb):>8}{porcentaje_visible(fila.porcentaje):>12}"
            f"  {etiqueta(fila.estado)}"
        )
    servidor = vista.servidor
    filas.extend(
        [
            "",
            (
                f"Servidor: {numero_visible(servidor.usado_gb)} GB usados de "
                f"{numero_visible(servidor.cupo_gb)} GB "
                f"({numero_visible(servidor.libre_gb)} GB libres, "
                f"{porcentaje_visible(servidor.porcentaje)}). "
                f"Estado: {etiqueta(servidor.estado)}."
            ),
            "",
            _bloque(
                "Alertas críticas de cuenta",
                [
                    f"{cuenta_visible(fila.cuenta)} en {fila.id}"
                    for fila in vista.filas
                    if fila.estado == "alerta_critica"
                ],
            ),
            "",
            _bloque(
                "Avisos",
                [
                    f"{cuenta_visible(fila.cuenta)} en {fila.id}"
                    for fila in vista.filas
                    if fila.estado == "aviso"
                ],
            ),
        ]
    )
    return "\n".join(filas)


def texto_consulta(vista: Vista, cuenta: str) -> str:
    fila = buscar_fila(vista, cuenta)
    if fila is None:
        return f"No hay una cuenta con el nombre {cuenta.strip()} en el entorno cargado."
    return "\n".join(
        [
            "Consulta de cuenta",
            f"Cuenta: {fila.cuenta}",
            f"Equipo: {fila.id}",
            f"Porcentaje: {porcentaje_visible(fila.porcentaje)}",
            f"Espacio libre: {numero_visible(fila.libre_gb)} GB",
            f"Estado: {etiqueta(fila.estado)}",
        ]
    )


def texto_permiso(persona: str, equipo_id: str, permiso: Permiso) -> str:
    return (
        f"¿Puede {persona.strip()} recibir {equipo_id.strip()}? "
        f"{mensaje_permiso(permiso)}"
    )


def _bloque(titulo: str, elementos: list) -> str:
    if not elementos:
        return f"{titulo}: ninguno."
    lineas = [f"{titulo}:"]
    lineas.extend(f"- {elemento}" for elemento in elementos)
    return "\n".join(lineas)
