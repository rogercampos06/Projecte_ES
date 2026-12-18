"""Controlador del cas d'ús 'Rebre alarma de salut'."""
from __future__ import annotations

from seniorlife.contractes.interficies import (INotificador, IRepositoriAlertes,
                                               IRepositoriRegistres)
from seniorlife.domini.model import Alerta, EstatRegistre, Mesura
from seniorlife.serveis.alerta_factory import AlertaFactory
from seniorlife.serveis.configuracio import Configuracio


class ControladorMonitoratge:
    def __init__(self, registres: IRepositoriRegistres, alertes: IRepositoriAlertes,
                 notificador: INotificador, factory: AlertaFactory,
                 telefons_metges: dict[str, str]) -> None:
        self._registres = registres
        self._alertes = alertes
        self._notificador = notificador
        self._factory = factory
        self._tels_metges = telefons_metges

    def rebre_mesura(self, id_usuari: str, mesura: Mesura) -> list[Alerta]:
        reg = self._registres.obtenir(id_usuari)
        # Precondició: registre validat i consentiment explícit (RGPD)
        if reg is None or reg.estat is not EstatRegistre.VALIDAT or not reg.consentiment:
            return []
        generades: list[Alerta] = []
        for llindar in reg.llindars:
            if llindar.constant.nom != mesura.constant.nom:
                continue
            if llindar.unitats != mesura.unitats:
                raise ValueError("RI: les unitats de la mesura i del llindar han de coincidir")
            if not any(llindar.esta_fora(v) for v in mesura.valors):
                continue
            alertes = self._factory.crear_alertes(
                reg.usuari, mesura, llindar,
                tel_metge=self._tels_metges[reg.metge_assignat],
                tels_cuidadors=reg.contactes_avis,
                tel_emergencies=Configuracio().telefon_emergencies)
            for alerta in alertes:
                self._alertes.desar(alerta)
                self._notificador.enviar(alerta.telefon_contacte, alerta.dades_a_enviar())
            generades.extend(alertes)
        return generades
