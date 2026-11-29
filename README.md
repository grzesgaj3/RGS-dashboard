# RGS Dashboard

Minimalny dashboard do odczytu danych i wysyłania polecenia czyszczenia czujnika deszczu. Działa jako osobny serwer Flask i wyłącznie pyta istniejące [RGS-fastapi](https://github.com/grzesgaj3/RGS-fastapi) o dane — nie ma własnej bazy ani logiki biznesowej.

## Co daje

- Pięć przycisków: wykres, ostatnie odczyty, stan czyszczenia, wyślij polecenie, anuluj polecenie.
- Wykres słupkowy z danych `/chart` i lista ostatnich odczytów z `/logs`.
- Pozostałe akcje pokazują odpowiedź API jako JSON wraz z kodem HTTP.
- Proxy po stronie serwera, więc nie wymaga zmian CORS w API i działa z dowolnego hosta.
- Zwykły HTML z Bootstrapem 5 z CDN i kilkoma liniami JavaScriptu — bez buildu i bez frameworka JS.

## Wymagania

- Python 3.10+
- Działające API [RGS-fastapi](https://github.com/grzesgaj3/RGS-fastapi), domyślnie na `http://localhost:8080`

## Szybki start

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/flask --app app run --host 0.0.0.0 --port 5000
```

Otwórz <http://localhost:5000> i kliknij **Status**. Przy działającym API zobaczysz:

```
{"isPending": false}
HTTP 200
```

Gdy API jest niedostępne, zobaczysz `{"error": "API unavailable"}` i `HTTP 502`.

## Użycie

| Przycisk | Wywołanie API | Efekt |
| --- | --- | --- |
| Wykres | `GET /api/device/chart` | Słupki z sumą i maksimum dla bieżącego dnia (24 kubełki godzinne) |
| Logi | `GET /api/device/logs` | Lista 20 ostatnich odczytów: czas, czujnik, milimetry |
| Status | `GET /api/device/clean-status` | Stan kolejki czyszczenia, bez efektu ubocznego |
| Czyść | `POST /api/device/trigger-clean` | Ustawia oczekujące polecenie; `409` gdy już oczekuje |
| Anuluj | `POST /api/device/cancel-clean` | Zdejmuje oczekujące polecenie |

Wykres i logi pobierają się automatycznie przy wczytaniu strony; przyciski służą do ich odświeżenia. Wąski ekran przewija wykres w poziomie zamiast ściskać słupki.

Dashboard **nie wywołuje** `GET /api/device/commands` — to endpoint dla urządzenia i konsumuje flagę czyszczenia.

## Konfiguracja

| Zmienna | Domyślna wartość | Opis |
| --- | --- | --- |
| `API_BASE_URL` | `http://localhost:8080/api/device` | Pełny prefiks API, bez końcowego `/` |

Przykład dla API na innym serwerze:

```bash
API_BASE_URL=http://192.168.1.10:8080/api/device .venv/bin/flask --app app run --host 0.0.0.0 --port 5000
```

Port i interfejs dashboardu ustawia się w wywołaniu `flask run` (`--host`, `--port`).

## Testy

```bash
.venv/bin/python test_app.py
```

Oczekiwany wynik: `proxy checks passed`. Testy sprawdzają przekazanie ścieżki, query i ciała POST, zachowanie kodu `409` z API oraz `502` przy niedostępnym API i przy resecie połączenia. Nie wymagają zewnętrznej bazy ani uruchomionego API.

## Struktura

| Plik | Opis |
| --- | --- |
| `app.py` | Serwer Flask: strona główna i proxy do API |
| `templates/index.html` | Strona w Bootstrapie z wykresem, listą logów i przyciskami |
| `test_app.py` | Testy proxy i strony, uruchamiane zwykłym Pythonem |
| `requirements.txt` | Jedyna zależność: Flask |

## Ograniczenia

- Wykres jest zawsze dla bieżącego dnia — nie ma przełączania widoku dzień/miesiąc/rok ani klikania w słupki.
- Dane nie odświeżają się same w tle — trzeba odświeżyć stronę lub kliknąć przycisk.
- Brak autoryzacji — API również jej nie ma.
- Brak retry i cache'u: niedostępne API daje natychmiast `502`.
- `API_BASE_URL` z końcowym `/` utworzy podwójny separator w adresie.
