"""Eventora DS engine: hand-built structures used by the application."""
import math

class DynamicArray:
    def __init__(self): self.data=[]
    def append(self, value): self.data.append(value)
    def remove_id(self, event_id): self.data=[x for x in self.data if x['id'] != event_id]
    def values(self): return self.data
    def __len__(self): return len(self.data)

class SinglyLinkedList:
    class Node:
        def __init__(self, value): self.value=value; self.next=None
    def __init__(self): self.head=self.tail=None; self.size=0
    def append(self, value):
        n=self.Node(value)
        if self.tail: self.tail.next=n
        else: self.head=n
        self.tail=n; self.size+=1
    def values(self, limit=None):
        out=[]; n=self.head
        while n and (limit is None or len(out)<limit): out.append(n.value); n=n.next
        return out

class DoublyLinkedList:
    class Node:
        def __init__(self,v): self.value=v; self.prev=self.next=None
    def __init__(self): self.head=self.tail=None; self.size=0
    def append(self,v):
        n=self.Node(v)
        if self.tail: n.prev=self.tail; self.tail.next=n
        else: self.head=n
        self.tail=n; self.size+=1
    def values(self, limit=None):
        out=[]; n=self.tail
        while n and (limit is None or len(out)<limit): out.append(n.value); n=n.prev
        return list(reversed(out))

class Stack:
    def __init__(self): self.items=[]
    def push(self,x): self.items.append(x)
    def pop(self): return self.items.pop() if self.items else None
    def __len__(self): return len(self.items)

class Queue:
    def __init__(self): self.items=[]; self.front=0
    def enqueue(self,x): self.items.append(x)
    def dequeue(self):
        if self.front>=len(self.items): return None
        x=self.items[self.front]; self.front+=1
        if self.front>=32 and self.front*2>=len(self.items): self.items=self.items[self.front:]; self.front=0
        return x
    def values(self): return self.items[self.front:]
    def __len__(self): return len(self.items)-self.front

class CircularQueue:
    def __init__(self, capacity=5):
        self.capacity=capacity; self.data=[None]*capacity; self.front=0; self.size=0
    def enqueue(self,x):
        if self.size==self.capacity: return False
        self.data[(self.front+self.size)%self.capacity]=x; self.size+=1; return True
    def dequeue(self):
        if not self.size: return None
        x=self.data[self.front]; self.data[self.front]=None
        self.front=(self.front+1)%self.capacity; self.size-=1; return x
    def values(self): return [self.data[(self.front+i)%self.capacity] for i in range(self.size)]

class HashTable:
    """Separate chaining hash table."""
    def __init__(self, capacity=17): self.capacity=capacity; self.buckets=[[] for _ in range(capacity)]; self.count=0
    def _index(self,k): return sum((i+1)*ord(c) for i,c in enumerate(str(k)))%self.capacity
    def put(self,k,v):
        b=self.buckets[self._index(k)]
        for pair in b:
            if pair[0]==k: pair[1]=v; return
        b.append([k,v]); self.count+=1
    def get(self,k):
        for key,val in self.buckets[self._index(k)]:
            if key==k: return val
        return None
    def remove(self,k):
        b=self.buckets[self._index(k)]
        for i,p in enumerate(b):
            if p[0]==k: b.pop(i); self.count-=1; return True
        return False
    def items(self): return [(k,v) for b in self.buckets for k,v in b]

class Trie:
    class Node:
        def __init__(self): self.children={}; self.end=False
    def __init__(self): self.root=self.Node()
    def insert(self,word):
        n=self.root
        for ch in word.casefold(): n=n.children.setdefault(ch,self.Node())
        n.end=True
    def suggest(self,prefix,limit=8):
        n=self.root; prefix=prefix.casefold()
        for ch in prefix:
            if ch not in n.children: return []
            n=n.children[ch]
        out=[]
        def walk(node,path):
            if len(out)>=limit: return
            if node.end: out.append(path)
            for ch,child in sorted(node.children.items()): walk(child,path+ch)
        walk(n,prefix); return out

class AVLTree:
    class Node:
        def __init__(self,k,v): self.key=k; self.value=v; self.left=self.right=None; self.height=1
    def __init__(self): self.root=None; self.comparisons=0
    def h(self,n): return n.height if n else 0
    def _update(self,n): n.height=1+max(self.h(n.left),self.h(n.right))
    def _bf(self,n): return self.h(n.left)-self.h(n.right) if n else 0
    def _right(self,y):
        x=y.left; t=x.right; x.right=y; y.left=t; self._update(y); self._update(x); return x
    def _left(self,x):
        y=x.right; t=y.left; y.left=x; x.right=t; self._update(x); self._update(y); return y
    def insert(self,key,value):
        def rec(n):
            if not n: return self.Node(key,value)
            self.comparisons+=1
            if key<n.key: n.left=rec(n.left)
            elif key>n.key: n.right=rec(n.right)
            else: n.value=value; return n
            self._update(n); b=self._bf(n)
            if b>1 and key<n.left.key: return self._right(n)
            if b<-1 and key>n.right.key: return self._left(n)
            if b>1 and key>n.left.key: n.left=self._left(n.left); return self._right(n)
            if b<-1 and key<n.right.key: n.right=self._right(n.right); return self._left(n)
            return n
        self.root=rec(self.root)
    def inorder(self):
        out=[]
        def walk(n):
            if n: walk(n.left); out.append(n.value); walk(n.right)
        walk(self.root); return out
    def height(self): return self.h(self.root)

class MaxHeap:
    def __init__(self): self.a=[]
    def push(self,priority,item):
        self.a.append((priority,item)); i=len(self.a)-1
        while i:
            p=(i-1)//2
            if self.a[p][0]>=self.a[i][0]: break
            self.a[p],self.a[i]=self.a[i],self.a[p]; i=p
    def pop(self):
        if not self.a: return None
        top=self.a[0]; last=self.a.pop()
        if self.a:
            self.a[0]=last; i=0
            while True:
                l=2*i+1; r=l+1; m=i
                if l<len(self.a) and self.a[l][0]>self.a[m][0]: m=l
                if r<len(self.a) and self.a[r][0]>self.a[m][0]: m=r
                if m==i: break
                self.a[i],self.a[m]=self.a[m],self.a[i]; i=m
        return top
    def sorted_items(self):
        cp=MaxHeap(); cp.a=self.a.copy(); out=[]
        while cp.a: out.append(cp.pop())
        return out


class MinHeap:
    """Custom binary min-heap used by Dijkstra's shortest-path algorithm."""
    def __init__(self): self.a=[]
    def push(self,item):
        self.a.append(item); i=len(self.a)-1
        while i:
            p=(i-1)//2
            if self.a[p]<=self.a[i]: break
            self.a[p],self.a[i]=self.a[i],self.a[p]; i=p
    def pop(self):
        if not self.a: return None
        top=self.a[0]; last=self.a.pop()
        if self.a:
            self.a[0]=last; i=0
            while True:
                l=2*i+1; r=l+1; m=i
                if l<len(self.a) and self.a[l]<self.a[m]: m=l
                if r<len(self.a) and self.a[r]<self.a[m]: m=r
                if m==i: break
                self.a[i],self.a[m]=self.a[m],self.a[i]; i=m
        return top
    def __len__(self): return len(self.a)

class Graph:
    def __init__(self): self.adj={}
    def add_edge(self,a,b,w):
        if w<0: raise ValueError('Dijkstra requires non-negative edge weights')
        self.adj.setdefault(a,[]).append((b,w)); self.adj.setdefault(b,[]).append((a,w))
    def bfs(self,start):
        if start not in self.adj: return []
        seen={start}; q=Queue(); q.enqueue(start); out=[]
        while q:
            u=q.dequeue(); out.append(u)
            for v,_ in self.adj[u]:
                if v not in seen: seen.add(v); q.enqueue(v)
        return out
    def dfs(self,start):
        if start not in self.adj: return []
        seen=set(); out=[]; st=Stack(); st.push(start)
        while len(st):
            u=st.pop()
            if u in seen: continue
            seen.add(u); out.append(u)
            for v,_ in reversed(self.adj[u]):
                if v not in seen: st.push(v)
        return out
    def dijkstra(self,start,target):
        if start not in self.adj or target not in self.adj: return {'distance':None,'path':[]}
        dist={n:math.inf for n in self.adj}; prev={}; dist[start]=0; pq=MinHeap(); pq.push((0,start))
        while len(pq):
            d,u=pq.pop()
            if d!=dist[u]: continue
            if u==target: break
            for v,w in self.adj[u]:
                nd=d+w
                if nd<dist[v]: dist[v]=nd; prev[v]=u; pq.push((nd,v))
        if math.isinf(dist[target]): return {'distance':None,'path':[]}
        path=[]; cur=target
        while cur!=start: path.append(cur); cur=prev[cur]
        return {'distance':dist[target],'path':[start]+list(reversed(path))}

class EventoraEngine:
    def __init__(self):
        self.events=DynamicArray(); self.by_id=HashTable(); self.trie=Trie(); self.date_tree=AVLTree(); self.demand_heap=MaxHeap()
        self.recent=SinglyLinkedList(); self.history=DoublyLinkedList(); self.undo=Stack(); self.booking_queue=Queue(); self.seat_ring=CircularQueue(5); self.graph=Graph(); self.next_id=1; self.next_ticket_id=1
        samples=[
          ('Lahore Live Music Night','Concert','Lahore','Alhamra Arts Council','2027-02-20',48,'A high-energy live music night.'),
          ('Campus Tech & AI Workshop','Workshop','Lahore','UOL Campus','2027-01-18',35,'Hands-on technology and AI sessions.'),
          ('Open Air Qawwali Evening','Qawwali','Lahore','Jilani Park','2027-03-05',67,'An evening of soulful qawwali.'),
          ('Startup Founders Meetup','Networking','Lahore','Arfa Software Technology Park','2027-01-28',29,'Meet founders, builders and creators.'),
          ('Indie Film Screening','Film','Islamabad','PNCA','2027-02-12',21,'Independent cinema and discussion.'),
          ('Food & Culture Festival','Festival','Karachi','Port Grand','2027-03-22',54,'Local food, music and culture.')]
        for t,c,city,v,d,votes,desc in samples: self._insert({'id':self.next_id,'title':t,'category':c,'city':city,'venue':v,'date':d,'votes':votes,'description':desc}); self.next_id+=1
        # Illustrative route weights, not live road distances or travel ETAs.
        self._build_graph()
    def _build_graph(self):
        self.graph=Graph()
        for a,b,w in [('Alhamra Arts Council','Jilani Park',3),('Jilani Park','UOL Campus',7),('UOL Campus','Arfa Software Technology Park',9),('Alhamra Arts Council','Arfa Software Technology Park',5),('PNCA','Jilani Park',380),('Port Grand','Alhamra Arts Council',1200)]: self.graph.add_edge(a,b,w)
        for e in self.events.values(): self.graph.adj.setdefault(e['venue'],[])
    def _insert(self,e):
        self.events.append(e); self.by_id.put(e['id'],e); self.trie.insert(e['title']); self.date_tree.insert(e['date']+'-'+str(e['id']).zfill(6),e); self.demand_heap.push(e['votes'],e); self.graph.adj.setdefault(e['venue'],[])
    def _rebuild_indexes(self):
        self.by_id=HashTable(); self.trie=Trie(); self.date_tree=AVLTree(); self.demand_heap=MaxHeap()
        for e in self.events.values(): self.by_id.put(e['id'],e); self.trie.insert(e['title']); self.date_tree.insert(e['date']+'-'+str(e['id']).zfill(6),e); self.demand_heap.push(e['votes'],e)
        self._build_graph()
    def add_event(self,data):
        e={'id':self.next_id,'title':data['title'].strip(),'category':data['category'].strip(),'city':data['city'].strip(),'venue':data['venue'].strip(),'date':data['date'],'votes':0,'description':data.get('description','').strip() or 'Community-requested event'}
        self.next_id+=1; self._insert(e); self.undo.push({'action':'add_event','id':e['id']}); return e
    def vote(self,event_id):
        e=self.by_id.get(int(event_id))
        if not e: return None
        self.undo.push({'action':'vote','id':e['id'],'old':e['votes']}); e['votes']+=1; self._rebuild_indexes(); return e
    def undo_last(self):
        a=self.undo.pop()
        if not a: return 'Nothing to undo.'
        if a['action']=='vote':
            e=self.by_id.get(a['id'])
            if e: e['votes']=a['old']
            msg='Last vote has been undone.'
        else:
            self.events.remove_id(a['id']); msg='Last event creation has been undone.'
        self._rebuild_indexes(); return msg
    def view_event(self,event_id):
        e=self.by_id.get(int(event_id))
        if e: self.recent.append(e['title']); self.history.append(e['title'])
        return e
    def book(self,event_id,name):
        e=self.by_id.get(int(event_id))
        if not e: return None,'Event not found.'
        if self.seat_ring.size>=self.seat_ring.capacity: return None,'Booking capacity reached. Process a booking before adding another.'
        item={'event_id':e['id'],'event':e['title'],'name':name.strip(),'ticket_ref':f"EVT-{e['id']}-{self.next_ticket_id:05d}"}
        self.next_ticket_id+=1
        self.booking_queue.enqueue(item); self.seat_ring.enqueue(item['ticket_ref']); return item,None
    def process_booking(self):
        item=self.booking_queue.dequeue()
        if item: self.seat_ring.dequeue()
        return item
    def rank(self): return [{'votes':v,'event':e} for v,e in self.demand_heap.sorted_items()]
    def stats(self):
        vals=self.events.values()
        return {'total_events':len(vals),'total_votes':sum(e['votes'] for e in vals),'cities':len({e['city'] for e in vals}),'pending_bookings':len(self.booking_queue),'capacity':self.seat_ring.capacity,'avl_height':self.date_tree.height(),'structures':12}
