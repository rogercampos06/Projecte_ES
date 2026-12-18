"""Controlador del cas d'ús 'Completar el registre mèdic' (capa Controller).

Cada mètode correspon a un pas de l'escenari principal de la DCUS i comprova
que el registre és a l'estat correcte (màquina d'estats)."""
from __future__ import annotations

from seniorlife.contractes.interficies import IAgenda, IRepositoriRegistres
from seniorlife.domini.data import DataHora
from seniorlife.domini.model import (EstatRegistre, Llindar, Medicament, RegistreMedic,
                                     Usuari)


class ErrorFlux(Exception):
    """S'intenta un pas del cas d'ús fora d'ordre."""


class ControladorRegistreMedic:
    def __init__(self, repositori: IRepositoriRegistres, agenda: IAgenda) -> None:
        self._repo = repositori
        self._agenda = agenda

    # --- helpers -----------------------------------------------------------
    def _obtenir(self, id_usuari: str, *estats: EstatRegistre) -> RegistreMedic:
        reg = self._repo.obtenir(id_usuari)
        if reg is None:
            raise KeyError(f"No hi ha registre per a {id_usuari}")
        if estats and reg.estat not in estats:
            raise ErrorFlux(f"Pas no permès en l'estat '{reg.estat.value}'")
        return reg

    # --- Persona gran / familiar ----------------------------------------------
    def iniciar(self, usuari: Usuari) -> RegistreMedic:
        reg = RegistreMedic(usuari=usuari)
        self._repo.desar(reg)
        return reg

    def donar_consentiment(self, id_usuari: str, accepta: bool) -> RegistreMedic:
        reg = self._obtenir(id_usuari, EstatRegistre.SENSE_CONSENTIMENT)
        if not accepta:  # Escenari alternatiu: sense consentiment no hi ha registre mèdic
            return reg
        reg.consentiment = True
        reg.estat = EstatRegistre.FORMULARI
        self._repo.desar(reg)
        return reg

    def enviar_formulari(self, id_usuari: str, malalties: list[str],
                         medicacio: list[Medicament]) -> RegistreMedic:
        reg = self._obtenir(id_usuari, EstatRegistre.FORMULARI)
        reg.malalties = list(malalties)
        reg.medicacio = list(medicacio)
        self._repo.desar(reg)
        return reg

    def dates_disponibles(self) -> list[DataHora]:
        return self._agenda.dates_disponibles()

    def triar_data(self, id_usuari: str, data: DataHora) -> RegistreMedic:
        reg = self._obtenir(id_usuari, EstatRegistre.FORMULARI, EstatRegistre.CITA_ADDICIONAL)
        reg.metge_assignat = self._agenda.reservar(data, id_usuari)
        reg.data_revisio = data
        reg.estat = EstatRegistre.PENDENT_REVISIO
        self._repo.desar(reg)
        return reg

    # --- Metge (durant la videoconferència) ------------------------------------
    def iniciar_revisio(self, id_usuari: str, id_metge: str) -> RegistreMedic:
        reg = self._obtenir(id_usuari, EstatRegistre.PENDENT_REVISIO)
        if reg.metge_assignat != id_metge:
            raise PermissionError("Només el metge assignat pot revisar aquest registre")
        reg.estat = EstatRegistre.EN_REVISIO
        self._repo.desar(reg)
        return reg

    def afegir_informacio(self, id_usuari: str, malalties: list[str]) -> RegistreMedic:
        reg = self._obtenir(id_usuari, EstatRegistre.EN_REVISIO)
        reg.malalties.extend(m for m in malalties if m not in reg.malalties)
        self._repo.desar(reg)
        return reg

    def modificar_posologia(self, id_usuari: str, nom_medicament: str,
                            nova_posologia: str) -> RegistreMedic:
        reg = self._obtenir(id_usuari, EstatRegistre.EN_REVISIO)
        for med in reg.medicacio:
            if med.nom == nom_medicament:
                med.posologia = nova_posologia
                break
        else:
            raise KeyError(f"El medicament {nom_medicament} no és al registre")
        self._repo.desar(reg)
        return reg

    def configurar_monitoratge(self, id_usuari: str, llindars: list[Llindar],
                               contactes_avis: list[str]) -> RegistreMedic:
        reg = self._obtenir(id_usuari, EstatRegistre.EN_REVISIO)
        if not llindars:
            raise ValueError("Cal configurar com a mínim un llindar")
        reg.llindars = list(llindars)
        reg.contactes_avis = list(contactes_avis)
        self._repo.desar(reg)
        return reg

    def validar_perfil(self, id_usuari: str, calen_mes_proves: bool = False) -> RegistreMedic:
        reg = self._obtenir(id_usuari, EstatRegistre.EN_REVISIO)
        if calen_mes_proves:  # Escenari alternatiu: el metge demana una nova cita
            reg.estat = EstatRegistre.CITA_ADDICIONAL
        else:
            if not reg.llindars:
                raise ErrorFlux("No es pot validar sense paràmetres de monitoratge")
            reg.estat = EstatRegistre.VALIDAT
        self._repo.desar(reg)
        return reg
