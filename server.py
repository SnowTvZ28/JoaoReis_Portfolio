#!/usr/bin/env python3
"""Local portfolio server. SQLite database kept outside the public document tree."""
import os, sys, sqlite3, json, secrets, time, hmac, getpass, pathlib, mimetypes, re, threading, hashlib, html, base64, datetime
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, unquote
from http.cookies import SimpleCookie
ROOT=pathlib.Path(__file__).resolve().parent
DATA=pathlib.Path(os.environ.get('JV_DATA_DIR',str(ROOT/'private-data'))).resolve(); DATA.mkdir(parents=True,exist_ok=True)
DB=DATA/'portfolio.sqlite3'; HOST=os.getenv('JV_HOST','127.0.0.1'); PORT=int(os.getenv('JV_PORT','8765'))
PASSWORD=os.getenv('JV_ADMIN_PASSWORD'); SECURE=os.getenv('JV_HTTPS','0')=='1'; ORIGIN=os.getenv('JV_ORIGIN',f'http://{HOST}:{PORT}'); SESSIONS={}; LIMITS={}; LOCK=threading.Lock(); SALT=secrets.token_bytes(32)

def connect():
 c=sqlite3.connect(DB,timeout=10);c.row_factory=sqlite3.Row;c.execute('PRAGMA foreign_keys=ON');return c
with connect() as c:
 c.executescript('''PRAGMA journal_mode=WAL;
 CREATE TABLE IF NOT EXISTS reviews(id INTEGER PRIMARY KEY,name TEXT NOT NULL,project TEXT NOT NULL,rating INTEGER NOT NULL CHECK(rating BETWEEN 1 AND 5),comment TEXT NOT NULL,improve TEXT NOT NULL DEFAULT '',consent INTEGER NOT NULL CHECK(consent IN (0,1)),status TEXT NOT NULL DEFAULT 'pending' CHECK(status IN ('pending','approved','rejected','private')),created TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
 CREATE TABLE IF NOT EXISTS catalog(slug TEXT PRIMARY KEY, payload TEXT NOT NULL, hidden INTEGER NOT NULL DEFAULT 0 CHECK(hidden IN (0,1)));
 CREATE TABLE IF NOT EXISTS briefings(id INTEGER PRIMARY KEY,service TEXT NOT NULL,service_title TEXT NOT NULL,name TEXT NOT NULL,email TEXT NOT NULL,phone TEXT NOT NULL,summary TEXT NOT NULL,status TEXT NOT NULL DEFAULT 'new' CHECK(status IN ('new','read','archived')),created TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
 ''')
try:os.chmod(DATA,0o700);os.chmod(DB,0o600)
except OSError:pass

BASE_PROJECTS=json.loads((ROOT/'projectsData.js').read_text(encoding='utf-8').split('=',1)[1].strip().rstrip(';'))
BASE_SLUGS={p['slug'] for p in BASE_PROJECTS}
TAGS={'brand','ux','social','static','packaging','motion','editorial','poster'}
RESERVED={p.stem for p in ROOT.glob('*.html')}-BASE_SLUGS

def catalog_all(public=False):
 with connect() as c: saved={r['slug']:(json.loads(r['payload']),bool(r['hidden'])) for r in c.execute('SELECT * FROM catalog')}
 items={p['slug']:dict(p,hidden=False) for p in BASE_PROJECTS}
 for slug,(payload,hidden) in saved.items():items[slug]=dict(payload,hidden=hidden)
 return sorted([p for p in items.values() if not public or not p['hidden']],key=lambda p:(p['order_index'],p['slug']))

def image_path(value):
 if not isinstance(value,str) or not value.startswith('assets/') or len(value)>500:raise ValueError('Caminho de imagem inválido.')
 p=(ROOT/value).resolve()
 if not p.is_relative_to(ROOT/'assets') or not p.is_file() or p.suffix.lower() not in {'.png','.jpg','.jpeg','.webp','.gif','.svg'}:raise ValueError('Imagem não encontrada: '+value)
 return value

def project_payload(d):
 slug=text(d,'slug',80)
 if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*',slug) or slug in RESERVED:raise ValueError('Identificador inválido ou reservado.')
 old=next((p for p in catalog_all() if p['slug']==slug),None)
 title=text(d,'title',120);desc=text(d,'description',1500);category=text(d,'category',120)
 year=d.get('year');order=d.get('order_index');tags=d.get('tags');gallery=d.get('gallery_items');deliverables=d.get('deliverables')
 if year is not None and (type(year) is not int or not 1900<=year<=2100):raise ValueError('Ano inválido.')
 if type(order) is not int or not 0<=order<=10000:raise ValueError('Ordem inválida.')
 if not isinstance(tags,list) or not tags or any(not isinstance(t,str) or t not in TAGS for t in tags):raise ValueError('Selecione categorias válidas.')
 if not isinstance(gallery,list) or len(gallery)>60:raise ValueError('Galeria inválida (até 60 imagens).')
 if not isinstance(deliverables,list) or len(deliverables)>20 or any(not isinstance(t,str) or len(t)>200 for t in deliverables):raise ValueError('Entregáveis inválidos.')
 cover=image_path(d.get('cover')); gallery=[image_path(x) for x in gallery]
 result=dict(old or {},slug=slug,id=(old or {}).get('id','N'),title=title,description=desc,category=category,year=year,order_index=order,tags=list(dict.fromkeys(tags)),cover_media=[cover],gallery_items=gallery,deliverables=deliverables,featured='brand' in tags,client=(old or {}).get('client',title),accent_color=(old or {}).get('accent_color','#2B7984'),catalogEdited=True)
 result.pop('hidden',None)
 return result

def text(d,k,maxlen,required=True):
 v=d.get(k,'');
 if not isinstance(v,str):raise ValueError('Campo inválido: '+k)
 v=v.strip();
 if (required and not v) or len(v)>maxlen:raise ValueError('Confira o campo '+k+'.')
 return v

def check_limit(key,n,seconds):
 now=time.monotonic()
 with LOCK:
  if len(LIMITS)>10000:
   for k,v in list(LIMITS.items()):
    if not v or now-v[-1]>3600:LIMITS.pop(k,None)
  a=[t for t in LIMITS.get(key,[]) if now-t<seconds];LIMITS[key]=a
  if len(a)>=n:return False
  a.append(now);return True

class Handler(BaseHTTPRequestHandler):
 def log_message(self,fmt,*args):print('%s - %s'%(self.client_address[0],fmt%args),flush=True)
 def send_json(self,d,status=200,cookie=None):
  data=json.dumps(d,ensure_ascii=False).encode();self.send_response(status);self.send_header('Content-Type','application/json; charset=utf-8');self.send_header('Cache-Control','no-store');self.send_header('X-Content-Type-Options','nosniff');self.send_header('Content-Length',str(len(data)))
  if cookie:self.send_header('Set-Cookie',cookie)
  self.end_headers();self.wfile.write(data)
 def send_bytes(self,data,mime,status=200):
  if isinstance(data,str):data=data.encode('utf-8')
  self.send_response(status);self.send_header('Content-Type',mime);self.send_header('Content-Length',str(len(data)));self.send_header('Cache-Control','no-store');self.send_header('X-Content-Type-Options','nosniff');self.send_header('Referrer-Policy','strict-origin-when-cross-origin');self.send_header('X-Frame-Options','DENY');self.end_headers();self.wfile.write(data)
 def fail(self,msg,status=400):self.send_json({'error':msg},status)
 def session(self):
  try:
   cookie=SimpleCookie(self.headers.get('Cookie',''));token=cookie['jv_admin'].value
   with LOCK:
    if SESSIONS.get(token,0)>time.monotonic():return token
    SESSIONS.pop(token,None)
  except (KeyError,ValueError):pass
  return None
 def safe_origin(self):
  origin=self.headers.get('Origin');host=self.headers.get('Host','');allowed={ORIGIN,f'http://localhost:{PORT}',f'http://127.0.0.1:{PORT}'} if HOST=='127.0.0.1' else {ORIGIN}
  return origin in allowed and urlparse(origin).netloc==host
 def body(self):
  if self.headers.get_content_type()!='application/json':raise ValueError('Use JSON.')
  try:n=int(self.headers.get('Content-Length','0'))
  except ValueError:raise ValueError('Requisição inválida.')
  limit=5*1024*1024 if urlparse(self.path).path=='/api/admin/upload' and self.session() else 32768
  if n<1 or n>limit:raise ValueError('Tamanho da requisição inválido.')
  d=json.loads(self.rfile.read(n));
  if not isinstance(d,dict):raise ValueError('Dados inválidos.')
  return d
 def do_GET(self):
  path=unquote(urlparse(self.path).path)
  if path=='/projectsData.js':
   data=json.dumps(catalog_all(True),ensure_ascii=True).replace('<','\\u003c')
   return self.send_bytes('window.projectCases = '+data+';','application/javascript; charset=utf-8')
  if path=='/api/projects':return self.send_json({'projects':catalog_all(True)})
  if path=='/robots.txt':
   if ORIGIN.startswith('https://'):return self.send_bytes('User-agent: *\nDisallow: /admin.html\nDisallow: /api/\nDisallow: /case-dinamico.html\nSitemap: '+ORIGIN+'/sitemap.xml\n','text/plain; charset=utf-8')
   return self.send_bytes('User-agent: *\nDisallow: /\n','text/plain; charset=utf-8')
  if path=='/sitemap.xml':
   pages=['','projetos.html','sobre-mim.html','servicos.html','lab.html','carreira.html','briefing.html','depoimentos.html','en.html','privacidade.html']+[p['slug']+'.html' for p in catalog_all(True)]
   xml='<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>'+html.escape(ORIGIN.rstrip('/')+'/'+x)+'</loc></url>' for x in pages)+'</urlset>'
   return self.send_bytes(xml,'application/xml; charset=utf-8')
  if path=='/api/capabilities':return self.send_json({'reactBits':(ROOT/'assets/pro/effects.js').is_file() and (ROOT/'assets/pro/style.css').is_file(),'database':True,'institutions':[p.stem for p in (ROOT/'assets/institutions').glob('*.png')],'software':[p.stem for p in (ROOT/'assets/software').glob('*.png')]})
  if path=='/api/reviews':
   with connect() as c:r=[dict(x) for x in c.execute("SELECT name,project,rating,comment FROM reviews WHERE status='approved' AND consent=1 ORDER BY id DESC LIMIT 100")]
   return self.send_json({'reviews':r})
  if path=='/api/admin/data':
   if not self.session():return self.fail('Autenticação necessária.',401)
   with connect() as c:r=[dict(x) for x in c.execute('SELECT * FROM reviews ORDER BY id DESC LIMIT 500')];b=[dict(x) for x in c.execute('SELECT * FROM briefings ORDER BY id DESC LIMIT 500')]
   return self.send_json({'reviews':r,'briefings':b,'projects':catalog_all()})
  if path.startswith('/api/'):return self.fail('Não encontrado.',404)
  # Only public HTML/CSS/JS and media are served; no DB, .env, source folders or directory listings.
  path='index.html' if path=='/' else path.lstrip('/');p=(ROOT/path).resolve()
  if path.endswith('.html') and '/' not in path:
   slug=path[:-5]; project=next((x for x in catalog_all() if x['slug']==slug),None)
   if project and project['hidden']:return self.fail('Projeto não publicado.',404)
   if path=='case-dinamico.html':return self.fail('Projeto não encontrado.',404)
   if project:
    if not p.is_file():p=ROOT/'case-dinamico.html'
    page=p.read_text(encoding='utf-8')
    # Metadata and cover for link previews; templates retain custom case narratives.
    page=re.sub(r'<title>.*?</title>',lambda _: '<title>'+html.escape(project['title'])+' — JV.</title>',page,count=1,flags=re.S)
    page=re.sub(r'<meta\b[^>]*name="description"[^>]*>','',page)
    page=page.replace('</head>','<meta name="description" content="'+html.escape(project['description'],quote=True)+'"></head>',1)
    for key,val in [('og:title',project['title']+' — JV.'),('og:description',project['description']),('og:image',ORIGIN.rstrip('/')+'/'+project['cover_media'][0]),('og:url',ORIGIN.rstrip('/')+'/'+path)]:
     page=re.sub(r'<meta\b[^>]*property="'+key+r'"[^>]*>','',page)
     page=page.replace('</head>','<meta property="'+key+'" content="'+html.escape(val,quote=True)+'"></head>',1)
    if project.get('catalogEdited'):
     page=re.sub(r'assets/covers47/'+re.escape(slug)+r'\.webp',lambda _:html.escape(project['cover_media'][0],quote=True),page)
    page=page.replace('</head>','<link rel="canonical" href="'+html.escape(ORIGIN.rstrip('/')+'/'+path,quote=True)+'"></head>',1)
    return self.send_bytes(page,'text/html; charset=utf-8')
  
  if not p.is_relative_to(ROOT) or not p.is_file() or not ((len(pathlib.Path(path).parts)==1 and p.suffix in ('.html','.css','.js')) or (path.startswith('assets/') and p.suffix.lower() in ('.png','.jpg','.jpeg','.webp','.svg','.gif','.mp4','.webm','.pdf','.js','.css','.woff2','.json'))):return self.fail('Não encontrado.',404)
  if p.suffix=='.html' and path!='admin.html':
   page=p.read_text(encoding='utf-8');canonical=ORIGIN.rstrip('/')+('/' if path=='index.html' else '/'+path)
   page=re.sub(r'(property="og:image" content=")(assets/[^"]+)',lambda m:m[1]+html.escape(ORIGIN.rstrip('/')+'/'+m[2],quote=True),page)
   # BeautifulSoup emits content before property; handle both attribute orders.
   page=re.sub(r'(content=")(assets/[^"]+)(" property="og:image")',lambda m:m[1]+html.escape(ORIGIN.rstrip('/')+'/'+m[2],quote=True)+m[3],page)
   page=page.replace('</head>','<link rel="canonical" href="'+html.escape(canonical,quote=True)+'"><meta property="og:url" content="'+html.escape(canonical,quote=True)+'"></head>',1)
   return self.send_bytes(page,'text/html; charset=utf-8')
  if path=='admin.html': pass # public login shell, protected API
  size=p.stat().st_size;start=0;end=size-1;range_header=self.headers.get('Range','');match=re.fullmatch(r'bytes=(\d+)-(\d*)',range_header)
  if match:
   start=int(match[1]);end=min(int(match[2]) if match[2] else end,end)
   if start>end:return self.fail('Intervalo inválido.',416)
  self.send_response(206 if match else 200);self.send_header('Content-Type',mimetypes.guess_type(p)[0] or 'application/octet-stream');self.send_header('X-Content-Type-Options','nosniff');self.send_header('Referrer-Policy','strict-origin-when-cross-origin');self.send_header('X-Frame-Options','DENY');self.send_header('Permissions-Policy','camera=(), microphone=(), geolocation=()');self.send_header('Cache-Control','no-cache' if p.suffix in ('.html','.js','.css') else 'public, max-age=3600');self.send_header('Accept-Ranges','bytes');self.send_header('Content-Length',str(end-start+1))
  if match:self.send_header('Content-Range',f'bytes {start}-{end}/{size}')
  self.end_headers()
  try:
   with p.open('rb') as f:
    f.seek(start);remaining=end-start+1
    while remaining>0:
     chunk=f.read(min(65536,remaining));
     if not chunk:break
     self.wfile.write(chunk);remaining-=len(chunk)
  except (BrokenPipeError,ConnectionResetError):pass
 def do_POST(self):
  path=urlparse(self.path).path
  if not self.safe_origin():return self.fail('Origem não autorizada.',403)
  try:d=self.body()
  except (ValueError,UnicodeError) as ex:return self.fail(str(ex))
  ip=self.client_address[0]
  try:
   if path=='/api/admin/login':
    if not check_limit(('login',ip),6,300):return self.fail('Muitas tentativas. Tente novamente mais tarde.',429)
    supplied=text(d,'password',256)
    if not PASSWORD or not hmac.compare_digest(hashlib.sha256(SALT+supplied.encode()).digest(),hashlib.sha256(SALT+PASSWORD.encode()).digest()):return self.fail('Credencial inválida.',401)
    token=secrets.token_urlsafe(32)
    with LOCK:
     for k,v in list(SESSIONS.items()):
      if v<=time.monotonic():SESSIONS.pop(k,None)
     SESSIONS[token]=time.monotonic()+8*3600
    return self.send_json({'ok':True},cookie=f'jv_admin={token}; HttpOnly; SameSite=Strict; Path=/api; Max-Age=28800'+('; Secure' if SECURE else ''))
   if path=='/api/admin/logout':
    token=self.session()
    if token:
     with LOCK:SESSIONS.pop(token,None)
    return self.send_json({'ok':True},cookie='jv_admin=; HttpOnly; SameSite=Strict; Path=/api; Max-Age=0')
   if path=='/api/reviews':
    if not check_limit(('review',ip),8,3600):return self.fail('Limite de envios atingido. Tente mais tarde.',429)
    if d.get('website'):return self.fail('Envio inválido.')
    rating=d.get('rating');consent=d.get('consent') is True
    if type(rating) is not int or not 1<=rating<=5:raise ValueError('Escolha uma nota de 1 a 5.')
    vals=(text(d,'name',120),text(d,'project',120),rating,text(d,'comment',1500),text(d,'improve',1500,False),int(consent),'pending' if consent else 'private')
    with connect() as c:cur=c.execute('INSERT INTO reviews(name,project,rating,comment,improve,consent,status) VALUES(?,?,?,?,?,?,?)',vals);id=cur.lastrowid
    return self.send_json({'id':id,'status':vals[-1]},201)
   if path=='/api/briefings':
    if not check_limit(('briefing',ip),8,3600):return self.fail('Limite de envios atingido. Tente mais tarde.',429)
    email=text(d,'email',254)
    if d.get('consent') is not True or not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+',email):raise ValueError('Confira o e-mail e autorize o contato.')
    vals=(text(d,'service',80),text(d,'service_title',160),text(d,'name',160),email,text(d,'phone',80,False),text(d,'summary',20000))
    with connect() as c:cur=c.execute('INSERT INTO briefings(service,service_title,name,email,phone,summary) VALUES(?,?,?,?,?,?)',vals);id=cur.lastrowid
    return self.send_json({'id':id},201)
   if path.startswith('/api/admin/'):
    if not self.session():return self.fail('Autenticação necessária.',401)
    if path=='/api/admin/upload':
     if not check_limit(('upload',ip),40,3600):return self.fail('Limite de uploads atingido.',429)
     raw=d.get('data')
     if not isinstance(raw,str):raise ValueError('Imagem inválida.')
     try:content=base64.b64decode(raw,validate=True)
     except (ValueError,TypeError):raise ValueError('Imagem inválida.')
     if not 24<=len(content)<=3*1024*1024:raise ValueError('Use imagens de até 3 MB.')
     if content.startswith(b'\x89PNG\r\n\x1a\n') and content[12:16]==b'IHDR':ext='.png'
     elif content.startswith(b'\xff\xd8\xff') and content.endswith(b'\xff\xd9'):ext='.jpg'
     elif content[:4]==b'RIFF' and content[8:12]==b'WEBP':ext='.webp'
     else:raise ValueError('Formatos permitidos: PNG, JPG e WebP.')
     folder=ROOT/'assets'/'catalog-uploads';folder.mkdir(exist_ok=True)
     filename=secrets.token_hex(16)+ext
     with (folder/filename).open('xb') as f:f.write(content)
     return self.send_json({'path':'assets/catalog-uploads/'+filename},201)
    if path=='/api/admin/project':
     action=d.get('action');slug=text(d,'slug',80)
     existing=next((p for p in catalog_all() if p['slug']==slug),None)
     if action=='reset':
      if not existing:return self.fail('Projeto não encontrado.',404)
      with connect() as c:c.execute('DELETE FROM catalog WHERE slug=?',(slug,))
      return self.send_json({'ok':True})
     if action in ('hide','show'):
      if not existing:return self.fail('Projeto não encontrado.',404)
      result=dict(existing);result.pop('hidden',None);hidden=int(action=='hide')
     elif action=='save':result=project_payload(d);hidden=int(bool(existing and existing['hidden']))
     else:raise ValueError('Ação inválida.')
     with connect() as c:c.execute('INSERT INTO catalog(slug,payload,hidden) VALUES(?,?,?) ON CONFLICT(slug) DO UPDATE SET payload=excluded.payload,hidden=excluded.hidden',(slug,json.dumps(result,ensure_ascii=False),hidden))
     return self.send_json({'ok':True})
    table='reviews' if path=='/api/admin/review' else 'briefings' if path=='/api/admin/briefing' else None
    if not table:return self.fail('Não encontrado.',404)
    id=d.get('id');status=d.get('status');allowed=('approved','rejected','pending','private','delete') if table=='reviews' else ('read','new','archived','delete')
    if type(id) is not int or status not in allowed:raise ValueError('Ação inválida.')
    with connect() as c:
     if status=='delete':cur=c.execute(f'DELETE FROM {table} WHERE id=?',(id,))
     elif table=='reviews' and status=='approved':cur=c.execute("UPDATE reviews SET status='approved' WHERE id=? AND consent=1",(id,))
     else:cur=c.execute(f'UPDATE {table} SET status=? WHERE id=?',(status,id))
     if not cur.rowcount:return self.fail('Registro indisponível ou sem consentimento.',409)
    return self.send_json({'ok':True})
   return self.fail('Não encontrado.',404)
  except ValueError as ex:return self.fail(str(ex))
  except sqlite3.Error:return self.fail('Banco temporariamente indisponível.',503)

if __name__=='__main__':
 if not PASSWORD:
  if sys.stdin.isatty():
   PASSWORD=getpass.getpass('Defina uma senha administrativa (mín. 12 caracteres): ')
  else:sys.exit('Configure JV_ADMIN_PASSWORD (mín. 12 caracteres).')
 if HOST not in ('127.0.0.1','localhost','::1') and (not SECURE or not ORIGIN.startswith('https://')):sys.exit('Para acesso externo, configure proxy HTTPS, JV_HTTPS=1 e JV_ORIGIN=https://seu-dominio.')
 if len(PASSWORD)<12:sys.exit('Senha administrativa deve ter pelo menos 12 caracteres.')
 print(f'Portfolio: http://{HOST}:{PORT}/ — Painel: /admin.html',flush=True)
 ThreadingHTTPServer((HOST,PORT),Handler).serve_forever()
