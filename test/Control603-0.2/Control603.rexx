/* Amiga603 Control Center 0.2 | AmigaOS 4.1 Classic | A1200 */
signal on halt
signal on syntax
address command
if ~exists('Boot603/AMIPI603') then do
 say 'Start vanuit de uitgepakte map Control603.'
 exit 10
end
tmp='T:ACC603-'||time('S')||'-'||random(100,999)
if exists(tmp) then exit 10
do forever
 state='Niet gekoppeld'
 if mounted() then state='AMIPI603 gevonden'
 q=ask('Amiga603 Control Center   /   0.2','A1200   /   AmigaOS 4.1 Classic   /   PiStorm*n*nBoot   -   '||state||'*nApps   -   Lokale gereedschappen beschikbaar','"EmuBoot" "Systeem" "Joystick" "Apps" "Sluit"')
 select
  when q=1 then call bootmenu
  when q=2 then call systemmenu
  when q=3 then call joymenu
  when q=4 then call apps
  otherwise leave
 end
end
exit 0

bootmenu:
do forever
 found=mounted()
 if found then do
  if ~checkboot() then do
   call msg 'Naam AMIPI603 is in gebruik maar de bootset is niet compleet.*nGeen tweede koppeling gemaakt.'
   return
  end
  k=ask('EmuBoot603   /   AMIPI603:','Vier bootbestanden gevonden.*nEditor werkt op een privekopie in RAM:.*nDe echte schijf kan beschrijfbaar zijn.','"Map" "Editor" "Back-up" "Alias" "Terug"')
  select
   when k=1 then call launch 'C:WBRun AMIPI603: SHOW=ALL'
   when k=2 then call editor
   when k=3 then call backup
   when k=4 then do
    'C:Assign EMUBOOT: EXISTS NOREQ'
    if rc~=5 then call msg 'EMUBOOT: bezet of onbekend. Geen wijziging.'
    else do
     'C:Assign EMUBOOT: AMIPI603: NOREQ'
     if rc=0 then call msg 'EMUBOOT: verwijst nu naar AMIPI603: tot de herstart.'
     else call msg 'Alias niet gemaakt.'
    end
   end
   otherwise leave
  end
 end
 else do
  k=ask('EmuBoot603   /   toegang','Voor directe toegang is AmiPi603 0.2.6 met SD-driver 1.6 nodig.*nGebruik alleen 126 MiB FAT. Sluit de firmware-updater.','"Controle" "Koppelen" "Terug"')
  if k=0 then leave
  if ~exists('L:CrossDOSFileSystem') then do
   call msg 'L:CrossDOSFileSystem ontbreekt.'
   iterate
  end
  'C:Version amigappc-sd.device 1 6'
  if rc~=0 then do
   call msg 'SD-driver 1.6 niet bevestigd. Geen mount uitgevoerd.*nLees de migratiestappen in LeesMij.txt.'
   iterate
  end
  if k=1 then do
   call msg 'SD-driver minimaal 1.6 en CrossDOS gevonden.*nFirmware en partitiegrootte zijn hiermee nog niet bevestigd.'
   iterate
  end
  if k~=2 then leave
  if ask('EmuBoot603   /   bevestigen','AmiPi603 0.2.6, standaard indeling.*nIs de FAT-partitie precies 126 MiB (258048 sectoren)?*nCrossDOS kan schrijven. Bij twijfel annuleren.','"Ja, koppelen" "Annuleren"')~=1 then iterate
  if mounted() then iterate
  'C:Version amigappc-sd.device 1 6'
  if rc~=0 then return
  'C:Mount Boot603/AMIPI603'
  if rc~=0 then do
   call msg 'Mount mislukt. Controleer firmware, driver en kaartindeling.'
   return
  end
  'C:Wait 2'
  if ~mounted() then do
   call msg 'AMIPI603 niet gevonden na Mount. Geen bestanden gewijzigd door het script.'
   return
  end
 end
end
return

mounted: procedure
address command 'C:Assign AMIPI603: EXISTS NOREQ'
return rc=0

checkboot: procedure
if ~mounted() then return 0
do n=1 to 4
 if ~exists('AMIPI603:'||word('config.txt AmiPi603.img rom-bppc.bin overlays/emu68.dtbo',n)) then return 0
end
return 1

editor:
if ask('Config   /   prive','config.txt kan je wifi-wachtwoord bevatten.*nMaak een tijdelijke kopie en open deze in NotePad?*nEr wordt niets teruggeschreven naar de kaart.','"Maak kopie" "Terug"')~=1 then return
draft=fresh('RAM:Config603-','.txt')
if draft='' then return
if ~duplicate('AMIPI603:config.txt',draft) then do
 call msg 'Kopie mislukt. Open geen onvolledig bestand.'
 return
end
call msg 'Kopie '||draft||'.*nVerwijder deze na de test.'
call launch 'SYS:Utilities/NotePad '||draft
return

backup:
if ask('Backup603','Kopieer vier bestanden naar Work:?*nGebruik alleen een privevolume.*nBevat je ROM en wifi-gegevens. Geen volledige kaartimage.','"Kopieer" "Terug"')~=1 then return
'C:Assign Work: EXISTS NOREQ'
if rc~=0 then do
 call msg 'Work: ontbreekt.'
 return
end
base=fresh('Work:BootBackup-','')
if base='' then return
'C:MakeDir '||base
if rc~=0 then do
 call msg 'Kan de back-upmap niet maken.'
 return
end
'C:MakeDir '||base||'/overlays'
if rc~=0 then do
 call msg 'Onvolledige map. Geen geldige back-up.'
 return
end
do j=1 to 4
 part=word('config.txt AmiPi603.img rom-bppc.bin overlays/emu68.dtbo',j)
 if ~duplicate('AMIPI603:'||part,base||'/'||part) then do
  call msg 'Kopie onvolledig. Controle mislukt voor '||part
  return
 end
end
if open('okfile',base||'/GECONTROLEERD.txt','W') then do
 call writeln 'okfile','Vier bestanden byte voor byte vergeleken. '||date()||' '||time()
 call close 'okfile'
end
call msg 'Vier bestanden teruggelezen en vergeleken in '||base||'.*nHoud deze map prive.'
return

duplicate: procedure
parse arg src,dst
if exists(dst) then return 0
address command 'C:Copy "'||src||'" TO "'||dst||'" QUIET'
if rc~=0 then return 0
if ~open('sourcefile',src,'R') then return 0
if ~open('destfile',dst,'R') then do
 call close 'sourcefile'
 return 0
end
ok=0
size1=seek('sourcefile',0,'E')
size2=seek('destfile',0,'E')
call seek 'sourcefile',0,'B'
call seek 'destfile',0,'B'
if size1>0 & size1=size2 then do
 leftbytes=size1
 do while leftbytes>0
  want=min(16384,leftbytes)
  a=readch('sourcefile',want)
  b=readch('destfile',want)
  if length(a)~=want | length(b)~=want | ~(a==b) then leave
  leftbytes=leftbytes-want
 end
 ok=(leftbytes=0)
end
call close 'sourcefile'
call close 'destfile'
return ok

systemmenu:
do forever
 k=ask('Systeem603','Lokale controle   /   Geen netwerkverbinding nodig*nOpen een rapport of start de systeemmonitor.','"Doctor" "Netwerk" "Meter603" "SD-rapport" "Terug"')
 select
  when k=1 then call diagnosis 0
  when k=2 then call diagnosis 1
  when k=3 then call launch 'C:WBRun Update603-0.6/Programmas/Meter603'
  when k=4 then call sdreport
  otherwise leave
 end
end
return

sdreport: procedure expose tmp
name=fresh('RAM:SD603-','.txt')
if name='' then return
if ~open('sdr',name,'W') then do
 call msg 'Geen ruimte voor een rapport.'
 return
end
call writeln 'sdr','Control603 SD / 1'
call close 'sdr'
address command 'C:Version >>' || name || ' amigappc-sd.device'
if rc~=0 then do
 call msg 'SD-versie niet gevonden. Controleer de driver op de Amiga.'
 return
end
call msg 'Opgeslagen in '||name||'.*nKopieer dit bestand naar de pc voor SD-driver lezen in Studio 3.4.'
call launch 'SYS:Utilities/MultiView '||name
return

diagnosis:
parse arg net
report=fresh('RAM:Doctor603-','.txt')
if report='' then return
if ~open('report',report,'W') then return
call writeln 'report','Amiga603 Control Center 0.2  /  '||date()||'  '||time()
call writeln 'report','Bootset gevonden = '||checkboot()
call writeln 'report','CrossDOS = '||exists('L:CrossDOSFileSystem')
call writeln 'report','curl = '||exists('C:curl')
call writeln 'report','AmigaPPCNet profiel = '||exists('DEVS:NetInterfaces/AmigaPPCNet')
call close 'report'
'C:Version >>' || report || ' amigappc-sd.device'
'C:Version >>' || report || ' amigappc-net.device'
'C:Avail >>' || report
if net then do
 'C:ShowNetStatus >>' || report || ' INTERFACES'
 if rc~=0 then call msg 'ShowNetStatus INTERFACES niet beschikbaar.'
 'C:ShowNetStatus >>' || report || ' ROUTES'
 if rc~=0 then call msg 'Geen routetabel ontvangen.'
 call msg 'Bekijk Address en de standaardroute. Alleen Up is onvoldoende.*nHet rapport bevat lokale netwerkadressen. Deel het niet ongezien.'
end
call launch 'SYS:Utilities/MultiView '||report
return

joymenu:
do forever
 k=ask('Joy603   /   DB9 poort 2','Alleen voor A1200 met OS4.1 Classic.*nSluit de andere joysticktool.*nHurrican in venster. F1 aan/uit, S wissel, A autovuur.','"JoyCheck" "Mapper" "Uitleg" "Terug"')
 select
  when k=1 then call launch 'Update603-0.6/Programmas/JoyCheck2 A1200'
  when k=2 then call launch 'Update603-0.6/Programmas/Joy603 A1200'
  when k=3 then call launch 'SYS:Utilities/MultiView Update603-0.6/Joy603.txt'
  otherwise leave
 end
end
return

apps:
do forever
 k=ask('Apps   /   Amiga603','Update603 beheert onze apps. De officiele updater beheert de firmware.*nMaak eerst een kaartkopie op de pc.','"Update603" "Programmas" "Spel" "Firmware-info" "Terug"')
 select
  when k=1 then call launch 'C:WBRun Update603-0.6/Update603'
  when k=2 then call launch 'C:WBRun Update603-0.6/Programmas SHOW=ALL'
  when k=3 then call game603
  when k=4 then call launch 'SYS:Utilities/MultiView LeesMij.txt'
  otherwise leave
 end
end
return

game603: procedure expose tmp
if exists(tmp) then return
address command 'C:RequestFile >' || tmp || ' TITLE "Game603 - kies een vertrouwd Workbench-spel" NOICONS'
resultcode=rc
if ~open('choicefile',tmp,'R') then return
game=strip(readln('choicefile'))
call close 'choicefile'
address command 'C:Delete '||tmp||' QUIET'
if resultcode~=0 | length(game)<3 then return
if left(game,1)='"' & right(game,1)='"' then game=substr(game,2,length(game)-2)
if length(game)>140 | verify(translate(game),'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_:/. ()+')~=0 then do
 call msg 'Dit pad bevat speciale tekens of is te lang. Start in Workbench.'
 return
end
if ~exists(game) then return
if ask('Game603','Via Workbench starten?*n'||game,'"Starten" "Annuleren"')=1 then call launch 'C:WBRun "'||game||'"'
return

fresh: procedure
parse arg prefix,suffix
do i=1 to 999
 name=prefix||i||suffix
 if ~exists(name) then return name
end
return ''

launch: procedure expose tmp
parse arg cmd
address command cmd
if rc~=0 then call msg 'Starten niet gelukt of programma gaf een fout terug.'
return

ask: procedure expose tmp
parse arg title,body,buttons
if exists(tmp) then return 0
address command 'C:RequestChoice "'||title||'" "'||body||'" '||buttons||' TO '||tmp
if rc~=0 then return 0
if ~open('answer',tmp,'R') then return 0
answer=strip(readln('answer'))
call close 'answer'
address command 'C:Delete '||tmp||' QUIET'
if length(answer)~=1 then return 0
if pos(answer,'0123456789')=0 then return 0
return answer

msg: procedure expose tmp
parse arg body
call ask 'Control603',body,'"OK"'
return

halt:
exit 5
syntax:
say 'ARexx fout op regel ' sigl 'code' rc
exit 10
