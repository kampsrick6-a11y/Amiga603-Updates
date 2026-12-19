# SPDX-License-Identifier: GPL-2.0-or-later
import tkinter as tk
from tkinter import ttk,messagebox as mb,filedialog as fd
import queue,threading,os
from pathlib import Path
import core34 as f

def show(root,app=None):
    w=tk.Toplevel(root,bg='#edf3f9')
    w.title('AmiPi603 Studio 3.4   /   Firmware PAL')
    if root.state()!='withdrawn':w.transient(root)
    w.grab_set()
    def title(s):
        tk.Label(w,text=s,anchor='w',font=('Segoe UI',13,'bold'),bg='#10263f',fg='white',padx=20,pady=14).pack(fill='x')
    title('AmiPi603 Studio   /   3.4                       PAL  0.2.6     CM4')
    steps=tk.Frame(w,bg='#edf3f9');steps.pack(fill='x',padx=16,pady=(12,0))
    def tile(name):
        x=tk.Label(steps,text=name,bg='#dce8f3',fg='#264865',font=('Segoe UI',10,'bold'),padx=12,pady=9)
        x.pack(side='left',expand=True,fill='x',padx=2)
        return x
    card=tile('1   Kaart')
    package=tile('2   PAL-pakket')
    system=tile('3   OS4-driver')
    def mark(tile,text,done=False):
        tile.configure(text=text,bg='#d4f1e7' if done else '#dce8f3',fg='#00604b' if done else '#264865')
    bar=tk.Frame(w,bg=w['bg']);bar.pack(fill='x',padx=16,pady=12)
    drive=ttk.Combobox(bar,state='readonly',width=12);drive.pack(side='left')
    info=tk.Text(w,width=86,height=16,relief='flat',padx=14,pady=12,font=('Segoe UI',10),wrap='word',fg='#142d48')
    info.pack(fill='both',expand=True,padx=16)
    row=tk.Frame(w,bg=w['bg']);row.pack(fill='x',padx=16,pady=14)
    def log(s):
        info.config(state='normal');info.insert('end',s+'\n');info.see('end');info.config(state='disabled')
    state={}; buttons=[];cache={}
    def btn(frame,name,fn,color='#1160ab'):
        b=tk.Button(frame,text=name,command=fn,bg=color,fg='white',relief='flat',padx=12,pady=7,font=('Segoe UI',10,'bold'))
        b.pack(side='left',padx=4);buttons.append(b)
        return b
    def busy(active):
        state['busy']=active
        for b in buttons:b.config(state='disabled' if active else 'normal')
        drive.config(state='disabled' if active else 'readonly')
        if not active and not state.get('ready'):update.config(state='disabled')
        if not active and not state.get('zip'):drivers.config(state='disabled')
    def job(fn,finish):
        q=queue.Queue();busy(True)
        def run():
            try:q.put((True,fn()))
            except Exception as e:q.put((False,str(e)))
        def poll():
            if q.empty():w.after(100,poll);return
            ok,value=q.get();busy(False)
            if ok:finish(value)
            else:
                mark(package,'2   Gestopt');log('Gestopt. '+value)
        threading.Thread(target=run,daemon=True).start();poll()
    def scan(event=None):
        mark(card,'1   Kaart');mark(package,'2   PAL-pakket');mark(system,'3   OS4-driver')
        state.clear();info.config(state='normal');info.delete('1.0','end')
        try:
            choices=list(map(str,f.detect()));drive.config(values=choices)
            if drive.get() not in choices:drive.set(choices[0] if len(choices)==1 else '')
            if not drive.get():
                log('Kies een kaart.' if choices else 'Geen kaart. Controleer online kan het driverpakket alvast ophalen.');return
            r=Path(drive.get());ident=f.volume(r);old=f.read(r)
            state.update(root=r,id=ident,old=old)
            log(f'AMIPI603   {r}     Volume {ident}')
            log('Firmware SHA-256   '+f.sha(old[f.IMG])[:24]+'…')
            version=f.FINGERPRINTS.get(f.sha(old[f.IMG]))
            mark(card,'1   '+(version or 'Onbekend'),bool(version))
            log('PAL-firmware   '+(version or 'onbekend')+'   /   Controleer online of kies de officiele PAL-zip.')
            log('Netwerkoptie in config.txt   /   '+f.network_mode(old[f.CFG])+'   /   blijft behouden')
            log('Gebruik SD-driver lezen voor DH0, een los bestand of een rapport.')
            log('Back-up bevat vier bootbestanden. Gebruik Volledige kopie voor apps en OS4.')
            log('Let op: een gekloonde kaart kan dezelfde volume-ID hebben.')
        except Exception as e:log(str(e))
        finally:busy(False)
    def instructions():
        mb.showinfo('Stap 2   /   AmigaOS 4.1', 'Kopieer Drivers026.zip naar de Amiga via je share of USB.\nPak uit op Work: en open een Shell in Drivers026.\n\nExecute Update-AmiPi603\n\nLet op eventuele kopieerfouten. Schakel daarna helemaal uit en weer in.\nControleer met   Version amigappc-sd.device\nVerwacht 1.6. Test daarna pas EmuBoot en ethernet.\n\nEen bootback-up op de laptop herstelt geen OS4-drivers.',parent=w)
    def folder():
        if state.get('zip'):os.startfile(str(state['zip'].parent))
    def local():
        path=fd.askopenfilename(parent=w,title='Officiele AmiPi603-0.2.6-pal.zip',filetypes=[('PAL-pakket','*.zip')])
        if path:compare(Path(path))
    def inspect():
        if app and getattr(app,'busy',False):log('Wacht tot de lopende taak klaar is.');return
        mark(system,'3   Zie bron in log')
        for p in (app.panes if app else []):
            if p.im and not p.im.classic:
                try:log(p.side+'   /   '+p.im.path.name+'   /   DH0   /   '+f.inspect_system(p.im))
                except Exception as e:log(str(e))
        if app and any(p.im and not p.im.classic for p in app.panes):
            log('Dit geldt voor de geopende bron. Controleer na de koude start ook de geladen driver op de Amiga.')
            return
        path=fd.askopenfilename(parent=w,title='Kies een driver of een SD603-rapport',filetypes=[('Driver of rapport','*.device *.txt'),('Alle','*.*')])
        if path:
            try:
                p=Path(path);f.check(0<p.stat().st_size<=2*1024**2,'Onverwachte grootte.')
                data=p.read_bytes()
                if p.suffix.lower()=='.txt':log(f.report_status(data))
                else:log('Los bestand   /   '+f.driver_status(data))
            except Exception as e:log(str(e))
    def compare(path=None):
        mark(package,'2   Controleren...')
        state['ready']=False
        state.pop('zip',None)
        old=state.get('old')
        log(('Lokaal' if path else 'GitHub')+'   /   Officieel PAL-pakket en SHA-256 controleren…')
        def work():
            target=f.source26(path)
            dst=f.export_drivers(target)
            known={f.TARGET:target[f.IMG]}
            if old and f.sha(old[f.IMG]) in f.FINGERPRINTS:
                known[f.FINGERPRINTS[f.sha(old[f.IMG])]]=old[f.IMG]
            elif old and not path:
                for v in f.VERSIONS[1:]:
                    try:
                        if v not in cache:cache[v]=f.release(v)[f.IMG]
                        known[v]=cache[v]
                    except Exception:continue
                    if old[f.IMG]==known[v]:break
            return target,dst,known
        def finish(res):
            target,dst,known=res
            state.update(package=target,zip=dst)
            mark(package,'2   PAL geverifieerd',True)
            log('PAL 0.2.6 gecontroleerd. OS4-stap voorbereid in '+str(dst))
            log('Driverpakket bevat de SD-driver 1.6. Installatie op de Amiga nog niet gecontroleerd.')
            try:
                if not old:
                    log('Pakket op de laptop klaar. Plaats pas na de back-up de reservekaart en scan opnieuw.')
                    return
                new,matches,names=f.plan(old,target,known)
                log('Firmware op FAT   '+(', '.join(matches) or 'onbekend'))
                if not matches:
                    log('Geen bekende PAL-versie. Schrijven geblokkeerd om een downgrade te voorkomen.')
                    return
                log('Wijzigingen   '+(', '.join(names) or 'geen'))
                log('Config, Kickstart en wifi-payload blijven gelijk.')
                if not names:log('Bootbestanden zijn gelijk aan 0.2.6. Controleer stap 2 op de Amiga.')
                state.update(new=new,ready=bool(names))
            except Exception as e:log(str(e))
            finally:busy(False)
        job(work,finish)
    def action(kind):
        if app and getattr(app,'busy',False):log('Wacht tot de lopende taak klaar is.');return
        if 'old' not in state:return
        r,i,d=state['root'],state['id'],state['old']
        if kind=='backup':
            job(lambda:f.backup(d,i),lambda dest:log('Kopie gecontroleerd op laptop in '+str(dest)));return
        if kind=='restore':
            b=f.BASE/i
            if not b.exists():log('Geen Studio-back-up gevonden voor deze kaart.');return
            path=fd.askopenfilename(parent=w,initialdir=b,title='Kies een herstelpunt van deze kaart',filetypes=[('Back-up','backup.json')])
            if not path:return
            try:new=f.restore_data(d,f.load_backup(Path(path).parent,i))
            except Exception as e:log(str(e));return
            label='Herstellen uit '+str(Path(path).parent)
        else:
            if not state.get('ready'):return
            new=state['new'];label='Stap 1 van 2   /   Firmware 0.2.6 PAL installeren'
        names=[k for k in f.FILES if d[k]!=new[k]]
        if not names:log('Geen wijziging nodig.');return
        if app and app.disks():
            log('Sluit eerst de SD-kaart in de Studio-panelen. Open daarna Firmware opnieuw.');return
        if not mb.askyesno('Schrijven naar SD-kaart',f'{label} op AMIPI603 {r} ({i})?\n\n'+ '\n'.join(names)+'\n\nEerst wordt een lokale back-up gemaakt. Laat de kaart zitten. De OS4-drivers veranderen niet mee. Controleer of de volledige back-up klaar is en dit de PAL-reservekaart is.',parent=w,default='no'):return
        def done(dest):
            scan();log('Schrijfcontrole geslaagd. Back-up in '+str(dest))
            if kind=='update':
                state['zip']=dst;mark(package,'2   FAT gecontroleerd',True);mark(system,'3   OS4 nog nodig');busy(False)
                log('Stap 1 gecontroleerd. Nu de OS4-drivers installeren via '+str(dst))
                instructions()
            else:log('Alleen de bootset is hersteld. Controleer of de OS4-drivers daarbij passen.')
        dst=state.get('zip')
        def write():
            if kind=='update':f.verify_drivers(dst,state['package'])
            return f.install(r,i,d,new)
        state['ready']=False
        job(write,done)
    btn(bar,'Opnieuw scannen',scan);btn(bar,'Controleer online',compare)
    btn(bar,'Lokale ZIP',local);btn(bar,'SD-driver lezen',inspect)
    btn(row,'Bootback-up',lambda:action('backup'))
    btn(row,'Herstellen…',lambda:action('restore'))
    update=btn(row,'Stap 1  /  Firmware…',lambda:action('update'),'#00745d')
    drivers=btn(row,'Driverpakket',folder)
    btn(row,'Stap 2 op Amiga',instructions)
    def close():
        if not state.get('busy'):
            w.destroy()
            if root.state()=='withdrawn':root.destroy()
    w.protocol('WM_DELETE_WINDOW',close);drive.bind('<<ComboboxSelected>>',scan);scan()
    return w
