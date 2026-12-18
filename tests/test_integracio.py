"""Tests d'integració (IT): controladors + repositoris + factory treballant junts,
seguint els escenaris de les DCUS 'Completar el registre mèdic' i 'Rebre alarma'."""
import pytest

from seniorlife.controladors.monitoratge import ControladorMonitoratge
from seniorlife.controladors.registre_medic import ControladorRegistreMedic, ErrorFlux
from seniorlife.domini.data import DataHora
from seniorlife.domini.model import (AlertaUrgencia, ConstantVital, EstatRegistre, Llindar,
                                     Medicament, Mesura, NivellRisc, Usuari)
from seniorlife.persistencia.memoria import (AgendaMemoria, GeneradorClausSegures,
                                             NotificadorConsola, RepositoriAlertesMemoria,
                                             RepositoriRegistresMemoria)
from seniorlife.serveis.alerta_factory import AlertaFactory
from seniorlife.serveis.configuracio import Configuracio

FC = ConstantVital("freq_cardiaca")
CITA = DataHora.des_de_text("18 Dec 2026 10:00 CET")


@pytest.fixture
def sistema():
    Configuracio._reset_per_tests()
    registres = RepositoriRegistresMemoria()
    alertes = RepositoriAlertesMemoria()
    notif = NotificadorConsola()
    reg = ControladorRegistreMedic(registres, AgendaMemoria({CITA: "MET01"}))
    mon = ControladorMonitoratge(registres, alertes, notif,
                                 AlertaFactory(GeneradorClausSegures()), {"MET01": "600111"})
    reg.iniciar(Usuari("U1", "Maria", DataHora.des_de_text("01 Dec 2026 CET")))
    return reg, mon, alertes, notif


def _fins_a_revisio(reg):
    reg.donar_consentiment("U1", True)
    reg.enviar_formulari("U1", ["hipertensió"], [Medicament("Enalapril", "10 mg/24 h")])
    reg.triar_data("U1", reg.dates_disponibles()[0])
    reg.iniciar_revisio("U1", "MET01")


def _validat(reg, risc=NivellRisc.MITJA):
    _fins_a_revisio(reg)
    reg.configurar_monitoratge("U1", [Llindar("FC", FC, 50, 100, "bpm", risc)], ["600222"])
    return reg.validar_perfil("U1")


def test_escenari_principal_registre_medic(sistema):
    reg, *_ = sistema
    r = _validat(reg)
    assert r.estat is EstatRegistre.VALIDAT and r.metge_assignat == "MET01"
    assert reg.dates_disponibles() == []  # la franja ja està reservada


def test_sense_consentiment_no_es_pot_omplir_formulari(sistema):
    reg, *_ = sistema
    reg.donar_consentiment("U1", False)
    with pytest.raises(ErrorFlux):
        reg.enviar_formulari("U1", [], [])


def test_nomes_el_metge_assignat_revisa(sistema):
    reg, *_ = sistema
    reg.donar_consentiment("U1", True)
    reg.triar_data("U1", CITA)
    with pytest.raises(PermissionError):
        reg.iniciar_revisio("U1", "ALTRE")


def test_metge_modifica_posologia_i_afegeix_info(sistema):
    reg, *_ = sistema
    _fins_a_revisio(reg)
    reg.afegir_informacio("U1", ["diabetis tipus 2"])
    r = reg.modificar_posologia("U1", "Enalapril", "5 mg/12 h")
    assert r.medicacio[0].posologia == "5 mg/12 h" and "diabetis tipus 2" in r.malalties


def test_calen_mes_proves_porta_a_nova_cita(sistema):
    reg, *_ = sistema
    _fins_a_revisio(reg)
    assert reg.validar_perfil("U1", calen_mes_proves=True).estat is EstatRegistre.CITA_ADDICIONAL


def test_no_es_valida_sense_llindars(sistema):
    reg, *_ = sistema
    _fins_a_revisio(reg)
    with pytest.raises(ErrorFlux):
        reg.validar_perfil("U1")


def test_mesura_dins_llindar_no_genera_alertes(sistema):
    reg, mon, alertes, notif = sistema
    _validat(reg)
    assert mon.rebre_mesura("U1", Mesura("W1", FC, CITA, [72], "bpm")) == []
    assert notif.enviats == []


def test_mesura_fora_llindar_avisa_metge_i_cuidador(sistema):
    reg, mon, alertes, notif = sistema
    _validat(reg)
    generades = mon.rebre_mesura("U1", Mesura("W1", FC, CITA, [120], "bpm"))
    assert [t for t, _ in notif.enviats] == ["600111", "600222"]
    assert len(alertes.per_usuari("U1")) == len(generades) == 2


def test_risc_alt_avisa_tambe_emergencies(sistema):
    reg, mon, _, notif = sistema
    _validat(reg, NivellRisc.ALT)
    generades = mon.rebre_mesura("U1", Mesura("W1", FC, CITA, [160], "bpm"))
    assert isinstance(generades[0], AlertaUrgencia) and notif.enviats[0][0] == "112"


def test_sense_registre_validat_no_hi_ha_monitoratge(sistema):
    reg, mon, _, notif = sistema
    _fins_a_revisio(reg)
    assert mon.rebre_mesura("U1", Mesura("W1", FC, CITA, [200], "bpm")) == []


def test_unitats_incoherents(sistema):
    reg, mon, *_ = sistema
    _validat(reg)
    with pytest.raises(ValueError):
        mon.rebre_mesura("U1", Mesura("W1", FC, CITA, [200], "ppm"))
