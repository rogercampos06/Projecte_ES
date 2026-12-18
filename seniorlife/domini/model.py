"""Model del domini (capa Model de l'MVC) del mòdul de salut de SeniorLife."""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum

from .data import DataHora


class NivellRisc(Enum):
    BAIX = 1
    MITJA = 2
    ALT = 3


class EstatRegistre(Enum):
    """Estats del cas d'ús 'Completar el registre mèdic'."""
    SENSE_CONSENTIMENT = "sense consentiment"
    FORMULARI = "omplint formulari"
    PENDENT_REVISIO = "pendent de revisió"
    EN_REVISIO = "en revisió"
    CITA_ADDICIONAL = "cal cita addicional"
    VALIDAT = "validat"


@dataclass
class Medicament:
    nom: str
    posologia: str


@dataclass
class Usuari:
    id_usuari: str
    nom: str
    data_registre: DataHora
    telefon_contacte: str = ""
    codi_historia_clinica: str = ""

    def __post_init__(self) -> None:
        if not self.id_usuari.isalnum():
            raise ValueError("L'identificador d'usuari ha de ser alfanumèric")


@dataclass
class ConstantVital:
    nom: str  # clau única: "freq_cardiaca", "spo2", "temperatura"...


@dataclass
class Llindar:
    nom: str
    constant: ConstantVital
    nivell_min: float
    nivell_max: float
    unitats: str
    nivell_risc: NivellRisc = NivellRisc.MITJA

    def __post_init__(self) -> None:
        if self.nivell_min >= self.nivell_max:
            raise ValueError("RI: nivellMin ha de ser estrictament menor que nivellMax")

    def esta_fora(self, valor: float) -> bool:
        return not (self.nivell_min <= valor <= self.nivell_max)


@dataclass
class Mesura:
    num_serie_dispositiu: str
    constant: ConstantVital
    data_hora: DataHora
    valors: list[float]
    unitats: str

    def __post_init__(self) -> None:
        if not self.valors:
            raise ValueError("RI: una mesura té com a mínim un valor")


@dataclass
class RegistreMedic:
    usuari: Usuari
    estat: EstatRegistre = EstatRegistre.SENSE_CONSENTIMENT
    consentiment: bool = False
    malalties: list[str] = field(default_factory=list)
    medicacio: list[Medicament] = field(default_factory=list)
    data_revisio: DataHora | None = None
    metge_assignat: str | None = None
    llindars: list[Llindar] = field(default_factory=list)
    contactes_avis: list[str] = field(default_factory=list)


# ----------------------------- Alertes -------------------------------------
@dataclass
class Alerta(ABC):
    """Classe abstracta: només es creen subclasses (via AlertaFactory)."""
    usuari: Usuari
    mesura: Mesura
    llindar: Llindar
    nivell_risc: NivellRisc
    telefon_contacte: str

    @abstractmethod
    def dades_a_enviar(self) -> dict:
        """Dades que s'envien juntament amb la trucada automàtica."""

    def _base(self) -> dict:
        return {
            "usuari": self.usuari.id_usuari,
            "constant": self.mesura.constant.nom,
            "valors": self.mesura.valors,
            "unitats": self.mesura.unitats,
            "data_hora": str(self.mesura.data_hora),
            "risc": self.nivell_risc.name,
        }


@dataclass
class AlertaUrgencia(Alerta):
    necessita_ambulancia: bool = True
    codi_historia_clinica: str = ""

    def __post_init__(self) -> None:
        if self.nivell_risc is not NivellRisc.ALT:
            raise ValueError("RI: una alerta als serveis d'emergència sempre és de nivell alt")

    def dades_a_enviar(self) -> dict:
        return {**self._base(), "ambulancia": self.necessita_ambulancia,
                "historia_clinica": self.codi_historia_clinica}


@dataclass
class AlertaPersonalMedic(Alerta):
    clau_acces_temporal: str = ""
    valid_fins: DataHora | None = None
    missatge: str = ""

    def dades_a_enviar(self) -> dict:
        return {**self._base(), "clau": self.clau_acces_temporal,
                "valid_fins": str(self.valid_fins), "missatge": self.missatge}


@dataclass
class AlertaCuidador(Alerta):
    instruccions: str = ""

    def dades_a_enviar(self) -> dict:
        return {**self._base(), "instruccions": self.instruccions}
