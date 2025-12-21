# ProgettoTesi
Questa repository contiene il progetto sviluppato per la mia tesi di laurea dal titolo *“Sistema immersivo a supporto della chinesiologia: uso della Realtà Virtuale e sensore EMG”*.  
Il lavoro propone un sistema basato su Realtà Virtuale (VR) per il supporto all’esecuzione di esercizi posturali, in cui un **avatar virtuale** guida visivamente l’utente. Il sistema è integrato con la raccolta e l’analisi di segnali elettromiografici (EMG), gestite tramite una **dashboard web** che consente il caricamento dei file EMG, la loro elaborazione e la visualizzazione dei risultati.

Il progetto è composto da due parti principali:
- un progetto Unity, utilizzato per la realizzazione dell’ambiente 3D;
- un’applicazione web in Python, sviluppata con Flask, per il caricamento, la gestione e l’elaborazione di segnali EMG.

Le due componenti sono raccolte nello stesso repository ma risultano logicamente indipendenti.

## 🎮 Progetto Unity

La parte Unity del repository segue la struttura standard di un progetto Unity e include scene, script e asset grafici.

Il progetto è completo e può essere avviato semplicemente scaricando il repository e aprendo la cartella principale tramite Unity Hub.  
Non è richiesta alcuna configurazione aggiuntiva.

## 🔧 Versione di Unity

La versione di Unity consigliata per aprire il progetto è indicata nel file:

ProjectSettings/ProjectVersion.txt

All’apertura del progetto tramite Unity Hub, se la versione corretta non è installata, verrà mostrato un avviso con la possibilità di installarla automaticamente.

Per garantire la massima compatibilità, si consiglia di utilizzare la stessa versione di Unity indicata nel file.

## ▶️ Avvio del progetto Unity

1. Scaricare o clonare il repository
2. Aprire Unity Hub
3. Selezionare Open
4. Aprire la cartella principale del progetto (contenente Assets)
5. Attendere l’importazione iniziale degli asset

## 🖥️ Interfaccia Web (Python / Flask)

La cartella Interfaccia contiene una web application sviluppata in Python che consente di caricare file EMG, processare i dati e visualizzare i risultati tramite interfaccia web.

## ⚙️ Installazione (Interfaccia Web)

Dalla cartella Interfaccia eseguire:

    pip install -r requirements.txt

## ▶️ Avvio dell’interfaccia Web

1. Spostarsi nella cartella Interfaccia:

    cd Interfaccia

2. Avviare il server:

    python app.py

3. Aprire il browser all’indirizzo indicato dal terminale  
   (di default http://127.0.0.1:5000)


