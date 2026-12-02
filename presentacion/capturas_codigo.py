"""Recorta las partes del código que muestran cada paradigma."""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw
from pygments import highlight
from pygments.lexers import PrologLexer, PythonLexer
from pygments.formatters.img import ImageFormatter
from pygments.style import Style
from pygments.token import Comment, Keyword, Name, Number, Operator, Punctuation, String

RAIZ = Path(__file__).resolve().parents[1]
CODIGO = RAIZ / "codigo"
SALIDA = Path(__file__).resolve().parent / "capturas"
FUENTE = "/System/Library/Fonts/Menlo.ttc"


class EstiloSuave(Style):
    background_color = "#FCFAF7"
    styles = {
        Comment: "italic #8A938E",
        Keyword: "bold #3E5C4E",
        Name.Function: "#3F7480",
        Name.Builtin: "#5E8674",
        Name.Class: "#3E5C4E",
        String: "#B8745E",
        String.Doc: "italic #8A938E",
        Number: "#5E8674",
        Operator: "#5C6A64",
        Punctuation: "#6A756F",
    }


def recorte(ruta: Path, inicio: int, fin: int) -> str:
    lineas = ruta.read_text(encoding="utf-8").splitlines()
    return "\n".join(lineas[inicio - 1 : fin]) + "\n"


def render(nombre: str, codigo: str, lexer, inicio: int) -> Path:
    SALIDA.mkdir(parents=True, exist_ok=True)
    formatter = ImageFormatter(
        font_name=FUENTE,
        font_size=28,
        line_numbers=True,
        line_number_start=inicio,
        line_number_chars=3,
        line_number_fg="#8A938E",
        line_number_bg="#F3EFE8",
        line_number_separator=False,
        line_pad=8,
        image_pad=22,
        style=EstiloSuave,
    )
    png = highlight(codigo, lexer, formatter)
    destino = SALIDA / nombre
    destino.write_bytes(png)
    imagen = Image.open(destino).convert("RGB")
    dibujo = ImageDraw.Draw(imagen)
    ancho, alto = imagen.size
    dibujo.rectangle([(0, 0), (ancho - 1, alto - 1)], outline=(228, 222, 214), width=2)
    imagen.save(destino)
    return destino


def generar() -> dict[str, Path]:
    calculos = CODIGO / "funcional" / "calculos.py"
    reglas = CODIGO / "logico" / "reglas.pl"
    servicio = CODIGO / "app" / "servicio.py"
    consola = CODIGO / "app" / "consola.py"
    return {
        "funcional_cuenta": render(
            "funcional-cuenta.png",
            recorte(calculos, 50, 72),
            PythonLexer(),
            50,
        ),
        "funcional_total": render(
            "funcional-total.png",
            recorte(calculos, 75, 102),
            PythonLexer(),
            75,
        ),
        "logico_estado": render(
            "logico-estado.png",
            recorte(reglas, 15, 35),
            PrologLexer(),
            15,
        ),
        "logico_permiso": render(
            "logico-permiso.png",
            recorte(reglas, 46, 49),
            PrologLexer(),
            46,
        ),
        "funcional_servidor": render(
            "funcional-servidor.png",
            recorte(calculos, 85, 94),
            PythonLexer(),
            85,
        ),
        "multi_servicio": render(
            "multi-servicio.png",
            recorte(servicio, 9, 16),
            PythonLexer(),
            9,
        ),
        "multi_consola": render(
            "multi-consola.png",
            recorte(consola, 28, 38),
            PythonLexer(),
            28,
        ),
    }


if __name__ == "__main__":
    for clave, ruta in generar().items():
        with Image.open(ruta) as imagen:
            print(f"{clave}: {imagen.size[0]}x{imagen.size[1]}  {ruta.name}")
