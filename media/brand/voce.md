# VITAFORTE – Voce narrante

## Regie in uso dal 16/12/2026 (stessa voce, Iapetus)

**SFERZANTE, per i ragionamenti (C05, video di riferimento, regola 1.8-bis):**

```
Di' questo testo in italiano con sarcasmo asciutto e ritmo svelto, come una conversazione tra amici intelligenti, mai da audiolibro: punge sulle battute, canzonatorio e incredulo su <LA DOMANDA IRONICA>, fermo e semplice sulle definizioni e sul finale. Pronuncia esattamente le parole scritte. Testo:
```

**COMPLICE, per i racconti (C04):**

```
Leggi in italiano a ritmo veloce e scorrevole, come la voce di un buon reel: frasi legate tra loro, pause brevissime. Tono caldo e complice, come chi racconta una storia vera a un amico, con un sorriso appena accennato nella voce; naturale, mai teatrale. Solo una piccola pausa prima di '<PAROLA FINALE>'. Testo:
```

Generarne almeno 3 e controllarle con la trascrizione: alcune sbagliano parole o tagliano l'ultima frase.

## Storico

Standard approvato da Filippo il 01/12/2026 (regola 1.4, VF_Istruzioni v1.8).
Sostituisce la versione del 27/11/2026 (Iapetus frase per frase, "veloce da reel").

- **Servizio:** Gemini TTS, chiamata diretta all'API dal banco di lavoro di Composio
  (`proxy_execute` su `https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-tts:generateContent`, toolkit `gemini`)
- **Modello:** `gemini-2.5-flash-preview-tts`
- **Voce:** `Iapetus`
- **Come si genera:** il TESTO INTERO in una sola chiamata (non frase per frase), con la regia qui sotto prima del testo.
  Si generano **due versioni** (ogni generazione varia un po') e l'utente sceglie.
- **Regia** (uguale ogni volta):

```
Leggi in italiano a ritmo veloce e scorrevole, come la voce di un buon reel: frasi legate tra loro, pause brevissime. Tono da narratore calmo e sobrio, naturale, senza enfasi teatrale e senza drammatizzare. Solo una piccola pausa prima di '<PAROLA CHIAVE FINALE>'. Testo:
```

  Sostituire `<PAROLA CHIAVE FINALE>` con la parola rivelata per ultima (es. "Coraggio").

- **Attenzione:** la velocità va chiesta per prima. Se la regia insiste su "narratore" e "pause", la voce rallenta molto e si riempie di silenzi (prova del 01/12: 43,5 s di cui 19 s di silenzio).
- **Uscita:** audio PCM 24 kHz mono → WAV (nel banco di lavoro manca ffmpeg), salvato in Drive VF_Social/03_Audio.
- **Montaggio:** le frasi si ricavano dalle brevi pause tra una frase e l'altra; se non bastano, si taglia sui punti indicati.
- **Ritmo di riferimento:** circa 2,7 parole al secondo (VF_C02: 70 parole in 25,9 s, prova B4).
  Per un reel di 30–40 secondi: testo di circa 80–105 parole.
- **Riferimento d'ascolto:** Drive 03_Audio/VF_C02_prova_voce_B4_sobrio_26s.wav.

Nota: la voce può cambiare a periodi; tenerne una sola per periodo e aggiornare questo file.
