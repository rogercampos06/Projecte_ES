"""Tipus de dada Data/DataHora amb el format legacy demanat per l'Alejandra.

Format: dia i any com a enters, mes amb les tres primeres lletres en anglès
(Jan, Feb, ...) i un indicatiu de zona horària. Exemple: "05 Jan 2027 CET".
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta

MESOS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun",
         "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")


@dataclass(frozen=True, order=True)
class DataHora:
    """Value object immutable: dues instàncies amb els mateixos valors són iguals."""
    any: int
    mes: int  # 1..12 (internament numèric per poder ordenar)
    dia: int
    hora: int = 0
    minut: int = 0
    zona: str = "CET"

    def __post_init__(self) -> None:
        # Validació delegada a datetime (dies per mes, anys de traspàs...)
        datetime(self.any, self.mes, self.dia, self.hora, self.minut)
        if not self.zona:
            raise ValueError("La zona horària és obligatòria")

    @classmethod
    def des_de_text(cls, text: str) -> "DataHora":
        """Llegeix el format legacy: 'DD Mmm AAAA ZONA' o 'DD Mmm AAAA HH:MM ZONA'."""
        parts = text.split()
        if len(parts) not in (4, 5):
            raise ValueError(f"Format de data no vàlid: {text!r}")
        dia, mes_txt, any_ = int(parts[0]), parts[1], int(parts[2])
        if mes_txt not in MESOS:
            raise ValueError(f"Mes no vàlid: {mes_txt!r}")
        hora = minut = 0
        if len(parts) == 5:
            hora, minut = (int(x) for x in parts[3].split(":"))
        return cls(any_, MESOS.index(mes_txt) + 1, dia, hora, minut, parts[-1])

    def a_text(self, amb_hora: bool = False) -> str:
        base = f"{self.dia:02d} {MESOS[self.mes - 1]} {self.any}"
        if amb_hora:
            base += f" {self.hora:02d}:{self.minut:02d}"
        return f"{base} {self.zona}"

    def mes_hores(self, hores: int) -> "DataHora":
        d = datetime(self.any, self.mes, self.dia, self.hora, self.minut) + timedelta(hours=hores)
        return DataHora(d.year, d.month, d.day, d.hour, d.minute, self.zona)

    def __str__(self) -> str:
        return self.a_text(amb_hora=True)
