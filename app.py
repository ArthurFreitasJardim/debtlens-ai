from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import json, webbrowser, threading
from engine import analyze
from demo import FILES, CRITICALITY
class Handler(BaseHTTPRequestHandler):
 def send(self, data, mime='application/json', status=200):
  self.send_response(status); self.send_header('Content-Type',mime+'; charset=utf-8'); self.send_header('Content-Length',str(len(data))); self.end_headers(); self.wfile.write(data)
 def do_GET(self):
  if self.path=='/': self.send(Path(__file__).with_name('index.html').read_bytes(),'text/html')
  elif self.path=='/demo': self.send(json.dumps({'files':FILES,'criticality':CRITICALITY,'target':'checkout.py'}).encode())
  else: self.send(b'Not found',status=404)
 def do_POST(self):
  try:
   if self.path!='/analyze': return self.send(b'Not found',status=404)
   n=int(self.headers.get('Content-Length','0'))
   if not 0<n<=1000000: raise ValueError('Limite de 1 MB')
   data=json.loads(self.rfile.read(n)); files=data['files']; crit=data.get('criticality',{}); target=data.get('target','')
   if not isinstance(files,dict) or not 1<=len(files)<=100 or any(not isinstance(k,str) or not k.endswith('.py') or not isinstance(v,str) for k,v in files.items()): raise ValueError('Informe 1 a 100 arquivos Python')
   self.send(json.dumps(analyze(files,target,crit),ensure_ascii=False).encode())
  except Exception as e: self.send(json.dumps({'error':str(e)}).encode(),status=400)
if __name__=='__main__':
 server=ThreadingHTTPServer(('127.0.0.1',8765),Handler); print('DebtLens AI: http://127.0.0.1:8765'); threading.Timer(.5,lambda:webbrowser.open('http://127.0.0.1:8765')).start(); server.serve_forever()
