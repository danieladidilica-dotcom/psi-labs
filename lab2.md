# Laboratorul nr. 2 – Estimarea solicitărilor și a volumului de date

**Disciplina:** Proiectarea Sistemelor Informatice  
**Studenta:** Didilica Daniela  
**Grupa:** InfA-241  
**Tema:** Personal Investment Dashboard

## Scopul lucrării

Stabilirea cerințelor de calitate, estimarea numărului de solicitări pe secundă și calcularea spațiului necesar pentru stocarea datelor financiare.

Se păstrează actorii și funcționalitățile stabilite în laboratorul nr. 1.

## 1. Cerințe de calitate

### 1.1. Latența (Latency)

Latența reprezintă timpul dintre trimiterea unei solicitări de către utilizator și primirea răspunsului complet.

- Minimum 95% dintre solicitările de citire trebuie să primească rezultate corecte în maximum 2 secunde, inclusiv în perioadele aglomerate.
- Pentru prețul unei acțiuni, ținta este p95 de maximum 500 ms.
- Dacă răspunsul nu poate fi oferit în 2 secunde, utilizatorul primește un mesaj de indisponibilitate.
- Răspunsurile cu date indisponibile sunt măsurate separat și nu sunt considerate rezultate corecte cu date.

### 1.2. Disponibilitatea (Availability)

Sistemul este considerat disponibil dacă utilizatorii autentificați pot accesa funcționalitățile principale, iar răspunsurile sunt corecte și respectă limitele stabilite.

Programul normal al bursei Nasdaq este între 09:30 și 16:00, ora New York.

Pentru estimare considerăm o perioadă de 30 de zile, dintre care 22 sunt zile bursiere complete.

| Indicator | În timpul programului bursei | În afara programului |
|---|---:|---:|
| Disponibilitate dorită | 99,9% | 99% |
| Număr de ore | 22 × 6,5 = 143 | 720 - 143 = 577 |
| Indisponibilitate permisă | 143 × 0,001 = 0,143 ore | 577 × 0,01 = 5,77 ore |
| Indisponibilitate în minute | 8,58 minute | 346,2 minute |

Formula utilizată:

    Indisponibilitate = Timp total × (1 - Disponibilitate)

Disponibilitatea trebuie să fie mai ridicată în timpul programului bursei, deoarece atunci utilizatorii urmăresc mai frecvent prețurile.

Disponibilitatea se măsoară separat pentru cele două intervale, pe parcursul a 30 de zile.

### 1.3. Consistența (Consistency)

În timpul programului bursei:

- Întârzierea normală a datelor furnizorului este de aproximativ 15 minute.
- Prețurile cu o vechime de maximum 20 de minute sunt acceptate și afișate cu momentul furnizării.
- Prețurile mai vechi de 20 de minute, dar de maximum 30 de minute, sunt marcate ca neactualizate.
- Prețurile mai vechi de 30 de minute sunt considerate indisponibile.
- Un preț lipsă nu este înlocuit cu valoarea zero.

În afara programului bursei se afișează ultimul preț valid de închidere, împreună cu data și mențiunea că piața este închisă. Dacă prețul ultimei sesiuni lipsește, datele sunt considerate indisponibile.

Pentru lista personală (Watchlist):

- După confirmarea unei modificări, următoarea citire efectuată de același utilizator trebuie să reflecte modificarea în 100% dintre cazuri.
- Accesul la lista altui utilizator nu este permis.

### 1.4. Capacitatea de procesare (Throughput)

Sistemul trebuie să poată procesa solicitările de citire fără depășirea limitelor de latență.

Pentru cele trei scenarii analizate, capacitatea necesară la deschiderea bursei este:

| Utilizatori simultani | Capacitate necesară |
|---:|---:|
| 300 | 103 RPS |
| 3 000 | 1 030 RPS |
| 30 000 | 10 296 RPS |

Țintele includ o rezervă de capacitate de 10%.

## 2. Estimarea RPS în condiții normale

RPS (Requests Per Second) reprezintă numărul de solicitări efectuate într-o secundă.

### Formula de calcul

    RPS = Număr utilizatori × Proporție × Acțiuni / Secunde

### Comportamentul utilizatorilor

| Operație | Comportament |
|---|---|
| Overview – prezentare generală | 70% actualizează o dată la 30 secunde |
| Filter – filtrare | 50% filtrează de 3 ori pe minut |
| Stock price – preț | 20% solicită prețul o dată pe secundă |
| History – istoric | 20% consultă istoricul o dată la 5 minute |
| Watchlist – lista personală | 60% actualizează lista o dată pe minut |
| Search – căutare | 10% caută de 3 ori pe minut |

### Calculele RPS

Toate rezultatele din tabel sunt exprimate în solicitări pe secundă.

| Operație | 300 utilizatori | 3 000 utilizatori | 30 000 utilizatori |
|---|---|---|---|
| Overview | 300 × 0,7 / 30 = 7 | 3000 × 0,7 / 30 = 70 | 30000 × 0,7 / 30 = 700 |
| Filter | 300 × 0,5 × 3 / 60 = 7,5 | 3000 × 0,5 × 3 / 60 = 75 | 30000 × 0,5 × 3 / 60 = 750 |
| Stock price | 300 × 0,2 / 1 = 60 | 3000 × 0,2 / 1 = 600 | 30000 × 0,2 / 1 = 6000 |
| History | 300 × 0,2 / 300 = 0,2 | 3000 × 0,2 / 300 = 2 | 30000 × 0,2 / 300 = 20 |
| Watchlist | 300 × 0,6 / 60 = 3 | 3000 × 0,6 / 60 = 30 | 30000 × 0,6 / 60 = 300 |
| Search | 300 × 0,1 × 3 / 60 = 1,5 | 3000 × 0,1 × 3 / 60 = 15 | 30000 × 0,1 × 3 / 60 = 150 |
| **Total RPS** | **79,2** | **792** | **7920** |

### Exemplu de calcul

Pentru 3 000 de utilizatori, 20% solicită prețul unei acțiuni o dată pe secundă.

    RPS = 3000 × 0,20 / 1
    RPS = 600 solicitări/secundă

Operația Stock price generează cel mai mare număr de solicitări.

## 3. Estimarea RPS la deschiderea bursei

La deschiderea bursei:

- 30% dintre utilizatori actualizează prezentarea generală în 10 secunde.
- 60% dintre acești utilizatori actualizează și lista personală.
- Solicitările suplimentare se adaugă traficului normal.
- Se adaugă o rezervă de capacitate de 10%.
- Se rotunjește în sus doar rezultatul final.

### Formule

    Overview suplimentar = N × 0,30 / 10

    Watchlist suplimentar = N × 0,30 × 0,60 / 10

    Subtotal = RPS normal + Overview suplimentar
               + Watchlist suplimentar

    Rezervă = Subtotal × 0,10

    Capacitate finală = Rotunjire în sus(Subtotal + Rezervă)

### Calcule

| Indicator | 300 utilizatori | 3 000 utilizatori | 30 000 utilizatori |
|---|---:|---:|---:|
| Trafic normal | 79,2 | 792 | 7920 |
| Overview suplimentar | 300 × 0,3 / 10 = 9 | 3000 × 0,3 / 10 = 90 | 30000 × 0,3 / 10 = 900 |
| Watchlist suplimentar | 300 × 0,3 × 0,6 / 10 = 5,4 | 3000 × 0,3 × 0,6 / 10 = 54 | 30000 × 0,3 × 0,6 / 10 = 540 |
| Subtotal | 93,6 | 936 | 9360 |
| Rezervă de 10% | 9,36 | 93,6 | 936 |
| Total înainte de rotunjire | 102,96 | 1029,6 | 10296 |
| **Capacitate finală (RPS)** | **103** | **1030** | **10296** |

### Compararea rezultatelor

| Utilizatori | RPS normal | RPS la deschiderea bursei, cu rezervă |
|---:|---:|---:|
| 300 | 79,2 | 103 |
| 3 000 | 792 | 1030 |
| 30 000 | 7920 | 10296 |

Aceste valori reprezintă solicitările către Dashboard, nu către furnizorul extern.

O solicitare a utilizatorului nu generează obligatoriu o solicitare către furnizorul de date. Traficul furnizorului necesită o estimare separată.

## 4. Estimarea spațiului de stocare

### 4.1. Definirea unei acțiuni (Stock)

O acțiune reprezintă o parte din dreptul de proprietate asupra unei companii.

Pentru prima versiune a produsului am ales următoarele limite:

| Caracteristică | Decizie |
|---|---|
| Piață | Statele Unite ale Americii |
| Bursă | Nasdaq |
| Instrumente acceptate | Acțiuni ordinare |
| Instrumente excluse | Acțiuni preferențiale, ADR-uri, ETF-uri și fonduri |
| Acțiuni inactive sau delistate | Nu sunt disponibile pentru monitorizare |
| Monedă | USD |
| Număr estimat de acțiuni | Aproximativ 100 |

Am ales Nasdaq pentru a limita volumul de date și a simplifica prima versiune a produsului.

Indicele Nasdaq-100 urmărește aproximativ 100 de companii. La data consultării, pagina oficială indică 101 instrumente, deoarece o companie poate avea mai multe clase de acțiuni.

Pentru calcule folosesc un catalog estimativ de 100 de acțiuni ordinare selectate dintre instrumentele eligibile. Acesta este un volum de proiectare, nu numărul exact de instrumente eligibile din indice.

Filtrarea după bursă rămâne disponibilă, dar în prima versiune există doar opțiunea Nasdaq.

### Surse

- [Investor.gov – Definiția acțiunilor](https://www.investor.gov/introduction-investing/investing-basics/investment-products/stocks)
- [Nasdaq-100 – Numărul instrumentelor](https://indexes.nasdaq.com/index/overview/NDX)
- [Nasdaq-100 – Metodologia de selecție](https://beta.indexes.nasdaq.com/docs/methodology_NDX.pdf)

Data consultării: 04.12.2026.

### 4.2. Datele sincronizate

| Set de date | Câmpuri păstrate | Scop |
|---|---|---|
| Date despre acțiuni | ID, simbol, denumire, bursă, monedă, statut | Căutare, filtrare și identificare |
| Ultimul preț | ID acțiune, preț, momentul furnizării | Afișarea prețului disponibil |
| Istoricul prețurilor | ID acțiune, dată, preț de închidere | Graficul evoluției prețurilor |

### Frecvența sincronizării

- Datele de identificare: o dată pe zi.
- Ultimele prețuri: o dată pe minut, în timpul programului bursei.
- Istoricul: o dată după încheierea fiecărei sesiuni bursiere, când datele finale sunt disponibile.
- Perioada de păstrare a istoricului: 365 de zile calendaristice.

Se păstrează un singur preț de închidere pentru fiecare acțiune și fiecare zi bursieră.

Aceste frecvențe sunt ipoteze de proiectare.

### 4.3. Estimarea dimensiunii unei înregistrări

Exemplu de date pentru o acțiune:

    ID: 1
    Simbol: AAPL
    Denumire: Apple Inc.
    Bursa: NASDAQ
    Moneda: USD
    Statut: Activ

Dimensiuni medii estimate pentru datele brute:

| Câmp | Dimensiune |
|---|---:|
| ID | 4 bytes |
| Simbol | 10 bytes |
| Denumire | 60 bytes |
| Bursă | 10 bytes |
| Monedă | 3 bytes |
| Statut | 1 byte |
| **Total** | **88 bytes** |

Exemplu pentru ultimul preț:

    ID acțiune: 1
    Preț: 200,50 USD
    Momentul furnizării: 04.12.2026 10:00

| Câmp | Dimensiune |
|---|---:|
| ID acțiune | 4 bytes |
| Preț | 8 bytes |
| Momentul furnizării | 8 bytes |
| **Total** | **20 bytes** |

Exemplu pentru istoricul prețurilor:

    ID acțiune: 1
    Data: 03.12.2026
    Preț de închidere: 198,50 USD

| Câmp | Dimensiune |
|---|---:|
| ID acțiune | 4 bytes |
| Data | 4 bytes |
| Preț de închidere | 8 bytes |
| **Total** | **16 bytes** |

Prețurile din exemple sunt fictive și sunt utilizate doar pentru estimarea dimensiunii.

### 4.4. Calcularea spațiului de stocare

Formule:

    Spațiu brut = Număr înregistrări × Bytes per înregistrare

    Număr înregistrări istorice =
    Număr acțiuni × Puncte pe zi × Zile bursiere păstrate

Ipoteze:

- 100 de acțiuni.
- 252 de zile bursiere într-un an.
- Un punct istoric pe zi bursieră.
- La lansare se importă istoricul ultimelor 30 de zile calendaristice, estimat la 22 de zile bursiere.
- Ultimul preț este înlocuit la fiecare actualizare.

### Stocarea inițială

| Set de date | Decizie și păstrare | Număr înregistrări | Bytes/înregistrare | Spațiu brut |
|---|---|---:|---:|---:|
| Date despre acțiuni | Catalog activ | 100 | 88 | 8800 B |
| Ultimele prețuri | Un preț per acțiune | 100 | 20 | 2000 B |
| Istoric | 22 zile bursiere | 100 × 1 × 22 = 2200 | 16 | 35200 B |
| Alte date financiare | Nu sunt necesare | 0 | 0 | 0 B |
| **Total** | | **2400** | | **46000 B** |

    46000 / 1000 = 46 KB

Spațiul inițial necesar este de aproximativ 46 KB.

### Creșterea zilnică

În fiecare zi bursieră se adaugă 100 de înregistrări istorice.

    100 × 16 = 1600 bytes/zi bursieră

    1600 / 1000 = 1,6 KB/zi bursieră

În zilele fără tranzacționare nu se adaugă puncte istorice.

Datele despre acțiuni și ultimele prețuri sunt actualizate prin înlocuire, fără acumularea versiunilor anterioare.

### Stocarea după un an

| Set de date | Decizie și păstrare | Număr înregistrări | Bytes/înregistrare | Spațiu brut |
|---|---|---:|---:|---:|
| Date despre acțiuni | Catalog activ | 100 | 88 | 8800 B |
| Ultimele prețuri | Un preț per acțiune | 100 | 20 | 2000 B |
| Istoric | 252 zile bursiere | 100 × 1 × 252 = 25200 | 16 | 403200 B |
| Alte date financiare | Nu sunt necesare | 0 | 0 | 0 B |
| **Total** | | **25400** | | **414000 B** |

    414000 / 1000 = 414 KB

    414000 / 1000000 = 0,414 MB

După atingerea perioadei de păstrare de 365 de zile calendaristice, datele istorice mai vechi sunt eliminate.

### Rezumatul stocării

| Perioadă | Spațiu brut estimat |
|---|---:|
| La lansare | 46 KB |
| Creștere într-o zi bursieră | 1,6 KB |
| După un an | 414 KB |

Estimarea include doar datele financiare brute, fără indexuri, copii de rezervă, datele conturilor și listele personale ale utilizatorilor.

Unitățile utilizate sunt: 1 KB = 1000 bytes și 1 MB = 1000000 bytes.

## 5. Identificarea problemelor potențiale (Bottlenecks)

| Calitate | Problemă potențială | Dovezi din laborator | Efect posibil | Ce trebuie măsurat |
|---|---|---|---|---|
| Latență | Citirea frecventă a prețurilor | 600 RPS pentru 3000 de utilizatori | Depășirea timpului de răspuns de 500 ms | Latența p95 pentru Stock price |
| Consistență | Întârzierea sincronizării prețurilor sau a modificărilor Watchlist | Furnizorul are o întârziere de aproximativ 15 minute, iar lista trebuie actualizată imediat după modificare | Date neactualizate sau afișarea unei liste vechi | Vechimea prețurilor și rezultatul citirii după modificarea listei |
| Throughput | Numărul mare de solicitări la deschiderea bursei | Capacitate necesară de 10296 RPS pentru 30000 de utilizatori | Supraîncărcarea sistemului și solicitări respinse | RPS procesat, latența și rata erorilor |
| Disponibilitate | Indisponibilitatea furnizorului de date | Dashboard-ul depinde de Market Data Provider | Prețurile devin indisponibile după depășirea limitei acceptate | Durata întreruperilor și disponibilitatea în cele două intervale |

Aceste probleme sunt ipoteze. Pentru a confirma existența lor sunt necesare teste de performanță și măsurători reale.

## Concluzie

În acest laborator am stabilit cerințele de calitate și am estimat solicitările pentru trei categorii de utilizatori.

Pentru 3000 de utilizatori, sistemul trebuie să proceseze 792 RPS în condiții normale și 1030 RPS la deschiderea bursei, inclusiv rezerva de capacitate.

Spațiul brut estimat pentru datele financiare păstrate timp de un an este de 414 KB.

## Checklist

- [x] Cerințe măsurabile pentru cele patru caracteristici de calitate.
- [x] Disponibilitate calculată separat pentru cele două intervale.
- [x] RPS normal calculat pentru toate cele trei scenarii.
- [x] RPS la deschiderea bursei calculat cu rezervă de 10%.
- [x] Definirea și cercetarea acțiunilor acceptate.
- [x] Estimarea stocării inițiale, zilnice și anuale.
- [x] Formule, unități și ipoteze prezentate.
- [x] Identificarea problemelor potențiale pentru fiecare caracteristică de calitate.
