# Consola del entorno local

Sistema de control de equipos, cuentas y cupos para un equipo local de trabajo.

El programa no modifica el disco real. Carga los casos del informe, calcula la ocupación, aplica las reglas y muestra el tablero.

## Qué usa cada parte

| Carpeta | Paradigma | Qué hace |
|---|---|---|
| `funcional/` | Funcional, en Python | Porcentaje, espacio libre y total del servidor |
| `logico/reglas.pl` | Lógico, en Prolog | Aviso, alerta crítica y permiso para recibir un equipo |
| `app/` | Multiparadigma, en Python | Carga los datos, llama a las otras dos partes y muestra la consola |

Hace falta Python 3.9 o superior y SWI-Prolog (`swipl`).

```bash
brew install swi-prolog
```

## Cómo ejecutarlo

Desde la carpeta `codigo`:

```bash
python3 -m app.consola --demo
python3 -m app.consola --caso a
python3 -m app.consola --caso a --cuenta maria.sol
python3 -m app.consola --caso a --puede pedro.dev EQ-04
python3 -m app.consola --caso b --puede pedro.dev EQ-04
python3 -m app.consola
python3 -m unittest pruebas.test_casos
```

Sin argumentos, la consola abre el menú. `--demo` recorre el caso A y el caso B.
