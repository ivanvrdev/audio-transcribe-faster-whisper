from faster_whisper import WhisperModel
from fastapi import FastAPI, UploadFile
from fastapi.responses import HTMLResponse
import tempfile, os

app = FastAPI()
model = WhisperModel("small", device="cpu", compute_type="int8")

HTML_UI = """<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>audio/transcribe</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@300;400;500&family=Syne:wght@400;600;700&display=swap" rel="stylesheet">
<style>
*{box-sizing:border-box;margin:0;padding:0}
:root{
  --bg:#0a0a0f;--surface:#111118;--border:#1e1e2e;--border-lit:#2e2e4e;
  --accent:#4fffb0;--accent2:#7c6fff;--text:#e8e8f0;--muted:#5a5a7a;
  --font-display:'Syne',sans-serif;--font-mono:'JetBrains Mono',monospace;
}
body{background:var(--bg);color:var(--text);font-family:var(--font-mono);
  min-height:100vh;padding:2rem 1rem;}
.shell{max-width:680px;margin:0 auto;}

.header{margin-bottom:2.5rem;}
.header-top{display:flex;align-items:center;gap:12px;margin-bottom:6px;}
.dot{width:8px;height:8px;border-radius:50%;background:var(--accent);
  box-shadow:0 0 8px var(--accent);}
.dot.d2{background:var(--accent2);box-shadow:0 0 8px var(--accent2);
  animation:pulse 2s ease-in-out infinite;}
@keyframes pulse{0%,100%{opacity:1}50%{opacity:.4}}
.badge{font-family:var(--font-mono);font-size:10px;color:var(--accent);
  border:1px solid var(--accent);padding:2px 8px;border-radius:2px;
  letter-spacing:2px;text-transform:uppercase;}
h1{font-family:var(--font-display);font-size:2rem;font-weight:700;
  letter-spacing:-1px;line-height:1.1;}
h1 span{color:var(--accent2);}
.subtitle{font-size:11px;color:var(--muted);margin-top:8px;letter-spacing:1px;}

.card{background:var(--surface);border:1px solid var(--border);
  border-radius:4px;overflow:hidden;margin-bottom:1.5rem;}
.card-header{display:flex;align-items:center;gap:10px;padding:12px 16px;
  border-bottom:1px solid var(--border);background:#0d0d16;}
.card-header-dots{display:flex;gap:6px;}
.cd{width:10px;height:10px;border-radius:50%;}
.cd1{background:#ff5f57;}.cd2{background:#febc2e;}.cd3{background:#28c840;}
.card-title{font-size:11px;color:var(--muted);letter-spacing:1.5px;
  text-transform:uppercase;flex:1;text-align:center;}
.card-body{padding:20px;}

.tabs{display:flex;gap:0;border-bottom:1px solid var(--border);margin-bottom:20px;}
.tab{background:none;border:none;padding:10px 20px;font-family:var(--font-mono);
  font-size:12px;color:var(--muted);cursor:pointer;border-bottom:2px solid transparent;
  transition:all .2s;letter-spacing:.5px;}
.tab.active{color:var(--accent);border-bottom-color:var(--accent);}
.tab-panel{display:none;}.tab-panel.active{display:block;}

.drop-zone{border:1px dashed var(--border-lit);border-radius:4px;padding:32px;
  text-align:center;cursor:pointer;transition:all .2s;position:relative;}
.drop-zone:hover,.drop-zone.drag{border-color:var(--accent);
  background:rgba(79,255,176,.03);}
.drop-icon{font-size:32px;margin-bottom:10px;display:block;}
.drop-label{font-size:13px;color:var(--text);margin-bottom:4px;}
.drop-sub{font-size:11px;color:var(--muted);}
.drop-zone input{position:absolute;inset:0;opacity:0;cursor:pointer;}
.file-name{font-size:11px;color:var(--accent);margin-top:10px;display:none;}

.rec-area{text-align:center;padding:16px 0;}
.rec-btn{width:72px;height:72px;border-radius:50%;border:2px solid var(--border-lit);
  background:var(--surface);cursor:pointer;display:inline-flex;align-items:center;
  justify-content:center;font-size:28px;transition:all .2s;}
.rec-btn:hover{border-color:var(--accent2);box-shadow:0 0 20px rgba(124,111,255,.3);}
.rec-btn.recording{border-color:#ff5f57;
  animation:ripple 1.2s ease-out infinite;}
@keyframes ripple{0%{box-shadow:0 0 0 0 rgba(255,95,87,.4)}
  70%{box-shadow:0 0 0 20px rgba(255,95,87,0)}
  100%{box-shadow:0 0 0 0 rgba(255,95,87,0)}}
.rec-status{font-size:12px;color:var(--muted);margin-top:12px;letter-spacing:1px;}
.rec-timer{font-family:var(--font-mono);font-size:18px;color:var(--accent);
  margin-top:6px;display:none;}
.waveform{height:40px;display:flex;align-items:center;justify-content:center;
  gap:3px;margin:12px 0;opacity:0;transition:opacity .3s;}
.waveform.active{opacity:1;}
.wave-bar{width:3px;background:var(--accent2);border-radius:2px;height:8px;
  animation:wave 1s ease-in-out infinite;}
.wave-bar:nth-child(2){animation-delay:.1s;}.wave-bar:nth-child(3){animation-delay:.2s;}
.wave-bar:nth-child(4){animation-delay:.3s;}.wave-bar:nth-child(5){animation-delay:.4s;}
.wave-bar:nth-child(6){animation-delay:.3s;}.wave-bar:nth-child(7){animation-delay:.2s;}
@keyframes wave{0%,100%{height:8px}50%{height:28px}}

.submit-btn{width:100%;padding:14px;background:transparent;border:1px solid var(--accent);
  color:var(--accent);font-family:var(--font-mono);font-size:13px;letter-spacing:2px;
  text-transform:uppercase;cursor:pointer;border-radius:2px;transition:all .2s;margin-top:4px;}
.submit-btn:hover{background:var(--accent);color:var(--bg);}
.submit-btn:disabled{opacity:.3;cursor:not-allowed;}

.output-header{display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;}
.output-label{font-size:10px;letter-spacing:2px;color:var(--muted);text-transform:uppercase;}
.copy-btn{background:none;border:1px solid var(--border-lit);color:var(--muted);
  font-family:var(--font-mono);font-size:10px;padding:4px 10px;cursor:pointer;
  border-radius:2px;letter-spacing:1px;transition:all .2s;}
.copy-btn:hover{border-color:var(--accent);color:var(--accent);}
.output-box{background:#0a0a0f;border:1px solid var(--border);border-radius:2px;
  padding:16px;font-size:13px;line-height:1.7;min-height:100px;color:var(--text);
  white-space:pre-wrap;position:relative;}
.output-box.empty::before{content:"// esperando transcripción...";
  color:var(--muted);font-style:italic;}
.output-box .cursor{display:inline-block;width:2px;height:14px;background:var(--accent);
  margin-left:2px;animation:blink .8s step-end infinite;vertical-align:text-bottom;}
@keyframes blink{50%{opacity:0}}

.meta-row{display:flex;gap:16px;flex-wrap:wrap;margin-top:12px;}
.meta-chip{font-size:10px;padding:4px 10px;border-radius:2px;letter-spacing:1px;border:1px solid;}
.meta-chip.lang{border-color:var(--accent2);color:var(--accent2);}
.meta-chip.dur{border-color:var(--border-lit);color:var(--muted);}
.meta-chip.segs{border-color:var(--border-lit);color:var(--muted);}

.segs-toggle{background:none;border:none;color:var(--muted);font-family:var(--font-mono);
  font-size:11px;cursor:pointer;letter-spacing:.5px;margin-top:14px;padding:0;
  transition:color .2s;}
.segs-toggle:hover{color:var(--accent);}
.segments-list{display:none;margin-top:10px;border:1px solid var(--border);
  border-radius:2px;overflow:hidden;}
.seg-item{display:flex;gap:12px;padding:8px 14px;
  border-bottom:1px solid var(--border);font-size:11px;}
.seg-item:last-child{border-bottom:none;}
.seg-time{color:var(--accent2);white-space:nowrap;width:80px;flex-shrink:0;}
.seg-text{color:var(--text);}

.status-bar{display:flex;align-items:center;gap:8px;padding:10px 16px;
  background:#0d0d16;border-top:1px solid var(--border);font-size:10px;
  color:var(--muted);letter-spacing:1px;}
.status-dot{width:6px;height:6px;border-radius:50%;background:var(--muted);flex-shrink:0;}
.status-dot.ok{background:var(--accent);box-shadow:0 0 6px var(--accent);}
.status-dot.err{background:#ff5f57;}
.status-dot.loading{background:var(--accent2);animation:pulse 1s ease-in-out infinite;}
</style>
</head>
<body>
<div class="shell">
  <div class="header">
    <div class="header-top">
      <div class="dot"></div>
      <div class="dot d2"></div>
      <span class="badge">localhost:8000</span>
    </div>
    <h1>audio<span>/transcribe</span></h1>
    <div class="subtitle">// POST multipart/form-data → JSON · modelo: faster-whisper small</div>
  </div>

  <div class="card">
    <div class="card-header">
      <div class="card-header-dots">
        <div class="cd cd1"></div><div class="cd cd2"></div><div class="cd cd3"></div>
      </div>
      <span class="card-title">input</span>
    </div>
    <div class="card-body">
      <div class="tabs">
        <button class="tab active" onclick="switchTab('upload',this)">[ archivo ]</button>
        <button class="tab" onclick="switchTab('record',this)">[ grabar ]</button>
      </div>

      <div class="tab-panel active" id="tab-upload">
        <div class="drop-zone" id="dropZone">
          <span class="drop-icon">◈</span>
          <div class="drop-label">Arrastrá o hacé clic para seleccionar</div>
          <div class="drop-sub">.mp3 · .wav · .ogg · .m4a · .webm</div>
          <div class="file-name" id="fileName"></div>
          <input type="file" id="fileInput" accept="audio/*" onchange="handleFile(this)">
        </div>
      </div>

      <div class="tab-panel" id="tab-record">
        <div class="rec-area">
          <button class="rec-btn" id="recBtn" onclick="toggleRecording()">🎙</button>
          <div class="waveform" id="waveform">
            <div class="wave-bar"></div><div class="wave-bar"></div>
            <div class="wave-bar"></div><div class="wave-bar"></div>
            <div class="wave-bar"></div><div class="wave-bar"></div>
            <div class="wave-bar"></div>
          </div>
          <div class="rec-status" id="recStatus">// presioná para grabar</div>
          <div class="rec-timer" id="recTimer">00:00</div>
        </div>
      </div>

      <button class="submit-btn" id="submitBtn" disabled onclick="submitAudio()">
        ► enviar al servidor
      </button>
    </div>
    <div class="status-bar">
      <div class="status-dot" id="statusDot"></div>
      <span id="statusText">inactivo</span>
    </div>
  </div>

  <div class="card">
    <div class="card-header">
      <div class="card-header-dots">
        <div class="cd cd1"></div><div class="cd cd2"></div><div class="cd cd3"></div>
      </div>
      <span class="card-title">response</span>
    </div>
    <div class="card-body">
      <div class="output-header">
        <span class="output-label">transcripción</span>
        <button class="copy-btn" onclick="copyText()">[ copiar ]</button>
      </div>
      <div class="output-box empty" id="outputBox"></div>
      <div class="meta-row" id="metaRow" style="display:none">
        <span class="meta-chip lang" id="metaLang"></span>
        <span class="meta-chip dur" id="metaDur"></span>
        <span class="meta-chip segs" id="metaSegs"></span>
      </div>
      <button class="segs-toggle" id="segsToggle" style="display:none"
        onclick="toggleSegs()">▶ ver segmentos</button>
      <div class="segments-list" id="segsList"></div>
    </div>
    <div class="status-bar">
      <div class="status-dot" id="respDot"></div>
      <span id="respStatus">sin respuesta</span>
    </div>
  </div>
</div>

<script>
let activeFile=null,mediaRecorder=null,audioChunks=[],recInterval=null,recSeconds=0;
let segsOpen=false;

function switchTab(tab,btn){
  document.querySelectorAll('.tab').forEach(t=>t.classList.remove('active'));
  document.querySelectorAll('.tab-panel').forEach(p=>p.classList.remove('active'));
  btn.classList.add('active');
  document.getElementById('tab-'+tab).classList.add('active');
  activeFile=null;
  document.getElementById('submitBtn').disabled=true;
}

function handleFile(input){
  if(!input.files[0])return;
  activeFile=input.files[0];
  const fn=document.getElementById('fileName');
  fn.textContent='◉ '+activeFile.name+' ('+(activeFile.size/1024).toFixed(1)+' KB)';
  fn.style.display='block';
  document.getElementById('submitBtn').disabled=false;
  setStatus('archivo listo','ok');
}

const dz=document.getElementById('dropZone');
dz.addEventListener('dragover',e=>{e.preventDefault();dz.classList.add('drag');});
dz.addEventListener('dragleave',()=>dz.classList.remove('drag'));
dz.addEventListener('drop',e=>{
  e.preventDefault();dz.classList.remove('drag');
  const f=e.dataTransfer.files[0];
  if(f&&f.type.startsWith('audio')){
    activeFile=f;
    const fn=document.getElementById('fileName');
    fn.textContent='◉ '+f.name;fn.style.display='block';
    document.getElementById('submitBtn').disabled=false;
    setStatus('archivo listo','ok');
  }
});

async function toggleRecording(){
  if(!mediaRecorder||mediaRecorder.state==='inactive'){
    try{
      const stream=await navigator.mediaDevices.getUserMedia({audio:true});
      audioChunks=[];recSeconds=0;
      mediaRecorder=new MediaRecorder(stream);
      mediaRecorder.ondataavailable=e=>audioChunks.push(e.data);
      mediaRecorder.onstop=()=>{
        const blob=new Blob(audioChunks,{type:'audio/webm'});
        activeFile=new File([blob],'grabacion.webm',{type:'audio/webm'});
        document.getElementById('submitBtn').disabled=false;
        setStatus('grabación lista ('+recSeconds+'s)','ok');
        stream.getTracks().forEach(t=>t.stop());
      };
      mediaRecorder.start();
      document.getElementById('recBtn').classList.add('recording');
      document.getElementById('recBtn').textContent='⏹';
      document.getElementById('recStatus').textContent='// grabando...';
      document.getElementById('recTimer').style.display='block';
      document.getElementById('waveform').classList.add('active');
      recInterval=setInterval(()=>{
        recSeconds++;
        const m=String(Math.floor(recSeconds/60)).padStart(2,'0');
        const s=String(recSeconds%60).padStart(2,'0');
        document.getElementById('recTimer').textContent=m+':'+s;
      },1000);
    }catch(e){setStatus('error: micrófono no disponible','err');}
  }else{
    mediaRecorder.stop();clearInterval(recInterval);
    document.getElementById('recBtn').classList.remove('recording');
    document.getElementById('recBtn').textContent='🎙';
    document.getElementById('recStatus').textContent='// grabación detenida';
    document.getElementById('waveform').classList.remove('active');
  }
}

async function submitAudio(){
  if(!activeFile)return;
  const btn=document.getElementById('submitBtn');
  btn.disabled=true;btn.textContent='⟳ procesando...';
  setStatus('enviando al servidor...','loading');
  setRespStatus('procesando...','loading');
  clearOutput();
  const fd=new FormData();
  fd.append('file',activeFile);
  try{
    const resp=await fetch('/transcribe',{method:'POST',body:fd});
    if(!resp.ok)throw new Error('HTTP '+resp.status);
    const data=await resp.json();
    renderOutput(data);
    setStatus('completado','ok');
    setRespStatus('200 OK · '+(data.duration?data.duration.toFixed(1)+'s':''),'ok');
  }catch(e){
    setStatus('error: '+e.message,'err');
    setRespStatus(e.message,'err');
  }finally{
    btn.disabled=false;btn.textContent='► enviar al servidor';
  }
}

function renderOutput(data){
  const box=document.getElementById('outputBox');
  box.classList.remove('empty');box.innerHTML='';
  let i=0;
  const words=data.text.split(' ');
  const cursor=document.createElement('span');
  cursor.className='cursor';
  function typeNext(){
    if(i<words.length){
      box.insertBefore(document.createTextNode((i>0?' ':'')+words[i]),cursor);
      i++;setTimeout(typeNext,30+Math.random()*40);
    }
  }
  box.appendChild(cursor);typeNext();
  if(data.language||data.duration||data.segments){
    document.getElementById('metaRow').style.display='flex';
    if(data.language)document.getElementById('metaLang').textContent='lang: '+data.language;
    if(data.duration)document.getElementById('metaDur').textContent='dur: '+data.duration.toFixed(1)+'s';
    if(data.segments)document.getElementById('metaSegs').textContent=data.segments.length+' segmentos';
  }
  if(data.segments&&data.segments.length){
    document.getElementById('segsToggle').style.display='block';
    const list=document.getElementById('segsList');
    list.innerHTML=data.segments.map(s=>
      `<div class="seg-item"><span class="seg-time">${s.start.toFixed(1)}s → ${s.end.toFixed(1)}s</span><span class="seg-text">${s.text}</span></div>`
    ).join('');
  }
}

function toggleSegs(){
  segsOpen=!segsOpen;
  document.getElementById('segsList').style.display=segsOpen?'block':'none';
  document.getElementById('segsToggle').textContent=(segsOpen?'▼':'▶')+' ver segmentos';
}

function clearOutput(){
  const box=document.getElementById('outputBox');
  box.classList.add('empty');box.innerHTML='';
  document.getElementById('metaRow').style.display='none';
  document.getElementById('segsToggle').style.display='none';
  document.getElementById('segsList').style.display='none';
  segsOpen=false;
}

function copyText(){
  const text=document.getElementById('outputBox').innerText.trim();
  if(text&&text!=='// esperando transcripción...'){
    navigator.clipboard.writeText(text);
    const btn=document.querySelector('.copy-btn');
    btn.textContent='[ copiado! ]';
    setTimeout(()=>btn.textContent='[ copiar ]',1500);
  }
}

function setStatus(msg,state){
  document.getElementById('statusDot').className='status-dot'+(state?' '+state:'');
  document.getElementById('statusText').textContent=msg;
}
function setRespStatus(msg,state){
  document.getElementById('respDot').className='status-dot'+(state?' '+state:'');
  document.getElementById('respStatus').textContent=msg;
}
</script>
</body>
</html>"""


@app.get("/", response_class=HTMLResponse)
async def ui():
    return HTML_UI


@app.post("/transcribe")
async def transcribe(file: UploadFile):
    suffix = os.path.splitext(file.filename or "audio")[1] or ".audio"
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(await file.read())
        tmp_path = tmp.name
    try:
        segments, info = model.transcribe(tmp_path, beam_size=5)
        segs = [{"start": round(s.start, 2), "end": round(s.end, 2), "text": s.text.strip()}
                for s in segments]
        return {
            "text": " ".join(s["text"] for s in segs),
            "language": info.language,
            "duration": round(info.duration, 2),
            "segments": segs
        }
    finally:
        os.unlink(tmp_path)