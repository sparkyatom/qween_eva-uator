#!/usr/bin/env python3
"""Resumable Assignment 5/6 C evaluator using local Qwen2.5-Coder through Ollama."""
from __future__ import annotations
import argparse, csv, hashlib, json, os, re, shutil, subprocess, sys, tempfile, time, urllib.request
from datetime import datetime
from pathlib import Path

DEFAULT_MODEL = 'qwen2.5-coder:7b'
DEFAULT_URL = 'http://127.0.0.1:11434'
ASSIGNMENTS = {'5', '6'}
QUESTIONS = {
'5': '''ASSIGNMENT 5 — ISLAND DETECTION (10 MARKS)
Implement island detection in a 2-D character grid. Required function: void find_island(int i, int j, int island_count).
Requirements: (1) Return if (i,j) is outside actual grid bounds. (2) Return for water ('0') or visited cells. (3) Mark is_visited[i][j] = island_count. (4) Recursively visit all eight neighbours: horizontal, vertical and diagonal. (5) Traverse every cell; for each unvisited land ('1'), increment island_count and call find_island(i,j,island_count). (6) Print total island count and visited matrix with island IDs. Use recursive logic. Input format and harmless prompt/label differences are not prescribed.''',
'6': '''ASSIGNMENT 6 — HISTOGRAM OF STUDENT MARKS (10 MARKS)
N is student count; marks[N] contains marks. M is maximum mark, valid range [0,M]. B is positive bin size. Compute K = M/B + 1 using integer division. Create int hist[K], initialize every element to zero. For each student i, compute j=marks[i]/B and increment hist[j]. Print frequency of every bin, including empty bins. Example N=8, M=100, B=20, marks={0,18,20,39,40,78,99,100}; expected bins={2,2,1,1,1,1}. Use arrays and loops. Assume B>0 and marks are within [0,M]. Input format and harmless prompt/label differences are not prescribed.'''
}
RUBRICS = {
'5': ['Identifies land (1) and water (0), respecting actual grid bounds.', 'Uses recursive find_island logic with visited-cell protection.', 'Explores all eight neighbours, including diagonals.', 'Traverses the whole grid and assigns one island ID per connected component.', 'Prints total island count and visited matrix containing island IDs.'],
'6': ['Computes K=M/B+1 using integer division.', 'Initializes all K histogram bins to zero.', 'Counts each mark in marks[i]/B, including repeated marks.', 'Handles marks 0 and M and prints every bin, including empty bins.']}
SYSTEM = '''You are a fair university C programming evaluator. Judge only stated requirements and functional correctness. Do NOT grade optimality, complexity, memory efficiency, style, variable names, formatting, comments, or similarity to a reference. Correct but non-optimal code gets FULL MARKS (10/10). Do not invent requirements or demand unspecified input/output wording. GCC syntax-only compilation has passed. Do not claim code was executed; this is source-based review. Deduct only for concrete defects. If all requirements are clearly met, award 10. Return ONLY JSON: {"score": integer 0..10, "verdict":"CORRECT|PARTIALLY_CORRECT|INCORRECT", "criteria":[{"criterion":"...","status":"PASS|PARTIAL|FAIL","evidence":"..."}], "deductions":[{"marks":number,"reason":"..."}], "explanation":"..."}.'''
FIELDS = ['assignment','roll_number','filename','relative_path','status','marks_out_of_10','verdict','explanation','gcc_diagnostics']

def atomic_text(path: Path, content: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=path.name+'.', suffix='.tmp', dir=path.parent)
    try:
        with os.fdopen(fd, 'w', encoding='utf-8', newline='') as f:
            f.write(content); f.flush(); os.fsync(f.fileno())
        os.replace(tmp, path)
    finally:
        try: os.unlink(tmp)
        except FileNotFoundError: pass

def file_hash(p: Path):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024), b''): h.update(chunk)
    return h.hexdigest()

def identify(p: Path, root: Path):
    stem=p.stem; assignment=None; roll=stem
    m=re.search(r'(?i)(?:asn|assn|assignment|assign)[_-]?([56])[_-]+(.+)$', stem)
    if m: assignment, roll=m.group(1), m.group(2)
    if assignment is None:
        for part in reversed(p.relative_to(root).parts[:-1]):
            m=re.search(r'(?i)(?:assignment|assign|assn|asn)[ _-]*([56])', part)
            if m: assignment=m.group(1); break
            if part.strip() in {'5','6'}: assignment=part.strip(); break
    roll=re.sub(r'(?i)^(?:asn|assn|assignment|assign)[_-]?[56][_-]*','',roll).strip('_- ') or stem
    return assignment, roll

def gcc_check(p: Path, gcc: str, timeout: int):
    if not shutil.which(gcc): return False, f"Compiler {gcc!r} not found on PATH."
    try:
        r=subprocess.run([gcc,'-std=c11','-Wall','-Wextra','-fsyntax-only',str(p)],capture_output=True,text=True,timeout=timeout)
        return r.returncode==0, (r.stderr or r.stdout or '').strip()[:12000]
    except subprocess.TimeoutExpired: return False, f'GCC syntax check timed out after {timeout}s.'
    except Exception as e: return False, f'GCC invocation failed: {e}'

def ask_ollama(url, model, prompt, timeout, retries, num_ctx):
    payload={'model':model,'stream':False,'format':'json','messages':[{'role':'system','content':SYSTEM},{'role':'user','content':prompt}], 'options':{'temperature':0,'num_ctx':num_ctx}}
    data=json.dumps(payload).encode()
    last='Unknown Ollama error'
    for attempt in range(retries+1):
        req=urllib.request.Request(url.rstrip('/')+'/api/chat',data=data,headers={'Content-Type':'application/json'},method='POST')
        try:
            with urllib.request.urlopen(req,timeout=timeout) as response: body=json.loads(response.read().decode())
            content=body.get('message',{}).get('content','')
            if not content: raise RuntimeError(f'Empty Ollama response: {body}')
            result=json.loads(content)
            if not isinstance(result,dict): raise ValueError('Model response is not a JSON object')
            return result
        except Exception as e:
            last=str(e)
            if attempt<retries:
                delay=5*(attempt+1); print(f'  Ollama attempt {attempt+1} failed: {e}; retrying in {delay}s',flush=True); time.sleep(delay)
    raise RuntimeError(last)

def normalize(raw):
    try: score=max(0,min(10,int(round(float(raw.get('score',0)))))
    except (TypeError,ValueError): score=0
    verdict='CORRECT' if score==10 else ('INCORRECT' if score==0 else 'PARTIALLY_CORRECT')
    return {'score':score,'verdict':verdict,'criteria':raw.get('criteria',[]) if isinstance(raw.get('criteria',[]),list) else [],'deductions':raw.get('deductions',[]) if isinstance(raw.get('deductions',[]),list) else [],'explanation':str(raw.get('explanation','No explanation returned.'))}

def save(out: Path, rows, root, model, url, gcc, total):
    summary={'generated_at':datetime.now().astimezone().isoformat(),'input_directory':str(root),'model':model,'ollama_url':url,'compiler':gcc,'total_files':total,'completed_records':len(rows),'marking_policy':'Exactly 10 marks per assignment. GCC syntax failures receive 0/10. Correct functional implementations receive 10/10. Style/optimality are not graded. Source-based assessment, not execution-based.','results':rows}
    atomic_text(out/'evaluation_results.json',json.dumps(summary,indent=2,ensure_ascii=False))
    for a in ('5','6'):
        write_csv(out/f'assignment_{a}_results.csv',[r for r in rows if r.get('assignment')==a])
    write_csv(out/'all_assignments_results.csv',rows)

def write_csv(path: Path, rows):
    fd,tmp=tempfile.mkstemp(prefix=path.name+'.',suffix='.tmp',dir=path.parent)
    try:
        with os.fdopen(fd,'w',newline='',encoding='utf-8-sig') as f:
            w=csv.DictWriter(f,fieldnames=FIELDS); w.writeheader()
            for row in rows: w.writerow({k:row.get(k,'') for k in FIELDS})
            f.flush(); os.fsync(f.fileno())
        os.replace(tmp,path)
    finally:
        try: os.unlink(tmp)
        except FileNotFoundError: pass

def main():
    ap=argparse.ArgumentParser(description='Resumable Assignment 5/6 C evaluator using local Ollama.')
    ap.add_argument('--input-dir',required=True); ap.add_argument('--output-dir',default='evaluation_output')
    ap.add_argument('--model',default=os.getenv('OLLAMA_MODEL',DEFAULT_MODEL)); ap.add_argument('--ollama-url',default=os.getenv('OLLAMA_HOST',DEFAULT_URL))
    ap.add_argument('--gcc',default='gcc'); ap.add_argument('--gcc-timeout',type=int,default=20); ap.add_argument('--llm-timeout',type=int,default=300)
    ap.add_argument('--retries',type=int,default=1); ap.add_argument('--max-source-mb',type=float,default=2.0); ap.add_argument('--num-ctx',type=int,default=16384)
    ap.add_argument('--fresh',action='store_true',help='Ignore existing checkpoint and start from scratch.')
    args=ap.parse_args(); root=Path(args.input_dir).expanduser().resolve(); out=Path(args.output_dir).expanduser().resolve()
    if not root.is_dir(): print(f'ERROR: input directory not found: {root}',file=sys.stderr); return 2
    if root==out or root in out.parents: print('ERROR: output directory must be outside input directory.',file=sys.stderr); return 2
    out.mkdir(parents=True,exist_ok=True); files=sorted(p for p in root.rglob('*.c') if p.is_file())
    if not files: print(f'No .c files found under {root}',file=sys.stderr); return 2
    old=[]
    cp=out/'evaluation_results.json'
    if cp.exists() and not args.fresh:
        try: old=json.loads(cp.read_text(encoding='utf-8')).get('results',[])
        except Exception as e: print(f'WARNING: checkpoint unreadable; starting empty: {e}',flush=True)
    oldmap={r.get('relative_path'):r for r in old if r.get('relative_path')}
    done={}
    for p in files:
        rel=str(p.relative_to(root)); prev=oldmap.get(rel)
        if prev and prev.get('status') in {'EVALUATED','SYNTAX_ERROR','SKIPPED_UNKNOWN_ASSIGNMENT'}:
            try:
                if prev.get('source_sha256')==file_hash(p): done[rel]=prev
            except OSError: pass
    rows=[done[str(p.relative_to(root))] for p in files if str(p.relative_to(root)) in done]
    print(f'Found {len(files)} C files | Model: {args.model}',flush=True)
    print(f'Already completed unchanged: {len(rows)} | Checkpoint: {out}',flush=True)
    for idx,p in enumerate(files,1):
        rel=str(p.relative_to(root))
        if rel in done: print(f'[{idx}/{len(files)}] SKIP checkpoint: {rel}',flush=True); continue
        print(f'\n[{idx}/{len(files)}] START: {rel}',flush=True)
        assignment,roll=identify(p,root)
        try: digest=file_hash(p)
        except Exception: digest=''
        row={'assignment':assignment or 'UNKNOWN','roll_number':roll,'filename':p.name,'relative_path':rel,'source_sha256':digest,'status':'EVALUATION_ERROR','marks_out_of_10':'','verdict':'NOT_GRADED','criteria':[],'deductions':[],'explanation':'','gcc_diagnostics':''}
        try:
            if assignment not in ASSIGNMENTS:
                row.update(status='SKIPPED_UNKNOWN_ASSIGNMENT',explanation='Cannot infer assignment. Put file in ASN-5/ASN-6 or name it asn5_ROLL.c / asn6_ROLL.c.')
            elif p.stat().st_size>args.max_source_mb*1024*1024: raise ValueError(f'Source exceeds {args.max_source_mb} MB limit.')
            else:
                source=p.read_text(encoding='utf-8',errors='replace'); ok,diag=gcc_check(p,args.gcc,args.gcc_timeout); row['gcc_diagnostics']=diag
                if not ok: row.update(status='SYNTAX_ERROR',marks_out_of_10=0,verdict='INCORRECT',explanation='GCC syntax-only compilation failed; policy assigns 0/10. '+(diag[:2500] or 'No diagnostic produced.'))
                else:
                    print('  GCC PASS; waiting for Ollama assessment...',flush=True)
                    rubric='\n'.join(f'{i+1}. {x}' for i,x in enumerate(RUBRICS[assignment]))
                    prompt=f'''Evaluate this student's C submission. Assignment: {assignment}. Roll: {roll}. Filename: {p.name}.\nOFFICIAL QUESTION:\n{QUESTIONS[assignment]}\nCRITERIA:\n{rubric}\nRULES: Exactly 10 marks. If all functional requirements are satisfied, give 10/10. Do not deduct for non-optimal but correct code. Deduct only for concrete functional defects. Equivalent correct implementations receive credit. Input/output wording is unspecified. GCC syntax-only compilation passed. Source-based review only; do not claim execution.\nSOURCE CODE:\n```c\n{source}\n```\nReturn only the required JSON object.'''
                    assessed=normalize(ask_ollama(args.ollama_url,args.model,prompt,args.llm_timeout,args.retries,args.num_ctx))
                    row.update(status='EVALUATED',marks_out_of_10=assessed['score'],verdict=assessed['verdict'],criteria=assessed['criteria'],deductions=assessed['deductions'],explanation=assessed['explanation'])
        except KeyboardInterrupt:
            print('\nInterrupted. Saving all completed rows before exit.',flush=True); save(out,rows,root,args.model,args.ollama_url,args.gcc,len(files)); return 130
        except Exception as e:
            row.update(status='EVALUATION_ERROR',marks_out_of_10='',verdict='NOT_GRADED',explanation=f'NOT A STUDENT SCORE — evaluation failed: {e}')
        rows=[r for r in rows if r.get('relative_path')!=rel]; rows.append(row)
        save(out,rows,root,args.model,args.ollama_url,args.gcc,len(files))
        if row['status']=='EVALUATED': print(f"  SAVED: {row['marks_out_of_10']}/10 ({row['verdict']})",flush=True)
        elif row['status']=='SYNTAX_ERROR': print('  SAVED: 0/10 (GCC syntax error)',flush=True)
        else: print(f"  SAVED: {row['status']} — {row['explanation'][:200]}",flush=True)
    evaluated=sum(r.get('status')=='EVALUATED' for r in rows); syntax=sum(r.get('status')=='SYNTAX_ERROR' for r in rows); errors=sum(r.get('status')=='EVALUATION_ERROR' for r in rows)
    print('\nEvaluation pass finished.',flush=True); print(f'LLM evaluated: {evaluated} | Syntax errors: {syntax} | Evaluation errors (not marks): {errors}',flush=True)
    print(f'Results: {out}',flush=True)
    if errors: print('Run the same command again to retry EVALUATION_ERROR rows.',flush=True)
    return 0

if __name__=='__main__': raise SystemExit(main())
