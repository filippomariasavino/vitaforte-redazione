# Montaggio BOTTEGA (STANDARD dal 14/12/2026, approvato dall'utente; sostituisce colpi_c02 e clip_video_p01)

- `monta_bottega.py`: sottotitoli come etichette di carta incollate (inchiostro su carta crema, bordi strappati, leggera rotazione); parole chiave in terracotta; parola detta sottolineata a mano in verde oliva; colpi = etichetta più grande in terracotta con nastro di carta che si incolla a scatti (passo stop-motion 12 al secondo); VITAFORTE finale su etichetta di carta. Niente fascia scura, niente oro, niente zoom.
- Musica: Lyria 3.5, prompt "workshop" (chitarra nylon pizzicata, archi pizzicato, contrabbasso, spazzole), scelta la A = media/brand/musica_brand_v2.mp3 (Drive 03_Audio/VF_musica_bottega_A.mp3); la v1 di tensione è in media/brand/_archivio; circa -30 LUFS sotto la voce a -16, sale su "scegli tu", si abbassa sulla domanda, sfuma alla fine.
- Prova su C03: Drive VF_C03_clip/VF_C03_semaforo_bottega_A.mp4 e _B.mp4.

## Copertina automatica (STANDARD dal 16/12/2026, approvata dall'utente)

- `copertina.py`: fotogramma pulito di Filo (dal video senza sottotitoli, `base.mp4`) + titolo di 2-4 parole su due strisce di carta (la seconda in terracotta) + VITAFORTE in basso. Formato 1080x1920; tutto il testo nel riquadro centrale 1080x1440. Esempio: `media/brand/copertine/modello_copertina.jpg`.
- Uso, dalla cartella che contiene `fonts/`: `python3 copertina.py base.mp4 21.2 copertina.jpg "La promessa" "*al contrario"`. Al massimo due righe, altrimenti il titolo copre la testa di Filo.
- `monta_c04.py`: come monta_bottega.py, con velocita, specchio e spostamento in basso per ogni clip.

## C05 "Il motivo sbagliato" (16/12/2026): VIDEO DI RIFERIMENTO per stile, ritmo e lavorazione

- `monta_c05.py`: come monta_c04.py, più zoom e taglio dall'alto per ogni pezzo (per escludere mani o libri sbagliati) e riempimento in alto con la prima riga sfumata.
- Audio: voce a -16 LUFS, musica a -30, più forte nella pausa centrale, più bassa sull'ultima frase; insieme a -14 LUFS.
- TikTok: stesso video con la copertina negli ultimi 0,6 secondi, da scegliere come fotogramma di copertina.

## C05b (17/12/2026): MODELLO ATTUALE

- `monta_c05b.py` + `testi_c05b.py`: dieci scene con Filo sempre presente; labiale allineato alla nostra voce nelle scene parlate (apertura, febbre, chiusura). Caricare una scena alla volta: la memoria non basta per tutte.
- TikTok: copertina negli ultimi 0,6 secondi (fotogramma a 49,6 s).
