# Montaggio con i "colpi" (VF_C02, 30/11/2026)

Proposta di nuovo modello standard, in attesa di approvazione (non sostituisce ancora `../monta_reel.py`).

Novità rispetto al modello C01:
- la voce parte dal primo fotogramma (taglio del silenzio iniziale di F01, `TRIM0`), pause tra le frasi di 0,05 s;
- "colpi": un gruppo di parole marcato con `*` nel testo compare da solo, più grande (1,45x; parole in `BIG` 1,6x), in oro, con un piccolo rimbalzo, un filo d'oro sotto che si allarga e uno scatto di zoom dell'immagine;
- un'immagine ogni 2–4 secondi; la stessa immagine può tornare con un altro zoom (richiamo);
- altezza dei sottotitoli scelta per ogni immagine (ultimo valore di `segs`).

Per un reel nuovo: aggiornare `dur`, `chunks` (pause con silencedetect), `KEY`, `BIG`, `segs`; in `mixa_audio_colpi.sh` gli inizi delle frasi, la durata totale e la curva della musica. Cartella attesa `v4/` con F01..F06.wav, le immagini e musica.mp3; `fonts/` dal kit.
