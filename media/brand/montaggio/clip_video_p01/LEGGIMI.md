# Montaggio su clip video (prova VF_P01, 10/12/2026)

- `monta_vito.py`: monta le clip video di Flow (S1.mp4 ... S7.mp4) sulla voce intera, con i sottotitoli e i colpi del modello `colpi_c02`.
- Ogni clip ha: inizio e fine nella clip, inizio e fine nel reel, altezza dei sottotitoli (`segs`).
- Le frasi hanno i tempi presi dalle pause della voce (silencedetect) nella lista `raw`.
- Audio: voce tagliata di 0,18 s all'inizio, -16 LUFS; musica del brand bassa, sale fino a CORAGGIO, tace sulla domanda, torna su VITAFORTE (comandi ffmpeg in VF_Stato e nella sessione del 10/12/2026).

Limite emerso: nella prova le clip sono state accelerate da 1,03 a 1,44 volte e il risultato e sembrato frenetico.
Per i prossimi reel le clip si generano gia della durata della frase (niente accelerazione oltre 1,1) e con meno stacchi.
