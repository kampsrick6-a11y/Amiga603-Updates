# Amiga603-Updates

### Control603 0.3 voor OS4.1 Classic · testversie

[Volledige ZIP](test/Control603-0.3/Control603-0.3.zip) · [Installatie, wijzigingen en terugval](test/Control603-0.3/LeesMij.txt)

Open de meegeleverde Update603 0.7 in de originele Control603 0.2. Sluit Start603. Kies **GitHub → > (pagina 2) → Control603 → Installeren → Bevestigen**, daarna **Starten → Bevestigen → Bijwerken**. Open vervolgens Start603 en kies één keer **Aan**. Na een herstart wordt AMIPI603: dan bij het openen van Start603 gekoppeld. Via **Auto** kun je dit uitzetten. De vorige versie blijft bewaard als Control603.02.

Alleen voor de bekende AmiPi603 0.2.6 PAL-opstelling met SD-driver 1.6 en FAT van 126 MiB. Sluit de firmware-updater. CrossDOS kan schrijven. Stop bij een schijfwaarschuwing. **Systeem → Netwerk** test desgewenst de GitHub-catalogus via de actieve route. PPC-tests geslaagd in simulatie. De praktijktest op de A1200 staat open.

SHA-256 van de volledige ZIP is `425d052922c2d11ed93a5852d5cc0dd2fa28051e9e2a61eee93bd7bff124c7ea`.

### Vorige versie

[Control603 0.2 voor OS4](test/Control603-0.2/Control603-0.2.zip) · [Studio 3.4 firmwaremodule voor Windows](test/Studio34/AmiPi603-Studio-3.4-PAL.zip)

Control603 bevat Update603 0.7, Joy603 0.2, JoyCheck2 2.2 en Meter603 0.4.2. Lees eerst de [testinstructies](test/Control603-0.2/LeesMij.txt). Voor PAL 0.2.6 zijn de bootbestanden en de OS4-drivers twee aparte stappen. Test op een reservekaart met een goede back-up. Zie de [Studio-handleiding](test/Studio34/LeesMij34.txt).

**Update603 0.7 alpha** · [Volledig pakket](https://raw.githubusercontent.com/kampsrick6-a11y/Amiga603-Updates/main/v1/Update603-0.7.zip) · [Losse downloader](https://raw.githubusercontent.com/kampsrick6-a11y/Amiga603-Updates/main/U603)

In 0.3, 0.4 of 0.5 kies je GitHub → Update603 → Download ZIP → Bevestigen. Open RAM:Update603-0.7.zip met UnArc. Pak uit naast de oude installatie en open de nieuwe Update603. De 0.7-map heeft een eigen Programmas-map. Bewaar je oude map met back-ups.

### Nieuw in 0.7

Kies **Lokaal** voor de meegeleverde pakketten. Als de online catalogus niet bereikbaar is, zoekt de updater de lokale catalogus. Gebruik **GitHub** om opnieuw te verbinden.

### Nieuw in 0.6

Klik op **Alles** om categorieën te wisselen. **Info** toont versienotities en voor Joy603 een beeld uit de PPC-test. De balk toont de stappen van downloaden tot teruglezen.

Vanaf de volledige 0.6 kun je na **Download ZIP** ook **Naast installeren** kiezen. Update603 controleert de ZIP in RAM: opnieuw en plaatst de nieuwe executable met versienummer naast de huidige. Sluit de oude versie en open het nieuwe icoon. Beide delen dezelfde map Programmas. Voor extra bestanden pak je de hele ZIP apart uit met UnArc.

### Joy603 Mapper 0.2 · A1200 Classic

Kies in 0.5 of 0.6 **GitHub → Joy603 → Installeren → Bevestigen**. Sluit JoyCheck en kies Starten. Test de twee knoppen, druk op F1 en laat de stick los. Kies in Hurrican de venstermodus met toetsenbordbediening. S wisselt de knoppen, A bedient autovuur. Lees Joy603.txt in de ZIP voor de beperkingen. Dit is een experimentele mapper voor Hurrican. Testen op echte hardware is nog nodig.

### Catalogi

0.5 en 0.6 gebruiken [index3](v1/index3.txt). Er is ruimte voor 32 apps, vier per pagina. Nieuwe PPC-apps vereisen een unieke naam van maximaal 12 letters of cijfers met een letter vooraan, een passende $VER-tag en een bestand Naam-versie.bin in v1. Voeg de naam, versie, grootte in bytes en SHA-256 toe als één regel in index3. Starten gebruikt standaard Workbench. Speciale startparameters vereisen ondersteuning in de updater.

0.3 en 0.4 blijven [index2](v1/index2.txt) gebruiken. Houd die lijst beperkt tot Meter603, JoyCheck2 en Update603. 0.1 en 0.2 gebruiken [index](v1/index.txt) met alleen Meter603 en JoyCheck2. Bij opnieuw installeren blijft de vorige back-up behouden.

De [testversie van Update603 0.2](test/Update603-0.2/LeesMij.txt) heeft een aparte installatiehandleiding.

[Download Update603-0.2-JoyCheck-2.1.zip](https://raw.githubusercontent.com/kampsrick6-a11y/Amiga603-Updates/main/Update603-0.2-JoyCheck-2.1.zip)

Pak de ZIP uit naast de oude versie en start Update603 in de map Update603-0.2. De meegeleverde JoyCheck2 in Programmas begint op 2.0 om de update naar 2.1 te testen.
