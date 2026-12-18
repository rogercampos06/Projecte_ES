"""Patró SINGLETON: configuració global del sistema (una sola instància
compartida per tots els controladors)."""
from __future__ import annotations

import threading


class Configuracio:
    _instancia: "Configuracio | None" = None
    _lock = threading.Lock()

    def __new__(cls) -> "Configuracio":
        if cls._instancia is None:
            with cls._lock:  # thread-safe (double-checked locking)
                if cls._instancia is None:
                    inst = super().__new__(cls)
                    inst.telefon_emergencies = "112"
                    inst.zona_horaria = "CET"
                    inst.max_preguntes_revisio = 10
                    cls._instancia = inst
        return cls._instancia

    @classmethod
    def _reset_per_tests(cls) -> None:
        cls._instancia = None
