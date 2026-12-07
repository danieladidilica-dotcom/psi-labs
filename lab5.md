# Laboratorul nr. 5 – Modelarea datelor și definirea API-ului

**Disciplina:** Proiectarea Sistemelor Informatice  
**Studenta:** Didilica Daniela  
**Grupa:** InfA-241  
**Tema:** Personal Investment Dashboard

## Scopul lucrării

Definirea modelului de date și a operațiilor HTTP necesare pentru funcționarea Dashboard-ului, precum și generarea documentației OpenAPI.

Se păstrează deciziile din laboratoarele 1–4.

## 1. Modelul de date

### 1.1. Entitățile sistemului

| Entitate | Responsabilitate | Identificator |
|---|---|---|
| Stock | Informații despre acțiuni | stock_id |
| LatestPrice | Ultimul preț acceptat | stock_id |
| PriceHistory | Istoricul zilnic al prețurilor | stock_id + date |
| Watchlist | Lista personală a utilizatorului | owner_id |
| WatchlistItem | Acțiunile salvate în listă | owner_id + stock_id |
| SyncRecord | Rezultatul unei sincronizări | sync_id |

Utilizatorul autentificat reprezintă o identitate externă. Nu este necesar un tabel local User.

### 1.2. Stock

| Câmp | Semnificație | Exemplu | Regula pentru lipsă |
|---|---|---|---|
| stock_id | Identificator unic | NASDAQ:AAPL | Obligatoriu |
| symbol | Simbol bursier | AAPL | Obligatoriu |
| name | Denumirea companiei | Apple Inc. | Obligatoriu |
| exchange | Bursa | NASDAQ | Obligatoriu |
| currency | Moneda | USD | Obligatoriu |
| active | Acțiune activă | true | Obligatoriu |

### 1.3. LatestPrice

| Câmp | Semnificație | Exemplu | Regula pentru lipsă |
|---|---|---|---|
| stock_id | Acțiunea asociată | NASDAQ:AAPL | Obligatoriu |
| price | Ultimul preț acceptat | 200.50 | Preț indisponibil dacă lipsește înregistrarea |
| provider_time | Momentul datelor furnizate | 2026-12-07T15:00:00Z | Datele fără timp sunt respinse |

Prețul lipsă nu este înlocuit cu zero.

### 1.4. PriceHistory

| Câmp | Semnificație | Exemplu | Regula pentru lipsă |
|---|---|---|---|
| stock_id | Acțiunea asociată | NASDAQ:AAPL | Obligatoriu |
| date | Data sesiunii bursiere | 2026-12-04 | Obligatoriu |
| close | Prețul de închidere | 200.50 | Punctul invalid este respins |

Istoricul este zilnic și se păstrează timp de 365 de zile calendaristice.

### 1.5. Watchlist

| Câmp | Semnificație | Exemplu | Regula pentru lipsă |
|---|---|---|---|
| owner_id | Identitatea proprietarului | user-101 | Obligatoriu |

Fiecare utilizator are o singură listă personală logică. Dacă nu există acțiuni salvate, lista este goală.

### 1.6. WatchlistItem

| Câmp | Semnificație | Exemplu | Regula pentru lipsă |
|---|---|---|---|
| owner_id | Proprietarul listei | user-101 | Obligatoriu |
| stock_id | Acțiunea salvată | NASDAQ:AAPL | Obligatoriu |

Aceeași acțiune nu apare de două ori în lista aceluiași utilizator.

### 1.7. SyncRecord

| Câmp | Semnificație | Exemplu | Regula pentru lipsă |
|---|---|---|---|
| sync_id | Identificatorul sincronizării | sync-001 | Obligatoriu |
| started_at | Momentul pornirii | 2026-12-07T15:15:00Z | Obligatoriu |
| finished_at | Momentul finalizării | 2026-12-07T15:15:02Z | Lipsește dacă sincronizarea continuă |
| status | Starea sincronizării | success | Obligatoriu |
| error_message | Descrierea erorii | Timeout | Lipsește la succes |

Această entitate este utilizată intern de Market Data Collector.

### 1.8. Diagrama ER

```mermaid
erDiagram
    EXTERNAL_IDENTITY ||--|| WATCHLIST : detine
    WATCHLIST ||--o{ WATCHLIST_ITEM : contine
    STOCK ||--o{ WATCHLIST_ITEM : este_salvata
    STOCK ||--o| LATEST_PRICE : are
    STOCK ||--o{ PRICE_HISTORY : are

    EXTERNAL_IDENTITY {
        string subject
    }

    STOCK {
        string stock_id
        string symbol
        string name
        string exchange
        string currency
        boolean active
    }

    LATEST_PRICE {
        string stock_id
        number price
        datetime provider_time
    }

    PRICE_HISTORY {
        string stock_id
        date date
        number close
    }

    WATCHLIST {
        string owner_id
    }

    WATCHLIST_ITEM {
        string owner_id
        string stock_id
    }

    SYNC_RECORD {
        string sync_id
        datetime started_at
        datetime finished_at
        string status
        string error_message
    }
```

EXTERNAL_IDENTITY reprezintă identitatea externă, nu un tabel local.

SYNC_RECORD este independent de acțiuni, deoarece o sincronizare poate prelucra mai multe acțiuni.

### 1.9. Date stocate și valori calculate

| Date stocate | Valori calculate |
|---|---|
| price | freshness |
| provider_time | Vechimea prețului |
| close | Variația procentuală |
| WatchlistItem | Numărul acțiunilor salvate |

Câmpurile stocate utilizează snake_case, iar câmpurile API utilizează camelCase.

Exemple:

| Model de date | API |
|---|---|
| stock_id | stockId |
| provider_time | providerTime |
| owner_id | Nu este transmis de client |
| active | active |

### 1.10. Actualitatea datelor

În timpul programului bursei:

- Până la 20 de minute: preț întârziat normal.
- Peste 20 și maximum 30 de minute: preț vechi, afișat cu avertizare.
- Peste 30 de minute: preț indisponibil.
- În afara programului: ultimul preț valid de închidere, cu data și mențiunea că piața este închisă.

Se verifică momentul furnizorului, nu doar TTL-ul cache-ului.

### 1.11. Clasamentul Trending

Acțiunile sunt ordonate descrescător după variația procentuală absolută dintre ultimele două prețuri zilnice de închidere valide.

    Variatie = (Ultima inchidere - Inchiderea precedenta)
               / Inchiderea precedenta * 100

Sunt excluse acțiunile fără două închideri valide și cele pentru care închiderea precedentă este zero.

La egalitate, ordonarea se face după stockId.

## 2. Definirea API-ului REST

### 2.1. Lista endpoint-urilor

| Acțiune | Metodă și adresă | Parametri | Succes | Acces |
|---|---|---|---|---|
| Overview | GET /api/v1/stocks | view=overview | 200 | Autentificat |
| Trending | GET /api/v1/stocks | view=trending | 200 | Autentificat |
| Filtrare | GET /api/v1/stocks | exchange | 200 | Autentificat |
| Căutare | GET /api/v1/stocks | q | 200 | Autentificat |
| Detalii | GET /api/v1/stocks/{stockId} | stockId | 200 | Autentificat |
| Preț | GET /api/v1/stocks/{stockId}/price | stockId | 200 | Autentificat |
| Istoric | GET /api/v1/stocks/{stockId}/history | stockId, days | 200 | Autentificat |
| Citire Watchlist | GET /api/v1/watchlist | pageNumber, pageSize | 200 | Proprietar |
| Adăugare | POST /api/v1/watchlist | stockId în JSON | 200 | Proprietar |
| Ștergere | DELETE /api/v1/watchlist/{stockId} | stockId | 200 | Proprietar |

### 2.2. Parametri și validare

| Parametru | Regulă | Valoare implicită |
|---|---|---|
| stockId | Identificator obligatoriu pentru detalii și modificări | Fără |
| view | overview sau trending | overview |
| exchange | NASDAQ sau NYSE | Toate bursele acceptate |
| q | Maximum 80 de caractere | Șir gol |
| pageNumber | Număr întreg, minimum 1 | 1 |
| pageSize | Număr întreg între 1 și 100 | 20 |
| days | 30, 90 sau 365 | 30 |

Un identificator necunoscut produce 404.

Parametrii invalizi produc 400.

### 2.3. Exemple de solicitări și răspunsuri

Toate exemplele financiare sunt demonstrative.

#### Overview, Trending, filtrare și căutare

    GET /api/v1/stocks?view=overview&exchange=NASDAQ&q=AAPL&pageNumber=1&pageSize=20

Răspuns 200:

```json
{
  "items": [
    {
      "stockId": "NASDAQ:AAPL",
      "symbol": "AAPL",
      "name": "Apple Inc.",
      "exchange": "NASDAQ",
      "currency": "USD",
      "active": true
    }
  ],
  "nextPage": null
}
```

Exemplu de rezultat gol:

```json
{
  "items": [],
  "nextPage": null
}
```

Overview și Watchlist sunt ordonate după stockId. Trending utilizează clasamentul definit anterior.

#### Detaliile unei acțiuni

    GET /api/v1/stocks/NASDAQ:AAPL

```json
{
  "stockId": "NASDAQ:AAPL",
  "symbol": "AAPL",
  "name": "Apple Inc.",
  "exchange": "NASDAQ",
  "currency": "USD",
  "active": true
}
```

#### Ultimul preț

    GET /api/v1/stocks/NASDAQ:AAPL/price

```json
{
  "stockId": "NASDAQ:AAPL",
  "price": 200.50,
  "providerTime": "2026-12-07T15:00:00Z",
  "freshness": "delayed"
}
```

Exemplu de preț indisponibil:

```json
{
  "stockId": "NASDAQ:AAPL",
  "price": null,
  "providerTime": null,
  "freshness": "unavailable"
}
```

Valorile posibile pentru freshness sunt delayed, stale, unavailable și closed.

#### Istoricul prețurilor

    GET /api/v1/stocks/NASDAQ:AAPL/history?days=30

```json
{
  "stockId": "NASDAQ:AAPL",
  "days": 30,
  "points": [
    {"date": "2026-12-03", "close": 198.50},
    {"date": "2026-12-04", "close": 200.50}
  ],
  "complete": false
}
```

Punctele sunt ordonate cronologic. Istoricul este limitat prin parametrul days și nu necesită paginare suplimentară.

#### Citirea Watchlist

    GET /api/v1/watchlist?pageNumber=1&pageSize=20

```json
{
  "items": [],
  "nextPage": null
}
```

#### Adăugarea unei acțiuni

    POST /api/v1/watchlist

Corpul solicitării:

```json
{
  "stockId": "NASDAQ:AAPL"
}
```

Răspuns 200:

```json
{
  "stockId": "NASDAQ:AAPL",
  "added": true
}
```

Dacă acțiunea există deja în listă, nu este duplicată.

#### Ștergerea unei acțiuni

    DELETE /api/v1/watchlist/NASDAQ:AAPL

Răspuns 200:

```json
{
  "stockId": "NASDAQ:AAPL",
  "added": false
}
```

Dacă acțiunea nu mai este în listă, rezultatul rămâne același.

GET și DELETE nu necesită corp JSON.

### 2.4. Codurile HTTP

| Cod | Semnificație |
|---|---|
| 200 | Solicitare procesată |
| 400 | Date sau parametri invalizi |
| 401 | Autentificare necesară |
| 403 | Acces interzis |
| 404 | Acțiune inexistentă |
| 429 | Prea multe solicitări |
| 503 | Serviciu temporar indisponibil |

Toate erorile utilizează aceeași structură JSON.

Exemplu pentru 400:

```json
{
  "code": "400",
  "message": "Date invalide"
}
```

Un preț lipsă poate fi reprezentat prin 200 și freshness=unavailable. O defecțiune a serviciului produce 503.

### 2.5. Politicile API

**Versionare**

Versiunea este inclusă în adresă: /api/v1/.

Adăugarea unui câmp opțional este o modificare compatibilă.

Redenumirea unui câmp obligatoriu este o modificare incompatibilă și poate necesita versiunea v2.

**Autentificare**

Utilizăm Bearer Token.

    Authorization: Bearer demo-a

În sistemul real, tokenul trebuie verificat, iar identitatea proprietarului este extrasă din acesta.

Clientul nu poate transmite ownerId pentru a accesa lista altui utilizator.

Toate citirile și modificările Watchlist sunt limitate la proprietarul autentificat.

**Paginare**

Dimensiunea implicită este de 20 de elemente, iar limita maximă este 100.

nextPage indică pagina următoare sau null dacă nu mai există rezultate.

**Rate limiting**

La primirea codului 429, clientul respectă timpul indicat în antetul Retry-After înainte de a repeta solicitarea.

**Integrarea cu furnizorul**

Market Data Collector comunică direct cu Market Data Provider pentru sincronizarea datelor.

Datele validate sunt salvate în Market Data Store.

Cheile furnizorului rămân pe server.

Cache-ul L1 și Redis nu necesită endpoint-uri publice separate.

## 3. Generarea documentației OpenAPI

Am ales FastAPI pentru definirea rutelor, modelelor și regulilor de validare.

Fișierele necesare:

| Fișier | Rol |
|---|---|
| main.py | Modele și endpoint-uri demonstrative |
| requirements.txt | Dependențe |
| generate_openapi.py | Generarea documentației |
| openapi.json | Documentația OpenAPI generată |

Comenzile pentru instalare și generare:

```bash
python -m pip install -r requirements.txt
python generate_openapi.py
```

Pornirea aplicației demonstrative:

```bash
python -m uvicorn main:app --reload
```

Documentația Swagger UI:

    http://127.0.0.1:8000/docs

Documentația OpenAPI:

    http://127.0.0.1:8000/openapi.json

Implementarea este demonstrativă (stub). Nu este conectată la un furnizor real sau la o bază de date.

Tokenurile demonstrative nu reprezintă un mecanism real de autentificare.

În implementarea finală, datele Watchlist trebuie păstrate în User Data Store, conform laboratorului 4.

## 4. Fluxul utilizatorului

Utilizatorul deschide lista Trending, selectează o acțiune, consultă datele și o adaugă în Watchlist.

Adresa de bază:

    http://127.0.0.1:8000

Autentificare:

    Authorization: Bearer demo-a

### 4.1. Ordinea solicitărilor

| Pas | Solicitare | Rezultat |
|---|---|---|
| 1 | GET /api/v1/stocks?view=trending | Lista Trending |
| 2 | GET /api/v1/stocks/NASDAQ:AAPL | Detaliile acțiunii |
| 3 | GET /api/v1/stocks/NASDAQ:AAPL/price | Ultimul preț |
| 4 | GET /api/v1/stocks/NASDAQ:AAPL/history?days=30 | Istoricul |
| 5 | POST /api/v1/watchlist | Confirmarea adăugării |
| 6 | GET /api/v1/watchlist | Lista actualizată |

### 4.2. Diagrama fluxului

```mermaid
sequenceDiagram
    actor U as Utilizator
    participant D as Dashboard API
    U->>D: GET stocks?view=trending
    D-->>U: 200 Lista Trending
    U->>D: GET stocks/NASDAQ:AAPL
    D-->>U: 200 Detalii
    U->>D: GET stocks/NASDAQ:AAPL/price
    D-->>U: 200 Pret
    U->>D: GET stocks/NASDAQ:AAPL/history
    D-->>U: 200 Istoric
    U->>D: POST watchlist
    alt Salvare reusita
        D-->>U: 200 added=true
        U->>D: GET watchlist
        D-->>U: 200 Lista actualizata
    else Salvare esuata
        D-->>U: 503 Temporar indisponibil
    end
```

Toate solicitările din diagramă folosesc prefixul /api/v1/.

### 4.3. Comportamentul interfeței

| Situație | Rezultat afișat |
|---|---|
| Încărcare | Se încarcă datele... |
| Succes | Sunt afișate datele solicitate |
| Listă goală | Nu există rezultate |
| Preț vechi | Prețul este afișat cu avertizare |
| Preț lipsă | Preț indisponibil |
| Eroare | Încercați din nou mai târziu |
| Adăugare reușită | Acțiunea a fost adăugată în Watchlist |
| Sesiune invalidă | Autentificare necesară |

Succesul unei modificări este confirmat numai după salvare.

Următoarea citire a listei trebuie să reflecte modificarea confirmată.

## Concluzie

În acest laborator am definit entitățile necesare pentru Dashboard, relațiile dintre acestea și operațiile API.

Am utilizat FastAPI pentru generarea documentației OpenAPI.

Soluția păstrează separarea datelor financiare de datele personale și permite utilizatorului să consulte acțiunile și să gestioneze propria listă Watchlist.

## Surse

- [FastAPI](https://fastapi.tiangolo.com/tutorial/first-steps/)
- [Swagger Editor](https://editor.swagger.io/)
- [OpenAPI Specification](https://spec.openapis.org/oas/latest.html)
- [Laboratorul 2](./lab2.md)
- [Laboratorul 3](./lab3.md)
- [Laboratorul 4](./lab4.md)
