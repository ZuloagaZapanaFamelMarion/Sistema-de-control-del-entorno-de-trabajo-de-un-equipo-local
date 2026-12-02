# Sistema de control de equipos, cuentas y cupos para un equipo local de trabajo

Docente: Luis Enrique Cuevas Tenorio  
Alumna: Famel Marion Zuloaga Zapana  
Código: U23319316

Consola para un equipo local con un servidor y cuatro equipos. Calcula la ocupación, aplica las reglas de cupo y préstamo, y avisa antes de que se agote el espacio. No modifica el disco real.

La problemática, los usuarios, los requerimientos y la justificación de los paradigmas están en `informe/`.

## Cómo ejecutarlo

Hace falta Python 3.9 o superior y SWI-Prolog (`swipl`).

```bash
brew install swi-prolog
```

Desde la carpeta del proyecto:

```bash
python3 consola.py --demo
python3 consola.py --caso a
python3 consola.py --caso a --cuenta maria.sol
python3 consola.py --caso a --puede pedro.dev EQ-04
python3 consola.py --caso b --puede pedro.dev EQ-04
python3 consola.py
```

Sin argumentos, la consola abre el menú. `--demo` recorre el caso A y el caso B.

Las pruebas se ejecutan desde `codigo`:

```bash
python3 -m unittest pruebas.test_casos
```

## Qué hay en el repositorio

| Carpeta | Contenido |
|---|---|
| `informe/` | Problemática, usuarios, requerimientos y justificación de los paradigmas |
| `codigo/funcional/` | Cálculo de porcentaje, espacio libre y total del servidor |
| `codigo/logico/reglas.pl` | Reglas de aviso, alerta crítica y préstamo de equipos |
| `codigo/app/` | Consola que carga los datos, llama a las otras dos partes y muestra el tablero |
| `presentacion/` | Presentación del proyecto |

## Los tres paradigmas

| Paradigma | Dónde | Qué resuelve |
|---|---|---|
| Funcional | `codigo/funcional/calculos.py` | Porcentaje, espacio libre y total del servidor |
| Lógico | `codigo/logico/reglas.pl` | Aviso, alerta crítica y permiso para recibir un equipo |
| Multiparadigma | `codigo/app/` | Carga, unión de los otros dos módulos y tablero |
