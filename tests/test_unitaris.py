"""Tests unitaris (UT): domini, factory i singleton, cadascun aïllat."""
import pytest

from seniorlife.domini.data import DataHora
from seniorlife.domini.model import (AlertaCuidador, AlertaPersonalMedic, AlertaUrgencia,
                                     ConstantVital, Llindar, Mesura, NivellRisc, Usuari)
from seniorlife.serveis.alerta_factory import AlertaFactory
from seniorlife.serveis.configuracio import Configuracio


class ClauFixa:
    def nova_clau(self) -> str:
        return "CLAU-TEST"


FC = ConstantVital("freq_cardiaca")
ARA = DataHora.des_de_text("31 Dec 2026 23:30 CET")


def usuari():
    return Usuari("U1", "Maria", DataHora.des_de_text("01 Dec 2026 CET"),
                  codi_historia_clinica="HC1")


# ---- DataHora (format legacy) -------------------------------------------------
def test_data_format_legacy_anada_i_tornada():
    d = DataHora.des_de_text("05 Jan 2027 CET")
    assert (d.dia, d.mes, d.any, d.zona) == (5, 1, 2027, "CET")
    assert d.a_text() == "05 Jan 2027 CET"


@pytest.mark.parametrize("text", ["05 Gen 2027 CET", "31 Feb 2027 CET", "05 Jan 2027"])
def test_data_invalida(text):
    with pytest.raises(ValueError):
        DataHora.des_de_text(text)


def test_mes_hores_canvia_d_any():
    assert ARA.mes_hores(24).a_text(True) == "01 Jan 2027 23:30 CET"


# ---- Restriccions d'integritat --------------------------------------------------
def test_usuari_id_alfanumeric():
    with pytest.raises(ValueError):
        Usuari("U-1", "x", ARA)


def test_llindar_min_menor_que_max():
    with pytest.raises(ValueError):
        Llindar("x", FC, 100, 50, "bpm")


def test_mesura_sense_valors():
    with pytest.raises(ValueError):
        Mesura("D1", FC, ARA, [], "bpm")


# ---- Factory ---------------------------------------------------------------------
def _crear(risc):
    llindar = Llindar("FC", FC, 50, 100, "bpm", risc)
    mesura = Mesura("D1", FC, ARA, [150], "bpm")
    return AlertaFactory(ClauFixa()).crear_alertes(
        usuari(), mesura, llindar, "M", ["C1", "C2"], "112")


def test_factory_risc_mitja_no_avisa_emergencies():
    tipus = [type(a) for a in _crear(NivellRisc.MITJA)]
    assert tipus == [AlertaPersonalMedic, AlertaCuidador, AlertaCuidador]


def test_factory_risc_alt_avisa_emergencies_amb_historia_clinica():
    alertes = _crear(NivellRisc.ALT)
    urg = alertes[0]
    assert isinstance(urg, AlertaUrgencia)
    assert urg.nivell_risc is NivellRisc.ALT and urg.codi_historia_clinica == "HC1"


def test_clau_temporal_valida_24_hores():
    metge = next(a for a in _crear(NivellRisc.MITJA) if isinstance(a, AlertaPersonalMedic))
    assert metge.clau_acces_temporal == "CLAU-TEST"
    assert metge.valid_fins == ARA.mes_hores(24)


def test_alerta_urgencia_ha_de_ser_risc_alt():
    llindar = Llindar("FC", FC, 50, 100, "bpm")
    with pytest.raises(ValueError):
        AlertaUrgencia(usuari(), Mesura("D1", FC, ARA, [150], "bpm"), llindar,
                       NivellRisc.BAIX, "112")


# ---- Singleton -------------------------------------------------------------------
def test_configuracio_es_singleton():
    Configuracio._reset_per_tests()
    a, b = Configuracio(), Configuracio()
    a.telefon_emergencies = "061"
    assert a is b and b.telefon_emergencies == "061"
    Configuracio._reset_per_tests()
