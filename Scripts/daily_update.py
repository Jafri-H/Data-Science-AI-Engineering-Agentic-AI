"""Update the existing learning portfolio; standard library only."""
import json, re, subprocess, math
from pathlib import Path
from datetime import date
from urllib.parse import quote
ROOT = Path(__file__).resolve().parents[1]
DB = ROOT/'Scripts/progress.json'
RANGES = [(1,25),(26,40),(41,55),(56,75),(76,85),(86,115),(116,135),(136,150),(151,160),(161,180),(181,195),(196,210),(211,220),(221,240),(241,255),(256,270)]
def git(*args):
    return subprocess.check_output(['git',*args],cwd=ROOT,text=True).strip()
def replace(text, pattern, value):
    result,n=re.subn(pattern,lambda m:value(m) if callable(value) else value,text,flags=re.M)
    if n!=1: raise ValueError(f'Expected one match, found {n}: {pattern}')
    return result
def render(readme, tracker, records):
    n=len(records); counts=[sum(a<=int(d)<=b for d in records) for a,b in RANGES]; full=sum(c==b-a+1 for c,(a,b) in zip(counts,RANGES)); pct=n/270*100
    bar='`'+'█'*int(n*20/270)+'░'*(20-int(n*20/270))+f'` **{pct:.2f}%**'
    for name in ['readme','tracker']:
        t=readme if name=='readme' else tracker
        t=replace(t,r'^`[█░]+` \*\*[\d.]+%\*\*$',bar)
        if name=='readme': readme=t
        else: tracker=t
    readme=replace(readme,r'(?<=Progress-)[^\n]+(?=-2563eb\?style=for-the-badge)',f'{n}%20of%20270%20days')
    readme=replace(readme,r'^\| \*\*\d+ / 270\*\* \| \*\*\d+\*\* \| \*\*\d+ / 16\*\* \| (.*)$',lambda m:f'| **{n} / 270** | **{270-n}** | **{full} / 16** | '+m[1])
    tracker=replace(tracker,r'Days-\d+%2F270-blue',f'Days-{n}%2F270-blue')
    tracker=replace(tracker,r'Phases-\d+%2F16-purple',f'Phases-{full}%2F16-purple')
    for label,value in [('Days completed',f'{n} / 270'),('Days remaining',str(270-n)),('Phases completed',f'{full} / 16'),('Actual hours',f'{sum(r["hours"] or 0 for r in records.values()):g} (recorded only)' if any(r['hours'] is not None for r in records.values()) else 'Not recorded')]:
        tracker=replace(tracker,rf'^\| {label} \| .* \|$',f'| {label} | {value} |')
    names=[]
    for i,((a,b),c) in enumerate(zip(RANGES,counts),1):
        p=f'{i:02}'; total=b-a+1; status='Completed' if c==total else 'In progress' if c else 'Pending'
        pattern=rf'^\| {p} \| (.*?) \| {a:03}–{b:03} \| .* \| .* \|$'
        m=re.search(pattern,tracker,re.M)
        if not m: raise ValueError('Missing phase '+p)
        names.append(m[1]); tracker=replace(tracker,pattern,f'| {p} | {m[1]} | {a:03}–{b:03} | {c}/{total} | {status} |')
        tracker=replace(tracker,rf'(<summary><b>Phase {p} — .*?</b> · )\d+/\d+ days</summary>',lambda m:m[1]+f'{c}/{total} days</summary>')
        folder=next((r['folder'].split('/')[0] for d,r in records.items() if a<=int(d)<=b),None)
        label=f'[{names[-1]}]({quote(folder)}/)' if folder else names[-1]
        readme=replace(readme,rf'^\| (?:\*\*)?{p}(?:\*\*)? \| .*? \| {a:03}–{b:03} \| .* \|$',f'| {p} | {label} | {a:03}–{b:03} | '+('✅ Completed' if c==total else '🟡 In progress' if c else '⚪ Planned')+' |')
    focus=next((f'Phase {i:02} — {name}' for i,(name,c,(a,b)) in enumerate(zip(names,counts,RANGES),1) if c<b-a+1),'Curriculum completed')
    readme=replace(readme,r'^\*\*Current focus:\*\*.*$',f'**Current focus:** {focus}  ')
    lines=[]
    for i,(a,b) in enumerate(RANGES,1):
        days=sorted((int(d),r) for d,r in records.items() if a<=int(d)<=b)
        if not days: continue
        lines += [f'### Phase {i:02} · {names[i-1]}','','| Day | Lesson | Status |','| :---: | :--- | :---: |']
        for d,r in days:
            link=quote(r['folder'])+'/'
            lines.append(f'| {d:03} | [{r["title"]}]({link}) | ✅ Completed |')
            score=lambda k: '—' if r[k] is None else f'{r[k]:g} ({r[k+"_source"]})'
            hours='—' if r['hours'] is None else f'{r["hours"]:g}'
            tracker=replace(tracker,rf'^\| {d:03} \| (?:Pending|Completed) \| .* \| .* \| .* \| .* \|$',f'| {d:03} | Completed | {hours} | {score("theory")} | {score("practical")} | [Day {d} materials]({link}) |')
        lines.append('')
    readme=replace(readme,r'(?ms)(?<=## Daily learning log\n).*?(?=^## Learning methodology)', '\n'+'\n'.join(lines)+'\n')
    tracker=tracker.replace('Progress is maintained manually until automation is configured.','Daily lesson progress is maintained by the local automation script. Project and checkpoint results are recorded separately.')
    return readme,tracker

def number(prompt,maximum):
    while True:
        s=input(prompt).strip()
        if not s:return None
        try:
            v=float(s)
            if math.isfinite(v) and 0<=v<=maximum:return v
        except ValueError:pass
        print(f'Enter a number from 0 to {maximum}, or leave blank.')
def main():
    if git('branch','--show-current')!='main':raise ValueError('Switch to main first.')
    if git('diff','--cached','--name-only'):raise ValueError('Unstage existing changes first.')
    if git('status','--porcelain','--','README.md','Progress-Tracker.md','Scripts/progress.json'):raise ValueError('Commit or resolve existing progress document changes first.')
    records=json.loads(DB.read_text(encoding='utf-8'))
    d=int(input('Completed day (1–270): ')); key=str(d)
    if not 1<=d<=270:raise ValueError('Invalid day.')
    if key in records:raise ValueError('Day already recorded; no changes made.')
    phase=next(i for i,(a,b) in enumerate(RANGES,1) if a<=d<=b)
    folders=list(ROOT.glob(f'Phase-{phase:02}-*/Day-{d:03}-*'))
    if len(folders)!=1 or not folders[0].is_dir():raise ValueError('Expected exactly one matching daily folder.')
    folder=folders[0]; required=['README.md','Notes.md','Lesson.ipynb','Exercises.ipynb','Assessment.ipynb','Revision.md']
    missing=[f for f in required if not (folder/f).is_file() or not (folder/f).stat().st_size]
    if missing:raise ValueError('Missing or empty files: '+', '.join(missing))
    title=input('Lesson title: ').strip()
    if not title or any(c in title for c in '|[]<>\\`*'):raise ValueError('Use a plain lesson title.')
    r={'title':title,'folder':folder.relative_to(ROOT).as_posix(),'hours':number('Actual hours (blank if unknown): ',24),'date':date.today().isoformat()}
    for k in ['theory','practical']:
        r[k]=number(f'{k.title()} score /50 (blank if unknown): ',50)
        r[k+'_source']='S'
        if r[k] is not None and input('Independently verified? [y/N]: ').lower()=='y':r[k+'_source']='V'
    records[key]=r
    paths=[ROOT/'README.md',ROOT/'Progress-Tracker.md',DB]
    old=[p.read_text(encoding='utf-8') for p in paths]
    new=[*render(old[0],old[1],records),json.dumps(records,ensure_ascii=False,indent=2)+'\n']
    print(f'Day {d:03}: {title}; {len(records)}/270 completed. Folder: {r["folder"]}')
    if input('Confirm completed lesson and update files? [y/N]: ').lower()!='y':return
    try:
        for p,s in zip(paths,new):p.write_text(s,encoding='utf-8')
    except OSError:
        for p,s in zip(paths,old):p.write_text(s,encoding='utf-8')
        raise
    subprocess.run(['git','diff','--stat'],cwd=ROOT,check=True)
    subprocess.run(['git','status','--short','--',r['folder']],cwd=ROOT,check=True)
    print('Review files for credentials before publishing.')
    if input('Stage and commit these files? [y/N]: ').lower()!='y':return
    subprocess.run(['git','add','--',r['folder'],'README.md','Progress-Tracker.md','Scripts/progress.json'],cwd=ROOT,check=True)
    subprocess.run(['git','diff','--cached','--stat'],cwd=ROOT,check=True)
    if input('Confirm commit? [y/N]: ').lower()!='y':return
    subprocess.run(['git','commit','-m',f'Day {d:03}: {title}'],cwd=ROOT,check=True)
    if input('Push to GitHub? [y/N]: ').lower()=='y':subprocess.run(['git','push','origin','main'],cwd=ROOT,check=True)
if __name__=='__main__':
    try:main()
    except (ValueError,OSError,subprocess.CalledProcessError) as e:print('Stopped:',e);raise SystemExit(1)
