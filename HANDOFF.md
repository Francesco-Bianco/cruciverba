# Cruciverba — passaggio di consegne a Claude Code

Questo file riassume la chat in cui il gioco è stato costruito. Il proprietario scrive in italiano: rispondigli in italiano.

## Cosa è
Una web app a file unico (`site/index.html`, ~1,7 MB) per giocare a cruciverba in italiano, pensata per iPhone e usata offline (PWA: `sw.js`, `manifest.webmanifest`, icone). Pubblicata su GitHub Pages: https://francesco-bianco.github.io/cruciverba/ (repository `Francesco-Bianco/cruciverba`, ramo `main`, radice). Uso personale.

## Struttura del repository
Nel repository i file del sito (`site/` nella chat) stanno nella **radice**, perché GitHub Pages pubblica `main` dalla radice. `generator/`, `pipeline/` e `data/` sono sottocartelle; gli script trovano i dati con percorsi relativi (non più `/home/claude/dict/`).

## Cosa NON fare
- Non copiare schemi, definizioni o contenuti de "La Settimana Enigmistica" / "Il Mese Enigmistico" o di altri dizionari protetti da copyright (Treccani, Zingarelli ecc.). Si può imitare solo il *modo* di porre le definizioni (stile), scrivendo contenuti propri o da fonti libere.
- Le definizioni vengono da Wikizionario (it.wiktionary.org), licenza CC BY-SA 4.0: il credito è nel menu dell'app, va mantenuto.
- L'elenco di ~60.000 parole italiane (`data/parole.txt`) è `60000_parole_italiane.txt` di napolux/paroleitaliane su GitHub, licenza MIT (testo in `data/LICENSE-parole.txt`, crediti in `data/README.md`).

## Requisiti scelti dall'utente (in ordine di arrivo)
- Interfaccia come una app di cruciverba iOS: griglia numerata con caselle nere, barra in alto, definizione corrente.
- Menu "Schemi" con tre livelli (facile, medio, difficile), storico dei completati con spunta, tema chiaro/scuro/auto, funzionamento offline.
- **Colori solo in scala di grigio.** Grafica moderna e giocosa (angoli arrotondati, ombre morbide), non schematica.
- Definizione corrente **sopra** la griglia (scheda con numero, direzione, testo, lunghezza, frecce ‹ ›), pulsante "Elenco" per l'elenco completo.
- **Tastiera nell'app, con sole lettere** (+ tasto cancella); non usare la tastiera di sistema.
- Suggerimenti ("Rivela lettera", "Rivela parola", "Controlla") **sotto la griglia**, non nel menu.
- Tasto **＋ Crea nuovo schema** nel menu: scelta livello → scelta dimensione (7×7, 9×9, 11×11, 13×13, 15×15) → generazione automatica in app → schema aggiunto all'elenco. L'utente non inserisce parole.
- Si può eliminare **ogni** schema, anche quelli di base (✕ con conferma al secondo tocco); in fondo al menu "Ripristina gli schemi di base eliminati".
- Limiti di caselle nere: **massimo 35** per le griglie fino a 13×13 (nell'app ora 7×7: 7–13, 9×9: 14–24, 11×11: 19–25, 13×13: 27–33); il 15×15 ha 36–45 (concordato con l'utente perché con 35 non si riusciva).
- Caselle nere **sparse e irregolari**, non a reticolo e **senza aree bianche 4×4** . Esempi dell'utente: schemi all'americana con nere isolate e anche parole da 3 lettere.
- Poche parole da 3–4 lettere, **molte parole lunghe**: l'utente ha detto che gli schemi con troppe parole da 4 lettere e poche lunghe non gli piacciono.
- Icona personalizzata che si capisca che è un cruciverba (`site/icon-*.png`, `icon.svg`): griglia grigia con CRUCI.

## Architettura (`site/index.html`)
- Un solo file: CSS, HTML, JS, dizionario (`<script type="application/json" id="LEX">`) e generatore.
- `const BUILT=[...]`: 15 schemi di base (`{id,level,n,title,size,fixed:true,g:[righe con '#' per le nere],clues:{"1h":"..","1v":".."}}`; la chiave è numero+direzione). Facile 9×9, medio 11×11, difficile 13×13.
- Stato in `localStorage` (con try/catch): `cw2_extra` (schemi creati), `cw2_done`, `cw2_prog`, `cw2_theme`, `cw2_last`, `cw2_hidden` (schemi di base eliminati).
- `fixedLayout(p)` ricava numerazione e parole dalle sequenze di 2+ lettere.
- Generatore `GEN` (anche in `generator/genjs.js`): `GEN.job(LEX, livello, n, seed, tempoMax).step(ms)` → `{done,g,clues,blacks}` o `{fail}`. Esegue a passi nel thread principale (setTimeout) per non bloccare l'interfaccia. Maschere: `makeMask` (nere isolate, niente sequenze di 2, niente aree bianche 4×4, rimescolo con punteggio che premia le sequenze lunghe e penalizza 3–4 lettere, filtro finale su quante sono corte). Riempimento: `solve` con MRV e insiemi di bit per (lunghezza, posizione, lettera).
- Livello = solo quantità di vocabolario (`POOL`); la dimensione si sceglie a parte.
- Tempi misurati su un PC con node: 7×7 e 9×9 pochi secondi (il facile 9×9 a volte 30 s), 11×11 da 40 s a 2,5 min, 13×13 da 1 s a 50 s, 15×15 circa 1–2 min. Su iPhone sarà più lento: `LIMITS` nell'app dà tempi massimi.

## Dati e pipeline (`pipeline/`, `data/`)
- `data/lex_app3.json`: ~36.900 parole `[PAROLA, definizione]` (3–11 lettere) già pulite, usate dall'app e dal generatore.
- `pipeline/parse_dump.py` → `defs_dump.jsonl` dal dump di itwiktionary (`dumps.wikimedia.org`, `itwiktionary-latest-pages-articles.xml.bz2`; non incluso).
- `pipeline/build.py`: `clean_clue`/`pick_clue` (taglio a ';', rimozione parole finali sospese, scarto di forme flesse, controllo infinito/passato, blocco di parole inglesi e di `BAN`), `lexicon()`.
- `pipeline/freq_dump.py` → `freq.json` (frequenza come stima di quanto una parola è comune).
- `pipeline/gen2.py` e `finalize.py`: vecchio generatore Python (non più usato dall'app), utile per confronti.
- Rigenerare `lex_app3.json`: vedi lo script nella cronologia (quote per lunghezza 3:900, 4:2500, 5:4500, 6:7000, 7:9000, 8:10000, 9:10000, 10:9000, 11:7000; scarta parole con j k w x y, definizioni con cifre o < 6 caratteri, parole grammaticali).

## Impostazioni e offline
- Pagina **Impostazioni** (dal menu ⋯ e in fondo al menu Schemi): tema, stato dell'uso offline, tasto **Aggiorna l'app**, crediti.
- `sw.js`: cache-first. Il tasto manda `{type:'refresh'}` al service worker, che riscarica tutti i `FILES` dalla rete (`cache:'reload'`) e sostituisce la cache solo se tutti i download riescono; `{type:'status'}` dice se la copia è completa e la versione (`CACHE`). Ultimo aggiornamento in `localStorage` `cw2_upd`.
- Barra di stato iOS: `apple-mobile-web-app-status-bar-style` = `black-translucent`, il contenuto va sotto la barra (padding `env(safe-area-inset-top)`). Il testo di stato resta bianco, quindi nel tema chiaro c'è una striscia scura `#sbar`. iOS legge questo meta solo quando si aggiunge l'app alla schermata Home.
- Solo iOS (`navigator.standalone`): con la barra traslucida iOS dà alla finestra un'altezza più corta della barra di stato e in basso restava una fascia bianca: `vv()` in modalità standalone usa l'altezza dello schermo (`screen.height`) se la differenza è al massimo 80 px. Non va applicato su Android: lì `screen.height` comprende la barra di navigazione e la tastiera veniva tagliata.

## Problemi noti / idee
- Alcune definizioni di Wikizionario sono generiche o strane (es. "Si usa in frasi interrogative" per NON; "Enzima che…" per sigle tecniche). Aggiungere parole a `BAN` in `build.py` e rigenerare `lex_app3.json`.
- Il difficile 13×13 ha ancora un po' di regolarità lungo il bordo sinistro.
- Manca un test su iPhone reale (installazione, uso offline, velocità del generatore). Un service worker non funziona su `file://`.
- Idee: Web Worker per il generatore (evita di bloccare l'interfaccia), aggiornare la cache (`CACHE` in `sw.js`) a ogni rilascio, più parole da 3 lettere con buone definizioni, numerazione delle definizioni nell'elenco su due colonne.
- `site/index.html` contiene anche codice vecchio non più usato (generatore libero con BANK e editor manuale rimosso): può essere ripulito.

## Come lavorare
- Testare con jsdom/playwright (screenshot a 390×780). Il generatore si prova con `node generator/stat.js medio 13 3` (livello, dimensione, seed).
- Dopo ogni modifica: incollare il nuovo generatore in `site/index.html` (blocco `// ===== Generatore ... // DATA-START`), incrementare `CACHE`, fare commit e push su `main`.
