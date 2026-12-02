% Reglas del equipo local.
%
% Paradigma lógico. Este archivo no suma GB ni calcula porcentajes.
% Recibe hechos ya calculados por el módulo funcional:
%
%   equipo(Id, Cuenta, Rol, UsadoGb, CupoGb, Porcentaje, LibreGb).
%   servidor(CupoGb, UsadoGb, LibreGb, Porcentaje).
%
% La cuenta sin asignar llega como el átomo sin_cuenta.
% Aviso desde 80 %. Alerta crítica desde 95 %.

:- dynamic equipo/7.
:- dynamic servidor/4.

estado_porcentaje(Porcentaje, normal) :-
    Porcentaje < 80.

estado_porcentaje(Porcentaje, aviso) :-
    Porcentaje >= 80,
    Porcentaje < 95.

estado_porcentaje(Porcentaje, alerta_critica) :-
    Porcentaje >= 95.

estado_cuenta(Id, libre) :-
    equipo(Id, sin_cuenta, _, _, _, _, _).

estado_cuenta(Id, Estado) :-
    equipo(Id, Cuenta, _, _, _, Porcentaje, _),
    Cuenta \= sin_cuenta,
    estado_porcentaje(Porcentaje, Estado).

estado_servidor(Estado) :-
    servidor(_, _, _, Porcentaje),
    estado_porcentaje(Porcentaje, Estado).

tiene_equipo(Persona) :-
    equipo(_, Persona, _, _, _, _, _),
    Persona \= sin_cuenta.

equipo_libre(Id) :-
    estado_cuenta(Id, libre).

% Una persona puede recibir un equipo si el equipo está libre,
% esa persona no tiene otro equipo y el servidor no está en alerta crítica.
puede_recibir(Persona, Id) :-
    equipo_libre(Id),
    \+ tiene_equipo(Persona),
    \+ estado_servidor(alerta_critica).

razon_rechazo(_, Id, equipo_ocupado) :-
    \+ equipo_libre(Id).

razon_rechazo(Persona, _, ya_tiene_equipo) :-
    tiene_equipo(Persona).

razon_rechazo(_, _, servidor_en_alerta_critica) :-
    estado_servidor(alerta_critica).

% Consultas que la consola lee línea por línea.
mostrar_estados :-
    equipo(Id, _, _, _, _, _, _),
    estado_cuenta(Id, Estado),
    format('ESTADO_CUENTA|~w|~w~n', [Id, Estado]),
    fail.
mostrar_estados :-
    estado_servidor(Estado),
    format('ESTADO_SERVIDOR|~w~n', [Estado]).

consultar_permiso(Persona, Id) :-
    puede_recibir(Persona, Id),
    !,
    writeln('PERMISO|si').
consultar_permiso(Persona, Id) :-
    writeln('PERMISO|no'),
    razon_rechazo(Persona, Id, Razon),
    format('RAZON|~w~n', [Razon]),
    fail.
consultar_permiso(_, _).
