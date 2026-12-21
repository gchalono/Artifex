import sys, os
from art import *

W=880
def header(b,t,kicker,title,sub=None,x=2,y=22):
    b.append(eyebrow(kicker,x,y,t))
    b.append(text(title,x,y+30,21,'semibold',t['ink'],tracking=-.2))
    if sub: b.append(text(sub,x,y+54,13,'sans',t['muted']))
    return y+74 if sub else y+52

def lifecycle(t):
    # README overview 880x340
    b=[]; y=header(b,t,'Execution model','The model proposes. The controller decides.',
        'Verification runs outside the coder’s conversation, and delivery needs a recorded approval.')
    stages=[('Plan',['read-only planner','criteria + checks'],'model'),
            ('Code',['one coder session','shell + edits'],'model'),
            ('Verify',['controller-run tests','Python differential*'],'gate'),
            ('Review',['fresh reviewer','criterion by criterion'],'gate'),
            ('Deliver',['local commit','push only if approved'],'plain')]
    x=2; w=158; gap=21; sy=y+18; h=86
    centers=[]
    for i,(ti,lines,k) in enumerate(stages):
        b.append(mono(f'0{i+1}',x+16,sy-8,t,10.5,t['faint']))
        b.append(node(x,sy,w,h,t,ti,lines,kind=k,title_size=16))
        centers.append(x+w/2)
        if i<4: b.append(arrow(x+w+3,sy+h/2,x+w+gap-3,sy+h/2,t))
        x+=w+gap
    # loops
    ly=sy+h+34
    b.append(elbow([(centers[2],sy+h),(centers[2],ly),(centers[1],ly),(centers[1],sy+h+4)],t,color=t['accent'],
        label_text='failed check: repair, up to 3 per verification step',lx=(centers[1]+centers[2])/2,ly=ly+18,lcolor=t['accent']))
    ly2=ly+48
    b.append(elbow([(centers[3]+30,sy+h),(centers[3]+30,ly2),(centers[1]-34,ly2),(centers[1]-34,sy+h+4)],t,color=t['slate'],
        label_text='revise: 2 nominal review rounds, hard cap 4  ·  confirmed conflicts pause for the operator',lx=430,ly=ly2+18,lcolor=t['slate']))
    b.append(caption('* Differential is optional and Python-only. A missing test command is recorded as absent verification, not as a pass.',2,ly2+48,t))
    return svg(W,ly2+64,b,'Artifex execution model','Plan, code, verify, review, deliver, with bounded repair and revision loops back to the coder.')

def architecture(t):
    b=[]; y=header(b,t,'System architecture','One process, one repository, one assignment',
        'The controller owns every lifecycle decision. Model sessions supply proposals, edits, and assessments.')
    # top row
    b.append(node(2,y,200,64,t,'Operator',['task · policy · prices'],'external'))
    b.append(arrow(206,y+32,228,y+32,t))
    b.append(node(232,y,250,64,t,'Standalone CLI',['explicit models, budget, review gates'],'plain'))
    b.append(arrow(486,y+32,508,y+32,t))
    b.append(node(512,y,366,64,t,'Run controller',['`pipeline.ts`  ·  phases, loops, delivery'],'controller'))
    cy=y+96
    cols=[(2,'Model sessions'),(300,'Repository and checks'),(598,'State and delivery')]
    for x,ti in cols:
        b.append(eyebrow(ti,x+2,cy,t,color=t['faint']))
    # controller bus
    b.append(elbow([(695,y+64),(695,cy-18),(140,cy-18)],t,head=False))
    for x,_ in cols: b.append(f'<line x1="{x+138}" y1="{cy-18}" x2="{x+138}" y2="{cy-8}" stroke="{t["line2"]}" stroke-width="1.4"/>')
    # col1
    yy=cy+12
    b.append(node(2,yy,276,58,t,'Planner',['read-only tools · criteria'],'model'))
    b.append(node(2,yy+68,276,58,t,'Coder',['edits + shell · one live session'],'model'))
    b.append(node(2,yy+136,276,58,t,'Fresh reviewer',['disposable probe copy, or static'],'model'))
    b.append(arrow(140,yy+194,140,yy+214,t))
    b.append(node(2,yy+218,276,64,t,'Pi runtime + BudgetGuard',['every request reserved before transport'],'gate'))
    b.append(arrow(140,yy+282,140,yy+302,t))
    b.append(node(2,yy+306,276,58,t,'Configured model provider',['live standalone use unverified'],'external'))
    # col2
    b.append(node(300,yy,276,58,t,'Inspection + repo map',['manifests · ranked context'],'plain'))
    b.append(node(300,yy+68,276,58,t,'Candidate clone',['pinned base · feature branch'],'store'))
    b.append(node(300,yy+136,276,58,t,'Verification subprocess',['controller executes the tests'],'gate'))
    b.append(node(300,yy+204,276,58,t,'Behavioral differential',['optional · Python · base vs candidate'],'gate'))
    b.append(node(300,yy+272,276,58,t,'Browser broker',['code only · not packaged'],'external'))
    b.append(caption('Tests are coder-editable;',300,yy+356,t)); b.append(caption('execution is procedural',300,yy+373,t)); b.append(caption('independence, not an oracle.',300,yy+390,t))
    # col3
    b.append(node(598,yy,280,80,t,'Run directory',['`state.json  budget.json`','events · patches · report'],'store'))
    b.append(arrow(738,yy+80,738,yy+100,t))
    b.append(node(598,yy+104,280,58,t,'Local commit',['approved or unapproved'],'plain'))
    b.append(arrow(738,yy+162,738,yy+182,t))
    b.append(node(598,yy+186,280,64,t,'Delivery gate',['approval · latest tests · fingerprint'],'gate'))
    b.append(arrow(738,yy+250,738,yy+270,t))
    b.append(node(598,yy+274,280,58,t,'Git remote / optional PR',['explicit flag · never forced or merged'],'external'))
    fy=yy+404
    b.append(f'<line x1="2" y1="{fy}" x2="878" y2="{fy}" stroke="{t["line"]}"/>')
    b.append(text('No queue, database, daemon, or dashboard in this distribution — and no sandbox.',2,fy+24,12.5,'medium',t['ink']))
    b.append(caption('Shell-capable agents inherit host permissions. Tool allowlists and disposable copies are conventions, not an OS boundary.',2,fy+44,t))
    return svg(W,fy+60,b,'Artifex system architecture','Operator and CLI feed a run controller that coordinates model sessions, repository checks, and state and delivery.')

FIGS={'lifecycle':lifecycle,'architecture':architecture}
def phases(t):
    b=[]; y=header(b,t,'Lifecycle','Eight phases, and failure can exit from any of them',
        'A pause is not a phase: it is a persisted tradeoff_required outcome with an operator interrupt.')
    row1=[('preparing',['clone · pin base','feature branch'],'plain'),('planning',['inspect · repo map','criteria + commands'],'model'),
          ('coding',['one coder session','STATUS marker'],'model'),('verifying',['tests, then differential','absent is not a pass'],'gate')]
    row2=[('reviewing',['fresh session each round','fail-closed parsing'],'gate'),('committing',['patch + local commit','even when unapproved'],'plain'),
          ('delivering',['explicit flag + gate','normal push, optional PR'],'plain'),('done',['success or unapproved','report written'],'good')]
    w=202; gap=24; h=78
    for r,row in enumerate([row1,row2]):
        sy=y+14+r*132
        for i,(ti,lines,k) in enumerate(row):
            x=2+i*(w+gap)
            b.append(node(x,sy,w,h,t,ti,lines,kind=k,title_size=15))
            if i<3: b.append(arrow(x+w+3,sy+h/2,x+w+gap-3,sy+h/2,t))
    # verifying down to reviewing? Row2 starts left; snake: verifying (right) down then left to reviewing top? Instead elbow right side down to delivering? Hmm sequence verifying->reviewing leftmost: long line below row1
    b.append(elbow([(777,y+14+78),(777,y+112),(103,y+112),(103,y+14+132-4)],t,label_text='checks pass, absent, or eligible conflict',lx=440,ly=y+106))
    # loops annotations below
    fy=y+14+132+78+26
    items=[('Repair loop','verifying back to coding, up to 3 repairs per step',t['accent']),
           ('Revision loop','reviewing back to coding; one redesign per sequence',t['slate']),
           ('Operator pause','confirmed conflict only; reject ends the run',t['warn']),
           ('Failure exit','state, candidate.patch, and report.md are preserved',t['muted'])]
    for i,(ti,sub,c) in enumerate(items):
        x=2+i*222
        b.append(f'<rect x="{x}" y="{fy}" width="26" height="3" rx="1.5" fill="{c}"/>')
        b.append(text(ti,x,fy+24,13,'semibold',t['ink']))
        for j,l in enumerate(wrap(sub,200,11.5)): b.append(text(l,x,fy+42+j*15,11.5,'sans',t['muted']))
    return svg(W,fy+96,b,'Artifex lifecycle phases','Preparing through done, with repair, revision, operator pause, and failure exits.')

def loops(t):
    b=[]; y=header(b,t,'Review and repair','Two bounded loops, counted differently',
        'Repairs reset at every verification step. Review rounds are capped per sequence, and an operator decision starts a new one.')
    # Inner panel
    b.append(card(2,y+8,428,252,t,fill='none',stroke=t['line'],r=12))
    b.append(eyebrow('Inner loop · verification',20,y+36,t))
    b.append(node(20,y+52,180,66,t,'Verify',['tests, then','differential'],'gate'))
    b.append(node(232,y+52,180,66,t,'Coder repair',['failure evidence','counterexample'],'model'))
    b.append(arrow(204,y+78,228,y+78,t,color=t['accent'],label_text='fail',ly=y+46,lcolor=t['accent']))
    b.append(elbow([(322,y+118),(322,y+148),(110,y+148),(110,y+122)],t,color=t['accent'],label_text='up to 3 repairs this step  ·  4 check runs at most',lx=216,ly=y+168,lcolor=t['accent']))
    b.append(text('Exhausted: terminal failure, candidate patch kept.',20,y+204,12.5,'medium',t['ink']))
    b.append(caption('One escape hatch: tests pass, differential fails, and the',20,y+226,t))
    b.append(caption('coder files a well-formed conflict claim for review.',20,y+243,t))
    # Outer
    b.append(card(450,y+8,428,252,t,fill='none',stroke=t['line'],r=12))
    b.append(eyebrow('Outer loop · review',468,y+36,t,color=t['slate']))
    b.append(node(468,y+52,180,66,t,'Fresh reviewer',['all criteria must','be literally true'],'gate'))
    b.append(node(680,y+52,180,66,t,'Coder revision',['findings + prior','rounds in sequence'],'model'))
    b.append(arrow(652,y+78,676,y+78,t,color=t['slate'],label_text='revise',ly=y+46,lcolor=t['slate']))
    b.append(elbow([(770,y+118),(770,y+148),(558,y+148),(558,y+122)],t,color=t['slate'],label_text='re-verify, then review again',lx=664,ly=y+168,lcolor=t['slate']))
    rows=[('2','nominal rounds per sequence'),('4','hard cap; grace needs fewer issues or a redesign'),('1','redesign per sequence, triggered by a stall')]
    for i,(n,s) in enumerate(rows):
        yy=y+196+i*22
        b.append(text(n,468,yy,15,'semibold',t['accent'])); b.append(text(s,492,yy,12,'sans',t['muted']))
    fy=y+284
    b.append(node(2,fy,276,66,t,'Approve',['differential cannot be failing'],'good'))
    b.append(node(300,fy,276,66,t,'Confirmed conflict',['pause for the operator'],'warn'))
    b.append(node(598,fy,280,66,t,'Round limit, no grace',['unapproved · local commit · no push'],'plain'))
    b.append(caption('Convergence means a strictly smaller issue count. The controller does not compare issue identity, and evidence text is checked for presence, not truth.',2,fy+92,t))
    return svg(W,fy+108,b,'Review and repair loops','Inner verification loop with up to three repairs per step; outer review loop capped at four rounds per sequence.')

def budget(t):
    b=[]; y=header(b,t,'Budget accounting','Reserved before transport, settled on usage',
        'An estimated, operator-priced guard around every model request. It is not a provider-enforced billing cap.')
    steps=[('Request',['turn, or compaction','summary'],'model'),('Cap + estimate',['output cap written in','bytes / 3 input tokens'],'plain'),
           ('Reserve',['persisted before','anything is sent'],'gate'),('Provider',['transport',''],'external'),('Settle',['greater of computed','or reported cost'],'plain')]
    w=158; gap=21; sy=y+20; h=84
    for i,(ti,lines,k) in enumerate(steps):
        x=2+i*(w+gap); lines=[l for l in lines if l]
        b.append(node(x,sy,w,h,t,ti,lines,kind=k,title_size=14.5))
        if i<4: b.append(arrow(x+w+3,sy+h/2,x+w+gap-3,sy+h/2,t))
    # refusal
    rx=2+2*(w+gap)+w/2
    b.append(elbow([(rx,sy+h),(rx,sy+h+26),(172,sy+h+26),(172,sy+h+48)],t,color=t['accent']))
    b.append(node(2,sy+h+52,340,62,t,'Refused before transport',['estimate exceeds limit minus committed and pending'],'warn'))
    b.append(node(380,sy+h+52,240,62,t,'budget.json',['atomic replacement, every step'],'store'))
    b.append(node(638,sy+h+52,240,62,t,'Shared ledger (optional)',['sequential runs · no lock'],'store'))
    fy=sy+h+146
    notes=[('Missing usage','The full reservation stays charged, because the provider may still bill it.'),
           ('Settlement can exceed the limit','The guard checks reservations, then charges actuals without a post-check.'),
           ('One price table','All three roles share the operator-supplied rates, even on different models.')]
    for i,(ti,s) in enumerate(notes):
        x=2+i*298
        b.append(text(ti,x,fy,13,'semibold',t['ink']))
        for j,l in enumerate(wrap(s,272,11.5)): b.append(text(l,x,fy+19+j*15,11.5,'sans',t['muted']))
    return svg(W,fy+72,b,'Budget accounting','Requests are capped, estimated, and reserved before transport, or refused; usage settles the reservation afterward.')

def recovery(t):
    b=[]; y=header(b,t,'Context and recovery','Compaction is Pi’s. Recovery is Artifex’s.',
        'Two different mechanisms, deliberately not one memory box.')
    b.append(eyebrow('During a run · compaction',2,y+16,t,color=t['faint']))
    steps=[('Long coder session',['Pi threshold or','overflow retry'],'model'),('Summary request',['through the same','BudgetGuard'],'gate'),
           ('Summary in place',['older turns replaced','recent turns kept'],'plain'),('Re-anchor',['task + criteria','restated verbatim'],'good')]
    w=202; gap=24; sy=y+30; h=76
    for i,(ti,lines,k) in enumerate(steps):
        x=2+i*(w+gap); b.append(node(x,sy,w,h,t,ti,lines,kind=k,title_size=14.5))
        if i<3: b.append(arrow(x+w+3,sy+h/2,x+w+gap-3,sy+h/2,t))
    b.append(caption('The re-anchor is coder-only. Planner and reviewer compactions are counted in state, not re-anchored.',2,sy+h+24,t))
    y2=sy+h+62
    b.append(eyebrow('After an interruption · cursor recovery',2,y2,t,color=t['faint']))
    steps2=[('Checkpoint',['cursor written','before each step'],'store'),('Crash or limit',['state + budget','on disk'],'warn'),
            ('Resume gate',['resumeDisposition','refuses weakened gates'],'gate'),('Replay one step',['code, verify, or review','counters intact'],'plain')]
    sy2=y2+14
    for i,(ti,lines,k) in enumerate(steps2):
        x=2+i*(w+gap); b.append(node(x,sy2,w,h,t,ti,lines,kind=k,title_size=14.5))
        if i<3: b.append(arrow(x+w+3,sy2+h/2,x+w+gap-3,sy2+h/2,t))
    fy=sy2+h+30
    notes=[('No transcript survives','A resumed coder knows the task, criteria, saved instruction, and what it reads from disk.'),
           ('Terminal stays terminal','Exhausted repairs, blocked, and unapproved runs cannot resume into extra chances.'),
           ('Best-effort reconciliation','Commit and PR adoption is pattern matching, not exactly-once delivery.')]
    for i,(ti,s) in enumerate(notes):
        x=2+i*298; b.append(text(ti,x,fy,13,'semibold',t['ink']))
        for j,l in enumerate(wrap(s,272,11.5)): b.append(text(l,x,fy+19+j*15,11.5,'sans',t['muted']))
    return svg(W,fy+72,b,'Compaction and recovery','Pi compaction with a budgeted summary and coder re-anchor, separately from cursor-based recovery after interruption.')

def evaluation(t):
    b=[]; y=header(b,t,'Evaluation boundaries','Four kinds of evidence. They do not add up to one rate.',
        'Each lane says what it can establish, and the missing middle of the live experiment is drawn as missing.')
    lanes=[
      ('Offline regression tests','CI · 223/223',t['good'],t['good_bg'],'12 test files · typecheck, build, CLI smoke · one Chromium E2E quarantined by name','Contract coverage at a pinned commit. Not a live-model benchmark or security certification.'),
      ('Scripted controller replay','RECORDED · 3/3',t['good'],t['good_bg'],'Predefined model responses · real controller, Git, Python · fresh-clone acceptance','Exercises the harness path end to end. Says nothing about live model ability.'),
      ('Historical Fusion runs','REPORTED · 7/14 APPROVED',t['warn'],t['warn_bg'],'Earlier revisions, live providers · parse fixture rerun in CI today','Pipeline approvals, not independent correctness. Raw traces live in Fusion.'),
      ('Controlled live comparison','PROTOCOL ONLY',t['accent'],t['accent_bg'],'Frozen manifest · seeded schedule · offline scorer with synthetic tests','Baseline, held-out tasks, grader, and executor do not exist yet. No results.')]
    sy=y+14
    for i,(ti,pill_s,c,bg,what,limit) in enumerate(lanes):
        yy=sy+i*100
        b.append(card(2,yy,876,88,t,fill='none' if i==3 else t['panel'],stroke=t['accent'] if i==3 else t['line'],dash='6 5' if i==3 else None,r=12,sw=1.4 if i==3 else 1.2))
        b.append(mono(f'0{i}',20,yy+34,t,11,t['faint']))
        b.append(text(ti,58,yy+34,16,'semibold',t['ink']))
        p,w_=pill(0,0,pill_s,t,c,bg)
        # reposition pill right
        b.append(f'<g transform="translate({858-w_} {yy+16})">'+p+'</g>')
        b.append(text(what,58,yy+57,12.5,'sans',t['muted']))
        b.append(text(limit,58,yy+76,12,'sans',t['faint']))
        # limit as second line inside? increase: place at yy+76 too low (card80) -> adjust below
    # redo limits inside by shifting? We'll overlay limit right side? Simpler: return with limits under what using smaller card spacing handled in v2
    b.append(caption('Beneath all four: the in-run gates themselves. Controller tests, the Python differential, and a fresh reviewer separate who executes and who judges,',2,sy+412,t))
    b.append(caption('but they share one trusted host and coder-editable tests. A pipeline approval is a recorded disposition, not correctness.',2,sy+430,t))
    return svg(W,sy+446,b,'Evaluation boundaries','In-run gates, scripted replay, historical Fusion runs, and a protocol-only controlled comparison.')


def historical(t):
    b=[]; y=header(b,t,'Historical Fusion runs','14 live attempts, 7 pipeline approvals',
        'Earlier orchestrator revisions, reported from Fusion pull requests. Approval is not independent correctness.')
    rows=[('Greenfield expense tracker CLI',2,1,'44.1 s · $0.0045'),
          ('Brownfield expense tracker extension',5,3,'133 s · $0.0188'),
          ('SQLite web application',1,1,'170 s · $0.0255'),
          ('humanize upstream bug',1,1,'66 s · $0.0106'),
          ('parse backtracking bug, original',3,0,'no approval'),
          ('parse PR1, planner vs operator spec',2,1,'1 approved, 1 failed')]
    sy=y+26
    b.append(eyebrow('Task',2,sy-8,t,color=t['faint'])); b.append(eyebrow('Attempts',430,sy-8,t,color=t['faint'])); b.append(eyebrow('Successful run',700,sy-8,t,color=t['faint']))
    for i,(ti,n,a,note) in enumerate(rows):
        yy=sy+12+i*44
        b.append(f'<line x1="2" y1="{yy-16}" x2="878" y2="{yy-16}" stroke="{t["line"]}"/>')
        b.append(text(ti,2,yy+8,13.5,'medium',t['ink']))
        for j in range(n):
            x=442+j*30
            if j<a: b.append(f'<circle cx="{x}" cy="{yy+3}" r="7" fill="{t["accent"]}"/>')
            else: b.append(f'<circle cx="{x}" cy="{yy+3}" r="7" fill="none" stroke="{t["line2"]}" stroke-width="1.6"/>')
        b.append(text(f'{a}/{n}',610,yy+8,12.5,'mono',t['muted']))
        b.append(text(note,700,yy+8,12,'mono',t['muted']))
    fy=sy+12+6*44+6
    b.append(f'<circle cx="9" cy="{fy}" r="6" fill="{t["accent"]}"/>'); b.append(text('pipeline approved',22,fy+4,11.5,'sans',t['muted']))
    b.append(f'<circle cx="170" cy="{fy}" r="6" fill="none" stroke="{t["line2"]}" stroke-width="1.6"/>'); b.append(text('not approved',183,fy+4,11.5,'sans',t['muted']))
    b.append(caption('Costs are estimates under the rate assumptions of those runs. Failed attempts also consumed time and cost, and a later PR3 parse',2,fy+30,t))
    b.append(caption('sample is excluded from this denominator. The parse fixture in CI is the only piece rerun today.',2,fy+48,t))
    return svg(W,fy+64,b,'Historical Fusion runs','Fourteen live attempts across six tasks, seven pipeline approvals, with per-task outcomes.')

def protocol(t):
    b=[]; y=header(b,t,'Proposed experiment','48 planned attempts, none of them run',
        'Eight independently authored tasks, two matched arms, three repetitions. The protocol and scorer exist; the experiment does not.')
    # equation
    items=[('8','independent tasks'),('x',''),('2','matched arms'),('x',''),('3','repetitions'),('=',''),('48','planned attempts')]
    x=2; sy=y+18
    for n,l in items:
        if n in 'x=':
            b.append(text('×' if n=='x' else '=',x,sy+38,22,'sans',t['faint'])); x+=44
        else:
            b.append(text(n,x,sy+40,40,'semibold',t['accent'] if n=='48' else t['ink'],tracking=-.5))
            b.append(text(l,x,sy+64,11.5,'sans',t['muted'])); x+=150 if n!='48' else 120
    y2=sy+104
    b.append(node(2,y2,276,72,t,'Single coder',['same model, tools, caps','runner not implemented'],'external'))
    b.append(node(302,y2,276,72,t,'Artifex',['planner, coder, gates, review','all overhead charged'],'plain'))
    b.append(node(602,y2,276,72,t,'Independent grading',['hidden verifier, fresh env','grader not implemented'],'external'))
    b.append(text('vs',290,y2+40,12,'mono',t['faint'],anchor='middle')); b.append(arrow(582,y2+36,598,y2+36,t))
    fy=y2+104
    notes=[('Primary endpoint','Externally passing candidates over all planned attempts. Unknowns count as non-successes.'),
           ('Also reported','False approvals, estimated cost including failures, elapsed time, failure class. No best-of-k.'),
           ('Gates before any run','Validated baseline and verifiers, isolation audit, explicit paid-inference approval.')]
    for i,(ti,s) in enumerate(notes):
        x=2+i*298; b.append(text(ti,x,fy,13,'semibold',t['ink']))
        for j,l in enumerate(wrap(s,272,11.5)): b.append(text(l,x,fy+19+j*15,11.5,'sans',t['muted']))
    return svg(W,fy+72,b,'Proposed controlled experiment','Eight tasks, two arms, three repetitions, 48 planned attempts, protocol only.')

FIGS.update({'historical':historical,'protocol':protocol,'phases':phases,'loops':loops,'budget':budget,'recovery':recovery,'evaluation':evaluation})

if __name__=='__main__':
    import cairosvg
    names=sys.argv[1:] or list(FIGS)
    os.makedirs('out',exist_ok=True)
    for n in names:
        for th,t in THEMES.items():
            s=FIGS[n](t)
            # add bg for preview only via separate file
            open(f'out/{n}-{th}.svg','w').write(s)
            prev=s
            # insert bg after desc
            i=prev.find('</desc>')+7
            prev=prev[:i]+f'\n<rect width="100%" height="100%" fill="{t["bg"]}"/>'+prev[i:]
            open('/tmp/prev.svg','w').write(prev)
            cairosvg.svg2png(url='/tmp/prev.svg',write_to=f'out/{n}-{th}.png',output_width=1320)
    print('ok',names)
