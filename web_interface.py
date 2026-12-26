"""Local-only browser interface. Run on a trusted desktop; no public service."""
import tempfile, subprocess, sys, threading
from pathlib import Path
from flask import Flask,request,send_file,render_template_string
from werkzeug.utils import secure_filename
app=Flask(__name__)
app.config['MAX_CONTENT_LENGTH']=100*1024*1024
lock=threading.Lock()
PAGE="""<!doctype html><html><head><meta name="viewport" content="width=device-width,initial-scale=1"><title>Forma Precision</title><style>
*{box-sizing:border-box}body{margin:0;background:#101318;color:#edf0f4;font:15px system-ui,sans-serif}main{max-width:1000px;margin:auto;padding:24px}header{display:flex;justify-content:space-between;align-items:center;margin-bottom:24px}h1{font-size:26px;margin:0}small,p{color:#aeb8c5}section{background:#1b2028;border:1px solid #303947;border-radius:14px;padding:20px;margin-bottom:16px}.grid{display:grid;grid-template-columns:1fr 1fr;gap:16px}button{background:#b9d5ff;color:#122238;border:0;border-radius:8px;padding:14px;font-weight:700;cursor:pointer}button:disabled{opacity:.5}progress{width:100%;height:16px;accent-color:#82b6ff}#photos{display:flex;flex-wrap:wrap;gap:8px;margin:14px 0}#photos img{width:90px;height:72px;object-fit:cover;border-radius:6px}pre{white-space:pre-wrap;overflow:auto;max-height:240px;font-size:12px;color:#b9c6d6}a{color:#b9d5ff}@media(max-width:650px){.grid{grid-template-columns:1fr}main{padding:14px}}</style></head><body><main><header><h1>FORMA / Precision</h1><small>Local reconstruction</small></header><div class="grid"><section><h2>Reference photographs</h2><form id="form" enctype="multipart/form-data"><input id="files" type="file" name="photos" accept="image/jpeg,image/png,image/webp" multiple required><div id="photos"></div><p id="count">Select photographs of one vehicle.</p><p><label>Geometry quality <select name="resolution"><option value="auto">Automatic (memory-aware)</option><option value="128">Standard 128</option><option value="256">High 256</option><option value="384">Precision 384</option><option value="512">Ultra 512 (high memory)</option></select></label></p><button id="build">Generate clay model</button></form></section><section><h2>Live geometry</h2><canvas id="mesh" width="640" height="420" style="width:100%;background:#101318;border-radius:8px;touch-action:none;cursor:grab"></canvas><div style="display:grid;gap:8px;margin:10px 0"><label><input type="checkbox" id="overlay"> Reference overlay</label><label>Opacity <input id="opacity" type="range" min="0" max="100" value="45"></label><label>Photo scale <input id="photoScale" type="range" min="25" max="200" value="100"></label><label>Photo horizontal offset <input id="photoX" type="range" min="-320" max="320" value="0"></label><label>Photo vertical offset <input id="photoY" type="range" min="-210" max="210" value="0"></label><label>Reference <select id="overlayPhoto"></select></label><small>Manually align camera and photo. Overlay is visual guidance, not calibrated accuracy.</small></div><section><h3>Silhouette discrepancy</h3><canvas id="difference" width="96" height="96" style="width:100%;max-width:240px;image-rendering:pixelated"></canvas><p id="fitScore">Waiting for reference comparison</p><small>Green: overlap · Red: missing · Blue: excess. Approximate orthographic fit.</small></section><p id="meshstatus">Waiting for initial mesh</p><button type="button" id="rotate">Pause rotation</button> <button type="button" id="reset">Reset camera</button><p>Drag to orbit · Shift-drag to pan · Scroll or pinch to zoom</p><p>Opaque matte clay · GLB</p><p>Primary-image mesh; multi-view fusion pending.</p><a id="download" hidden>Download GLB</a></section></div><section><h2 id="stage">Ready</h2><progress id="bar" max="100" value="0"></progress><p id="detail">Waiting for photographs.</p><pre id="log" aria-live="polite"></pre></section></main><script>
const form=document.querySelector('#form'),files=document.querySelector('#files'),photos=document.querySelector('#photos'),bar=document.querySelector('#bar'),stage=document.querySelector('#stage'),detail=document.querySelector('#detail'),log=document.querySelector('#log'),build=document.querySelector('#build'),download=document.querySelector('#download');let urls=[];const overlayImage=new Image();const overlaySelect=document.querySelector('#overlayPhoto');overlaySelect.onchange=()=>{overlayImage.src=urls[Number(overlaySelect.value)]||''};document.querySelector('#overlay').onchange=e=>{if(e.target.checked)stopRotation()};let triangles=[],angle=0,rotating=true,pitch=.35,zoom=1,panX=0,panY=0;const canvas=document.querySelector('#mesh'),ctx=canvas.getContext('2d');document.querySelector('#rotate').onclick=e=>{rotating=!rotating;e.target.textContent=rotating?'Pause rotation':'Resume rotation'};const pointers=new Map();let lastDistance=0;
function stopRotation(){rotating=false;document.querySelector('#rotate').textContent='Resume rotation'}
canvas.onpointerdown=e=>{canvas.setPointerCapture(e.pointerId);pointers.set(e.pointerId,[e.clientX,e.clientY]);stopRotation();lastDistance=0};
canvas.onpointermove=e=>{if(!pointers.has(e.pointerId))return;let old=pointers.get(e.pointerId);pointers.set(e.pointerId,[e.clientX,e.clientY]);if(pointers.size===2){let [a,b]=Array.from(pointers.values());let d=Math.hypot(a[0]-b[0],a[1]-b[1]);if(lastDistance>0)zoom=Math.max(.3,Math.min(5,zoom*d/lastDistance));lastDistance=d;return}let dx=e.clientX-old[0],dy=e.clientY-old[1];if(e.shiftKey){panX+=dx*640/canvas.clientWidth;panY+=dy*420/canvas.clientHeight}else{angle+=dx*.012;pitch=Math.max(-1.45,Math.min(1.45,pitch+dy*.012))}};
canvas.onpointerup=canvas.onpointercancel=canvas.onlostpointercapture=e=>{pointers.delete(e.pointerId);lastDistance=0};
canvas.addEventListener('wheel',e=>{e.preventDefault();zoom=Math.max(.3,Math.min(5,zoom*Math.exp(-e.deltaY*.001)))},{passive:false});
document.querySelector('#reset').onclick=()=>{angle=0;pitch=.35;zoom=1;panX=panY=0};
function draw(){ctx.clearRect(0,0,640,420);if(rotating)angle+=.025;const c=Math.cos(angle),s=Math.sin(angle);let projected=triangles.map(t=>t.map(p=>[p[0]*c+p[2]*s,p[1]*Math.cos(pitch)-(-p[0]*s+p[2]*c)*Math.sin(pitch),p[1]*Math.sin(pitch)+(-p[0]*s+p[2]*c)*Math.cos(pitch)]));projected.sort((a,b)=>a.reduce((n,p)=>n+p[2],0)-b.reduce((n,p)=>n+p[2],0));for(const t of projected){ctx.beginPath();t.forEach((p,i)=>{let x=320+panX+p[0]*310*zoom,y=210+panY-p[1]*310*zoom;i?ctx.lineTo(x,y):ctx.moveTo(x,y)});ctx.closePath();let a=t[1].map((v,k)=>v-t[0][k]),b=t[2].map((v,k)=>v-t[0][k]);let n=[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];let l=Math.hypot(...n)||1;let shade=Math.round(85+125*Math.abs((n[0]*.3+n[1]*.5+n[2]*.81)/l));ctx.fillStyle='rgb('+shade+','+shade+','+shade+')';ctx.fill()}if(document.querySelector('#overlay').checked&&overlayImage.complete&&overlayImage.naturalWidth){let scale=Math.min(640/overlayImage.naturalWidth,420/overlayImage.naturalHeight)*Number(document.querySelector('#photoScale').value)/100;let w=overlayImage.naturalWidth*scale,h=overlayImage.naturalHeight*scale;ctx.save();ctx.globalAlpha=Number(document.querySelector('#opacity').value)/100;ctx.drawImage(overlayImage,(640-w)/2+Number(document.querySelector('#photoX').value),(420-h)/2+Number(document.querySelector('#photoY').value),w,h);ctx.restore()}setTimeout(()=>requestAnimationFrame(draw),50)}draw();async function refreshMesh(id){try{let r=await fetch('/jobs/'+id+'/mesh',{cache:'no-store'});if(!r.ok)return;let data=await r.json();if(!data.length)return;let lo=[Infinity,Infinity,Infinity],hi=[-Infinity,-Infinity,-Infinity];for(const t of data)for(const p of t)for(let k=0;k<3;k++){lo[k]=Math.min(lo[k],p[k]);hi[k]=Math.max(hi[k],p[k])}let scale=Math.max(...hi.map((v,k)=>v-lo[k]),1e-9);triangles=data.map(t=>t.map(p=>p.map((v,k)=>(v-(lo[k]+hi[k])/2)/scale)));document.querySelector('#meshstatus').textContent='Connected mesh preview · '+triangles.length+' preview triangles'}catch(e){}}
files.onchange=()=>{urls.forEach(u=>URL.revokeObjectURL(u));urls=[];photos.replaceChildren();overlaySelect.replaceChildren();overlayImage.removeAttribute('src');for(const f of Array.from(files.files).slice(0,36)){let u=URL.createObjectURL(f);urls.push(u);let opt=document.createElement('option');opt.value=String(urls.length-1);opt.textContent=f.name;overlaySelect.append(opt);if(urls.length===1)overlayImage.src=u;let im=document.createElement('img');im.src=u;im.alt=f.name;photos.append(im)}document.querySelector('#count').textContent=files.files.length+' photographs selected'};
async function refreshComparison(id){try{let r=await fetch('/jobs/'+id+'/comparison',{cache:'no-store'});if(!r.ok)return;let d=await r.json(),m=d.mask,c=document.querySelector('#difference');c.width=m[0].length;c.height=m.length;let g=c.getContext('2d'),colors=['#101318','#65b987','#ef6868','#6098e8'];m.forEach((row,y)=>row.forEach((v,x)=>{g.fillStyle=colors[v];g.fillRect(x,y,1,1)}));document.querySelector('#fitScore').textContent='Silhouette IoU: '+(100*d.report.final_iou).toFixed(1)+'% · approximate yaw '+d.report.yaw_degrees.toFixed(1)+'°'}catch(e){}}
form.onsubmit=async e=>{e.preventDefault();build.disabled=true;download.hidden=true;triangles=[];document.querySelector('#meshstatus').textContent='Waiting for initial mesh';bar.removeAttribute('value');stage.textContent='Uploading / preparing';detail.textContent='Waiting for backend stages';log.textContent='';try{let response=await fetch('/jobs',{method:'POST',body:new FormData(form)});if(!response.ok)throw Error(await response.text());let job=await response.json();while(true){await new Promise(r=>setTimeout(r,1000));let res=await fetch('/jobs/'+job.id);if(!res.ok)throw Error('Status unavailable');let s=await res.json();await refreshMesh(job.id);await refreshComparison(job.id);stage.textContent=s.stage;detail.textContent=s.state;log.textContent=s.log;log.scrollTop=log.scrollHeight;if(s.progress===null)bar.removeAttribute('value');else bar.value=s.progress;if(s.state==='finished'){download.href='/jobs/'+job.id+'/download';download.hidden=false;break}if(s.state==='failed')break}}catch(err){stage.textContent='Failed';detail.textContent=err.message;bar.value=0}finally{build.disabled=false}};
</script></body></html>"""
@app.route('/',methods=['GET','POST'])
def index():
    if request.method=='GET': return render_template_string(PAGE)
    files=request.files.getlist('photos')
    if not 1<=len(files)<=36: return 'Choose 1–36 photos',400
    if not lock.acquire(blocking=False): return 'Another reconstruction is running',409
    try:
        with tempfile.TemporaryDirectory(prefix='forma-web-') as d:
            root=Path(d); paths=[]
            for i,file in enumerate(files):
                name=secure_filename(file.filename or '')
                if Path(name).suffix.lower() not in ('.jpg','.jpeg','.png','.webp'): return 'Unsupported photo',400
                path=root/f'{i}-{name}'; file.save(path); paths.append(path)
            out=root/'vehicle.glb'
            cmd=[sys.executable,'-m','unified','reconstruct',str(paths[0]),'--out',str(out),'--geometry-only','--reference-lock']
            for path in paths[1:]: cmd+=['--reference-photo',str(path)]
            try: subprocess.run(cmd,check=True,timeout=3600)
            except (subprocess.SubprocessError,OSError): return 'Reconstruction failed; inspect server console',500
            from io import BytesIO
            return send_file(BytesIO(out.read_bytes()),mimetype='model/gltf-binary',as_attachment=True,download_name='vehicle.glb')
    finally: lock.release()
def main():
    app.run(host='127.0.0.1',port=8765,debug=False)

# One local job at a time; completed output retained until next job.
import uuid
import shutil
from flask import jsonify
jobs={}
def job_worker(job,root,paths,resolution):
    try:
        out=root/'vehicle.glb'
        cmd=[sys.executable,'-u','-m','unified','reconstruct',str(paths[0]),'--out',str(out),'--geometry-only','--reference-lock','--preview-path',str(root/'mesh.json')]
        for path in paths[1:]: cmd+=['--reference-photo',str(path)]
        if resolution!='auto': cmd+=['--resolution',resolution]
        with subprocess.Popen(cmd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,errors='replace') as proc:
            for line in proc.stdout:
                job['log']=(job['log']+line)[-16000:]
                for marker,label in [('Preparing','Preparing AI'),('Reference viewpoint','Analyzing photographs'),('Feature overlap','Matching photographs'),('Running model','AI reconstruction'),('Extracting mesh','Extracting mesh'),('Repairing solid','Repairing geometry'),('Refining surfaces','Refining surfaces'),('Precision export audit','Validating GLB')]:
                    if marker.lower() in line.lower(): job['stage']=label
            code=proc.wait()
        if code or not out.is_file(): raise RuntimeError('Backend did not produce a valid output')
        job.update(state='finished',stage='Complete',progress=100)
    except Exception as exc:
        job.update(state='failed',stage='Reconstruction failed',progress=0)
        job['log']+=str(exc)
    finally: lock.release()

@app.post('/jobs')
def start_job():
    files=request.files.getlist('photos')
    if not 1<=len(files)<=36: return 'Choose 1–36 photos',400
    if not lock.acquire(blocking=False): return 'Another reconstruction is running',409
    root=None
    try:
        resolution=request.form.get('resolution','auto')
        if resolution not in ('auto','128','256','384','512'): raise ValueError('Invalid geometry quality')
        for old in jobs.values(): shutil.rmtree(old['root'],ignore_errors=True)
        jobs.clear()
        root=Path(tempfile.mkdtemp(prefix='forma-job-')); paths=[]
        for i,file in enumerate(files):
            name=secure_filename(file.filename or '')
            if Path(name).suffix.lower() not in ('.jpg','.jpeg','.png','.webp'): raise ValueError('Unsupported photo')
            path=root/f'{i}-{name}'; file.save(path); paths.append(path)
        key=uuid.uuid4().hex
        job=dict(root=root,state='running',stage='Preparing AI',progress=None,log='')
        jobs[key]=job
        threading.Thread(target=job_worker,args=(job,root,paths,resolution),daemon=True).start()
        return jsonify(id=key)
    except Exception as exc:
        if root: shutil.rmtree(root,ignore_errors=True)
        lock.release()
        return str(exc),400

@app.get('/jobs/<key>')
def job_status(key):
    job=jobs.get(key)
    if job is None: return 'Unknown job',404
    return jsonify({k:v for k,v in job.items() if k!='root'})

@app.get('/jobs/<key>/download')
def job_download(key):
    job=jobs.get(key)
    if not job or job['state']!='finished': return 'Not ready',404
    return send_file(job['root']/'vehicle.glb',as_attachment=True,download_name='vehicle.glb')

@app.get('/jobs/<key>/mesh')
def job_mesh(key):
    job=jobs.get(key)
    if not job: return 'Unknown job',404
    path=job['root']/'mesh.json'
    if not path.is_file(): return 'Waiting for mesh',404
    return send_file(path,mimetype='application/json',max_age=0)

@app.get('/jobs/<key>/comparison')
def job_comparison(key):
    job=jobs.get(key)
    if not job: return 'Unknown job',404
    path=job['root']/'comparison.json'
    if not path.is_file(): return 'Waiting for comparison',404
    return send_file(path,mimetype='application/json',max_age=0)

if __name__=='__main__': main()
