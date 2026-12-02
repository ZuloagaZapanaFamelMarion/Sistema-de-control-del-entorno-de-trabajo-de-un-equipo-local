"""Comprueba el caso A y el caso B contra el informe."""

from __future__ import annotations

import unittest

from app.carga import cargar_caso
from app.presentacion import texto_consulta, texto_tablero
from app.servicio import evaluar, pedir_permiso
from funcional.calculos import calcular_entorno


class PruebasFuncionales(unittest.TestCase):
    def test_rf01_conserva_los_cuatro_equipos_y_el_cupo(self) -> None:
        entorno = cargar_caso("a")
        self.assertEqual(entorno.cupo_servidor_gb, 400)
        self.assertEqual([equipo.id for equipo in entorno.equipos], ["EQ-01", "EQ-02", "EQ-03", "EQ-04"])
        self.assertEqual(entorno.equipos[0].cuenta, "ana.rios")
        self.assertEqual(entorno.equipos[0].rol, "Programadora")
        self.assertEqual(entorno.equipos[0].usado_gb, 82)
        self.assertEqual(entorno.equipos[0].cupo_gb, 100)
        self.assertIsNone(entorno.equipos[3].cuenta)

    def test_rf02_porcentaje_y_espacio_libre(self) -> None:
        calculado = calcular_entorno(cargar_caso("a"))
        por_id = {equipo.id: equipo for equipo in calculado.equipos}
        self.assertEqual(por_id["EQ-01"].porcentaje, 82)
        self.assertEqual(por_id["EQ-01"].libre_gb, 18)
        self.assertEqual(por_id["EQ-02"].porcentaje, 96)
        self.assertEqual(por_id["EQ-02"].libre_gb, 4)
        self.assertEqual(por_id["EQ-03"].porcentaje, 30)
        self.assertEqual(por_id["EQ-03"].libre_gb, 70)

    def test_rf03_total_del_servidor(self) -> None:
        servidor = calcular_entorno(cargar_caso("a")).servidor
        self.assertEqual(servidor.usado_gb, 208)
        self.assertEqual(servidor.libre_gb, 192)
        self.assertEqual(servidor.porcentaje, 52)

    def test_el_calculo_no_modifica_los_datos_de_entrada(self) -> None:
        entorno = cargar_caso("a")
        calcular_entorno(entorno)
        self.assertEqual(entorno.equipos[0].usado_gb, 82)
        self.assertEqual(len(entorno.equipos), 4)


class PruebasDeReglas(unittest.TestCase):
    def test_rf05_clasifica_cada_cuenta(self) -> None:
        vista = evaluar(cargar_caso("a"))
        estados = {fila.id: fila.estado for fila in vista.filas}
        self.assertEqual(
            estados,
            {
                "EQ-01": "aviso",
                "EQ-02": "alerta_critica",
                "EQ-03": "normal",
                "EQ-04": "libre",
            },
        )

    def test_rf06_servidor_normal_y_en_alerta_critica(self) -> None:
        servidor_a = evaluar(cargar_caso("a")).servidor
        servidor_b = evaluar(cargar_caso("b")).servidor
        self.assertEqual(servidor_a.estado, "normal")
        self.assertEqual(round(servidor_a.porcentaje), 52)
        self.assertEqual(servidor_b.usado_gb, 208)
        self.assertEqual(servidor_b.cupo_gb, 210)
        self.assertEqual(round(servidor_b.porcentaje), 99)
        self.assertEqual(servidor_b.estado, "alerta_critica")

    def test_rf04_permisos_del_caso_a_y_del_caso_b(self) -> None:
        caso_a = cargar_caso("a")
        caso_b = cargar_caso("b")
        self.assertTrue(pedir_permiso(caso_a, "pedro.dev", "EQ-04").aceptado)
        ocupado = pedir_permiso(caso_a, "pedro.dev", "EQ-01")
        self.assertFalse(ocupado.aceptado)
        self.assertIn("equipo_ocupado", ocupado.razones)
        repetido = pedir_permiso(caso_a, "ana.rios", "EQ-04")
        self.assertFalse(repetido.aceptado)
        self.assertIn("ya_tiene_equipo", repetido.razones)
        bloqueado = pedir_permiso(caso_b, "pedro.dev", "EQ-04")
        self.assertFalse(bloqueado.aceptado)
        self.assertIn("servidor_en_alerta_critica", bloqueado.razones)

    def test_los_umbrales_empiezan_en_80_y_en_95(self) -> None:
        self.assertEqual(_estado_de_porcentaje(79.9), "normal")
        self.assertEqual(_estado_de_porcentaje(80), "aviso")
        self.assertEqual(_estado_de_porcentaje(94.9), "aviso")
        self.assertEqual(_estado_de_porcentaje(95), "alerta_critica")


class PruebasDeConsola(unittest.TestCase):
    def test_rf07_el_tablero_muestra_cuatro_filas_y_la_alerta_de_luis(self) -> None:
        texto = texto_tablero(evaluar(cargar_caso("a")))
        for equipo in ("EQ-01", "EQ-02", "EQ-03", "EQ-04"):
            self.assertIn(equipo, texto)
        self.assertIn("luis.paz", texto)
        self.assertIn("Alertas críticas de cuenta:\n- luis.paz en EQ-02", texto)
        self.assertNotIn("Alertas críticas de cuenta:\n- ana.rios", texto)
        self.assertIn("Estado: normal.", texto)

    def test_rf08_la_consulta_muestra_solo_la_fila_de_maria(self) -> None:
        texto = texto_consulta(evaluar(cargar_caso("a")), "maria.sol")
        self.assertIn("Cuenta: maria.sol", texto)
        self.assertIn("Equipo: EQ-03", texto)
        self.assertIn("Porcentaje: 30 %", texto)
        self.assertIn("Espacio libre: 70 GB", texto)
        self.assertIn("Estado: normal", texto)
        self.assertNotIn("ana.rios", texto)
        self.assertNotIn("luis.paz", texto)
        self.assertNotIn("EQ-01", texto)
        self.assertNotIn("EQ-02", texto)


def _estado_de_porcentaje(porcentaje: float) -> str:
    """Arma un entorno de una sola cuenta para comprobar el corte de las reglas."""
    from funcional.calculos import Entorno, Equipo

    entorno = Entorno(
        nombre="umbral",
        cupo_servidor_gb=100,
        equipos=(
            Equipo("EQ-01", "cuenta.prueba", "Programadora", porcentaje, 100),
        ),
    )
    return evaluar(entorno).filas[0].estado


if __name__ == "__main__":
    unittest.main()
