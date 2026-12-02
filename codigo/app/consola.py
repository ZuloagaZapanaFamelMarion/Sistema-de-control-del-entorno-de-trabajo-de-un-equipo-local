"""Consola del administrador y consulta de una cuenta.

Paradigma multiparadigma: carga el estado, pide el cálculo funcional,
consulta las reglas en Prolog y muestra el resultado.
"""

from __future__ import annotations

import argparse
import sys

from app.carga import cargar_caso
from app.presentacion import texto_consulta, texto_permiso, texto_tablero
from app.servicio import evaluar, pedir_permiso
from funcional.calculos import Entorno


def main(argumentos: list[str] | None = None) -> int:
    parser = _parser()
    opciones = parser.parse_args(argumentos)
    if opciones.demo:
        return demostrar()
    if opciones.caso is None and not sys.stdin.isatty():
        parser.print_help()
        return 1
    if opciones.caso is None:
        return menu()
    entorno = cargar_caso(opciones.caso)
    vista = evaluar(entorno)
    if opciones.cuenta:
        print(texto_consulta(vista, opciones.cuenta))
    elif opciones.puede:
        persona, equipo = opciones.puede
        permiso = pedir_permiso(entorno, persona, equipo)
        print(texto_permiso(persona, equipo, permiso))
    else:
        print(texto_tablero(vista))
    return 0


def menu() -> int:
    entorno: Entorno | None = None
    print("Consola del entorno local")
    while True:
        print(
            "\n1. Cargar caso A\n"
            "2. Cargar caso B\n"
            "3. Ver tablero del administrador\n"
            "4. Consultar una cuenta\n"
            "5. Preguntar si una persona puede recibir un equipo\n"
            "6. Salir"
        )
        opcion = input("Opción: ").strip()
        if opcion == "1":
            entorno = cargar_caso("a")
            print(f"Cargado: {entorno.nombre}")
        elif opcion == "2":
            entorno = cargar_caso("b")
            print(f"Cargado: {entorno.nombre}")
        elif opcion == "3":
            if entorno is None:
                print("Primero carga un caso.")
                continue
            print(texto_tablero(evaluar(entorno)))
        elif opcion == "4":
            if entorno is None:
                print("Primero carga un caso.")
                continue
            cuenta = input("Cuenta: ").strip()
            print(texto_consulta(evaluar(entorno), cuenta))
        elif opcion == "5":
            if entorno is None:
                print("Primero carga un caso.")
                continue
            persona = input("Persona: ").strip()
            equipo = input("Equipo: ").strip()
            permiso = pedir_permiso(entorno, persona, equipo)
            print(texto_permiso(persona, equipo, permiso))
        elif opcion == "6":
            return 0
        else:
            print("Elige una opción del 1 al 6.")


def demostrar() -> int:
    """Recorre el caso A y el caso B con los resultados del informe."""
    caso_a = cargar_caso("a")
    caso_b = cargar_caso("b")
    vista_a = evaluar(caso_a)
    vista_b = evaluar(caso_b)
    print(texto_tablero(vista_a))
    print()
    print(texto_consulta(vista_a, "maria.sol"))
    print()
    for persona, equipo in (
        ("pedro.dev", "EQ-04"),
        ("pedro.dev", "EQ-01"),
        ("ana.rios", "EQ-04"),
    ):
        print(texto_permiso(persona, equipo, pedir_permiso(caso_a, persona, equipo)))
    print()
    print(texto_tablero(vista_b))
    print()
    print(texto_permiso("pedro.dev", "EQ-04", pedir_permiso(caso_b, "pedro.dev", "EQ-04")))
    return 0


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Consola del entorno local: equipos, cuentas, cupos y alertas."
    )
    parser.add_argument("--caso", choices=("a", "b"), help="Caso de ejemplo del informe.")
    parser.add_argument("--cuenta", help="Muestra solo la fila de esa cuenta.")
    parser.add_argument(
        "--puede",
        nargs=2,
        metavar=("PERSONA", "EQUIPO"),
        help="Pregunta si la persona puede recibir el equipo.",
    )
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Muestra el caso A y el caso B completos.",
    )
    return parser


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (RuntimeError, ValueError) as error:
        print(error, file=sys.stderr)
        sys.exit(1)
