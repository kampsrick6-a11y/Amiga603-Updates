# SPDX-License-Identifier: GPL-2.0-or-later
import tkinter as tk
from tkinter import ttk,messagebox as mb,filedialog as fd
import queue,threading,os
from pathlib import Path
import core34 as f

def show(root):
    w=tk.Toplevel(root,bg='#edf3f9')
    w.title('AmiPi603 Studio 3.4   /   Firmware PAL')
    if root.state()!='withdrawn':w.transient(root)
    w.grab_set()
    def title(s):
        tk.Label(w,text=s,anchor='w',font=('Segoe UI',13,'bold'),bg='#10263f',fg='white',padx=20,pady=14).pack(fill='x')
    title('Firmware   /   PAL                                         v0.2.6   CM4')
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
            else:log('Gestopt. '+value)
        threading.Thread(target=run,daemon=True).start();poll()
    def scan(event=None):
        state.clear();info.config(state='normal');info.delete('1.0','end')
        try:
            choices=list(map(str,f.detect()));drive.config(values=choices)
            if drive.get() not in choices:drive.set(choices[0] if len(choices)==1 else '')
            if not drive.get():
                log('Kies een kaart.' if choices else 'Geen kaart. Controleer online kan het driverpakket alvast ophalen.');return
            r=Path(drive.get());ident=f.volume(r);old=f.read(r)
            state.update(root=r,id=ident,old=old)
            log(f'AMIPI603   {r}     Volume {ident}     |     Kernel   {", ".join(f.kernel(old)) or "onbekend"}')
            log('Firmware SHA-256   '+f.sha(old[f.IMG])[:24]+'…')
            log('Versie onbekend. Kies Controleer online voor vergelijking met PAL-releases.')
            log('De OS4-driverversie is niet zichtbaar op deze partitie.')
            log('Back-up bevat vier bootbestanden. Gebruik Volledige kopie voor apps en OS4.')
            log('Let op: een gekloonde kaart kan dezelfde volume-ID hebben.')
        except Exception as e:log(str(e))
        finally:busy(False)
    def instructions():
        mb.showinfo('Stap 2   /   AmigaOS 4.1', 'Kopieer Drivers026.zip naar de Amiga via je share of USB.\nPak uit op Work: en open een Shell in Drivers026.\n\nExecute Update-AmiPi603\n\nLet op eventuele kopieerfouten. Schakel daarna helemaal uit en weer in.\nControleer met   Version amigappc-sd.device\nVerwacht 1.6. Test daarna pas EmuBoot en ethernet.\n\nEen bootback-up op de laptop herstelt geen OS4-drivers.',parent=w)
    def folder():
        if state.get('zip'):os.startfile(str(state['zip'].parent))
    def compare():
        state['ready']=False
        state.pop('zip',None)
        old=state.get('old')
        log('GitHub   /   Officieel PAL-pakket en SHA-256 controleren…')
        def work():
            target=f.release(f.TARGET)
            dst=f.export_drivers(target)
            known={f.TARGET:target[f.IMG]}
            if old and old[f.IMG]!=target[f.IMG]:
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
        if not mb.askyesno('Schrijven naar SD-kaart',f'{label} op AMIPI603 {r} ({i})?\n\n'+ '\n'.join(names)+'\n\nEerst wordt een lokale back-up gemaakt. Laat de kaart zitten. De OS4-drivers veranderen niet mee. Controleer of de volledige back-up klaar is en dit de PAL-reservekaart is.',parent=w,default='no'):return
        def done(dest):
            scan();log('Schrijfcontrole geslaagd. Back-up in '+str(dest))
            if kind=='update':
                state['zip']=dst;busy(False)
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
