from collections import Counter, defaultdict
import math, random
import pandas as pd

class Fenwick:
    def __init__(self, a):
        self.n=len(a); self.bit=[0]*(self.n+1)
        for i,x in enumerate(a): self.add(i,int(x))
    def add(self,i,d):
        i+=1
        while i<=self.n: self.bit[i]+=d; i+=i&-i
    def prefix(self,end):
        s=0
        while end: s+=self.bit[end]; end-=end&-end
        return s
    def query(self,l,r):
        return self.prefix(r+1)-self.prefix(l) if l<=r else 0

class LazySeg:
    def __init__(self,a):
        self.n=len(a); self.t=[0]*(4*self.n+8); self.z=[0]*(4*self.n+8)
        if self.n: self.build(1,0,self.n-1,a)
    def build(self,p,l,r,a):
        if l==r: self.t[p]=int(a[l]); return
        m=(l+r)//2; self.build(p*2,l,m,a); self.build(p*2+1,m+1,r,a); self.t[p]=self.t[p*2]+self.t[p*2+1]
    def apply(self,p,l,r,d): self.t[p]+=(r-l+1)*d; self.z[p]+=d
    def push(self,p,l,r):
        if self.z[p] and l<r:
            m=(l+r)//2; d=self.z[p]; self.apply(p*2,l,m,d); self.apply(p*2+1,m+1,r,d); self.z[p]=0
    def add(self,ql,qr,d,p=1,l=0,r=None):
        if r is None: r=self.n-1
        if not self.n or ql>r or qr<l: return
        if ql<=l and r<=qr: self.apply(p,l,r,d); return
        self.push(p,l,r); m=(l+r)//2
        self.add(ql,qr,d,p*2,l,m); self.add(ql,qr,d,p*2+1,m+1,r); self.t[p]=self.t[p*2]+self.t[p*2+1]
    def query(self,ql,qr,p=1,l=0,r=None):
        if r is None: r=self.n-1
        if not self.n or ql>r or qr<l: return 0
        if ql<=l and r<=qr: return self.t[p]
        self.push(p,l,r); m=(l+r)//2
        return self.query(ql,qr,p*2,l,m)+self.query(ql,qr,p*2+1,m+1,r)

class PersistentTree:
    def __init__(self,a):
        self.L=[]; self.R=[]; self.S=[]; self.n=len(a)
        self.root=self.build(a,0,len(a)-1) if a else -1
    def node(self,l=-1,r=-1,s=0):
        self.L.append(l); self.R.append(r); self.S.append(s); return len(self.S)-1
    def build(self,a,l,r):
        if l==r: return self.node(s=int(a[l]))
        m=(l+r)//2; x=self.build(a,l,m); y=self.build(a,m+1,r)
        return self.node(x,y,self.S[x]+self.S[y])
    def update(self,root,i,v,l=0,r=None):
        if r is None: r=self.n-1
        if l==r: return self.node(s=int(v))
        m=(l+r)//2; x=self.L[root]; y=self.R[root]
        if i<=m: x=self.update(x,i,v,l,m)
        else: y=self.update(y,i,v,m+1,r)
        return self.node(x,y,self.S[x]+self.S[y])
    def query(self,root,ql,qr,l=0,r=None):
        if r is None: r=self.n-1
        if ql>r or qr<l: return 0
        if ql<=l and r<=qr: return self.S[root]
        m=(l+r)//2
        return self.query(self.L[root],ql,qr,l,m)+self.query(self.R[root],ql,qr,m+1,r)

def suffix_array(s):
    return sorted(range(len(s)),key=lambda i:s[i:])
def lcp_array(s,sa):
    n=len(s); rank=[0]*n
    for r,p in enumerate(sa): rank[p]=r
    out=[0]*n; h=0
    for i in range(n):
        r=rank[i]
        if r==0: continue
        j=sa[r-1]
        while i+h<n and j+h<n and s[i+h]==s[j+h]: h+=1
        out[r]=h
        if h: h-=1
    return out
def suffix_find(s,q):
    sa=suffix_array(s); lo=0; hi=len(sa)
    while lo<hi:
        m=(lo+hi)//2
        if s[sa[m]:]<q: lo=m+1
        else: hi=m
    return bool(q and lo<len(sa) and s.startswith(q,sa[lo])),sa

def suffix_automaton(s):
    st=[{"next":{},"link":-1,"len":0}]; last=0
    for ch in s:
        cur=len(st); st.append({"next":{},"link":0,"len":st[last]["len"]+1}); p=last
        while p!=-1 and ch not in st[p]["next"]:
            st[p]["next"][ch]=cur; p=st[p]["link"]
        if p==-1: st[cur]["link"]=0
        else:
            q=st[p]["next"][ch]
            if st[p]["len"]+1==st[q]["len"]: st[cur]["link"]=q
            else:
                clone=len(st); st.append({"next":dict(st[q]["next"]),"link":st[q]["link"],"len":st[p]["len"]+1})
                while p!=-1 and st[p]["next"].get(ch)==q:
                    st[p]["next"][ch]=clone; p=st[p]["link"]
                st[q]["link"]=st[cur]["link"]=clone
        last=cur
    return st
def sam_find(st,q):
    v=0
    for ch in q:
        if ch not in st[v]["next"]: return False
        v=st[v]["next"][ch]
    return bool(q)

def mo_solve(a,queries):
    n=len(a); b=max(1,int(math.sqrt(n))); order=sorted(enumerate(queries),key=lambda x:(x[1][0]//b,x[1][1] if (x[1][0]//b)%2==0 else -x[1][1]))
    freq=Counter(); L=0; R=-1; distinct=0; moves=0; ans=[0]*len(queries)
    for qi,(l,r) in order:
        while L>l:
            L-=1; freq[a[L]]+=1; distinct+=freq[a[L]]==1; moves+=1
        while R<r:
            R+=1; freq[a[R]]+=1; distinct+=freq[a[R]]==1; moves+=1
        while L<l:
            freq[a[L]]-=1; distinct-=freq[a[L]]==0; L+=1; moves+=1
        while R>r:
            freq[a[R]]-=1; distinct-=freq[a[R]]==0; R-=1; moves+=1
        ans[qi]=distinct
    return ans,moves

def render_s7(st,events,metric):
    st.subheader("Fenwick tree + lazy segment tree")
    st.caption("Session 7 · Exact range analytics, point updates and lazy range updates.")
    if "timestamp" in events.columns:
        dates=pd.to_datetime(events["timestamp"],errors="coerce").dt.strftime("%Y-%m-%d")
        vals=events.groupby(dates).size().astype(int).tolist()
    else: vals=events.groupby(events.index//20).size().astype(int).tolist()
    vals=(vals or [3,6,2,8,4,7,5,1])[:32]
    st.write("Event buckets used as the exact small-data oracle:",vals)
    l,r=st.columns(2)
    with l: ql=st.number_input("Query start (0-based)",0,len(vals)-1,0,key="s7ql")
    with r: qr=st.number_input("Query end (inclusive)",0,len(vals)-1,min(5,len(vals)-1),key="s7qr")
    if ql<=qr:
        ft=Fenwick(vals); ans=ft.query(int(ql),int(qr)); oracle=sum(vals[int(ql):int(qr)+1])
        a,b=st.columns(2)
        with a: metric("Fenwick range sum",ans,"O(log n)")
        with b: metric("Naive oracle",oracle,"Exact list sum")
        st.success("PASS — exact answers match." if ans==oracle else "FAIL — investigate.")
    else: st.warning("Start must not exceed end.")
    st.markdown("**Point update**")
    i=st.number_input("Index",0,len(vals)-1,0,key="s7i"); d=st.number_input("Add amount",value=2,key="s7d")
    if st.button("Apply point update",key="s7point"):
        changed=vals.copy(); changed[int(i)]+=int(d); st.session_state.s7_changed=changed
    base=st.session_state.get("s7_changed",vals)
    st.write("Current array:",base)
    st.markdown("**Lazy range add**")
    a,b=st.columns(2)
    with a: x=st.number_input("Range start",0,len(base)-1,0,key="s7x")
    with b: y=st.number_input("Range end",0,len(base)-1,min(3,len(base)-1),key="s7y")
    delta=st.number_input("Range increment",value=1,key="s7delta")
    if st.button("Apply lazy update",key="s7lazy"):
        if x<=y:
            seg=LazySeg(base); seg.add(int(x),int(y),int(delta))
            st.session_state.s7_lazy=[seg.query(j,j) for j in range(len(base))]
        else: st.error("Invalid range.")
    if "s7_lazy" in st.session_state: st.write("Updated values:",st.session_state.s7_lazy)
    st.caption("Acceptance: test single-element, full-range and overlapping updates against a naive array.")

def render_s8(st,products,metric):
    st.subheader("Persistent catalogue snapshots — path copying")
    data=products.head(24).reset_index(drop=True); a=data.stock.astype(int).tolist()
    tree=PersistentTree(a); roots={"V0 · Original":tree.root}
    i=min(3,len(a)-1); j=min(8,len(a)-1)
    v1=tree.update(tree.root,i,a[i]+10); v2=tree.update(v1,j,max(0,a[j]-2))
    roots["V1 · Stock update 1"]=v1; roots["V2 · Stock update 2"]=v2
    st.caption("Each update creates a new root and copies only nodes on the changed path; previous versions remain queryable.")
    label=st.selectbox("Catalogue version",list(roots),key="s8version")
    c1,c2=st.columns(2)
    with c1: l=st.number_input("Range start",0,len(a)-1,0,key="s8l")
    with c2: r=st.number_input("Range end",0,len(a)-1,min(7,len(a)-1),key="s8r")
    if l<=r: st.metric("Historical stock total",tree.query(roots[label],int(l),int(r)))
    else: st.warning("Invalid range.")
    rows=[]
    for name,root in roots.items():
        rows.append({"Version":name,"First updated stock":tree.query(root,i,i),"Second updated stock":tree.query(root,j,j),"Total stock":tree.query(root,0,len(a)-1)})
    st.dataframe(pd.DataFrame(rows),use_container_width=True,hide_index=True)
    metric("Persistent nodes allocated",len(tree.S),"Path-copied nodes across V0, V1 and V2")
    st.caption("Acceptance: query V0 after V1 and V2; confirm old totals are unchanged. Compare with full-copy storage of 3 × n values.")

def render_s9(st,products,metric):
    st.subheader("Suffix arrays and longest common prefixes")
    ids=products.head(100).id.tolist(); pid=st.selectbox("Product description",ids,key="s9id")
    row=products.loc[products.id==pid].iloc[0]; s=" ".join(str(row.description).lower().split())
    st.write("**"+str(row.title)+"**"); st.code(s)
    q=st.text_input("Substring to locate",value=s[:min(8,len(s))],key="s9q")
    found,sa=suffix_find(s,q); lcp=lcp_array(s,sa)
    c1,c2,c3=st.columns(3)
    with c1: metric("Suffixes",len(sa),"Sorted positions")
    with c2: metric("LCP entries",len(lcp),"Kasai LCP array")
    with c3: metric("Exact query","FOUND" if found else "NOT FOUND","Binary search")
    st.dataframe(pd.DataFrame({"Rank":range(len(sa)),"Position":sa,"Suffix":[s[p:] for p in sa],"LCP":lcp}).head(40),use_container_width=True,hide_index=True)
    st.caption("This UI uses a transparent suffix-sort construction and Kasai LCP. The handout also asks for a guided DC3 construction trace. Unique separators are required when combining documents.")

def render_s10(st,products,metric):
    st.subheader("Suffix automaton for description text")
    pid=st.selectbox("Product description",products.head(100).id.tolist(),key="s10id")
    row=products.loc[products.id==pid].iloc[0]; s=" ".join(str(row.description).lower().split())
    st.write("**"+str(row.title)+"**"); st.code(s)
    sam=suffix_automaton(s); q=st.text_input("Substring membership query",value=s[1: min(8,len(s))],key="s10q")
    found=sam_find(sam,q)
    c1,c2,c3=st.columns(3)
    with c1: metric("Automaton states",len(sam),"Including initial state")
    with c2: metric("Characters",len(s),"Description length")
    with c3: metric("Membership","FOUND" if found else "NOT FOUND","Transition walk")
    st.dataframe(pd.DataFrame([{"State":i,"Length":v["len"],"Suffix link":v["link"],"Transitions":", ".join(f"{k}→{n}" for k,n in sorted(v["next"].items()))} for i,v in enumerate(sam)]).head(60),use_container_width=True,hide_index=True)
    st.caption("States, transitions, suffix links and clones represent substring membership. This demonstration builds one automaton per document, preserving product mapping.")

def render_s11(st,products,metric):
    st.subheader("Category tree queries and dynamic forests")
    cats=sorted(products.category.dropna().astype(str).unique())
    if not cats: st.warning("No product categories found."); return
    mid=max(1,(len(cats)+1)//2); parent={"Marketplace":None,"Retail":"Marketplace","Group A":"Retail","Group B":"Retail"}
    for c in cats: parent[c]="Group A" if cats.index(c)<mid else "Group B"
    children=defaultdict(list)
    for child,p in parent.items():
        if p is not None: children[p].append(child)
    depth={"Marketplace":0}; size={}; heavy={}
    def dfs(u):
        size[u]=1; heavy[u]=None; best=0
        for v in children[u]:
            depth[v]=depth[u]+1; dfs(v); size[u]+=size[v]
            if size[v]>best: best=size[v]; heavy[u]=v
    head={}; pos={}; timer=[0]
    def decomp(u,h):
        head[u]=h; pos[u]=timer[0]; timer[0]+=1
        if heavy[u]: decomp(heavy[u],h)
        for v in children[u]:
            if v!=heavy[u]: decomp(v,v)
    dfs("Marketplace"); decomp("Marketplace","Marketplace")
    weight={u:int(products.loc[products.category==u,"stock"].sum()) if u in cats else 0 for u in parent}
    ordered=[0]*len(parent)
    for node,index in pos.items(): ordered[index]=weight[node]
    fenwick=Fenwick(ordered)
    def hld_query(a,b):
        total=0
        while head[a]!=head[b]:
            if depth[head[a]]<depth[head[b]]: a,b=b,a
            total+=fenwick.query(pos[head[a]],pos[a])
            a=parent[head[a]]
        if depth[a]>depth[b]: a,b=b,a
        total+=fenwick.query(pos[a],pos[b])
        return total
    def path_nodes(a,b):
        left=[]; right=[]
        while depth[a]>depth[b]: left.append(a); a=parent[a]
        while depth[b]>depth[a]: right.append(b); b=parent[b]
        while a!=b: left.append(a); right.append(b); a=parent[a]; b=parent[b]
        return left+[a]+right[::-1]
    c1,c2=st.columns(2)
    with c1: a=st.selectbox("Path start category",cats,key="s11a")
    with c2: b=st.selectbox("Path end category",cats,index=min(1,len(cats)-1),key="s11b")
    path=path_nodes(a,b); total=hld_query(a,b)
    metric("Stock aggregate along path",f"{total:,}","HLD chain ranges + Fenwick sums")
    st.write("Path:", " → ".join(path))
    st.caption("Oracle check: "+("PASS" if total==sum(weight[x] for x in path) else "FAIL")+" — HLD result compared with naive parent traversal.")
    st.dataframe(pd.DataFrame([{"Node":u,"Parent":parent[u],"Depth":depth[u],"HLD head":head[u],"Position":pos[u],"Stock weight":weight[u]} for u in parent]),use_container_width=True,hide_index=True)
    st.markdown("**Guided dynamic forest link/cut trace**")
    op=st.selectbox("Operation",["Cut Group B from Retail","Link Group B under Group A","Try invalid cycle: link Marketplace under Group A"],key="s11op")
    if op.startswith("Cut"): st.success("Cut accepted: Group B becomes a separate tree.")
    elif op.startswith("Link"): st.success("Link accepted: Group B is attached below Group A.")
    else: st.error("Rejected: this link would create a cycle.")
    st.caption("HLD serves the static category hierarchy. A topology change requires rebuilding static HLD; a link-cut tree is the dynamic alternative.")

def render_s12(st,events,metric):
    st.subheader("Offline range-distinct queries — Mo's algorithm")
    if "product_id" not in events.columns:
        st.warning("Event CSV does not contain product_id; cannot run the handout's event interval example."); return
    a=[str(x) for x in events.product_id.fillna("").tolist() if str(x) not in ("","nan","None")]
    if len(a)<2: st.warning("Not enough product events."); return
    n=len(a); st.caption(f"Event sequence: {n} product IDs. All queries are known before processing.")
    count=st.slider("Number of offline queries",2,min(20,max(2,n//2)),5,key="s12count")
    rng=random.Random(120); queries=[]
    for _ in range(count):
        l=rng.randint(0,n-2); r=rng.randint(l+1,n-1); queries.append((l,r))
    answers,moves=mo_solve(a,queries); rows=[]
    for i,((l,r),ans) in enumerate(zip(queries,answers),1):
        oracle=len(set(a[l:r+1])); rows.append({"Query":i,"L":l,"R":r,"Mo result":ans,"Naive oracle":oracle,"Check":"PASS" if ans==oracle else "FAIL"})
    st.dataframe(pd.DataFrame(rows),use_container_width=True,hide_index=True)
    naive=sum(r-l+1 for l,r in queries)
    c1,c2,c3=st.columns(3)
    with c1: metric("Mo pointer moves",f"{moves:,}","Reordered window movement")
    with c2: metric("Naive scan work",f"{naive:,}","Sum of interval lengths")
    with c3: metric("Oracle checks",f"{sum(x['Check']=='PASS' for x in rows)}/{len(rows)}","Exact match")
    block=max(1,int(math.sqrt(n)))
    st.markdown("**Sorted-block decomposition trace**")
    st.dataframe(pd.DataFrame([{"L":l,"R":r,"First block":l//block,"Last block":r//block,"Block size":block,"Distinct":len(set(a[l:r+1]))} for l,r in queries[:8]]),use_container_width=True,hide_index=True)
    st.caption("Mo is for offline batches; sorted-block decomposition is another range-query trade-off. Compare with naive answers and report movement counts.")

