from __future__ import annotations
import hashlib, json, math, random, time
from pathlib import Path
from collections import defaultdict, Counter
import numpy as np
import pandas as pd
import streamlit as st

ROOT = Path(__file__).parent
DATA = ROOT / "data"
st.set_page_config(page_title="Smart Marketplace Search and Real Time Analytics System", page_icon="🛍️", layout="wide")

# ---------- Theme ----------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
html, body, [class*="css"] {font-family:'DM Sans',sans-serif;}
.stApp {background:linear-gradient(180deg,#f6f8f5 0%,#f3f6f2 100%);}
.block-container {padding-top:1.4rem;padding-bottom:2rem;max-width:1440px;}
[data-testid="stSidebar"] {background:#142b24;}
[data-testid="stSidebar"] * {color:#eef5ef !important;}
.hero {background:linear-gradient(115deg,#183d31,#27664d);padding:28px 32px;border-radius:22px;color:white;margin-bottom:20px;box-shadow:0 12px 32px rgba(20,55,41,.14);}
.hero h1 {font-family:Manrope,sans-serif;font-size:2.15rem;margin:0 0 6px 0;color:white;}
.hero p {color:#d7e8dc;margin:0;font-size:1rem;}
.eyebrow {letter-spacing:.14em;text-transform:uppercase;font-size:.7rem;font-weight:700;color:#a8d8b7;}
.metric {background:white;border:1px solid #e5ebe5;border-radius:16px;padding:16px 18px;min-height:100px;}
.metric .k {color:#718078;font-size:.78rem;font-weight:600;text-transform:uppercase;letter-spacing:.06em;}
.metric .v {color:#173b2e;font-family:Manrope,sans-serif;font-size:1.7rem;font-weight:800;margin-top:4px;}
.section-title {font-family:Manrope,sans-serif;color:#183d31;font-size:1.25rem;font-weight:800;margin:8px 0 12px;}
.info-card {background:white;border:1px solid #e5ebe5;border-radius:16px;padding:18px;}
.small-muted {color:#718078;font-size:.88rem;}
div[data-testid="stDataFrame"] {border:1px solid #e5ebe5;border-radius:12px;overflow:hidden;}
.stButton>button {border-radius:10px;font-weight:700;}
</style>
""", unsafe_allow_html=True)

@st.cache_data
def load_data():
    products = pd.read_csv(DATA / "products_1000.csv")
    events = pd.read_csv(DATA / "events_360.csv")
    products["price"] = pd.to_numeric(products["price"], errors="coerce").fillna(0)
    products["stock"] = pd.to_numeric(products["stock"], errors="coerce").fillna(0).astype(int)
    products["version"] = pd.to_numeric(products["version"], errors="coerce").fillna(1).astype(int)
    return products, events

if "products" not in st.session_state:
    p, e = load_data()
    st.session_state.products = p.copy()
    st.session_state.events = e.copy()
    st.session_state.approved_duplicates = set()

products = st.session_state.products
events = st.session_state.events

def metric(label, value, hint=""):
    st.markdown(f'<div class="metric"><div class="k">{label}</div><div class="v">{value}</div><div class="small-muted">{hint}</div></div>', unsafe_allow_html=True)

def hero(title, subtitle, eyebrow="Smart Marketplace Search and Real Time Analytics System • AEDS MILESTONES 1 & 2"):
    st.markdown(f'<div class="hero"><div class="eyebrow">{eyebrow}</div><h1>{title}</h1><p>{subtitle}</p></div>', unsafe_allow_html=True)

def exact_filter(df, category=None, max_price=None, in_stock=False, query=""):
    out = df
    if category and category != "All categories":
        out = out[out.category == category]
    if max_price is not None:
        out = out[out.price <= max_price]
    if in_stock:
        out = out[out.stock > 0]
    if query.strip():
        q = query.lower().strip()
        mask = (out.title.str.lower().str.contains(q, na=False) |
                out.description.str.lower().str.contains(q, na=False) |
                out.category.str.lower().str.contains(q, na=False))
        out = out[mask]
    return out.copy()

def fingerprint(text):
    return hashlib.sha256(" ".join(str(text).lower().split()).encode()).hexdigest()

def simulate_dynamic_array(n, initial=4):
    cap, size, copies = initial, 0, 0
    rows=[]
    for i in range(1,n+1):
        copied = 0
        if size == cap:
            copied = size
            copies += size
            cap *= 2
        size += 1
        rows.append((i, size, cap, copied, copies))
    return pd.DataFrame(rows, columns=["Append","Size","Capacity","Elements copied","Total copied"])

def sorted_index_experiment(df, queries=80):
    rng = random.Random(42)
    prices = [rng.randint(200, 9000) for _ in range(queries)]
    scan_t=[]; idx_t=[]
    sorted_df = df.sort_values("price")
    vals = sorted_df.price.to_numpy()
    for x in prices:
        t=time.perf_counter(); _=df[df.price <= x]; scan_t.append(time.perf_counter()-t)
        t=time.perf_counter(); pos=np.searchsorted(vals,x,side="right"); _=sorted_df.iloc[:pos]; idx_t.append(time.perf_counter()-t)
    return np.median(scan_t)*1e6, np.median(idx_t)*1e6

# ---------- Sidebar ----------
with st.sidebar:
    st.markdown("## 🛍️ Smart Marketplace Search and Real Time Analytics System")
    st.caption("Smart Marketplace Search")
    page = st.radio("WORKSPACE", ["Overview","Product Catalogue","Search & Filters","Algorithm Lab","Live Analytics","Project Evidence"], label_visibility="visible")
    st.divider()
    st.markdown("**AEDS MILESTONES 01 & 02**")
    st.caption("Sessions 1–6 · Baseline & Profiling")
    st.caption("Sessions 7–12 · Advanced Query Structures")
    st.caption("Local dataset · Reproducible experiments")
    st.divider()
    st.caption("Built with Python + Streamlit")

# ---------- Pages ----------
if page == "Overview":
    hero("Marketplace intelligence, made measurable.", "A local product catalogue, exact search and twelve algorithm engineering sessions across two milestones.")
    c1,c2,c3,c4=st.columns(4)
    with c1: metric("Products", f"{len(products):,}", "Synthetic catalogue")
    with c2: metric("Categories", products.category.nunique(), "Distinct product groups")
    with c3: metric("Events", f"{len(events):,}", "Seeded activity records")
    with c4: metric("In stock", f"{(products.stock>0).sum():,}", "Available catalogue items")
    st.markdown('<div class="section-title">Explore the workspace</div>', unsafe_allow_html=True)
    a,b,c=st.columns(3)
    with a:
        st.markdown('<div class="info-card"><h3>📦 Product Catalogue</h3><p class="small-muted">Browse, filter, edit stock and export the catalogue.</p></div>',unsafe_allow_html=True)
    with b:
        st.markdown('<div class="info-card"><h3>🔎 Search & Filters</h3><p class="small-muted">Run exact text, category, price and stock queries.</p></div>',unsafe_allow_html=True)
    with c:
        st.markdown('<div class="info-card"><h3>⚙️ Algorithm Lab</h3><p class="small-muted">Explore and compare Sessions 1–12 with measurable output.</p></div>',unsafe_allow_html=True)
    st.markdown('<div class="section-title">Catalogue mix</div>', unsafe_allow_html=True)
    x,y=st.columns([1.15,1])
    with x:
        counts=products.category.value_counts().rename_axis("Category").reset_index(name="Products")
        st.bar_chart(counts.set_index("Category"))
    with y:
        st.dataframe(products[["id","title","category","price","stock"]].head(8), use_container_width=True, hide_index=True)

elif page == "Product Catalogue":
    hero("Product catalogue", "Manage the synthetic BazaarFlow inventory. Stock edits update the local session and product version.")
    q1,q2,q3=st.columns([1.3,1,1])
    with q1: search=st.text_input("Find a product", placeholder="Search title, description or category")
    with q2: cat=st.selectbox("Category",["All categories"]+sorted(products.category.unique().tolist()))
    with q3: stock_only=st.checkbox("Only show in-stock products", value=False)
    view=exact_filter(products,cat,None,stock_only,search)
    st.caption(f"{len(view):,} matching products")
    st.dataframe(view[["id","title","category","price","stock","version"]],use_container_width=True,hide_index=True)
    st.markdown('<div class="section-title">Update stock</div>',unsafe_allow_html=True)
    chosen=st.selectbox("Select product ID",products.id.tolist())
    current=int(products.loc[products.id==chosen,"stock"].iloc[0])
    new_stock=st.number_input("New stock quantity",min_value=0,max_value=100000,value=current,step=1)
    if st.button("Save stock update",type="primary"):
        idx=st.session_state.products.index[st.session_state.products.id==chosen][0]
        st.session_state.products.loc[idx,"stock"]=int(new_stock)
        st.session_state.products.loc[idx,"version"]+=1
        st.success(f"{chosen} updated. Product version is now {int(st.session_state.products.loc[idx,'version'])}.")
        st.rerun()
    csv=view.to_csv(index=False).encode("utf-8")
    st.download_button("⬇️ Export current view as CSV",csv,"bazaarflow_catalogue_export.csv","text/csv")

elif page == "Search & Filters":
    hero("Exact catalogue search", "Combine category, maximum price, availability and keyword constraints.")
    c1,c2,c3=st.columns(3)
    with c1: cat=st.selectbox("Category",["All categories"]+sorted(products.category.unique().tolist()))
    with c2: max_price=st.slider("Maximum price (₹)",0,10000,5000,250)
    with c3: available=st.toggle("In stock only",value=True)
    query=st.text_input("Keyword",placeholder="e.g. bottle, mixer, travel")
    start=time.perf_counter()
    result=exact_filter(products,cat,max_price,available,query)
    elapsed=(time.perf_counter()-start)*1000
    m1,m2,m3=st.columns(3)
    with m1: metric("Matches",f"{len(result):,}","Exact filter output")
    with m2: metric("Execution time",f"{elapsed:.3f} ms","Measured locally")
    with m3: metric("Catalogue scanned",f"{len(products):,}","Linear baseline")
    st.dataframe(result[["id","title","category","price","stock"]],use_container_width=True,hide_index=True)
    st.info("Correctness rule: the result contains only records satisfying every enabled condition. The baseline implementation scans the catalogue.")

elif page == "Algorithm Lab":
    hero("Algorithm engineering lab", "Interactive experiments aligned with AEDS Sessions 1–12. Select a session to run its project activity.")
    session=st.selectbox("Choose session",[
        "Session 1 · Computational models & baseline",
        "Session 2 · Hardware-aware performance",
        "Session 3 · Amortised analysis",
        "Session 4 · Fingerprints & duplicate verification",
        "Session 5 · Profile-guided optimisation",
        "Session 6 · Sorted indexes & batch queries",
        "Session 7 · Range queries & lazy updates",
        "Session 8 · Persistent catalogue snapshots",
        "Session 9 · Suffix arrays & LCP",
        "Session 10 · Suffix automata",
        "Session 11 · Category trees & dynamic forests",
        "Session 12 · Offline queries & exact service review"])
    if session.startswith("Session 1"):
        st.subheader("Linear scan baseline")
        cat=st.selectbox("Required category",sorted(products.category.unique()),key="s1cat")
        maxp=st.number_input("Maximum price (₹)",min_value=0,value=5000,step=250,key="s1price")
        stock=st.checkbox("Require stock > 0",True,key="s1stock")
        if st.button("Run baseline scan",type="primary"):
            t=time.perf_counter(); ans=products[(products.category==cat)&(products.price<=maxp)&((products.stock>0) if stock else True)]; dt=(time.perf_counter()-t)*1000
            st.success(f"{len(ans)} matching records · {dt:.4f} ms")
            st.dataframe(ans[["id","title","category","price","stock"]],use_container_width=True,hide_index=True)
        st.markdown("**Cost model**")
        n=st.slider("Number of records (n)",20,1000,1000,20)
        block=st.slider("Records per I/O block (B)",4,64,8,4)
        workers=st.slider("Ideal PRAM workers (P)",1,16,4)
        c1,c2,c3=st.columns(3)
        with c1: metric("RAM visits",f"{n:,}","Θ(n) linear scan")
        with c2: metric("Block reads",f"{math.ceil(n/block):,}",f"ceil(n / {block})")
        with c3: metric("Ideal span",f"{math.ceil(n/workers)+math.ceil(math.log2(workers)):,}","Simplified work/span estimate")
        st.caption("I/O assumes sequential blocks; PRAM span is an idealised model, not a real multi-core benchmark.")
    elif session.startswith("Session 2"):
        st.subheader("Memory layout and branch behaviour")
        n=st.slider("Array size",1000,200000,30000,1000)
        reps=st.slider("Repetitions",3,25,7)
        rng=np.random.default_rng(12); arr=rng.integers(0,1000,size=n)
        scattered=list(arr)
        def timed(fn):
            samples=[]
            for _ in range(reps):
                t=time.perf_counter(); fn(); samples.append((time.perf_counter()-t)*1000)
            return float(np.median(samples))
        contiguous=timed(lambda: int(np.sum(arr)))
        scattered_ms=timed(lambda: sum(scattered))
        threshold=500
        branch=timed(lambda: int(np.sum(arr[arr>threshold])))
        vector=timed(lambda: int(np.count_nonzero(arr>threshold)))
        a,b=st.columns(2)
        with a: metric("Contiguous NumPy sum",f"{contiguous:.3f} ms","Median")
        with b: metric("Python list sum",f"{scattered_ms:.3f} ms","Median")
        c,d=st.columns(2)
        with c: metric("Conditional count",f"{branch:.3f} ms","Python / NumPy filtering")
        with d: metric("Vectorised count",f"{vector:.3f} ms","NumPy vectorised")
        st.caption("These are local runtime observations. Python lists and NumPy arrays differ in representation and execution path; this is not a pure cache-only comparison.")
    elif session.startswith("Session 3"):
        st.subheader("Dynamic array doubling")
        n=st.slider("Number of append operations",8,256,64,8)
        initial=st.select_slider("Initial capacity",[1,2,4,8,16],value=4)
        trace=simulate_dynamic_array(n,initial)
        st.line_chart(trace.set_index("Append")[["Size","Capacity"]])
        total=int(trace["Elements copied"].sum())
        c1,c2,c3=st.columns(3)
        with c1: metric("Appends",f"{n:,}","One item per append")
        with c2: metric("Total copied",f"{total:,}","During resize operations")
        with c3: metric("Amortised copies",f"{total/n:.2f}","Copies per append")
        st.dataframe(trace[trace["Elements copied"]>0],use_container_width=True,hide_index=True)
        st.caption("When full, capacity doubles and existing elements are copied. Individual resize operations are expensive, but the total copying over n appends is linear.")
    elif session.startswith("Session 4"):
        st.subheader("Fingerprint candidates + exact verification")
        samples=products.head(60).copy()
        samples["normalised"]=samples.description.str.lower().str.replace(r"[^a-z0-9 ]","",regex=True).str.replace(r"\s+"," ",regex=True).str.strip()
        # Inject one exact duplicate and one near-duplicate for a visible demonstration.
        demo=pd.concat([samples, samples.iloc[[2]].assign(id="DEMO_DUP"), samples.iloc[[7]].assign(id="DEMO_NEAR",description=samples.iloc[7].description+" Durable finish.")],ignore_index=True)
        groups=defaultdict(list)
        for _,r in demo.iterrows(): groups[fingerprint(r.normalised)].append(r.id)
        exact_pairs=[]
        for ids in groups.values():
            if len(ids)>1:
                for i in range(len(ids)):
                    for j in range(i+1,len(ids)): exact_pairs.append((ids[i],ids[j]))
        st.metric("Exact duplicate candidate pairs",len(exact_pairs))
        if exact_pairs: st.dataframe(pd.DataFrame(exact_pairs,columns=["Record A","Record B"]),use_container_width=True,hide_index=True)
        else: st.info("No exact duplicates detected in this subset.")
        st.caption("A hash is only a candidate-generation aid. Verify the original normalised text before declaring a duplicate; hash collisions must not be treated as proof.")
        st.markdown("**All-pairs work vs fingerprint grouping**")
        st.write(f"Records: {len(demo)} · All-pairs comparisons: {len(demo)*(len(demo)-1)//2:,} · Fingerprint groups: {len(groups):,}")
    elif session.startswith("Session 5"):
        st.subheader("Profile-guided text normalisation")
        corpus=products.description.fillna("").tolist()
        def baseline():
            return [" ".join(x.lower().split()) for x in corpus]
        def staged():
            cache={}
            out=[]
            for x in corpus:
                if x not in cache: cache[x]=" ".join(x.lower().split())
                out.append(cache[x])
            return out
        reps=st.slider("Profiling repetitions",3,30,9)
        def profile(fn):
            vals=[]
            for _ in range(reps):
                t=time.perf_counter(); fn(); vals.append((time.perf_counter()-t)*1000)
            return float(np.median(vals))
        b=profile(baseline); opt=profile(staged)
        c1,c2,c3=st.columns(3)
        with c1: metric("Baseline",f"{b:.3f} ms","Median")
        with c2: metric("Cached normalisation",f"{opt:.3f} ms","Median")
        with c3: metric("Relative change",f"{((b-opt)/b*100):+.1f}%","Positive means faster")
        st.caption("The cache has a build and lookup cost. This corpus may contain few repeated descriptions, so caching is not guaranteed to improve performance. Profile before optimising.")
    elif session.startswith("Session 6"):
        st.subheader("Scan vs sorted price index")
        st.write("The experiment compares exact price-threshold queries against a sorted price array with binary-search boundary lookup.")
        n=st.slider("Catalogue size",100,1000,1000,100)
        subset=products.head(n).copy()
        scan_us,index_us=sorted_index_experiment(subset)
        c1,c2,c3=st.columns(3)
        with c1: metric("Median scan",f"{scan_us:.2f} µs","80 query thresholds")
        with c2: metric("Sorted boundary",f"{index_us:.2f} µs","Build cost excluded")
        with c3: metric("Index build",f"{(time.perf_counter_ns()):,}","Clock reading (ns)")
        st.caption("The sorted lookup shown here excludes index construction. For a fair decision, include build cost and expected query count; always compare result ID sets for correctness.")
        st.code("sort once → binary-search price boundary → return prefix",language="text")


    elif session.startswith("Session 7"):
        from session_modules import render_s7
        render_s7(st,events,metric)
    elif session.startswith("Session 8"):
        from session_modules import render_s8
        render_s8(st,products,metric)
    elif session.startswith("Session 9"):
        from session_modules import render_s9
        render_s9(st,products,metric)
    elif session.startswith("Session 10"):
        from session_modules import render_s10
        render_s10(st,products,metric)
    elif session.startswith("Session 11"):
        from session_modules import render_s11
        render_s11(st,products,metric)
    elif session.startswith("Session 12"):
        from session_modules import render_s12
        render_s12(st,events,metric)

elif page == "Live Analytics":
    hero("Activity analytics", "Explore the seeded event stream and summary metrics from the project dataset.")
    ev=events.copy()
    ev["timestamp"]=pd.to_datetime(ev.timestamp,errors="coerce",utc=True)
    types=st.multiselect("Event types",sorted(ev.type.dropna().unique()),default=sorted(ev.type.dropna().unique()))
    ev=ev[ev.type.isin(types)]
    c1,c2,c3=st.columns(3)
    with c1: metric("Events",f"{len(ev):,}","Filtered stream")
    with c2: metric("Unique users",f"{ev.user_id.nunique():,}","Exact distinct count")
    with c3: metric("Purchases",f"{(ev.type=='purchase').sum():,}","Purchase events")
    st.markdown('<div class="section-title">Events over time</div>',unsafe_allow_html=True)
    if not ev.empty:
        timeline=ev.set_index("timestamp").resample("1H").size().rename("Events")
        st.area_chart(timeline)
    st.markdown('<div class="section-title">Most active products</div>',unsafe_allow_html=True)
    top=ev[ev.product_id.notna() & (ev.product_id!="")].product_id.value_counts().head(10).rename_axis("Product ID").reset_index(name="Events")
    st.bar_chart(top.set_index("Product ID"))
    st.dataframe(ev.head(30),use_container_width=True,hide_index=True)

elif page == "Project Evidence":
    hero("Project evidence", "Milestones 1 and 2 documentation, data schema and reproducibility notes.")
    evidence_files=sorted((ROOT/"artifacts").glob("L*_T*.md"))
    m2_summary=ROOT/"artifacts"/"M2_Sessions_07_to_12.md"
    if m2_summary.exists():
        evidence_files.append(m2_summary)
    tabs=st.tabs([p.stem.replace("_"," ") for p in evidence_files]+["Reference measurements","Data schema"])
    for tab,path in zip(tabs,evidence_files):
        with tab:
            st.markdown(path.read_text(encoding="utf-8"))
    with tabs[-2]:
        p=ROOT/"artifacts"/"M1_reference_measurements.json"
        st.json(json.loads(p.read_text(encoding="utf-8")))
    with tabs[-1]:
        st.json(json.loads((DATA/"schema.json").read_text(encoding="utf-8")))

st.sidebar.markdown("---")
st.sidebar.caption("BazaarFlow · Python / Streamlit · Local prototype")
