"""Patró FACTORY: centralitza la creació dels tres tipus d'alerta i aplica
les regles de negoci de cada tipus (nivell alt per a urgències, clau de 24 h
per al personal mèdic...). El controlador no fa mai `AlertaXxx(...)` directament."""
from __future__ import annotations

from seniorlife.contractes.interficies import IGeneradorClaus
from seniorlife.domini.model import (Alerta, AlertaCuidador, AlertaPersonalMedic,
                                     AlertaUrgencia, Llindar, Mesura, NivellRisc, Usuari)

HORES_VALIDESA_CLAU = 24


class AlertaFactory:
    def __init__(self, generador_claus: IGeneradorClaus) -> None:
        self._claus = generador_claus

    def crear_alertes(self, usuari: Usuari, mesura: Mesura, llindar: Llindar,
                      tel_metge: str, tels_cuidadors: list[str],
                      tel_emergencies: str) -> list[Alerta]:
        """Retorna totes les alertes que cal disparar per a una mesura fora de llindar."""
        risc = llindar.nivell_risc
        alertes: list[Alerta] = [
            self.crear("metge", usuari, mesura, llindar, tel_metge),
            *(self.crear("cuidador", usuari, mesura, llindar, t) for t in tels_cuidadors),
        ]
        if risc is NivellRisc.ALT:
            alertes.insert(0, self.crear("urgencia", usuari, mesura, llindar, tel_emergencies))
        return alertes

    def crear(self, tipus: str, usuari: Usuari, mesura: Mesura, llindar: Llindar,
              telefon: str) -> Alerta:
        comu = dict(usuari=usuari, mesura=mesura, llindar=llindar, telefon_contacte=telefon)
        if tipus == "urgencia":
            return AlertaUrgencia(**comu, nivell_risc=NivellRisc.ALT,
                                  necessita_ambulancia=True,
                                  codi_historia_clinica=usuari.codi_historia_clinica)
        if tipus == "metge":
            return AlertaPersonalMedic(
                **comu, nivell_risc=llindar.nivell_risc,
                clau_acces_temporal=self._claus.nova_clau(),
                valid_fins=mesura.data_hora.mes_hores(HORES_VALIDESA_CLAU),
                missatge=(f"{mesura.constant.nom} = {mesura.valors} {mesura.unitats} "
                          f"fora del llindar '{llindar.nom}' "
                          f"[{llindar.nivell_min}-{llindar.nivell_max}]"))
        if tipus == "cuidador":
            return AlertaCuidador(
                **comu, nivell_risc=llindar.nivell_risc,
                instruccions=("Truqueu-la ara i comproveu com es troba. "
                              "Si no respon, aneu-hi o truqueu al 112."))
        raise ValueError(f"Tipus d'alerta desconegut: {tipus!r}")
