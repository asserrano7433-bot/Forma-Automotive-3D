"""Local-only browser interface. Run on a trusted desktop; no public service."""
import tempfile, subprocess, sys, threading
from pathlib import Path
from flask import Flask,request,send_file,render_template_string
from werkzeug.utils import secure_filename
app=Flask(__name__)
app.config['MAX_CONTENT_LENGTH']=100*1024*1024
lock=threading.Lock()
PAGE="""<!doctype html><meta name="viewport" content="width=device-width,initial-scale=1"><title>Forma Precision</title><h1>Forma Precision</h1><p>Choose photographs of one vehicle. Processing runs on this computer. Current mesh uses a primary photo.</p><form method="post" enctype="multipart/form-data"><input type="file" name="photos" accept="image/jpeg,image/png,image/webp" multiple required><button>Generate clay GLB</button></form>"""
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
