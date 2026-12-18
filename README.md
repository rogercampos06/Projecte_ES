# SeniorLife · Mòdul de salut (MVP) — Data Care Solutions

Backend en Python 3.10+ dels casos d'ús **Completar el registre mèdic** i **Rebre alarma de salut**.

## Estructura (MVC + capes)

```
seniorlife/
  domini/        Model: entitats, DataHora (format legacy "05 Jan 2027 CET"), restriccions d'integritat
  contractes/    Interfícies (IRepositoriRegistres, IRepositoriAlertes, INotificador, IAgenda, IGeneradorClaus)
  persistencia/  Implementacions en memòria dels contractes (substituïbles per PostgreSQL)
  serveis/       AlertaFactory (Factory) i Configuracio (Singleton)
  controladors/  ControladorRegistreMedic, ControladorMonitoratge (Controller)
  vistes/        Vista de consola per a la demo (View)
tests/           Tests unitaris i d'integració (pytest)
```

## Execució

```bash
pip install pytest
python -m pytest -v               # 24 tests
python -m seniorlife.vistes.consola   # demo
```

## Patrons de disseny

- **MVC**: el model no coneix els controladors; la vista només parla amb els controladors.
- **Factory** (`AlertaFactory`): crea el tipus d'alerta correcte i aplica les regles de negoci de cada tipus.
- **Singleton** (`Configuracio`): configuració global thread-safe.
- **Repository + inversió de dependències**: els controladors depenen de les interfícies de `contractes/`.
- **Màquina d'estats** (`EstatRegistre`): impedeix executar passos del registre mèdic fora d'ordre.
