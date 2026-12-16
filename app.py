"""Eventora WSGI application. Uses only the Python standard library."""
from http.server import BaseHTTPRequestHandler, HTTPServer
from wsgiref.simple_server import make_server
from urllib.parse import parse_qs
from pathlib import Path
import json, mimetypes
from datetime import date
from ds_engine import EventoraEngine

BASE=Path(__file__).parent
engine=EventoraEngine()

def _json(start_response, status, payload):
    body=json.dumps(payload,ensure_ascii=False).encode('utf-8')
    start_response(f'{status} '+{200:'OK',201:'Created',400:'Bad Request',404:'Not Found',409:'Conflict'}.get(status,'Error'), [('Content-Type','application/json; charset=utf-8'),('Content-Length',str(len(body))),('Cache-Control','no-store')])
    return [body]

def app(environ,start_response):
    method=environ.get('REQUEST_METHOD','GET').upper(); path=environ.get('PATH_INFO','/'); query=parse_qs(environ.get('QUERY_STRING',''))
    if method=='GET' and path=='/':
        body=(BASE/'static'/'index.html').read_bytes(); start_response('200 OK',[('Content-Type','text/html; charset=utf-8'),('Content-Length',str(len(body))) ]); return [body]
    if method=='GET' and path.startswith('/static/'):
        name=path.removeprefix('/static/')
        if '/' in name or name.startswith('.'): return _json(start_response,404,{'error':'Not found'})
        f=BASE/'static'/name
        if f.is_file():
            body=f.read_bytes(); start_response('200 OK',[('Content-Type',mimetypes.guess_type(str(f))[0] or 'application/octet-stream'),('Content-Length',str(len(body))) ]); return [body]
        return _json(start_response,404,{'error':'Not found'})
    if method=='GET' and path=='/health': return _json(start_response,200,{'status':'ok','app':'Eventora DS'})
    if method=='GET' and path=='/api/events': return _json(start_response,200,engine.events.values())
    if method=='GET' and path=='/api/search':
        term=query.get('q',[''])[0].strip(); suggestions=engine.trie.suggest(term,10) if term else [e['title'] for e in engine.events.values()[:8]]
        matches=[e for e in engine.events.values() if term.casefold() in e['title'].casefold() or term.casefold() in e['city'].casefold() or term.casefold() in e['category'].casefold()]
        return _json(start_response,200,{'suggestions':suggestions,'matches':matches})
    if method=='GET' and path=='/api/rank': return _json(start_response,200,engine.rank())
    if method=='GET' and path=='/api/recent': return _json(start_response,200,{'singly_linked_list':engine.recent.values(10),'doubly_linked_list':engine.history.values(10)})
    if method=='GET' and path=='/api/stats': return _json(start_response,200,engine.stats())
    if method=='GET' and path=='/api/structures':
        return _json(start_response,200,{'hash_table':[{'key':k,'title':v['title']} for k,v in engine.by_id.items()],'avl_inorder':[{'title':e['title'],'date':e['date']} for e in engine.date_tree.inorder()],'avl_height':engine.date_tree.height(),'booking_queue':engine.booking_queue.values(),'circular_queue':engine.seat_ring.values(),'graph_nodes':list(engine.graph.adj),'heap':[{'votes':v,'title':e['title']} for v,e in engine.demand_heap.sorted_items()]})
    if method=='GET' and path=='/api/graph':
        start=query.get('start',['Alhamra Arts Council'])[0]; target=query.get('target',['UOL Campus'])[0]
        return _json(start_response,200,{'bfs':engine.graph.bfs(start),'dfs':engine.graph.dfs(start),'shortest':engine.graph.dijkstra(start,target),'note':'Illustrative graph weights only; not live road distances or ETAs.'})
    data={}
    if method=='POST':
        try:
            length=int(environ.get('CONTENT_LENGTH') or 0); data=json.loads(environ['wsgi.input'].read(length) or b'{}')
            if not isinstance(data,dict): raise ValueError()
        except (ValueError,TypeError,KeyError): return _json(start_response,400,{'error':'Invalid JSON request body.'})
    if method=='POST' and path=='/api/events':
        required=['title','category','city','venue','date']
        if any(not isinstance(data.get(k),str) or not data[k].strip() for k in required): return _json(start_response,400,{'error':'Complete title, category, city, venue and date.'})
        if len(data['title'].strip())>80 or len(data.get('description',''))>300: return _json(start_response,400,{'error':'Title max 80 characters; description max 300.'})
        try: date.fromisoformat(data['date'])
        except ValueError: return _json(start_response,400,{'error':'Date must be a valid YYYY-MM-DD date.'})
        return _json(start_response,201,{'event':engine.add_event(data)})
    if method=='POST' and path=='/api/vote':
        e=engine.vote(data.get('event_id',-1)); return _json(start_response,200,{'event':e}) if e else _json(start_response,404,{'error':'Event not found.'})
    if method=='POST' and path=='/api/view':
        e=engine.view_event(data.get('event_id',-1)); return _json(start_response,200,{'event':e}) if e else _json(start_response,404,{'error':'Event not found.'})
    if method=='POST' and path=='/api/book':
        name=data.get('name','Guest')
        if not isinstance(name,str) or not name.strip() or len(name)>60: return _json(start_response,400,{'error':'Enter a valid name (max 60 characters).'})
        item,error=engine.book(data.get('event_id',-1),name)
        if error: return _json(start_response,404 if error=='Event not found.' else 409,{'error':error})
        return _json(start_response,201,{'booking':item,'queue_position':len(engine.booking_queue)})
    if method=='POST' and path=='/api/queue/next': return _json(start_response,200,{'processed':engine.process_booking(),'remaining':len(engine.booking_queue)})
    if method=='POST' and path=='/api/undo': return _json(start_response,200,{'message':engine.undo_last()})
    return _json(start_response,404,{'error':'Not found'})

if __name__=='__main__':
    print('Eventora DS running at http://localhost:8000')
    make_server('0.0.0.0',8000,app).serve_forever()
