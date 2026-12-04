# Laboratorul nr. 1 – Definirea produsului inițial

**Disciplina:** Proiectarea Sistemelor Informatice  
**Studenta:** Didilica Daniela  
**Grupa:** InfA-241  
**Tema:** Personal Investment Dashboard

## 1. Cercetarea produselor existente

### Întrebarea de cercetare

Cum ajută produsele existente utilizatorii să urmărească informațiile despre piața financiară și ce funcționalități putem prelua în prima versiune a produsului?

| Produs | Utilizator și scop | Funcționalități pe care le putem prelua |
|---|---|---|
| Google Finance | Persoane care doresc să urmărească evoluția acțiunilor. | Căutarea acțiunilor, afișarea prețurilor și a graficelor. |
| TradingView | Investitori care urmăresc și analizează piața financiară. | Lista personală de acțiuni (Watchlist) și filtrarea acțiunilor. |

### Surse

- [Google Finance](https://www.google.com/finance/)
- [Google Finance – urmărirea acțiunilor](https://support.google.com/websearch/answer/7579076)
- [TradingView – Watchlist](https://www.tradingview.com/support/solutions/43000745825-mastering-the-tradingview-watchlists/)
- [TradingView – filtrarea acțiunilor](https://www.tradingview.com/support/solutions/43000724549-how-to-scan-watchlist-or-flagged-list/)

### Concluzie

În urma cercetării, am ales să păstrez funcționalitățile de bază: căutarea acțiunilor, afișarea prețurilor, istoricul și lista personală. Prima versiune va fi destinată monitorizării, fără tranzacții sau analiză financiară avansată.

## 2. Părțile interesate și actorii

### Identificarea părților interesate

| Parte interesată | Motivație | Influență | Motiv |
|---|---|---|---|
| Utilizatorul | Ridicată | Scăzută | Dorește să urmărească acțiunile care îl interesează. |
| Proprietarul produsului | Ridicată | Ridicată | Decide scopul și funcționalitățile produsului. |
| Furnizorul de date financiare | Scăzută | Ridicată | Disponibilitatea produsului depinde de datele furnizate. |
| Echipa de dezvoltare | Ridicată | Ridicată | Este responsabilă de realizarea produsului. |

### Matricea motivație – influență

| Motivație | Influență scăzută | Influență ridicată |
|---|---|---|
| Ridicată | Utilizatorul | Proprietarul produsului, echipa de dezvoltare |
| Scăzută | — | Furnizorul de date financiare |

### Clasificarea actorilor

| Participant | Clasificare |
|---|---|
| Utilizatorul (User) | Actor uman direct |
| Sistemul furnizorului de date (Market Data Provider) | Sistem extern |
| Proprietarul produsului | Parte interesată |
| Echipa de dezvoltare | Parte interesată |
| Organizația furnizoare de date | Parte interesată |

Doar utilizatorul și sistemul furnizorului de date interacționează direct cu produsul.

Metoda utilizată: [Stakeholder Mapping Guide](https://analysisfunction.civilservice.gov.uk/policy-store/stakeholder-mapping/).

## 3. Promisiunea și scopul produsului

### Promisiunea produsului

Personal Investment Dashboard ajută investitorii începători să urmărească informațiile despre acțiuni într-un singur loc, pentru a înțelege mai ușor evoluția acestora.

### Obiective (Goals)

1. Utilizatorul poate căuta și filtra acțiunile disponibile.
2. Utilizatorul poate vedea ultimul preț disponibil al unei acțiuni.
3. Utilizatorul poate consulta istoricul prețurilor.
4. Utilizatorul poate adăuga și elimina acțiuni din lista personală.
5. Utilizatorul își poate accesa în siguranță lista personală prin autentificare.

### Non-obiective (Non-goals)

1. Cumpărarea și vânzarea acțiunilor.
2. Oferirea recomandărilor personalizate de investiții.
3. Calcularea automată a profitului și a pierderilor din investiții.

## 4. Cerințe funcționale

### DASH-1 – Autentificarea utilizatorului

**Scopul actorului:** Accesarea contului personal.

**User Story:**  
Ca utilizator, vreau să mă autentific, pentru a avea acces la informațiile mele personale.

**Criterii de finalizare (Definition of Done):**

- Datele de autentificare corecte permit accesul în cont.
- Datele incorecte generează un mesaj de eroare.
- Utilizatorul neautentificat nu poate accesa lista personală.

### DASH-2 – Căutarea și filtrarea acțiunilor

**Scopul actorului:** Găsirea rapidă a acțiunilor dorite.

**User Story:**  
Ca utilizator, vreau să caut și să filtrez acțiunile, pentru a găsi companiile care mă interesează.

**Criterii de finalizare:**

- Acțiunile pot fi căutate după denumire sau simbol.
- Acțiunile pot fi filtrate după piața bursieră.
- Dacă nu există rezultate, este afișat un mesaj corespunzător.

### DASH-3 – Vizualizarea prețului unei acțiuni

**Scopul actorului:** Aflarea ultimului preț disponibil.

**User Story:**  
Ca utilizator, vreau să văd prețul unei acțiuni, pentru a urmări valoarea acesteia.

**Criterii de finalizare:**

- Sunt afișate ultimul preț disponibil, moneda și momentul actualizării.
- Datele întârziate sunt marcate corespunzător.
- Datele expirate sunt marcate ca neactualizate.
- Dacă prețul lipsește sau este invalid, este afișat mesajul „Date indisponibile”.

### DASH-4 – Vizualizarea istoricului prețurilor

**Scopul actorului:** Înțelegerea evoluției unei acțiuni.

**User Story:**  
Ca utilizator, vreau să consult istoricul prețurilor, pentru a observa creșterile și scăderile valorii unei acțiuni.

**Criterii de finalizare:**

- Este afișată evoluția prețului sub formă de grafic.
- Utilizatorul poate selecta perioada de 7 sau 30 de zile.
- Dacă istoricul lipsește sau perioada nu este disponibilă, utilizatorul este informat.

### DASH-5 – Gestionarea listei personale (Watchlist)

**Scopul actorului:** Urmărirea acțiunilor preferate.

**User Story:**  
Ca utilizator, vreau să gestionez o listă personală de acțiuni, pentru a le găsi mai ușor ulterior.

**Criterii de finalizare:**

- Utilizatorul poate adăuga și elimina acțiuni din listă.
- Aceeași acțiune nu poate fi adăugată de două ori.
- Lista este păstrată după deconectare.
- Utilizatorul nu poate accesa lista altui utilizator.

## 5. Diagrama C4 System Context

### Limitele sistemului

Personal Investment Dashboard este responsabil de:

- Autentificarea utilizatorilor.
- Căutarea și filtrarea acțiunilor.
- Prezentarea prețurilor și a istoricului.
- Gestionarea listei personale.
- Informarea utilizatorului despre disponibilitatea datelor.

Furnizarea datelor financiare este responsabilitatea unui sistem extern. Tranzacțiile financiare nu fac parte din produs.

### Diagrama de context

```mermaid
flowchart LR
    U["Utilizator<br/>[Person]<br/>Investitor individual"]
    D["Personal Investment Dashboard<br/>[Software System]<br/>Monitorizarea actiunilor"]
    M["Market Data Provider<br/>[External Software System]<br/>Furnizor de date financiare"]

    U -->|"Se autentifica, cauta actiuni si gestioneaza Watchlist"| D
    D -->|"Afiseaza preturi, istoric si lista personala"| U
    D -->|"Solicita date despre actiuni"| M
    M -->|"Furnizeaza preturi si date istorice"| D

    style U fill:#08427b,color:#ffffff,stroke:#052e56
    style D fill:#1168bd,color:#ffffff,stroke:#08427b
    style M fill:#666666,color:#ffffff,stroke:#444444
```

### Dependența de sistemul extern

| Element | Descriere |
|---|---|
| Sistem extern | Market Data Provider |
| Responsabilitatea Dashboard-ului | Prezentarea informațiilor despre acțiuni. |
| Rezultatul furnizat | Prețuri, simboluri, monede, momente de actualizare și date istorice. |
| Date lipsă sau invalide | Se afișează mesajul „Date indisponibile”. |
| Date întârziate | Se afișează ultimul preț disponibil și momentul actualizării. |
| Date expirate | Prețul este marcat ca neactualizat. |
| Acțiune nesuportată | Utilizatorul este informat că acțiunea nu este disponibilă. |

Furnizorul răspunde de datele sursă, iar Dashboard-ul răspunde de prezentarea corectă și clară a acestora.

### Surse metodologice

- [Agile Alliance – User Stories](https://agilealliance.org/glossary/user-stories/)
- [C4 Model – System Context](https://c4model.com/diagrams/system-context)

## Concluzie

În acest laborator am definit scopul produsului, actorii, cerințele funcționale și limitele sistemului. Personal Investment Dashboard va permite monitorizarea simplă a acțiunilor, fără efectuarea tranzacțiilor financiare.

## Checklist

- [x] Două produse existente analizate.
- [x] Surse pentru funcționalitățile selectate.
- [x] Decizii privind scopul produsului.
- [x] Matricea motivație – influență.
- [x] Clasificarea actorilor și a părților interesate.
- [x] Promisiunea produsului.
- [x] Cinci obiective și trei non-obiective.
- [x] Cinci User Stories.
- [x] Criterii de finalizare pentru fiecare cerință.
- [x] Tratarea rezultatelor alternative.
- [x] Tratarea datelor indisponibile și neactualizate.
- [x] Diagrama C4 System Context.
