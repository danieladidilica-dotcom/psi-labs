# Laboratorul nr. 3 – Proiectarea arhitecturii sistemului

**Disciplina:** Proiectarea Sistemelor Informatice  
**Studenta:** Didilica Daniela  
**Grupa:** InfA-241  
**Tema:** Personal Investment Dashboard

## Scopul lucrării

Proiectarea arhitecturii sistemului prin utilizarea diagramelor C4 și verificarea funcționării acestuia prin diagrame de secvență.

## Cerințe preluate din laboratorul nr. 2

| Indicator | Valoare |
|---|---:|
| Utilizatori simultani | 3000 |
| Trafic normal | 792 RPS |
| Capacitate la deschiderea bursei | 1030 RPS |
| Solicitări pentru prețuri | 600 RPS |
| Latența generală p95 | Maximum 2 secunde |
| Latența prețurilor p95 | Maximum 500 ms |
| Disponibilitate în timpul bursei | 99,9% |
| Disponibilitate în afara programului | 99% |
| Întârzierea normală a datelor | 15 minute |
| Vechimea maximă acceptată | 30 minute |

Se păstrează funcționalitățile și limitele stabilite în laboratoarele anterioare.

## 1. Diagrama System Context

Diagrama prezintă sistemul în raport cu utilizatorul și furnizorul extern de date financiare, fără a prezenta structura internă.

```mermaid
flowchart TD
    U["Utilizator<br/>[Persoană]"]
    D["Personal Investment Dashboard<br/>[Sistem informatic]"]
    M["Market Data Provider<br/>[Sistem extern]"]

    U -->|"Consultă acțiuni și gestionează Watchlist"| D
    D -->|"Solicită date financiare"| M
    M -->|"Furnizează prețuri și istoric"| D

    style U fill:#08427b,color:#ffffff
    style D fill:#1168bd,color:#ffffff
    style M fill:#666666,color:#ffffff
```

| Element | Responsabilitate |
|---|---|
| Utilizator | Consultă acțiunile și gestionează lista personală. |
| Personal Investment Dashboard | Prelucrează solicitările și prezintă informațiile. |
| Market Data Provider | Furnizează datele financiare. |

## 2. Diagrama Container

Sistemul este împărțit în patru containere, fiecare având o responsabilitate principală.

```mermaid
flowchart TD
    U["Utilizator"]
    P["Market Data Provider"]

    subgraph SYS["Personal Investment Dashboard"]
        A["Dashboard Application"]
        C["Market Data Collector"]
        M[("Market Data Store")]
        W[("User Data Store")]

        A -->|"Citește date financiare"| M
        A -->|"Citește și modifică date personale"| W
        C -->|"Salvează date validate"| M
    end

    U -->|"Utilizează aplicația"| A
    C -->|"Solicită date"| P
    P -->|"Returnează date"| C

    style U fill:#08427b,color:#ffffff
    style P fill:#666666,color:#ffffff
    style A fill:#1168bd,color:#ffffff
    style C fill:#1168bd,color:#ffffff
    style M fill:#2874a6,color:#ffffff
    style W fill:#2874a6,color:#ffffff
```

### Responsabilitățile containerelor

| Container | Tip | Responsabilitate |
|---|---|---|
| Dashboard Application | Aplicație | Prelucrează solicitările utilizatorilor. |
| Market Data Collector | Aplicație | Sincronizează și validează datele financiare. |
| Market Data Store | Depozit de date | Păstrează acțiunile, prețurile și istoricul. |
| User Data Store | Depozit de date | Păstrează conturile și listele personale. |

### Justificarea arhitecturii

Am separat colectarea datelor financiare de solicitările utilizatorilor pentru ca fiecare citire să nu depindă direct de furnizorul extern.

Datele financiare și cele personale sunt păstrate separat, deoarece au cerințe diferite de acces și actualizare.

Nu sunt necesare alte aplicații în această etapă.

## 3. Diagrama Component

Diagrama prezintă doar componentele interne ale Dashboard Application.

```mermaid
flowchart TD
    U["Utilizator"]

    subgraph APP["Dashboard Application"]
        R["Request Handler"]
        A["Auth Service"]
        S["Stock Service"]
        W["Watchlist Service"]

        R -->|"Verifică identitatea"| A
        R -->|"Solicită date financiare"| S
        R -->|"Solicită operații Watchlist"| W
    end

    M[("Market Data Store")]
    D[("User Data Store")]

    U -->|"Trimite solicitări"| R
    A -->|"Verifică datele contului"| D
    S -->|"Citește acțiuni și prețuri"| M
    W -->|"Verifică acțiunea"| M
    W -->|"Citește și modifică lista"| D

    style U fill:#08427b,color:#ffffff
    style R fill:#1168bd,color:#ffffff
    style A fill:#1168bd,color:#ffffff
    style S fill:#1168bd,color:#ffffff
    style W fill:#1168bd,color:#ffffff
    style M fill:#666666,color:#ffffff
    style D fill:#666666,color:#ffffff
```

### Responsabilitățile componentelor

| Componentă | Responsabilitate |
|---|---|
| Request Handler | Primește solicitările, verifică datele de intrare și transmite rezultatul. |
| Auth Service | Verifică identitatea utilizatorului. |
| Stock Service | Gestionează căutarea, filtrarea, prețurile și istoricul acțiunilor. |
| Watchlist Service | Verifică permisiunile și gestionează lista personală. |

Componentele fac parte din aceeași aplicație și nu sunt aplicații independente.

Market Data Collector nu apare în această diagramă deoarece nu comunică direct cu componentele Dashboard Application. Comunicarea se realizează prin Market Data Store.

## 4. Diagrame de secvență

### A. Sincronizarea datelor financiare

Market Data Collector preia periodic datele de la furnizor, le validează și salvează doar datele acceptate.

```mermaid
sequenceDiagram
    participant C as Market Data Collector
    participant P as Market Data Provider
    participant M as Market Data Store

    Note over C: Pornește sincronizarea programată
    C->>P: Solicită date cu cheia serverului

    alt Furnizorul răspunde
        P-->>C: Returnează date financiare
        C->>C: Verifică simbolul, prețul și data

        alt Date valide
            C->>M: Salvează datele validate

            alt Salvare reușită
                M-->>C: Confirmă salvarea
                Note over C,M: Date disponibile pentru citiri
            else Eroare de stocare
                M-->>C: Salvare eșuată
                Note over C,M: Se păstrează datele anterioare
            end

        else Date invalide
            C->>C: Respinge datele invalide
            Note over C,M: Datele anterioare rămân
        end

    else Limită de solicitări
        P-->>C: Limită depășită
        C->>C: Amână următoarea încercare

    else Timeout sau indisponibilitate
        C->>C: Înregistrează eroarea
        C->>C: Reîncearcă ulterior
    end
```

#### Ipoteze și reguli

- Prețurile sunt sincronizate o dată pe minut în timpul programului bursei.
- Catalogul acțiunilor este sincronizat zilnic.
- Istoricul este actualizat după încheierea sesiunii bursiere.
- Cheia de acces la furnizor este păstrată pe server, în Market Data Collector.
- Sunt verificate simbolul, moneda, prețul pozitiv și momentul furnizării.
- Datele mai vechi nu înlocuiesc datele mai recente.
- Datele devin disponibile doar după confirmarea salvării.
- Dacă sincronizarea eșuează, ultimele date valide sunt păstrate.
- Dacă furnizorul impune o limită, următoarea încercare respectă timpul de așteptare indicat.

Datele păstrate anterior sunt afișate numai dacă respectă regulile de vechime stabilite în laboratorul nr. 2.

### B. Citirea prețului unei acțiuni

Utilizatorul solicită prețul unei acțiuni. Aplicația verifică identitatea și citește datele deja sincronizate.

```mermaid
sequenceDiagram
    actor U as Utilizator
    participant R as Request Handler
    participant A as Auth Service
    participant S as Stock Service
    participant D as User Data Store
    participant M as Market Data Store

    U->>R: Solicită prețul unei acțiuni
    R->>A: Verifică identitatea
    A->>D: Verifică sesiunea
    D-->>A: Rezultatul verificării
    A-->>R: Identitate validă sau invalidă

    alt Identitate invalidă
        R-->>U: Autentificare necesară

    else Identitate validă
        R->>R: Verifică simbolul introdus

        alt Simbol invalid
            R-->>U: Simbol invalid

        else Simbol valid
            R->>S: Solicită prețul
            S->>M: Citește prețul și data

            alt Eroare de stocare
                M-->>S: Eroare
                S-->>R: Date indisponibile

            else Acțiune nesuportată
                M-->>S: Acțiune inexistentă
                S-->>R: Acțiune nesuportată

            else Preț lipsă
                M-->>S: Preț inexistent
                S-->>R: Preț indisponibil

            else Preț disponibil
                M-->>S: Preț și momentul furnizării
                S->>S: Verifică vechimea datelor

                alt Vechime peste 30 minute
                    S-->>R: Preț indisponibil
                else Vechime între 20 și 30 minute
                    S-->>R: Preț cu avertizare
                else Vechime de maximum 20 minute
                    S-->>R: Preț și momentul furnizării
                end
            end

            R-->>U: Afișează rezultatul
        end
    end
```

#### Ipoteze și reguli

- Utilizatorul trebuie să fie autentificat.
- Diagrama prezintă citirea în timpul programului bursei.
- Prețul lipsă nu este înlocuit cu zero.
- Prețurile cu vechime de maximum 20 de minute sunt acceptate.
- Prețurile mai vechi de 20 de minute și de maximum 30 de minute sunt marcate ca neactualizate.
- Prețurile mai vechi de 30 de minute sunt indisponibile.
- În afara programului se afișează ultimul preț valid de închidere.
- Ținta p95 pentru citirea prețului este de maximum 500 ms.
- La limita de 2 secunde se returnează un mesaj de indisponibilitate.

Citirea prețului nu generează o solicitare nouă către Market Data Provider. Datele sunt citite din Market Data Store.

### C. Modificarea listei personale (Watchlist)

Utilizatorul poate adăuga sau elimina o acțiune doar din propria listă personală.

```mermaid
sequenceDiagram
    actor U as Utilizator
    participant R as Request Handler
    participant A as Auth Service
    participant W as Watchlist Service
    participant M as Market Data Store
    participant D as User Data Store

    U->>R: Adaugă sau elimină o acțiune
    R->>A: Verifică identitatea
    A->>D: Verifică sesiunea
    D-->>A: Rezultatul verificării
    A-->>R: Identitate validă sau invalidă

    alt Identitate invalidă
        R-->>U: Autentificare necesară

    else Identitate validă
        R->>R: Verifică simbolul și operația

        alt Date de intrare invalide
            R-->>U: Solicitare invalidă

        else Date de intrare valide
            R->>W: Transmite operația și identitatea
            W->>W: Verifică proprietarul listei

            alt Acces neautorizat
                W-->>R: Acces interzis
                R-->>U: Operație respinsă

            else Acces autorizat
                W->>M: Verifică acțiunea

                alt Eroare la verificare
                    M-->>W: Date indisponibile
                    W-->>R: Operație indisponibilă
                    R-->>U: Încearcă mai târziu

                else Acțiune nesuportată
                    M-->>W: Acțiune inexistentă
                    W-->>R: Operație respinsă
                    R-->>U: Acțiune nesuportată

                else Acțiune acceptată
                    M-->>W: Acțiune validă
                    W->>D: Salvează modificarea

                    alt Salvare reușită
                        D-->>W: Confirmă modificarea
                        Note over W,D: Punctul de confirmare a succesului
                        W-->>R: Operație reușită
                        R-->>U: Lista a fost actualizată

                    else Eroare de stocare
                        D-->>W: Salvare neconfirmată
                        W-->>R: Modificare neconfirmată
                        R-->>U: Operația nu a putut fi confirmată
                    end
                end
            end
        end
    end
```

#### Ipoteze și reguli

- Identitatea utilizatorului este stabilită pe baza sesiunii verificate.
- Proprietarul listei este verificat înainte de modificare.
- Adăugarea repetată a aceleiași acțiuni nu creează duplicate.
- Eliminarea unei acțiuni deja absente nu modifică lista.
- Salvarea modificării este atomică.
- Succesul este comunicat doar după confirmarea salvării.
- În cazul unei erori, aplicația nu raportează un succes neconfirmat.
- Următoarea citire efectuată de același utilizator trebuie să reflecte modificarea confirmată.

Lista personală este citită din User Data Store, după verificarea identității și a dreptului de acces.

## 5. Verificarea arhitecturii

| Cerință | Soluție propusă |
|---|---|
| Citirea rapidă a prețurilor | Citirea datelor deja sincronizate. |
| Protejarea datelor personale | Autentificare și verificarea permisiunilor. |
| Consistența listei personale | Confirmarea salvării înainte de raportarea succesului. |
| Date financiare corecte | Validarea datelor înainte de salvare. |
| Indisponibilitatea furnizorului | Păstrarea ultimelor date valide. |
| Separarea solicitărilor | Colectarea datelor independent de citirile utilizatorilor. |

Arhitectura propusă trebuie verificată ulterior prin teste de performanță pentru a confirma că respectă valorile RPS, latența și disponibilitatea din laboratorul nr. 2.

## Concluzie

În acest laborator am realizat trei diagrame de arhitectură și trei diagrame de secvență.

Am separat colectarea datelor financiare de solicitările utilizatorilor și am stabilit modul de gestionare a datelor personale, a erorilor și a situațiilor de indisponibilitate.

Arhitectura este simplă și poate fi extinsă ulterior.

## Surse

- [Lecture 4 – Architecture Decomposition and Data Flows](https://github.com/metreniuk/system-design-labs/blob/main/lectures/lecture-04-architecture-decomposition-and-data-flows.md)
- [C4 Model](https://c4model.com/)
- [Mermaid Documentation](https://mermaid.js.org/)
- [Laboratorul nr. 1](./lab1.md)
- [Laboratorul nr. 2](./lab2.md)
