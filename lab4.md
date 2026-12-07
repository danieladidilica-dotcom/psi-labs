# Laboratorul nr. 4 – Scalarea sistemului și utilizarea cache-ului

**Disciplina:** Proiectarea Sistemelor Informatice  
**Studenta:** Didilica Daniela  
**Grupa:** InfA-241  
**Tema:** Personal Investment Dashboard

## Scopul lucrării

Creșterea capacității sistemului prin utilizarea mai multor instanțe, distribuirea solicitărilor și utilizarea cache-ului pentru reducerea numărului de citiri din depozitul de date.

Se păstrează limitele sistemului din laboratorul 3 și cerințele de calitate din laboratorul 2.

## 1. Scalarea aplicației și distribuirea solicitărilor

### 1.1. Date inițiale

| Indicator | Valoare |
|---|---:|
| Utilizatori simultani | 3000 |
| Solicitări Stock price | 600 RPS |
| Rezervă de capacitate | 20% |
| Capacitatea unei instanțe Dashboard | 250 RPS |
| Capacitatea unei replici de citire | 400 RPS |
| Latența Stock price p95 | Maximum 500 ms |

### 1.2. Calcularea numărului de instanțe

Calculăm capacitatea necesară cu o rezervă de 20%.

    Capacitate necesară = 600 × 1,20
    Capacitate necesară = 720 RPS

Numărul minim de instanțe active:

    N = Rotunjire în sus(720 / 250)
    N = 3 instanțe

Pentru a păstra capacitatea după oprirea unei instanțe:

    N total = 3 + 1 = 4 instanțe

| Situație | Calcul | Capacitate |
|---|---|---:|
| Funcționare normală | 4 × 250 | 1000 RPS |
| O instanță oprită | 3 × 250 | 750 RPS |
| Capacitate necesară | 600 × 1,20 | 720 RPS |

După oprirea unei instanțe:

    750 RPS > 720 RPS

Prin urmare, sunt necesare minimum 4 instanțe Dashboard pregătite să primească solicitări.

Cu doar 3 instanțe inițiale, după o oprire ar rămâne 500 RPS, ceea ce nu este suficient.

Calculele sunt realizate fără a presupune că datele există în cache.

Aceste valori se referă doar la Stock price. Pentru celelalte operații sunt necesare teste separate de capacitate.

### 1.3. Distribuirea solicitărilor

Am ales următoarea metodă:

| Caracteristică | Alegere |
|---|---|
| Nivel | L7 – Application Layer |
| Metodă | Round Robin |
| Verificarea instanțelor | Readiness checks |
| Număr minim de instanțe pregătite | 4 |

Load Balancer distribuie solicitările HTTP pe rând către instanțele disponibile.

Round Robin este potrivit deoarece solicitările pentru prețuri au un cost de procesare asemănător.

Dacă o instanță nu mai este pregătită, aceasta este eliminată din distribuirea solicitărilor.

Limita metodei este că nu ține cont direct de încărcarea fiecărei instanțe. Dacă solicitările au costuri diferite, distribuirea poate deveni dezechilibrată.

Scalarea automată poate adăuga instanțe când crește încărcarea, dar nu trebuie să reducă numărul minim sub 4. Capacitatea de 250 RPS presupune aceleași resurse ca în testul inițial.

### 1.4. Datele care trebuie păstrate

| Date | Locul de păstrare | Trebuie să supraviețuiască opririi unei instanțe? |
|---|---|---|
| Conturi și sesiuni | User Data Store | Da |
| Watchlist | User Data Store | Da |
| Prețuri și momentul furnizării | Market Data Store | Da |
| Istoricul prețurilor | Market Data Store | Da |
| Cache local L1 | Memoria instanței | Nu |
| Date temporare ale solicitării | Memoria instanței | Nu |

Instanțele Dashboard nu păstrează date importante exclusiv în memoria proprie.

Astfel, utilizatorul poate continua activitatea prin altă instanță fără să piardă lista personală sau sesiunea validă.

## 2. Scalarea Market Data Store

Capacitatea unei replici de citire este de 400 RPS.

    Număr replici = Rotunjire în sus(720 / 400)
    Număr replici = 2

Capacitatea totală:

    2 × 400 = 800 RPS

Pentru a păstra capacitatea și după pierderea unei replici, aleg 3 replici de citire.

| Element | Număr | Capacitate publică de citire |
|---|---:|---:|
| Write Leader | 1 | Nu este inclusă |
| Read Replica | 3 | 1200 RPS |
| După pierderea unei replici | 2 | 800 RPS |

    800 RPS > 720 RPS

Write Leader este rezervat pentru salvarea datelor validate și citirile care necesită ultima valoare confirmată.

Solicitările publice obișnuite sunt distribuite către replicile de citire disponibile.

Replicile care au întârzieri prea mari sau nu funcționează sunt eliminate temporar din distribuire.

### Diagrama Container actualizată

```mermaid
flowchart TD
    U["Utilizator"]
    P["Market Data Provider"]

    subgraph SYS["Personal Investment Dashboard"]
        LB["Load Balancer L7"]

        subgraph APP["Dashboard Application"]
            D1["Instanta 1 - L1"]
            D2["Instanta 2 - L1"]
            D3["Instanta 3 - L1"]
            D4["Instanta 4 - L1"]
        end

        R[("Redis Cache")]
        C["Market Data Collector"]
        W[("User Data Store")]

        subgraph STORE["Market Data Store"]
            L[("Write Leader")]
            R1[("Read Replica 1")]
            R2[("Read Replica 2")]
            R3[("Read Replica 3")]
        end

        LB -->|"Distribuie"| D1
        LB -->|"Distribuie"| D2
        LB -->|"Distribuie"| D3
        LB -->|"Distribuie"| D4

        APP -->|"Cache public"| R
        APP -->|"Date personale"| W
        APP -->|"Citiri publice"| R1
        APP -->|"Citiri publice"| R2
        APP -->|"Citiri publice"| R3
        APP -->|"Citiri speciale"| L

        C -->|"Salveaza date valide"| L

        L -->|"Replica datele"| R1
        L -->|"Replica datele"| R2
        L -->|"Replica datele"| R3
    end

    U -->|"Solicitari HTTP"| LB
    C <-->|"Sincronizare date"| P

    style U fill:#08427b,color:#ffffff
    style P fill:#666666,color:#ffffff
    style LB fill:#1168bd,color:#ffffff
    style R fill:#a93226,color:#ffffff
    style L fill:#2874a6,color:#ffffff
    style R1 fill:#2874a6,color:#ffffff
    style R2 fill:#2874a6,color:#ffffff
    style R3 fill:#2874a6,color:#ffffff
```

### Modificări față de laboratorul 3

- Am adăugat Load Balancer.
- Dashboard Application are 4 instanțe.
- Fiecare instanță are propriul cache local L1.
- Am adăugat Redis ca memorie cache comună.
- Market Data Store are un lider de scriere și 3 replici de citire.

Actorii externi și funcționalitățile produsului rămân neschimbate.

Rezerva de 20% se aplică doar citirilor Stock price din acest laborator. Rezerva generală de 10% din laboratorul 2 rămâne neschimbată.

## 3. Utilizarea cache-ului pentru două citiri publice

Cache-ul păstrează temporar rezultate care sunt solicitate frecvent.

Utilizăm două niveluri:

- L1 – memoria locală a fiecărei instanțe Dashboard.
- L2 – Redis, utilizat în comun de toate instanțele.

Sursa principală a datelor rămâne Market Data Store.

Utilizăm metoda Simple TTL, prin care datele sunt eliminate din cache după expirarea timpului stabilit.

Nu păstrăm în cache-ul comun conturi, sesiuni sau liste Watchlist.

### 3.1. Cache pentru Stock price

Mai mulți utilizatori pot solicita prețul aceleiași acțiuni într-un interval scurt.

Cache-ul reduce citirile repetate din Market Data Store.

#### Contractul cache-ului

| Caracteristică | Decizie |
|---|---|
| Cheie | price:NASDAQ:AAPL:USD |
| Valoare | Simbol, bursă, monedă, preț, provider_time, cached_at |
| Sursă | Ultimul preț acceptat din Market Data Store |
| Durata L1 | Maximum 2 secunde |
| Durata Redis | Maximum 30 secunde |
| Metodă | Simple TTL |
| Date proaspete în cache | Intrare neexpirată care respectă politica sursei |
| Date expirate în cache | Nu sunt returnate |
| Date vechi ale furnizorului | Peste 20 și maximum 30 minute: avertizare |
| Limită maximă a sursei | Peste 30 minute: indisponibil |
| Eroare L1 sau Redis | Se încearcă următorul nivel |
| Eroare a sursei | Mesaj de indisponibilitate dacă nu există un rezultat valid în cache |

Cheia conține bursa, simbolul și moneda, deoarece acestea identifică prețul solicitat.

Exemplu de valoare JSON:

```json
{
  "symbol": "AAPL",
  "exchange": "NASDAQ",
  "currency": "USD",
  "price": 200.50,
  "provider_time": "2026-12-07T15:00:00Z",
  "cached_at": "2026-12-07T15:15:00Z"
}
```

Datele din exemplu sunt fictive.

La fiecare citire se verifică atât expirarea cache-ului, cât și vechimea datelor furnizorului.

TTL-ul L1 nu poate depăși durata rămasă în Redis. Durata cache-ului este limitată și de politica de vechime a sursei.

În afara programului bursei se aplică regula din laboratorul 2: se afișează ultimul preț valid de închidere, cu data și mențiunea că piața este închisă.

#### Diagrama de secvență – Stock price

```mermaid
sequenceDiagram
    actor U as Utilizator
    participant D as Dashboard
    participant L as Cache L1
    participant R as Redis
    participant M as Market Data Store

    U->>D: Solicita pretul AAPL
    Note over D: Verifica identitatea si simbolul
    D->>L: Cauta pretul

    alt L1 hit valid
        L-->>D: Pret si data sursei
        D-->>U: Afiseaza pretul

    else L1 miss sau eroare
        D->>R: GET price key

        alt Redis hit valid
            R-->>D: Pret si TTL ramas
            D->>L: Salveaza temporar
            D-->>U: Afiseaza pretul

        else Redis miss sau eroare
            D->>M: Citeste ultimul pret

            alt Sursa disponibila si pret acceptat
                M-->>D: Pret si data sursei
                D->>R: SET cu EX
                D->>L: Salveaza temporar
                D-->>U: Afiseaza pretul

            else Sursa indisponibila sau pret invalid
                M-->>D: Date lipsa sau eroare
                D-->>U: Pret indisponibil
            end
        end
    end
```

În diagramă, un rezultat valid presupune verificarea politicii de vechime din laboratorul 2.

Dacă prețul are peste 20 de minute, dar nu depășește 30 de minute, se afișează cu avertizare.

Dacă Redis nu permite salvarea, rezultatul valid citit din Market Data Store poate fi afișat utilizatorului.

Citirea prețului nu generează o solicitare nouă către Market Data Provider.

### 3.2. Cache pentru History

Mai mulți utilizatori pot consulta istoricul aceleiași acțiuni pentru aceeași perioadă.

Cache-ul reduce citirile repetate și pregătirea repetată a datelor istorice.

Pentru prima versiune folosim istoricul zilnic, cu perioade prestabilite de 30, 90 și 365 de zile calendaristice.

#### Contractul cache-ului

| Caracteristică | Decizie |
|---|---|
| Cheie | history:NASDAQ:AAPL:USD:1d:2026-11-07:2026-12-06 |
| Valoare | Simbol, bursă, monedă, interval, perioadă, puncte istorice, source_as_of, cached_at |
| Sursă | Istoricul validat din Market Data Store |
| Durata L1 | Maximum 10 secunde |
| Durata Redis | Maximum 300 secunde |
| Metodă | Simple TTL |
| Date proaspete în cache | Intrare neexpirată cu istoric acceptat |
| Date expirate în cache | Nu sunt returnate |
| Date istorice incomplete | Se afișează cu mențiunea că lipsesc date |
| Eroare L1 sau Redis | Se încearcă următorul nivel |
| Eroare a sursei | Mesaj de indisponibilitate dacă nu există un rezultat valid |

Cheia include toate elementele care pot schimba rezultatul: bursa, simbolul, moneda, intervalul și datele de început și sfârșit.

Exemplu de valoare JSON:

```json
{
  "symbol": "AAPL",
  "exchange": "NASDAQ",
  "currency": "USD",
  "interval": "1d",
  "from": "2026-11-07",
  "to": "2026-12-06",
  "points": [
    {"date": "2026-12-03", "close": 198.50},
    {"date": "2026-12-04", "close": 200.50}
  ],
  "complete": false,
  "source_as_of": "2026-12-04",
  "cached_at": "2026-12-07T15:15:00Z"
}
```

Exemplul conține doar două puncte fictive pentru a demonstra structura unui rezultat incomplet.

Istoricul este actualizat după încheierea sesiunii bursiere, conform laboratorului 2.

Dacă lipsesc puncte din zilele bursiere solicitate, istoricul este marcat ca incomplet. Zilele fără tranzacționare nu sunt considerate date lipsă.

Datele istorice mai vechi decât perioada de păstrare de 365 de zile nu sunt returnate.

#### Diagrama de secvență – History

```mermaid
sequenceDiagram
    actor U as Utilizator
    participant D as Dashboard
    participant L as Cache L1
    participant R as Redis
    participant M as Market Data Store

    U->>D: Solicita istoricul AAPL
    Note over D: Verifica identitatea si perioada
    D->>L: Cauta istoricul

    alt L1 hit valid
        L-->>D: Istoric
        D-->>U: Afiseaza istoricul

    else L1 miss sau eroare
        D->>R: GET history key

        alt Redis hit valid
            R-->>D: Istoric si TTL ramas
            D->>L: Salveaza temporar
            D-->>U: Afiseaza istoricul

        else Redis miss sau eroare
            D->>M: Citeste istoricul

            alt Sursa disponibila
                M-->>D: Date istorice acceptate
                D->>R: SET cu EX
                D->>L: Salveaza temporar
                D-->>U: Afiseaza istoricul

            else Sursa indisponibila
                M-->>D: Date lipsa sau eroare
                D-->>U: Istoric indisponibil
            end
        end
    end
```

Rezultatele incomplete sunt afișate cu avertizare.

Dacă Redis nu funcționează, aplicația poate afișa rezultatul citit direct din Market Data Store.

### 3.3. Compararea celor două tipuri de cache

| Caracteristică | Stock price | History |
|---|---:|---:|
| TTL local L1 | 2 secunde | 10 secunde |
| TTL Redis | 30 secunde | 300 secunde |
| Date publice | Da | Da |
| Sursă | Market Data Store | Market Data Store |
| Date personale | Nu | Nu |

Prețurile au o durată mai mică în cache deoarece se actualizează mai frecvent decât istoricul zilnic.

### 3.4. Încălzirea cache-ului (Cache Warmup)

Înainte de deschiderea bursei și după repornirea Redis, încărcăm cele mai frecvent solicitate date.

Pentru catalogul de aproximativ 100 de acțiuni din laboratorul 2 aleg următoarele limite:

| Date | Număr maxim de chei |
|---|---:|
| Prețurile a 100 de acțiuni | 100 |
| Istoricul pe 30 de zile pentru 20 de acțiuni populare | 20 |
| **Total** | **120** |

Datele sunt citite din Market Data Store, nu direct de la furnizor.

Reguli:

- Încărcarea se face cu maximum 20 de citiri pe secundă.
- Solicitările utilizatorilor au prioritate.
- Încărcarea este oprită temporar dacă sistemul este suprasolicitat.
- Nu se încarcă prețuri expirate sau date invalide.
- Solicitările simultane pentru aceeași cheie lipsă sunt grupate într-o singură citire, când este posibil.

Dacă încălzirea nu este completă, utilizatorul poate primi date direct din sursa principală.

### 3.5. Reguli în cazul erorilor

Dacă L1 sau Redis nu funcționează, sistemul utilizează replicile de citire disponibile.

Pentru Stock price, capacitatea minimă după pierderea unei replici este:

    2 × 400 = 800 RPS

Limităm citirile Stock price către sursă la maximum 720 RPS, distribuite fără a depăși 400 RPS pe replică.

Pentru celelalte operații și warmup se utilizează limite separate, stabilite prin teste de încărcare. Warmup se suspendă dacă nu există capacitate liberă verificată.

Dacă nu există capacitate disponibilă:

- Nu supraîncărcăm Write Leader.
- Nu trimitem solicitări suplimentare către furnizor.
- Nu returnăm date expirate din cache.
- Returnăm un mesaj de indisponibilitate temporară în maximum 2 secunde.

Exemplu de mesaj:

    Datele sunt temporar indisponibile.
    Încercați din nou mai târziu.

Capacitatea este calculată fără a presupune o rată de succes a cache-ului.

## 4. Implementarea cache-ului prin comenzi Redis

Redis este utilizat pentru păstrarea temporară a rezultatelor publice.

### 4.1. Verificarea conexiunii

```bash
redis-cli PING
```

Rezultatul așteptat:

```text
PONG
```

### 4.2. Stock price

Mai jos este un exemplu de transcript pentru verificarea cache-ului. Se presupune că Redis este inițial gol.

```text
127.0.0.1:6379> GET price:NASDAQ:AAPL:USD
(nil)

127.0.0.1:6379> SET price:NASDAQ:AAPL:USD '{"symbol":"AAPL","exchange":"NASDAQ","currency":"USD","price":200.50,"provider_time":"2026-12-07T15:00:00Z","cached_at":"2026-12-07T15:15:00Z"}' EX 30
OK

127.0.0.1:6379> GET price:NASDAQ:AAPL:USD
"{\"symbol\":\"AAPL\",\"exchange\":\"NASDAQ\",\"currency\":\"USD\",\"price\":200.50,\"provider_time\":\"2026-12-07T15:00:00Z\",\"cached_at\":\"2026-12-07T15:15:00Z\"}"

127.0.0.1:6379> TTL price:NASDAQ:AAPL:USD
(integer) 29
```

Explicație:

1. Prima comandă GET verifică existența cheii.
2. Rezultatul nil indică un cache miss.
3. Aplicația citește datele din Market Data Store, conform diagramei.
4. SET salvează exemplul JSON în Redis pentru 30 de secunde.
5. Al doilea GET returnează valoarea salvată.
6. TTL afișează numărul de secunde rămase.

### 4.3. History

```text
127.0.0.1:6379> GET history:NASDAQ:AAPL:USD:1d:2026-11-07:2026-12-06
(nil)

127.0.0.1:6379> SET history:NASDAQ:AAPL:USD:1d:2026-11-07:2026-12-06 '{"symbol":"AAPL","exchange":"NASDAQ","currency":"USD","interval":"1d","from":"2026-11-07","to":"2026-12-06","points":[{"date":"2026-12-03","close":198.50},{"date":"2026-12-04","close":200.50}],"complete":false,"source_as_of":"2026-12-04","cached_at":"2026-12-07T15:15:00Z"}' EX 300
OK

127.0.0.1:6379> GET history:NASDAQ:AAPL:USD:1d:2026-11-07:2026-12-06
"{\"symbol\":\"AAPL\",\"exchange\":\"NASDAQ\",\"currency\":\"USD\",\"interval\":\"1d\",\"from\":\"2026-11-07\",\"to\":\"2026-12-06\",\"points\":[{\"date\":\"2026-12-03\",\"close\":198.50},{\"date\":\"2026-12-04\",\"close\":200.50}],\"complete\":false,\"source_as_of\":\"2026-12-04\",\"cached_at\":\"2026-12-07T15:15:00Z\"}"

127.0.0.1:6379> TTL history:NASDAQ:AAPL:USD:1d:2026-11-07:2026-12-06
(integer) 299
```

Istoricul este păstrat în Redis timp de 300 de secunde.

Valorile TTL din exemple sunt orientative. Rezultatul real depinde de timpul dintre executarea comenzilor.

### 4.4. Diferența dintre TTL și vechimea datelor

TTL reprezintă timpul rămas până la expirarea unei chei din Redis.

provider_time reprezintă momentul datelor furnizate.

cached_at reprezintă momentul salvării rezultatului în cache.

Exemplu:

    Momentul furnizorului: 15:00
    Momentul salvării în Redis: 15:15
    TTL: 30 secunde

Chiar dacă cheia a fost salvată recent, prețul are deja o vechime de 15 minute.

Prin urmare, TTL nu demonstrează că datele financiare sunt actualizate.

Aplicația verifică separat timpul furnizorului și respectă limita maximă de 30 de minute în timpul programului bursei.

### 4.5. Persistența Redis

Am ales Redis fără persistență pe disc.

Nu utilizăm RDB sau AOF deoarece Redis păstrează doar copii temporare ale datelor publice.

Configurarea propusă:

```text
save ""
appendonly no
```

După repornirea Redis:

- Cache-ul este gol.
- Datele financiare rămân în Market Data Store.
- Datele personale rămân în User Data Store.
- Cache-ul este reconstruit prin citiri și warmup controlat.

Pierderea cache-ului nu înseamnă pierderea datelor principale.

## 5. Verificarea soluției

| Cerință | Rezultat |
|---|---|
| Capacitate Stock price cu rezervă | 720 RPS |
| Instanțe Dashboard | 4 |
| Capacitate după pierderea unei instanțe | 750 RPS |
| Write Leader | 1 |
| Replici de citire | 3 |
| Capacitate după pierderea unei replici | 800 RPS |
| Distribuirea solicitărilor | L7 Round Robin |
| Cache local | L1 |
| Cache comun | Redis |
| Metoda de expirare | Simple TTL |
| Date personale în cache comun | Nu |
| Persistență Redis | Fără persistență |

Pentru confirmarea soluției sunt necesare teste cu:

- 720 RPS și cache gol.
- O instanță Dashboard oprită.
- O replică de citire oprită.
- Redis indisponibil.
- Furnizorul extern indisponibil.

Se verifică latența p95, numărul solicitărilor procesate, erorile, vechimea datelor și păstrarea listei personale.

Calculele demonstrează capacitatea teoretică pentru Stock price, dar nu confirmă singure disponibilitatea sau performanța întregului sistem.

## Concluzie

În acest laborator am extins arhitectura sistemului pentru a suporta 720 de solicitări Stock price pe secundă.

Am ales 4 instanțe Dashboard, un lider de scriere și 3 replici de citire.

Am utilizat cache local și Redis pentru prețurile acțiunilor și istoricul acestora.

Soluția reduce citirile repetate și permite continuarea funcționării după pierderea unei instanțe Dashboard, fără pierderea datelor principale.

## Surse

- [Lecture 5 – Horizontal Scaling, Caching and Availability](https://github.com/metreniuk/system-design-labs/blob/main/lectures/lecture-05-horizontal-scaling-caching-and-availability.md)
- [Redis Installation](https://redis.io/docs/latest/operate/oss_and_stack/install/install-redis/)
- [Redis CLI](https://redis.io/docs/latest/develop/tools/cli/)
- [Redis SET](https://redis.io/docs/latest/commands/set/)
- [Redis GET](https://redis.io/docs/latest/commands/get/)
- [Redis TTL](https://redis.io/docs/latest/commands/ttl/)
- [Laboratorul nr. 2](./lab2.md)
- [Laboratorul nr. 3](./lab3.md)
