"""Implementacions en memòria dels contractes (per a tests i per a la demo).
En producció se substitueixen per adaptadors de PostgreSQL sense tocar els controladors."""
from __future__ import annotations

import secrets
from collections import defaultdict

from seniorlife.contractes.interficies import (IAgenda, IGeneradorClaus, INotificador,
                                               IRepositoriAlertes, IRepositoriRegistres)
from seniorlife.domini.data import DataHora
from seniorlife.domini.model import Alerta, RegistreMedic


class RepositoriRegistresMemoria(IRepositoriRegistres):
    def __init__(self) -> None:
        self._dades: dict[str, RegistreMedic] = {}

    def desar(self, registre: RegistreMedic) -> None:
        self._dades[registre.usuari.id_usuari] = registre

    def obtenir(self, id_usuari: str) -> RegistreMedic | None:
        return self._dades.get(id_usuari)


class RepositoriAlertesMemoria(IRepositoriAlertes):
    def __init__(self) -> None:
        self._dades: dict[str, list[Alerta]] = defaultdict(list)

    def desar(self, alerta: Alerta) -> None:
        self._dades[alerta.usuari.id_usuari].append(alerta)

    def per_usuari(self, id_usuari: str) -> list[Alerta]:
        return list(self._dades[id_usuari])


class NotificadorConsola(INotificador):
    """Simula la trucada automàtica; desa l'historial per poder-lo comprovar."""

    def __init__(self) -> None:
        self.enviats: list[tuple[str, dict]] = []

    def enviar(self, telefon: str, dades: dict) -> None:
        self.enviats.append((telefon, dades))


class AgendaMemoria(IAgenda):
    def __init__(self, franges: dict[DataHora, str]) -> None:
        self._lliures = dict(franges)  # data -> id del metge

    def dates_disponibles(self) -> list[DataHora]:
        return sorted(self._lliures)

    def reservar(self, data: DataHora, id_usuari: str) -> str:
        if data not in self._lliures:
            raise ValueError("Aquesta data ja no està disponible")
        return self._lliures.pop(data)


class GeneradorClausSegures(IGeneradorClaus):
    def nova_clau(self) -> str:
        return secrets.token_urlsafe(16)
