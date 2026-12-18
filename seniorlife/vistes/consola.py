"""Vista mínima per a la demo (la vista real seria l'app de tablet/mòbil).
Executa: python -m seniorlife.vistes.consola"""
from __future__ import annotations

from seniorlife.controladors.monitoratge import ControladorMonitoratge
from seniorlife.controladors.registre_medic import ControladorRegistreMedic
from seniorlife.domini.data import DataHora
from seniorlife.domini.model import (ConstantVital, Llindar, Medicament, Mesura,
                                     NivellRisc, Usuari)
from seniorlife.persistencia.memoria import (AgendaMemoria, GeneradorClausSegures,
                                             NotificadorConsola, RepositoriAlertesMemoria,
                                             RepositoriRegistresMemoria)
from seniorlife.serveis.alerta_factory import AlertaFactory


def main() -> None:
    cita = DataHora.des_de_text("18 Dec 2026 10:00 CET")
    registres, alertes = RepositoriRegistresMemoria(), RepositoriAlertesMemoria()
    notificador = NotificadorConsola()
    ctrl_reg = ControladorRegistreMedic(registres, AgendaMemoria({cita: "MET01"}))
    ctrl_mon = ControladorMonitoratge(registres, alertes, notificador,
                                      AlertaFactory(GeneradorClausSegures()),
                                      {"MET01": "+34600000001"})

    maria = Usuari("U0001", "Maria", DataHora.des_de_text("01 Dec 2026 CET"),
                   codi_historia_clinica="HC-7781")
    fc = ConstantVital("freq_cardiaca")
    ctrl_reg.iniciar(maria)
    ctrl_reg.donar_consentiment("U0001", True)
    ctrl_reg.enviar_formulari("U0001", ["hipertensió"], [Medicament("Enalapril", "10 mg/24 h")])
    ctrl_reg.triar_data("U0001", ctrl_reg.dates_disponibles()[0])
    ctrl_reg.iniciar_revisio("U0001", "MET01")
    ctrl_reg.configurar_monitoratge(
        "U0001", [Llindar("FC crítica", fc, 40, 130, "bpm", NivellRisc.ALT)], ["+34600000002"])
    reg = ctrl_reg.validar_perfil("U0001")
    print(f"Registre mèdic de {maria.nom}: {reg.estat.value}")

    mesura = Mesura("WR-123", fc, DataHora.des_de_text("19 Dec 2026 09:40 CET"), [142], "bpm")
    for a in ctrl_mon.rebre_mesura("U0001", mesura):
        print(f"  -> {type(a).__name__:20s} {a.telefon_contacte}  risc={a.nivell_risc.name}")


if __name__ == "__main__":
    main()
