"""Build dependency-free standalone examples. Trusted repository sources only; not an HTML sanitizer."""
from pathlib import Path
import json, html, hashlib
R=Path(__file__).resolve().parents[1]
def write(p,s):
 p=R/p;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s,encoding='utf-8')
def read(p):return (R/p).read_text(encoding='utf-8')
def esc(x):return html.escape(str(x),quote=True)
css=read('design-system/tokens.css')+read('design-system/base.css')
js=read('financial/math.js')+read('animations/effects.js')+read('tools/runtime.js')
def block(title,body,k='DESIGN PATTERN'):
 return f'<section class="shell"><p class="kicker">{k}</p><h2>{title}</h2>{body}</section>'
def card(title,body):return f'<article class="card"><h3>{title}</h3>{body}</article>'
def grid(items,n=3):return f'<div class="grid{n}">'+''.join(card(*x) for x in items)+'</div>'
chart='''<svg class="chart" role="img" aria-label="Fictional price series from 100 to 103 points; not live data" viewBox="0 0 400 190"><path class="gridline" d="M35 30H385 M35 75H385 M35 120H385 M35 160H385"/><text x="0" y="35">108</text><text x="0" y="80">104</text><text x="0" y="125">100</text><text x="0" y="165">96</text><polyline class="trend" points="45,120 110,98 175,109 240,75 305,131 370,86"/><text x="40" y="180">D1</text><text x="355" y="180">D6</text></svg><p class="muted">Illustrative points: 100, 102, 101, 104, 99, 103.</p>'''
candles='<svg class="chart" role="img" aria-label="Six fictional daily candles, values listed in table below" viewBox="0 0 400 200"><path class="gridline" d="M30 30H385 M30 75H385 M30 120H385 M30 165H385"/>'
rows=[(100,103,99,102),(102,104,100,101),(101,106,100,105),(105,107,103,104),(104,105,98,99),(99,104,98,103)]
y=lambda v:175-(v-96)*12
for i,(o,h,l,c) in enumerate(rows):
 x=50+i*60;cl='up' if c>=o else 'down';candles+=f'<line class="{cl}" x1="{x}" y1="{y(h)}" x2="{x}" y2="{y(l)}" stroke-width="2"/><rect class="{cl}" x="{x-10}" y="{min(y(o),y(c))}" width="20" height="{abs(y(o)-y(c))}"/><text x="{x-8}" y="192">{i+1}</text>'
candles+='</svg><details><summary>Fictional OHLC values</summary><div class="tablewrap"><table><caption>Illustrative points</caption><thead><tr>'+''.join(f'<th scope="col">{h}</th>' for h in ['Day','Open','High','Low','Close'])+'</tr></thead><tbody>'+''.join('<tr>'+''.join(f'<td>{v}</td>' for v in (i+1,*r))+'</tr>' for i,r in enumerate(rows))+'</tbody></table></div></details>'
heat='<div class="heatmap">'+''.join(f'<div class="{"gain" if v>=0 else "loss"}"><strong>{n}</strong><br>{v:+.1f}%</div>' for n,v in [('A',1.2),('B',-.8),('C',.4),('D',-1.5),('E',0),('F',2.1)])+'</div><p class="muted">Fictional categories; equal tile sizes do not encode capitalization.</p>'
calcs={
'risk':('Position sizing lab',[('Capital (₹)',100000,0,1e8,.01),('Loss budget (₹)',1000,0,1e8,.01),('Entry (₹)',250,.01,1e6,.01),('Modeled exit (₹)',245,0,1e6,.01),('Round-trip cost per unit (₹)',1,0,1e6,.01)],'Long cash position only. Modeled stop execution is not guaranteed. Quantity is capped by both budget and capital; excludes taxes not entered and gap risk.'),
'payoff':('Bull call spread expiry lab',[('Underlying at expiry (₹)',110,0,1e6,.01),('Lower strike (₹)',100,0,1e6,.01),('Upper strike (₹)',120,0,1e6,.01),('Net debit per unit (₹)',5,.01,1e6,.01),('Units',25,1,1e6,1)],'Fictional European-style expiry payoff. Excludes fees, early exercise, settlement and liquidity effects.'),
'compound':('Compound growth lab',[('Principal (₹)',10000,0,1e8,.01),('Annual assumed return (%)',8,-99.99,100,.01),('Years',5,0,100,.1)],'Annual compounding, fixed hypothetical rate, no contributions or fees. Not a forecast or guarantee.'),
'cost':('Subscription cost lab',[('Monthly charge (₹)',499,0,1e6,.01),('Months',12,1,120,1),('Setup fee (₹)',100,0,1e6,.01),('Total tax for period (₹)',0,0,1e6,.01)],'Fictional fixed monthly plan, not actual STOXRA pricing. Enter all applicable taxes and fees; excludes price changes and variable usage.')}
def calculator(k):
 t,fields,note=calcs[k];return '<form class="card" data-calculator="'+k+'"><h3>'+t+'</h3>'+''.join(f'<label>{n}<input type="number" value="{v}" min="{lo}" max="{hi}" step="{step}" required></label>' for n,v,lo,hi,step in fields)+'<output class="metric" aria-live="polite">Enable JavaScript to calculate.</output><button type="reset" class="secondary">Reset</button><p class="muted">'+note+'</p></form>'
faq='<details><summary>Are these real market figures?</summary><p>No. The examples use fictional values for learning.</p></details><details><summary>Can this predict trading outcomes?</summary><p>No. Actual outcomes depend on market conditions, costs and execution.</p></details><details><summary>How can I reuse the design?</summary><p>Read the catalogue and source, then adapt the copy and test the exact resulting page.</p></details>'
steps=''.join(f'<div class="step"><span class="stepnum">{i}</span><div><h3>{t}</h3><p>{d}</p></div></div>' for i,(t,d) in enumerate([('Define','Write the objective and constraints.'),('Model','Use clearly stated hypothetical assumptions.'),('Review','Check adverse scenarios and verify evidence.')],1))
compare='<div class="tablewrap"><table><caption>Fictional workflow comparison</caption><thead><tr><th scope="col">Criterion</th><th scope="col">Guided study</th><th scope="col">Independent lab</th></tr></thead><tbody><tr><th scope="row">Support</th><td>Step-by-step examples</td><td>Self-directed exploration</td></tr><tr><th scope="row">Data</th><td>Illustrative</td><td>Illustrative</td></tr><tr><th scope="row">Execution</th><td>No orders</td><td>No orders</td></tr><tr><th scope="row">Limitations</th><td>Fixed examples</td><td>Assumption dependent</td></tr></tbody></table></div>'
replay='<div class="card"><h3>Price replay</h3>'+chart+'<output aria-live="polite">Step 1 of 6 · price 100 illustrative points</output><button type="button" data-replay>Next step</button></div>'
features=grid([('Understand','<p>Explain the idea in everyday language.</p>'),('Explore','<p>Change one assumption at a time.</p>'),('Review','<p>Compare both favorable and adverse scenarios.</p>')])
bento='<div class="bento"><article class="card wide"><h3>See the whole workflow</h3>'+chart+'</article>'+card('Model','<p>Test a small hypothetical example.</p>')+card('Evaluate','<p>Read the assumptions and limitations.</p>')+'</div>'
cta='<div class="card"><h2>Continue at your own pace.</h2><p>Review the example before deciding what to learn next.</p><a class="btn" href="#main">Return to overview</a></div>'
components={'feature-grid':features,'bento-features':bento,'timeline':steps,'faq':faq,'comparison-table':compare,'risk-note':'<aside class="note"><strong>Risk and assumptions</strong><p>These examples are illustrative; they do not predict actual outcomes.</p></aside>','next-step':cta,'price-replay':replay,'split-content':'<div class="split"><div><h3>Make the relationship visible</h3><p>Explain what the chart means and where it stops being reliable.</p></div><div class="card">'+chart+'</div></div>','metrics':grid([('Initial value','<span class="metric">100</span><small>Illustrative points</small>'),('Final value','<span class="metric">103</span><small>Illustrative points</small>'),('Change','<span class="metric gain">+3%</span><small>Fictional sample</small>')]),'checklist':'<fieldset class="card"><legend>Review checklist</legend><label><input type="checkbox"> Assumptions reviewed</label><label><input type="checkbox"> Risks understood</label><label><input type="checkbox"> Example calculations checked</label><p class="muted">Self-assessment only; not a qualification.</p></fieldset>','toc':'<nav class="card toc" aria-label="Sections"><a href="#main">Overview</a><a href="#details">Details</a><a href="#faq">Questions</a></nav>'}
charts={'line-chart':chart,'candlestick-chart':candles,'heatmap':heat}
for k,v in components.items():write(f'components/{k}.html',v+'\n')
for k,v in charts.items():write(f'financial/{k}.html',v+'\n')
for k in calcs:write(f'financial/{k}.html',calculator(k)+'\n')
# Each template has a distinct section arrangement, not a clone of reference sites.
templates=[
('learning-guide','Learning guide','Groww','Understand compounding','A plain-language guide with a practical example.','editorial','light',['toc','split-content','compound','faq']),
('product-landing','Product landing','Upstox','See the workflow clearly','An original product presentation skeleton, with no unverified product claims.','cinema','light',['bento-features','timeline','next-step','faq']),
('market-workspace','Market workspace','TradingView','Explore a fictional market','An analytical workspace with labeled charts and a heatmap.','split','dark',['metrics','candlestick-chart','heatmap','price-replay']),
('strategy-studio','Options strategy studio','Dhan','Model the payoff before you act','Explore a hypothetical spread under clearly stated assumptions.','split','light',['payoff','comparison-table','risk-note','faq']),
('program-overview','Program overview','FundedNext','Know the rules before you choose','A premium journey layout for a fictional learning program, not a funded account offer.','cinema','dark',['timeline','comparison-table','checklist','faq']),
('pricing-comparison','Pricing comparison','Upstox / FundedNext','Compare the complete cost','A transparent pricing design with fictional charges and equal evaluation criteria.','center','light',['comparison-table','cost','risk-note','faq']),
('risk-workshop','Risk workshop','Dhan / Groww','Start with the downside','A practical worksheet for understanding modeled loss and exposure.','editorial','light',['risk','split-content','checklist','faq']),
('scrollytelling','Scrollytelling','Cross-platform','From idea to evidence','A paced narrative with a sticky supporting diagram and normal scrolling.','editorial','dark',['split-content','price-replay','timeline','faq']),
('onboarding','Onboarding tutorial','Upstox / Dhan','Learn one step at a time','A self-paced guide with a checklist and no automatic enrollment.','center','light',['timeline','checklist','feature-grid','next-step']),
('calculator-hub','Calculator hub','Groww','Choose the right learning tool','Four educational calculators with explicit assumptions.','center','light',['compound','risk','payoff','cost','faq'])]
allblocks={**components,**charts,**{k:calculator(k) for k in calcs}}
def hero(title,desc,style):
 content=f'<p class="kicker">STOXRA DESIGN ENGINE / DEMO</p><h1>{esc(title)}</h1><p>{esc(desc)}</p><div class="actions"><a class="btn" href="#details">Explore the example</a></div>'
 if style in ['split','cinema']:content='<div class="split"><div>'+content+'</div><div class="card">'+chart+'</div></div>'
 return f'<section class="hero hero--{style}"><div class="shell">{content}</div></section>'
def header(home):return f'<a class="skip" href="#main">Skip to content</a><header class="top"><div class="shell nav"><a class="wordmark" href="{home}">STOXRA <span style="color:var(--accent)">/</span> Design Engine</a><nav class="navlinks" aria-label="Main navigation"><a href="{home}">Gallery</a><a href="#details">Explore</a></nav><button class="secondary" type="button" data-theme-toggle aria-pressed="false">Toggle theme</button></div></header>'
def page(title,body,theme='light',home='../index.html'):
 return f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><meta name="description" content="Original educational design demonstration; fictional data."><title>{esc(title)} | STOXRA Design Engine</title><style>{css}</style></head><body class="sde" data-theme="{theme}">{header(home)}<main id="main">{body}</main><footer class="footer"><div class="shell"><p><strong>STOXRA Design Engine</strong> · Open design prototype</p><p class="muted">Original components. No live data, actual product pricing, trading execution or competitor assets.</p></div></footer><script>{js}</script></body></html>'
entries=[]
for k,n,ref,t,d,style,theme,blocks in templates:
 parts=[]
 for i,b in enumerate(blocks):
  title=b.replace('-',' ').title();body=allblocks[b];id_='details' if i==0 else 'faq' if b=='faq' else 'section-'+str(i)
  if k=='scrollytelling' and b=='split-content':body='<div class="split"><div class="card sticky">'+chart+'</div><div class="stack">'+''.join(card(t,'<p>'+d+'</p>') for t,d in [('Observe','Notice the change, not just the final value.'),('Question','Ask what assumptions explain the sample.'),('Compare','Review a different scenario before drawing a conclusion.')])+'</div></div>'
  parts.append(f'<div id="{id_}">'+block(title,body,'LEARNING / '+str(i+1).zfill(2))+'</div>')
 body=hero(t,d,style)+''.join(parts)
 write(f'templates/{k}.json',json.dumps({'id':k,'title':n,'reference_inspiration':ref,'hero':style,'theme':theme,'sections':blocks,'demo_title':t,'demo_description':d},indent=2)+'\n')
 write(f'dist/{k}.html',page(n,body,theme))
 entries.append({'id':k,'category':'template','title':n,'source':f'templates/{k}.json','preview':f'dist/{k}.html','inspiration':ref,'dependencies':['design-system/tokens.css','design-system/base.css','tools/runtime.js','financial/math.js','animations/effects.js'],'skill_roles':['M001','R001','R002','R003','R005','R006','R007']})
for group,items,path in [('component',components,'components'),('chart',charts,'financial'),('calculator',calcs,'financial')]:
 for k in items:
  n=k.replace('-',' ').title(); preview=f'dist/demo-{k}.html';write(preview,page(n,block(n,'<div id="details">'+allblocks[k]+'</div>')));entries.append({'id':k,'category':group,'title':n,'source':f'{path}/{k}.html','preview':preview,'dependencies':['design-system/tokens.css','design-system/base.css','tools/runtime.js','financial/math.js','animations/effects.js'],'skill_roles':['R002','R003','R004','S006']})
effect_ids=['fade-up','fade-in','slide-left','slide-right','scale-pop','flip-y','flip-x','float','underline','mask-reveal','border-glow','gradient-shift','rotate-in','soft-focus','skew-reveal']
effectcards=''
for k in effect_ids:
 n=k.replace('-',' ').title();body=f'<article class="card" data-search="{k} animation effect"><h3>{n}</h3><div class="effect-stage"><div class="effect-object">Design in motion</div></div><button data-effect="{k}">Play once</button><p class="muted" data-motion-status aria-live="polite">Ready.</p></article>'
 effectcards+=body;entries.append({'id':k,'category':'animation','title':n,'source':'animations/effects.js','preview':'dist/motion-lab.html','preview_target':k,'dependencies':['tools/runtime.js'],'skill_roles':['R004','R002']})
write('dist/motion-lab.html',page('Motion lab','<div id="details" class="shell"><h1>Motion lab</h1><p>15 finite, user-controlled original effects. Reduced motion is respected. No autoplay.</p><button data-stop class="secondary">Stop all</button><label>Filter effects<input data-filter type="search"></label><div class="grid3">'+effectcards+'</div></div>'))
# Source and preview paths are explicitly versioned; no claims of native execution.
write('catalog.json',json.dumps({'version':'0.1.0','license':'MIT (proposed; review before publishing)','entries':entries},indent=2)+'\n')
links=''.join(f'<a class="card gallery-card" data-search="{esc(e["title"]+" "+e["category"]+" "+e.get("inspiration",""))}" href="{e["preview"]}"><p class="kicker">{e["category"]}</p><h3>{esc(e["title"])}</h3><p class="muted">{esc(e.get("inspiration","Original reusable component"))}</p><span>Open example →</span></a>' for e in entries if e['category']!='animation')
intro='<section class="hero hero--cinema"><div class="shell split"><div><p class="kicker">OPEN DESIGN LIBRARY / V0.1</p><h1>Finance meets design.</h1><p>Original, reusable website patterns, educational calculators and user-controlled motion. Built for accessible financial storytelling.</p><div class="actions"><a class="btn" href="#details">Browse library</a><a class="btn secondary" href="dist/motion-lab.html">Motion studio</a></div></div><div class="card"><p class="kicker">FICTIONAL MARKET STUDY</p>'+chart+'</div></div></section>'
write('index.html',page('Gallery',intro+'<section id="details" class="shell"><p class="kicker">THE CATALOGUE</p><h2>Build with tested patterns.</h2><p>10 page templates · 12 reusable sections · 3 charts · 4 calculators · 15 effects.</p><label>Search designs<input data-filter type="search" placeholder="e.g. strategy, pricing, chart"></label><div class="grid3"><a class="card gallery-card" href="dist/motion-lab.html"><p class="kicker">ANIMATION</p><h3>Motion lab</h3><p>15 effects, each playable on demand.</p></a>'+links+'</div></section>',home='index.html'))
print('Built',len(entries),'catalog entries')
