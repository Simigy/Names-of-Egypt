import subprocess,time,sys,json,collections,os
from playwright.sync_api import sync_playwright

_src=open(os.path.join(os.path.dirname(__file__),'..','index.html'),encoding='utf-8').read()
import re as _re
for _n in ["ws.length<=4",'lines=[ws.map',"isBold(g)?800:",'700 40px Cinzel','_labW','sec.labLines','_hmode=\'each\'','var Hn=Hl||Math.round(P+ph+res.tot','window.__labB']: assert _n in _src,_n; assert 'lines.reverse' not in _src
assert _re.search(r"window\.BUILD='\d{4}-\d{2}-\d{2}-\d+'",_src), 'BUILD constant missing or malformed'
JS=r'''
async (cfgs)=>{
const P=CanvasRenderingContext2D.prototype;window.__rec=[];
if(!P.__patched){P.__patched=1;const of=P.fillText,os=P.strokeText,oi=P.drawImage;
const box=(c,t,x,y)=>{let m;try{m=c.measureText(t)}catch(e){return}let w=m.width,a=m.actualBoundingBoxAscent||0,d=m.actualBoundingBoxDescent||0,l=m.actualBoundingBoxLeft||0,r=m.actualBoundingBoxRight||w;
let x0=x-l,x1=x+r;if(c.textAlign=='center'){x0=x-w/2;x1=x+w/2}if(c.textAlign=='right'||c.textAlign=='end'){x0=x-w;x1=x}
let y0=y-a,y1=y+d;if(c.textBaseline=='middle'){y0=y-a/2;y1=y+d/2}if(c.textBaseline=='top'){y0=y;y1=y+a+d}if(c.textBaseline=='bottom'){y0=y-a-d;y1=y}
let tr=c.getTransform(),pts=[[x0,y0],[x1,y0],[x0,y1],[x1,y1]].map(p=>[tr.a*p[0]+tr.c*p[1]+tr.e,tr.b*p[0]+tr.d*p[1]+tr.f]);
window.__rec.push({k:'t',t:String(t),x0:Math.min(...pts.map(p=>p[0])),x1:Math.max(...pts.map(p=>p[0])),y0:Math.min(...pts.map(p=>p[1])),y1:Math.max(...pts.map(p=>p[1]))})};
P.fillText=function(t,x,y){box(this,t,x,y);return of.apply(this,arguments)};
P.strokeText=function(t,x,y){box(this,t,x,y);return os.apply(this,arguments)};
P.drawImage=function(){let a=arguments,dx,dy,dw,dh;if(a.length==3){dx=a[1];dy=a[2];dw=a[0].width;dh=a[0].height}else if(a.length==5){dx=a[1];dy=a[2];dw=a[3];dh=a[4]}else{dx=a[5];dy=a[6];dw=a[7];dh=a[8]}
let tr=this.getTransform(),pts=[[dx,dy],[dx+dw,dy+dh]].map(p=>[tr.a*p[0]+tr.c*p[1]+tr.e,tr.b*p[0]+tr.d*p[1]+tr.f]);window.__rec.push({k:'i',x0:Math.min(pts[0][0],pts[1][0]),x1:Math.max(pts[0][0],pts[1][0]),y0:Math.min(pts[0][1],pts[1][1]),y1:Math.max(pts[0][1],pts[1][1])});return oi.apply(this,arguments)};}
let pc=document.createElement('canvas');pc.width=pc.height=400;let px=pc.getContext('2d');px.fillStyle='#c33';px.fillRect(0,0,400,400);
let pimg=new Image();await new Promise(r=>{pimg.onload=r;pimg.src=pc.toDataURL()});let out=[];
for(let cfg of cfgs){let base=__N.DF();let bo=Object.assign({},base.o);let S=Object.assign(base,cfg.s||{});S.o=Object.assign({},bo,(cfg.s||{}).o||{});if(cfg.hpx)S.fsz.h={v:cfg.hpx,b:78.8};__N.S=S;
document.getElementById('n').value=cfg.n1||'Alexander';document.getElementById('n2').value=cfg.n2||'';
__N.port=(S.pst&&S.pst!='n')?pimg:null;try{__N.build()}catch(e){out.push({id:cfg.id,err:'build '+e});continue}
window.__rec=[];let res;try{res=await __N.render()}catch(e){out.push({id:cfg.id,err:'render '+e});continue}
let cv=res.cv||res,ks=res.ks||1,W=res.layoutW||Math.round(cv.width/ks),H=res.layoutH||Math.round(cv.height/ks),rec=window.__rec.slice();rec.forEach(function(r){r.x0/=ks;r.x1/=ks;r.y0/=ks;r.y1/=ks});
let seen=new Set(),texts=rec.filter(r=>r.k=='t'&&r.t.trim()).filter(r=>{let k=r.t+'|'+Math.round(r.x0)+'|'+Math.round(r.y0);if(seen.has(k))return false;seen.add(k);return true});
let imgs=rec.filter(r=>r.k=='i'&&(r.x1-r.x0)>20&&(r.y1-r.y0)>20);
let ss=Math.min(W,H),inset=0;try{inset=__N.frameInnerInset(S.bd,S.sy,ss)}catch(e){}
let fail=[];let _hrows=()=>((window.__blocks||[]).filter(b=>b.k==='ho'||b.k==='hm'||b.k==='h').reduce((a,b)=>a+(b.rows||0),0));if(cfg.exp){let _hr=_hrows();if(_hr!==cfg.exp)fail.push(['hiero_rows',cfg.exp,_hr])}let ov=(a,b)=>Math.max(0,Math.min(a.x1,b.x1)-Math.max(a.x0,b.x0))*Math.max(0,Math.min(a.y1,b.y1)-Math.max(a.y0,b.y0));
let rnd=r=>[r.t||r.k,Math.round(r.x0),Math.round(r.y0),Math.round(r.x1),Math.round(r.y1)];
for(let r of texts.concat(imgs)){if(r.x0<-2||r.y0<-2||r.x1>W+2||r.y1>H+2)fail.push(['out_of_card',rnd(r)])}
texts=texts.filter(r=>!(inset>0&&[...r.t].length<=2&&r.t.codePointAt(0)>0x13000&&(r.x1<inset||r.y1<inset||r.x0>W-inset||r.y0>H-inset)));if(inset>0)for(let r of texts){if(r.x0<inset-2||r.y0<inset-2||r.x1>W-inset+2||r.y1>H-inset+2)fail.push(['out_of_frame',rnd(r),Math.round(inset)])}
if(inset>0)for(let r of texts){if(r.x0<inset-2||r.y0<inset-2||r.x1>W-inset+2||r.y1>H-inset+2)fail.push(['out_of_frame',rnd(r),Math.round(inset)])}for(let i=0;i<texts.length;i++)for(let j=i+1;j<texts.length;j++){let a=texts[i],b=texts[j],o=ov(a,b),m=Math.min((a.x1-a.x0)*(a.y1-a.y0),(b.x1-b.x0)*(b.y1-b.y0));if(m>0&&o/m>0.2)fail.push(['text_overlap',rnd(a),rnd(b),Math.round(o/m*100)])}
for(let i=0;i<texts.length;i++)for(let j=i+1;j<texts.length;j++){let a=texts[i],b=texts[j],o=ov(a,b),m=Math.min((a.x1-a.x0)*(a.y1-a.y0),(b.x1-b.x0)*(b.y1-b.y0));if(m>0&&o/m>0.2)fail.push(['text_overlap',rnd(a),rnd(b),Math.round(o/m*100)])}let fb=window.__fb;if(fb&&fb.qr&&!fb.qrTop){let _ftx=texts.filter(r=>/names[- ]of[- ]egypt|simigy/.test(r.t.toLowerCase()));if(_ftx.length){let _fbBot=Math.max.apply(null,_ftx.map(r=>r.y1));let _qmb=(typeof fb.qrModB=='number'&&fb.qrModB>0)?fb.qrModB:fb.qrBottom;let dd=Math.abs(_fbBot-_qmb);if(dd>2)fail.push(['footer_baseline',Math.round(_fbBot),Math.round(_qmb),Math.round(dd)]);let _fcg=(H-inset)-fb.qrB;if(!(_fcg>=6))fail.push(['qr_frame_clearance',Math.round(fb.qrB),Math.round(H-inset),Math.round(_fcg)])}}if(cfg.s&&cfg.s.fsz){let pv=window.__pxv||{},sS=((window.__fb||{}).Sshort)||720;for(let g in cfg.s.fsz){let vv=cfg.s.fsz[g].v;if(!(vv>0))continue;let exp=Math.max(8,Math.round(vv*Math.max(.25,Math.min(3.5,sS/720))));let got=pv[g==='h'?'ho':g];if(got!==undefined&&Math.abs(got-exp)>1)fail.push(['saved_size_ignored',g,got,exp])}}let bl=window.__blocks||[];if(bl.length>1){let cols={};for(let b of bl){(cols[b.col]=cols[b.col]||[]).push(b)}for(let ck in cols){let arr=cols[ck].slice().sort((a,b)=>a.top-b.top);for(let i2=1;i2<arr.length;i2++){let g=arr[i2].top-arr[i2-1].bot;if(g<Math.round(Math.min(W,H)*0.02))fail.push(['blocks_touch',arr[i2-1].k,arr[i2].k,Math.round(g)])}}}let _pb=(window.__fb||{}).port;if(_pb){let ro=_pb.ro||_pb.r;for(let r of texts){let ccx=(r.x0+r.x1)/2,ccy=(r.y0+r.y1)/2;if(Math.hypot(ccx-_pb.cx,ccy-_pb.cy)<=ro+6)continue;let dx=Math.max(_pb.cx-r.x1,r.x0-_pb.cx,0),dy=Math.max(_pb.cy-r.y1,r.y0-_pb.cy,0);if(Math.hypot(dx,dy)<ro-1)fail.push(['text_over_portrait',rnd(r),Math.round(_pb.cx),Math.round(_pb.cy),Math.round(ro)])}}let lb=window.__labB||[];for(let b of lb){if(!b.side||b.nameL===undefined)continue;let Ssh=((window.__fb||{}).Sshort)||720,minC=Math.round(Ssh*0.02),cl=b.ar?(b.x0-b.nameR):(b.nameL-b.x1);if(cl<minC)fail.push(['label_clearance',b.k,Math.round(b.x1),Math.round(b.nameL),Math.round(cl),minC,b.t,b.w,b.allow,b.lp,b.n])}let fb2=window.__fb;if(fb2&&fb2.qr){let L=fb2.qrL,R=fb2.qrR,T=fb2.qrT,B=fb2.qrB,G=fb2.qrGap;/*already layout units - dividing by ks again put the box at half size, up and left*/for(let r of texts){if(/names[- ]of[- ]egypt|simigy|\d{4}|http/.test(r.t.toLowerCase()))continue;if(r.y1>T+1&&r.y0<B-1&&r.x1>L-G+1&&r.x0<R+G-1)fail.push(['text_beside_qr',rnd(r),Math.round(L),Math.round(T)])}/*the QR is the last block: it must sit below every row of text and in the bottom half of the card*/if(fb2.qr){let _lastBot=0;for(let b of (window.__blocks||[]))_lastBot=Math.max(_lastBot,b.bot);if(_lastBot&&fb2.qrT<_lastBot-1)fail.push(['qr_not_last',Math.round(fb2.qrT),Math.round(_lastBot)]);if(fb2.qrT<H*0.5)fail.push(['qr_not_bottom',Math.round(fb2.qrT),Math.round(H)])}if(_pb){let _ro=_pb.ro||_pb.r,_qx0=fb2.qrL,_qx1=fb2.qrR,_qy0=fb2.qrT,_qy1=fb2.qrB,_dx=Math.max(_qx0-_pb.cx,0,_pb.cx-_qx1),_dy=Math.max(_qy0-_pb.cy,0,_pb.cy-_qy1);if(Math.hypot(_dx,_dy)<_ro-1)fail.push(['portrait_over_qr',Math.round(_pb.cx),Math.round(_pb.cy),Math.round(_ro),Math.round(_qy0)])}}let _fbq=window.__fb||{};for(let r of texts){if(r.x0<inset)continue;if(r.x1>W-inset+2)fail.push(['zone_overflow',rnd(r),Math.round(W-inset)]);if(_fbq.qr&&r.y1>_fbq.qrT+1&&r.y0<_fbq.qrB-1&&r.x1>_fbq.qrL-_fbq.qrGap+2)fail.push(['zone_overflow_qr',rnd(r),Math.round(_fbq.qrL-_fbq.qrGap)])}let foot=texts.filter(r=>/names[- ]of[- ]egypt|simigy|\d{4}|http/.test(r.t.toLowerCase()));
var foot2=texts.filter(r=>/names-of-egypt|simigy|http/.test(r.t.toLowerCase()));let body=texts.concat(imgs).filter(r=>!foot.includes(r));let _pp=(window.__fb||{}).port;if(_pp){let _pr=_pp.ro||_pp.r;body=body.concat([{x0:_pp.cx-_pr,x1:_pp.cx+_pr,y0:_pp.cy-_pr,y1:_pp.cy+_pr}]);}let _ff=window.__fb||{};if(_ff.qr){body=body.concat([{x0:_ff.qrL,x1:_ff.qrR,y0:_ff.qrT,y1:_ff.qrB}]);}let _eb=null;if(body.length){let top=Math.min(...body.map(r=>r.y0)),bot=Math.max(...body.map(r=>r.y1));
let ftop=foot.length?Math.min(...foot.map(r=>r.y0)):H;if(S.sz!='auto'){_eb=Math.round((ftop-bot)/H*100);if((_pp||_ff.qr)&&ftop-bot>H*0.16)fail.push(['large_empty_below',Math.round(bot),Math.round(ftop),H]);
if(top>H*0.16&&(ftop-bot)<top*0.5&&(!S.pst||S.pst=='n'))fail.push(['large_empty_top',Math.round(top),H])}}
{if(cfg.hrows){let _hr=_hrows();if(_hr>cfg.hrows)fail.push(['hiero_rows',_hr,cfg.hrows])}}{let _cl=texts.map(r=>String(r.t).trim()).filter(t=>/^coptic/i.test(t));if(_cl.length>1){let _u=[...new Set(_cl)];if(_u.length<_cl.length)fail.push(['coptic_label_dup',_u])}}out.push({id:cfg.id,W:W,H:H,inset:Math.round(inset),eb:_eb,fail:fail})}
return out}
'''
SIZES='auto sq st ig wq pxv pxh a4 cu c57 a5 a4c bc pl plh fold bn'.split()
def configs():
 c=[]
 for sz in SIZES:
  for d in 'hv':
   for bd in ['x','eg','co']:
    for sy in ['p','f','n','o']:
     c.append({'id':f'A {sz} {d} {bd} {sy}','s':{'sz':sz,'d':d,'bd':bd,'sy':sy}})
 for sz in SIZES:
  for pst in ['e','p','c']:
   for bd in ['x','eg']:
    c.append({'id':f'B {sz} pst{pst} {bd}','s':{'sz':sz,'pst':pst,'bd':bd,'o':{'ps':1}}})
 for sz in ['sq','ig','a4','a5','bc','pxh','pl','bn','st','pxv','c57','fold']:
  for pst in ['p','c','e']:
   for qr in [0,1]:
    c.append({'id':f'F six {sz} pst{pst} qr{qr}','s':{'sz':sz,'pst':pst,'qr':qr,'o':{'ps':1,'cb':1,'hm':1}},'n1':'Sherif Ibrahim Mourice'})
 opts=[{'qr':1},{'o':{'msg':1}},{'o':{'date':1}},{'qr':1,'o':{'msg':1,'date':1}},{'cart':1},{'oneL':1},{'lab':0},{'dual':1},{'vert':1},{'lang':'ar'},{'lang':'en'},{'o':{'tl':0,'mn':0}},{'fsz':{'ti':1.6,'hg':1.6,'nm':1.6,'mn':1.6,'tl':1.6,'br':1.6,'ms':1.6}},{'sl':1.6},{'pst':'e','qr':1}]
 for sz in ['auto','sq','pxh','bc','fold','bn','a4','pl']:
  for i,op in enumerate(opts):
   s=dict(op);s['sz']=sz;c.append({'id':f'C {sz} opt{i}','s':s,'n2':'Cleopatra' if op.get('dual') else ''})
 for nm in ['A','Alexander the Great','Abdelrahman','Jean-Baptiste','محمد عبد الرحمن الشاذلي']:
  for sz in SIZES:
   for bd in ['x','eg']:
    c.append({'id':f'D {nm} {sz} {bd}','s':{'sz':sz,'bd':bd,'oneL':0},'n1':nm})
 c.append({'id':'Z hiero pack auto','s':{'sz':'auto','lay':'beside','cart':1,'fsz':{'lab':{'v':16.7},'h':{'v':35},'c':{'v':30},'e':{'v':30},'a':{'v':45}}},'n1':'Sherif Ibrahim Mourice','hrows':4})
 for px,exp in [(20,1),(50,3),(70,3),(80,3),(120,3)]:c.append({'id':f'R beside hiero{px}','s':{'lay':'beside','lab':1,'qr':1},'n1':'Sherif Ibrahim Mourice','hpx':px,'exp':exp})
 LONGAR='\u0645\u062d\u0645\u062f \u0639\u0628\u062f \u0627\u0644\u0631\u062d\u0645\u0646 \u0627\u0644\u0634\u0627\u0630\u0644\u064a \u0627\u0628\u0631\u0627\u0647\u064a\u0645'
 LONGEN='Abdelrahman Muhammad Alashadhali Ibrahim'
 LONGMSG='\u0643\u0644 \u0633\u0646\u0629 \u0648\u0627\u0646\u062a \u0637\u064a\u0628 \u064a\u0627 \u062d\u0628\u064a\u0628\u064a \u0648\u0639\u0642\u0628\u0627\u0644 \u0633\u0646\u064a\u0646 \u0643\u062a\u064a\u0631 \u0645\u0646 \u063a\u064a\u0631 \u062a\u0639\u0628 \u0648\u0644\u0627 \u0632\u0639\u0644 \u0648\u0631\u0628\u0646\u0627 \u064a\u062e\u0644\u064a\u0643 \u0644\u064a\u0627'
 for sz in ['sq','a5','pxh','bc']:
  c.append({'id':f'Y saved-ar {sz}','s':{'sz':sz,'fsz':{'a':{'v':40,'b':67.5}}},'n1':'Sherif Ibrahim Mourice'})
  c.append({'id':f'Y saved-hiero {sz}','s':{'sz':sz,'fsz':{'h':{'v':50,'b':78.8}}},'n1':'Sherif Ibrahim Mourice'})
 for sz in SIZES:
  c.append({'id':f'E longest-ar {sz}','s':{'sz':sz},'n1':LONGAR})
  c.append({'id':f'E longest-en {sz}','s':{'sz':sz},'n1':LONGEN})
  c.append({'id':f'E longest-msg {sz}','s':{'sz':sz,'msg':LONGMSG},'n1':'Sherif Ibrahim Mourice'})
  c.append({'id':f'E longest-both {sz}','s':{'sz':sz,'msg':LONGMSG,'qr':1},'n1':LONGAR})
 return c
def main():
 os.makedirs('tests/site',exist_ok=True)
 s=open('index.html').read();hook="window.__N={get S(){return S},set S(v){S=v},get port(){return port},set port(v){port=v},DF:DF,render:render,build:build,frameInnerInset:frameInnerInset};"
 i=s.rfind('})();');open('tests/site/index.html','w').write(s[:i]+hook+s[i:])
 srv=subprocess.Popen([sys.executable,'-m','http.server','8766','-d','tests/site'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
 cfgs=configs()
 _only=os.environ.get('NOE_MATRIX_ONLY')
 if _only: cfgs=[c for c in cfgs if c['id'].startswith(_only)]
 print('configs',len(cfgs),flush=True);res=[]
 with sync_playwright() as p:
  b=p.chromium.launch(**({'channel':os.environ['NOE_BROWSER_CHANNEL']} if os.environ.get('NOE_BROWSER_CHANNEL') else {}));pg=b.new_page(viewport={'width':1400,'height':1000});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
  pg.goto('http://localhost:8766/?test=1');pg.wait_for_timeout(2500)
  print('selftest',pg.evaluate('document.documentElement.dataset.tests'),'errs',errs,flush=True)
  for k in range(0,len(cfgs),100):
   res+=pg.evaluate(JS,cfgs[k:k+100]);print('done',min(k+100,len(cfgs)),flush=True)
  b.close()
 srv.terminate();json.dump(res,open('tests/results.json','w'))
 cnt=collections.Counter();bad=0
 for r in res:
  ks=set(f[0] for f in r.get('fail',[]));cnt.update(ks);bad+=bool(ks or r.get('err'))
 print('TOTAL',len(res),'BAD',bad);print(dict(cnt))
 for cat in cnt:
  rows=[r for r in res if any(f[0]==cat for f in r.get('fail',[]))]
  print('==',cat,len(rows),collections.Counter(' '.join(r['id'].split()[:3]) for r in rows).most_common(10))
  for r in rows[:5]:print(r['id'],r['W'],r['H'],'in',r['inset'],[f for f in r['fail'] if f[0]==cat][:3])
 _z=sum(1 for r in res if r.get('eb') == 0)
 _nm=sum(1 for r in res if r.get('eb') is None)
 print('EMPTY-BELOW informational, percent of card height between the last content and the footer; never a failure. '+str(_z)+' configurations at 0%; '+str(_nm)+' not measured.')
 for r in sorted(res,key=lambda r:-(r['eb'] if r.get('eb') is not None else -1)):
  if r.get('eb') is None:print('  not measured  '+r['id'])
  elif r['eb']:print('  %3d%%  %s'%(r['eb'],r['id']))
main()
