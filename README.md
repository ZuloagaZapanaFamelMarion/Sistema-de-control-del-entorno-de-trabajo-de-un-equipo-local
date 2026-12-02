# Sistema de control del entorno de trabajo de un equipo local

## 1. Título

Sistema de control de equipos, cuentas y cupos para un equipo local de trabajo.

## 2. Problemática

Un equipo local de trabajo reúne programadores, personal de oficina y técnicos de soporte. Comparten un entorno controlado: un servidor de archivos y cuatro equipos. Cada persona tiene una cuenta y un cupo de almacenamiento. Un administrador reparte los equipos, vigila las cuentas y decide cuándo un recurso ya no se puede usar.

Ese control se hace de memoria o en una hoja de cálculo. Nadie ve, al mismo tiempo, qué equipo está libre, qué cuenta se está llenando y qué regla del equipo aplica. Las causas son concretas:

- Los cupos no se revisan hasta que una cuenta ya no puede guardar.
- El préstamo de equipos no queda registrado, así que dos personas creen tener la misma máquina.
- Las reglas viven solo en la cabeza del administrador: quién puede usar el servidor, qué cuenta ya tiene un equipo asignado y a partir de qué porcentaje se debe avisar.
- El aviso llega tarde, cuando el trabajo ya se detuvo.

La dificultad aparece en la jornada diaria. El programador no puede guardar ni compilar el proyecto. El personal de oficina no puede dejar los documentos del día. El técnico no encuentra un equipo libre para revisar un incidente. El administrador se entera cuando alguien ya está bloqueado.

Hace falta un software que lleve el estado del entorno, calcule la ocupación, aplique las reglas del equipo y genere una alerta antes de que se agote el almacenamiento o se ocupen los cuatro equipos.

### Alcance: equipo local

El sistema es para ese equipo, en su lugar de trabajo. Los cuatro equipos y el servidor están en la misma oficina. El administrador usa la consola en esa red local.

Una persona que trabaje desde su casa podría consultar su cupo solo si entra al mismo servidor de la oficina. Esta entrega no incluye ese acceso. No hay servicio en internet, ni usuarios fuera del equipo, ni administración remota. Si más adelante la oficina habilita una conexión privada hacia su servidor, la misma consola podría abrirse desde fuera sin cambiar las reglas. Eso queda fuera del proyecto.

### Relación con la idea de un entorno controlado

En la práctica de operaciones, un entorno controlado es un conjunto de recursos conocidos, con dueño, límites y avisos antes de la falla. Este proyecto toma solo esa base: un servidor, cuatro equipos, cuentas con cupo y alertas al 80 % y al 95 % de ocupación. No incluye integración continua, contenedores ni despliegue automático.

## 3. Objetivo general

Desarrollar un sistema que permita al administrador de un equipo local conocer el estado de sus cuatro equipos y de sus cuentas, aplicar las reglas de uso y cupo, y generar alertas antes de que se agote el almacenamiento o no queden equipos libres.

## 4. Usuarios y beneficiarios

La consola la opera el administrador. Las demás personas del equipo consultan su propio estado: cuenta, cupo, porcentaje usado y equipo asignado.

| Usuario | Relación con el problema | Cómo se beneficia |
|---|---|---|
| Administrador del entorno | Reparte equipos y cupos, y hoy se entera tarde de los bloqueos | Ve el tablero del servidor y de los cuatro equipos, aplica las reglas y recibe la alerta antes de que el recurso se agote |
| Programador | Guarda código y resultados en su cuenta y necesita un equipo asignado | Sabe cuánto espacio le queda y si tiene un equipo disponible, sin esperar a que el guardado falle |
| Personal de oficina | Guarda documentos diarios en su cuenta | Recibe el aviso de cupo y puede liberar espacio antes de quedarse sin lugar para los archivos del día |
| Técnico de soporte | Necesita un equipo libre para atender un incidente | Consulta qué máquina está libre y evita tomar un equipo ya asignado a otra persona |

El beneficiario de conjunto es el equipo local: el trabajo sigue porque el espacio y los equipos se agotan con aviso, no en medio de una tarea.

## 5. Solución

El sistema se llama consola del entorno local. Trabaja con datos del propio equipo: cuatro equipos, las cuentas asignadas, el espacio usado, el cupo de cada cuenta y el cupo del servidor. No modifica el disco real. Calcula, decide y muestra.

Hace cinco cosas:

1. Registrar cada equipo con su cuenta, el espacio usado y el cupo.
2. Calcular el porcentaje de ocupación y el espacio libre de cada cuenta, y el total del servidor.
3. Decidir si una persona puede usar un equipo, según las reglas del equipo.
4. Generar alerta de aviso al llegar al 80 % del cupo y alerta crítica al llegar al 95 %, por cuenta y por servidor.
5. Mostrar al administrador el tablero con el estado de los cuatro equipos y las alertas activas.

Reglas del equipo que el sistema aplica:

- Cada cuenta tiene un solo equipo asignado a la vez.
- Un equipo asignado no puede entregarse a otra persona.
- Una cuenta con alerta crítica no puede recibir más carga de almacenamiento.
- Si el servidor llega al 95 %, no se asignan equipos nuevos hasta liberar espacio.
- Al 80 % se emite aviso. Al 95 % se emite alerta crítica.

Esas funciones se reparten en los tres paradigmas del curso:

| Parte del problema | Paradigma | Qué resuelve |
|---|---|---|
| Pasar de los datos de uso a porcentajes, espacio libre y totales del entorno | Funcional | Cálculos sobre las listas de equipos y cuentas, sin modificar esos datos |
| Decidir préstamo, bloqueo, aviso y alerta crítica | Lógico | Hechos del entorno y reglas del equipo |
| Cargar el estado, llamar a los otros dos módulos y mostrar el tablero al administrador | Multiparadigma | Entrada, salida y unión de las dos partes anteriores |

Con un caso de ejemplo, el administrador carga el estado de las cuatro cuentas, ve cuál está en aviso, cuál está en alerta crítica y cuál equipo sigue libre. El programador, el personal de oficina y el técnico consultan solo su fila del tablero.

Los requerimientos, el recorrido de los datos y la justificación de cada paradigma quedan en las secciones 6, 7 y 8.

## 6. Requerimientos funcionales

Cada requerimiento se puede comprobar con los datos de ejemplo de la sección 7. El resultado esperado es único: si el sistema lo entrega, el requerimiento se cumple.

| ID | Requerimiento | Cómo se comprueba |
|---|---|---|
| RF-01 | El sistema debe registrar los cuatro equipos del entorno. Cada registro guarda el identificador del equipo, la cuenta asignada (o ninguna), el rol, el espacio usado en GB y el cupo en GB. También registra el cupo total del servidor. | Al cargar el caso A, el sistema conserva los cuatro equipos y el cupo del servidor, con esos campos y sin perder ninguno. |
| RF-02 | El sistema debe calcular, para cada cuenta, el porcentaje de ocupación y el espacio libre en GB. El porcentaje es el espacio usado dividido entre el cupo de esa cuenta. | Con el caso A, EQ-01 queda en 82 % y 18 GB libres; EQ-02 en 96 % y 4 GB libres; EQ-03 en 30 % y 70 GB libres. |
| RF-03 | El sistema debe calcular el espacio usado del servidor, sumando el uso de los cuatro equipos, y su porcentaje frente al cupo del servidor. | Con el caso A, el servidor queda en 208 GB usados, 192 GB libres y 52 % de ocupación. |
| RF-04 | El sistema debe indicar si una persona puede recibir un equipo. Puede recibirlo cuando el equipo está libre, esa persona no tiene otro equipo asignado y el servidor no está en alerta crítica. | Con el caso A, `pedro.dev` puede recibir EQ-04. No puede recibir EQ-01, porque ya lo tiene `ana.rios`. `ana.rios` no puede recibir un segundo equipo. Con el caso B, `pedro.dev` tampoco puede recibir EQ-04, porque el servidor está en alerta crítica. |
| RF-05 | El sistema debe clasificar cada cuenta en estado normal, aviso o alerta crítica. El aviso empieza en 80 % del cupo. La alerta crítica empieza en 95 %. | Con el caso A, EQ-01 queda en aviso, EQ-02 en alerta crítica y EQ-03 en normal. EQ-04, sin cuenta, queda libre. |
| RF-06 | El sistema debe clasificar el servidor con los mismos umbrales: aviso desde 80 % y alerta crítica desde 95 %. En alerta crítica no se asignan equipos nuevos. | Con el caso A, el servidor queda en normal (52 %). Con el caso B, el cupo del servidor baja a 210 GB y el sistema lo marca en alerta crítica (99 %). |
| RF-07 | El sistema debe mostrar al administrador un tablero con los cuatro equipos, la cuenta, el rol, el espacio usado, el cupo, el porcentaje, el estado y las alertas activas del servidor. | Con el caso A, el tablero muestra las cuatro filas y una sola alerta crítica de cuenta: `luis.paz` en EQ-02. |
| RF-08 | El sistema debe permitir que programador, personal de oficina y técnico consulten solo su fila: cuenta, equipo, porcentaje, espacio libre y estado. | Al consultar `maria.sol`, la respuesta muestra únicamente EQ-03, 30 %, 70 GB libres y estado normal. |

## 7. Entradas, procesos y resultados esperados

Las entradas son datos del equipo. El sistema no lee el disco real de las máquinas. Hay dos casos para poder comprobar los requerimientos.

**Caso A. Jornada con una cuenta en aviso y otra en alerta crítica**

| Equipo | Cuenta | Rol | Usado (GB) | Cupo (GB) |
|---|---|---|---|---|
| EQ-01 | ana.rios | Programadora | 82 | 100 |
| EQ-02 | luis.paz | Personal de oficina | 96 | 100 |
| EQ-03 | maria.sol | Técnica de soporte | 30 | 100 |
| EQ-04 | sin cuenta | — | 0 | 100 |

Cupo del servidor en el caso A: 400 GB.

**Caso B. El mismo uso, con el servidor al límite**

Se usan las mismas cuatro filas. El cupo del servidor pasa a 210 GB. Sirve para comprobar el bloqueo de asignaciones nuevas.

| Requerimiento | Entrada | Proceso | Resultado esperado |
|---|---|---|---|
| RF-01 | Los cuatro equipos y el cupo del servidor | Guardar cada dato en el estado del entorno, sin calcular todavía | Estado cargado con EQ-01 a EQ-04 y el cupo del servidor |
| RF-02 | Usado y cupo de cada cuenta | Dividir usado entre cupo y restar el usado al cupo | EQ-01: 82 % y 18 GB libres. EQ-02: 96 % y 4 GB libres. EQ-03: 30 % y 70 GB libres |
| RF-03 | Usado de los cuatro equipos y cupo del servidor | Sumar los usados y dividir esa suma entre el cupo del servidor | Caso A: 208 GB usados, 192 GB libres, 52 % |
| RF-04 | Persona que pide un equipo, estado de los cuatro equipos y estado del servidor | Consultar si el equipo está libre, si la persona ya tiene equipo y si el servidor está en alerta crítica | Caso A: `pedro.dev` recibe EQ-04. Caso B: la asignación se rechaza |
| RF-05 | Porcentaje de cada cuenta | Comparar ese porcentaje con 80 % y con 95 % | EQ-01 aviso, EQ-02 alerta crítica, EQ-03 normal, EQ-04 libre |
| RF-06 | Porcentaje del servidor | Comparar ese porcentaje con 80 % y con 95 % | Caso A: servidor en normal. Caso B: 208 GB de 210 GB, 99 %, alerta crítica |
| RF-07 | El estado ya calculado y ya clasificado | Reunir filas y alertas en una sola vista | Tablero del administrador con cuatro filas y la alerta de `luis.paz` |
| RF-08 | Nombre de una cuenta | Buscar esa cuenta en el estado y dejar fuera las demás filas | Consulta de `maria.sol`: EQ-03, 30 %, 70 GB libres, normal |

El orden de la relación es fijo. Primero entra el estado (RF-01). Después se calculan los porcentajes y los totales (RF-02 y RF-03). Con esos resultados se clasifica y se decide (RF-04, RF-05 y RF-06). Al final se muestra el tablero o la fila de una persona (RF-07 y RF-08).

## 8. Justificación de los tres paradigmas

El problema tiene tres componentes distintos. El primero transforma números de uso en porcentajes, espacio libre y totales. El segundo decide con las reglas del equipo. El tercero le muestra el resultado al administrador y a cada persona. Cada paradigma se aplica al componente cuyas características le son propias.

### 8.1 Programación funcional: cálculos de ocupación

**Componente.** RF-02 y RF-03. A partir de la lista de equipos se obtienen el porcentaje, el espacio libre de cada cuenta y el total del servidor.

**Por qué encaja.** Esta parte es una transformación de datos. Los mismos GB de entrada producen siempre el mismo porcentaje y el mismo espacio libre. El cálculo no reparte equipos ni cambia una regla. En el caso A, 82 GB de un cupo de 100 GB son 82 % y 18 GB libres, hoy y en cualquier otra consulta.

El paradigma funcional facilita eso porque trabaja con funciones puras: el resultado depende solo de los datos que recibe. Las listas se recorren sin modificarlas. Una función calcula el porcentaje de una cuenta; otra, el espacio libre; otra, la suma del servidor. El total del servidor se arma componiendo esas funciones, no repitiendo la cuenta en otra parte del programa.

**Ventaja en este problema.** El administrador puede confiar en el tablero: el porcentaje sale del usado y del cupo, y se puede comprobar con una división. Si el dato de `ana.rios` cambia de 82 GB a 70 GB, solo cambia el resultado de esa cuenta.

**Limitación.** La función que divide y resta no sabe la política de la oficina. No decide si 82 % es aviso, ni si `pedro.dev` puede llevarse EQ-04. Meter esas reglas dentro del cálculo obligaría a reescribir las funciones cada vez que el equipo cambie un umbral. Esa decisión queda en el paradigma lógico.

**Lenguaje previsto.** Python, escrito en estilo funcional: funciones que reciben la lista de equipos y devuelven una lista nueva de resultados.

### 8.2 Programación lógica: reglas de uso y de alerta

**Componente.** RF-04, RF-05 y RF-06. El sistema clasifica cada cuenta y el servidor, y responde si una persona puede recibir un equipo.

**Por qué encaja.** Esta parte es conocimiento del equipo, expresado como hechos y reglas. Los hechos son el estado: EQ-01 está asignado a `ana.rios`, EQ-04 no tiene cuenta, el servidor está o no en alerta crítica. Las reglas son la política:

- si el porcentaje de una cuenta es mayor o igual a 80 y menor a 95, el estado es aviso;
- si el porcentaje es mayor o igual a 95, el estado es alerta crítica;
- una persona puede recibir un equipo si ese equipo está libre, esa persona no tiene otro equipo y el servidor no está en alerta crítica.

El paradigma lógico facilita eso porque la regla se declara y la consulta se deduce. Preguntar «¿puede `pedro.dev` recibir EQ-04?» recorre los hechos y las reglas, en lugar de escribir una secuencia de pasos para cada persona del equipo.

**Ventaja en este problema.** La política queda separada de las cuentas. Si el equipo decide avisar desde 85 % en lugar de 80 %, se ajusta la regla. Los cálculos de GB no se tocan. En la sustentación se puede leer la regla y compararla con el criterio de la oficina.

**Limitación.** Sumar los GB de los cuatro equipos y obtener el porcentaje es una transformación de datos, no una deducción. Hacer esa aritmética dentro de las reglas mezcla el cálculo con la política y la vuelve difícil de comprobar. El paradigma lógico tampoco dibuja el tablero ni lee el archivo con el estado del día. Recibe hechos ya calculados y responde consultas.

**Lenguaje previsto.** Prolog. Python le entrega los hechos ya calculados y muestra la respuesta.

### 8.3 Programación multiparadigma: consola del entorno

**Componente.** RF-01, RF-07 y RF-08. Alguien carga el estado del día, pide los cálculos, consulta las reglas y presenta el tablero o la fila de una cuenta.

**Por qué encaja.** Esta parte tiene efectos visibles: leer los datos, conservar el estado de la jornada, llamar al módulo funcional, consultar las reglas y escribir la pantalla del administrador. Un solo paradigma se queda corto. Lo funcional no abre el archivo ni escribe el tablero. Lo lógico no recorre la jornada del administrador ni filtra la fila de `maria.sol` para mostrarla.

El paradigma multiparadigma facilita unir esas piezas en un solo programa. La consola sigue un orden: cargar, calcular, consultar y mostrar. Cada paso usa el paradigma que corresponde y deja el resultado listo para el siguiente.

**Ventaja en este problema.** El administrador tiene un solo lugar para ver los cuatro equipos y las alertas. El programador, el personal de oficina y el técnico consultan su fila sin entrar a las reglas ni a las fórmulas. El caso A y el caso B se recorren completos desde esta consola.

**Limitación.** Si la consola calcula los porcentajes con operaciones sueltas y decide las alertas con condiciones propias, los otros dos paradigmas dejan de aportar y el criterio de pertinencia se pierde. Su papel es orquestar. El cálculo permanece en las funciones puras y la política permanece en las reglas.

**Lenguaje previsto.** Python, como programa que organiza la entrada, la salida y las llamadas a los otros dos módulos.

### 8.4 Pertinencia de conjunto

| Componente concreto | Paradigma | Característica que se usa | Qué queda fuera de ese paradigma |
|---|---|---|---|
| Porcentaje, espacio libre y total del servidor | Funcional | Función pura sobre la lista de equipos: el mismo dato produce el mismo resultado | Decidir avisos, bloqueos y préstamos |
| Aviso, alerta crítica y permiso para recibir un equipo | Lógico | Hechos del entorno y reglas de la oficina, consultadas por deducción | Sumar GB y presentar la pantalla |
| Carga del estado, tablero y consulta de una cuenta | Multiparadigma | Un programa que lee, llama a los otros dos módulos y escribe el resultado | Contener él mismo las fórmulas y la política |

Los tres se necesitan a la vez. Sin el cálculo, la regla no tiene un porcentaje que clasificar. Sin la regla, el porcentaje no dice si el equipo se puede prestar. Sin la consola, el administrador sigue enterándose cuando el trabajo ya se detuvo.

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
