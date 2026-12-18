"""Contractes (interfícies) del mòdul. Els controladors depenen NOMÉS d'aquestes
abstraccions (principi d'inversió de dependències), no de les implementacions."""
from __future__ import annotations

from abc import ABC, abstractmethod

from seniorlife.domini.data import DataHora
from seniorlife.domini.model import Alerta, RegistreMedic


class IRepositoriRegistres(ABC):
    """Persistència dels registres mèdics (una implementació en memòria i, en
    producció, una amb PostgreSQL)."""

    @abstractmethod
    def desar(self, registre: RegistreMedic) -> None: ...

    @abstractmethod
    def obtenir(self, id_usuari: str) -> RegistreMedic | None: ...


class IRepositoriAlertes(ABC):
    @abstractmethod
    def desar(self, alerta: Alerta) -> None: ...

    @abstractmethod
    def per_usuari(self, id_usuari: str) -> list[Alerta]: ...


class INotificador(ABC):
    """Canal de sortida: trucada automàtica + enviament de dades."""

    @abstractmethod
    def enviar(self, telefon: str, dades: dict) -> None: ...


class IAgenda(ABC):
    """Dates disponibles del personal mèdic per a la videoconferència de revisió."""

    @abstractmethod
    def dates_disponibles(self) -> list[DataHora]: ...

    @abstractmethod
    def reservar(self, data: DataHora, id_usuari: str) -> str:
        """Reserva la data i retorna l'identificador del metge assignat."""


class IGeneradorClaus(ABC):
    @abstractmethod
    def nova_clau(self) -> str: ...
