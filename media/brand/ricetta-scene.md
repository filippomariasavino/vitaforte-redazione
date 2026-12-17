# Ricetta delle scene (dal 17/12/2026, provata su C05b)

Questi testi si copiano identici. Cambia solo cio' che sta tra parentesi quadre. Regole: VF_Istruzioni 2.2.

## 1. Immagine di partenza (Nano Banana, 9:16)
Si allegano due immagini: media/brand/filo_riferimento.jpg e un'immagine del mondo (VF_mondo_* di C05b).

```
Attached image 1: FILO, the main character, a three-dimensional papier-mache puppet. Keep him identical: face, bald head, moustache, eyebrows, gold hoop earrings, olive jacket with brown corduroy collar, checked shirt, brown waistcoat, brown trousers, brogues, exactly one small brown leather book in his left hand.
Attached image 2: HIS WORLD. Match this world exactly: a REAL THREE-DIMENSIONAL handmade diorama photographed on a table, with true depth, floor and cast shadows; standing cardboard hills and trees painted in matte WATERCOLOUR in soft olive, sage, brown, cream and a little terracotta; paper grass tufts and small flowers in the foreground; calm cream paper sky.
THEME PIECES: every object or person that illustrates the theme is a COMPLETE standing cardboard piece inside the set, with its own thickness, its feet on the floor and its shadow, printed with a sober realistic black woodcut drawing and tinted with the same matte watercolour (grey, cream, muted olive, brown). They are opaque and soft like the rest of the set, they belong to the place, and they are at Filo's own scale so he can walk among them, touch them and look at them. People, clothes and objects are of TODAY. NEVER torn holes, never ripped paper, never pictures inside openings, never half-hidden or cropped figures, never a Victorian look, never cartoon.
FILO IS ALWAYS IN THE SCENE, full body, large (about 60% of the picture height), alive in mid-action, taking part in what happens. His mouth is closed. Vertical 9:16, upper quarter calm cream paper. No readable text, no logos, no real person. SCENE: [WHAT IS IN THE SET, WHERE FILO IS, WHAT HE TOUCHES]
```

## 2. Clip muta (Flow: immagine allegata + questo testo)

```
Create 1 vertical video using the attached image as the exact first frame.
CAMERA: locked, completely still, one single continuous shot. No zoom, no cuts, no change of framing.
ACTION: [ONE SMALL ACTION AND ONE EXPRESSION]. His feet never move and he never turns his back. The puppet man's mouth stays closed the whole time; he never speaks. Silent.
LOOK: everything stays exactly as in the image: a real handmade diorama of cardboard and matte watercolour, with depth and soft shadows. The puppet man is papier-mache and keeps exactly the same face, bald head, moustache, earrings, clothes and proportions; he is the only three-dimensional character. All the other people stay FLAT printed cardboard cut-outs, whole and complete, never turning into real people. Exactly one small brown book, always in the same hand, never moved or duplicated. Plain cream paper sky, always the same. Grass and leaves move very slightly. Gentle, smooth stop-motion. No new characters or objects. No text, no logo, no music.
```

Se la scena e' vuota si aggiunge: There is nobody else in the scene, from beginning to end.

## 3. Clip parlata
Come la 2, ma ACTION diventa:

```
ACTION: the puppet man looks straight at the viewer and speaks in Italian from the very first moment, [TONE]: "[EXACT ITALIAN SENTENCE]" Clear, precise lip-sync on every Italian word; the mouth opens under the moustache like a well-animated stop-motion puppet, simple paper mouth, no realistic teeth. His right hand underlines [WORD]. At the end he closes his mouth and [FINAL EXPRESSION]. Only his voice.
```

L'audio della clip si butta; i movimenti si allineano alla nostra voce con mappa() in montaggio/bottega/monta_c05b.py. Inquadratura a mezzo busto: il volto deve essere grande.

## 4. Durate
Clip di 4, 6 o 8 secondi, almeno 0,3 s piu' lunghe della frase. Velocita' massima al montaggio 1,12.

## 5. Errori visti e rimedi
- Filo cammina sul posto, si gira, il libro cambia mano: troppe azioni insieme. Due scene e un taglio.
- Figura sullo sfondo che si sdoppia: toglierla dall'immagine di partenza.
- Libro nella mano destra: e' gia' sbagliata l'immagine. Correggerla prima, oppure specchiare.
- La testa sale sotto i sottotitoli: camera bloccata.

## 6. Senza Flow (solo se non c'e' alternativa, a pagamento)
Modello gemini-omni-1.2-flash, POST v1beta/interactions, immagine + testo, 9:16, duration "6s". Circa 0,07 $ al secondo. Prima si dice il costo.
