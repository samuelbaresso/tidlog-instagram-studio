# Tidlog Instagram Studio
Gör ett manus (JSON) till en färdig Reel med röst, 3D-animation och musik.
Startas av n8n via arbetsflödet "Gör reel". Färdiga videor läggs på grenen `gh-pages`.
Lägg aldrig nycklar eller kunddata här. Röstnyckeln ligger under Settings > Secrets som `ELEVENLABS_API_KEY`.
Namn och belopp i skärmarna är påhittade. Typsnitt: Plus Jakarta Sans (SIL Open Font License).

## Bilder
`gor_bild.py` gör karuseller (1080x1350) och Stories (1080x1920) i samma stil. Se `manus/exempel-bilder.json`. Samma byggjobb används: finns `bilder` i manuset blir det bilder, annars video.

## Skärmar
Alla vyer i `skarmar/` är riktiga skärmbilder ur TidLog med demodata (Bistro Exempel, påhittade personer). Rita aldrig egna vyer: ändras systemet tas bilderna om.
