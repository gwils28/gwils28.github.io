"""Figures de l'article Contextual Retrieval, tracées depuis les résultats du dépôt.

Usage, depuis un dossier de travail qui contient toy.json (à côté de ce script) et le dépôt
gwils28/contextual-retrieval cloné sous le nom « cr » (uv sync) :
    mkdir figs && cr/.venv/bin/python figures.py [nom_de_figure ...]
    cr/.venv/bin/python figures.py --en    (version anglaise, suffixe -en, libellés dans labels_en.json)
Les PNG sortent dans figs/, à convertir en WebP pour le bundle de l'article.
"""
import json, re, sys
from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, numpy as np, pandas as pd
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle
ROOT=Path("cr"); OUT=Path("figs"); B2=ROOT/"blocks/02-retrieval-bench/results"; B3=ROOT/"blocks/03-system-design/results/evaluation"
BG,INK,INK2,GRID="#FBFCFA","#181D16","#5B6656","#E1E6DE"
G1,G2,G3,G4="#E4F2DE","#9FD18A","#54A630","#2E6218"
AM,AML,TC,TCL,GR="#E59A12","#FBE5B6","#C4552D","#F6DACE","#B5BEB1"
from matplotlib import font_manager as fm; import glob
for p in glob.glob("/usr/share/fonts/truetype/gfonts/nunito-sans/*.ttf")+glob.glob("/home/wilsjazz/.local/share/fonts/IBMPlexMono-*.ttf"): fm.fontManager.addfont(p)
MONO=["IBM Plex Mono","DejaVu Sans Mono"]
plt.rcParams.update({"font.family":["Nunito Sans","DejaVu Sans"],"font.size":12,"figure.facecolor":BG,"axes.facecolor":BG,"text.color":INK,
 "axes.labelcolor":INK2,"xtick.color":INK2,"ytick.color":INK2,"axes.edgecolor":GRID,"axes.spines.top":False,"axes.spines.right":False,
 "axes.grid":False,"grid.color":GRID,"axes.axisbelow":True,"xtick.major.size":0,"ytick.major.size":0,"legend.frameon":False,"mathtext.default":"regular"})
def fr(x,n=3): return f"{x:.{n}f}".replace(".",",")
def title(fig,t,s=None):
    h=fig.get_figheight()
    fig.text(.03,1-.18/h,t,fontsize=16.5,fontweight="bold",va="top")
    if s: fig.text(.03,1-.58/h,s,fontsize=11,color=INK2,va="top")
from matplotlib.text import Text
def tr(f,name):
    """Version anglaise d'un texte : libellé exact (labels_en.json), sinon conversion des nombres et des unités."""
    if not f.strip(): return f
    e=EN.get(f)
    if e is None:
        e=re.sub(r"(?<=\d),(?=\d)",".",f)
        e=re.sub(r"(?<=\d) (?=\d{3}\b)",",",e).replace(" %","%")
        e=re.sub(r"(\d[\d.]*) \$",r"$\1",e) if re.match(r"\d[\d.]* \$,",e) else e
        for x,y in EN_PARTS.items(): e=e.replace(x,y)
    if re.search(r"[à-ÿÀ-ÖØ-Ý«»]| [:;?!]|\b(le|la|les|des|une|par|sur|et|contexte|hybride|recherches|lectures|ligne|rachat)\b",e): MISSING.append((name,f))
    return e
def translate(fig,name):
    """Traduit textes et graduations ; les graduations passent par leur formateur, qui les régénère à chaque tracé."""
    from matplotlib.ticker import FixedFormatter, FuncFormatter
    fig.canvas.draw(); ticks,done=set(),set()
    for ax in fig.axes:
        for a in (ax.xaxis,ax.yaxis):
            ticks|={id(t) for t in a.get_ticklabels()}
            f=a.get_major_formatter()
            if id(f) in done: continue
            done.add(id(f))
            if isinstance(f,FixedFormatter): f.seq=[tr(str(x),name) for x in f.seq]
            elif isinstance(f,FuncFormatter): f.func=lambda x,p,g=f.func: tr(g(x,p),name)
            elif any(re.search("[a-zA-Z]{2}|,",t.get_text()) for t in a.get_ticklabels()): MISSING.append((name,"graduations "+type(f).__name__))
    for t in fig.findobj(Text):
        if id(t) not in ticks: t.set_text(tr(t.get_text(),name))
def save(fig,name):
    if LANG=="en": translate(fig,name)
    for t in fig.findobj(Text): t.set_fontsize(t.get_fontsize()*(1.0 if "Mono" in str(t.get_fontfamily()) else 1.13))
    fig.savefig(OUT/f"{name}{'-en' if LANG=='en' else ''}.png",dpi=160); plt.close(fig)
def canvas(w,h):
    fig=plt.figure(figsize=(w,h)); ax=fig.add_axes([0,0,1,1]); ax.set_xlim(0,w); ax.set_ylim(0,h); ax.axis("off"); return fig,ax
def box(ax,x,y,w,h,fc="white",ec=GRID,lw=1.4,r=.09,**k):
    ax.add_patch(FancyBboxPatch((x+r,y+r),w-2*r,h-2*r,boxstyle=f"round,pad={r},rounding_size={r}",fc=fc,ec=ec,lw=lw,**k))
def arrow(ax,a,b,c=INK2,lw=1.8,**k): ax.add_patch(FancyArrowPatch(a,b,arrowstyle="-|>",mutation_scale=15,color=c,lw=lw,shrinkA=0,shrinkB=0,**k))
F={}; MISSING=[]
LANG="en" if "--en" in sys.argv else "fr"
_L=json.load(open(Path(__file__).with_name("labels_en.json"))) if LANG=="en" else {}
EN,EN_PARTS=_L.get("exact",{}),_L.get("parts",{})
def figure(f): F[f.__name__]=f; return f

@figure
def cut_table():
    fig,ax=canvas(11,6.5)
    title(fig,"Le même tableau, découpé de deux façons","Republic Services, rapport 2018 : évolution de la provision pour créances douteuses (millions de dollars)")
    ax.text(.35,5.4,"Découpage naïf : fenêtres de 200 tokens",fontweight="bold",fontsize=13)
    ax.text(5.95,5.4,"Découpage « table-aware » : un chunk par ligne",fontweight="bold",fontsize=13)
    H=["","2018","2017","2016"]; R=[["balance at beginning of year","$ 38.9","$ 44.0","$ 46.7"],["additions charged to expense","34.8","30.6","20.4"],["accounts written-off","(39.4)","(35.7)","(23.1)"],["balance at end of year","$ 34.3","$ 38.9","$ 44.0"]]
    X=[.55,3.35,4.05,4.75]
    def cells(row,y,c=INK,cols=range(4),w="normal"):
        for j in cols: ax.text(X[j],y,row[j],fontfamily=MONO,fontsize=9.3,color=c,va="center",fontweight=w)
    box(ax,.35,3.62,5.15,1.5,fc=G1,ec=G3); ax.text(.55,4.88,"chunk 334",fontsize=10,color=G4,fontweight="bold",va="center")
    ax.text(.55,4.55,"… activity in our allowance for doubtful accounts …",fontfamily=MONO,fontsize=8.6,color=INK2,va="center",style="italic")
    cells(H,4.22,G4,w="medium"); cells(R[0],3.88,cols=[0])
    ax.plot([.2,5.65],[3.43,3.43],color=TC,lw=2,ls=(0,(4,3))); ax.text(2.92,3.43," coupure ",color=TC,fontsize=10.5,ha="center",fontweight="bold",va="center",bbox=dict(fc=BG,ec="none",pad=1))
    box(ax,.35,1.42,5.15,1.83,fc=TCL,ec=TC); ax.text(.55,3.02,"chunk 335",fontsize=10,color=TC,fontweight="bold",va="center")
    cells(R[0],2.72,cols=[1,2,3])
    for i in (1,2,3): cells(R[i],2.72-.33*i)
    ax.text(.35,1.12,"38,9 est séparé de son libellé. Et 34,3 ou 38,9, de quelle année ?",fontsize=11,color=TC,fontweight="bold",va="center")
    for i,r in enumerate(R):
        y=4.38-.98*i; box(ax,5.95,y-.05,4.7,.79,fc=G1,ec=G3)
        ax.text(6.12,y+.53,r[0],fontfamily=MONO,fontsize=9.3,va="center",fontweight="medium")
        x=6.12
        for h,v in zip(H[1:],r[1:]):
            ax.text(x,y+.2,h+":",fontfamily=MONO,fontsize=9.3,color=G4,va="center",fontweight="bold"); ax.text(x+.45,y+.2,v,fontfamily=MONO,fontsize=9.3,va="center"); x+=1.5
    ax.text(5.95,1.12,"L'année est là, mais les preuves sont dispersées.",fontsize=11,color=G4,fontweight="bold",va="center")
    box(ax,.35,.22,10.3,.6,fc="white"); ax.text(.55,.52,"Question du jeu de test : de quel pourcentage la provision pour créances douteuses a-t-elle baissé en 2018 ?   (34,3 − 38,9) / 38,9",fontsize=11,va="center")
    save(fig,"cut_table")

@figure
def toy_heatmap():
    t=json.load(open("toy.json")); gold=[7,2,4,5,1]
    docs=["ASC 842, contrats de location","ASC 606, chiffre d'affaires","ASU 2016-13, pertes de crédit","ligne de crédit KX-4471","ligne de crédit KX-4417","ligne de crédit RV-2093","revenus du 2e trimestre","rachat d'actions","dépréciation du goodwill","taux d'impôt effectif","flux de trésorerie","ratio Tier 1, Bâle III"]
    cm=LinearSegmentedColormap.from_list("m",["#FFFFFF",G1,G2,G3,G4])
    fig,axs=plt.subplots(1,2,figsize=(11,6.3)); fig.subplots_adjust(left=.235,right=.975,top=.71,bottom=.08,wspace=.07)
    title(fig,"Deux moteurs, deux façons de voir le même corpus","Score de chaque phrase pour cinq requêtes. Cadre orange : la bonne réponse. Point : la phrase classée première.")
    for ax,k,n in zip(axs,("dense","bm25"),("Recherche dense : similarité cosinus","BM25 : mots en commun")):
        M=np.array(t[k]).T
        ax.imshow(M,cmap=cm,aspect="auto",vmin=.38 if k=="dense" else 0,vmax=.78 if k=="dense" else 4.7)
        for j in range(5):
            top=int(M[:,j].argmax()) if M[:,j].max()>0 else None
            for i in range(12):
                v=M[i,j]; lo,hi=(.38,.78) if k=="dense" else (0,4.7); d=(v-lo)/(hi-lo)
                ax.text(j,i,("· " if False else "")+fr(v,2 if k=="dense" else 1) if v>0 else "0",ha="center",va="center",fontsize=10,color="white" if d>.6 else (INK if v>0 else GR),fontweight="bold" if i==top else "normal")
                if i==top: ax.plot(j+.36,i-.3,"o",ms=5,color=AM)
            ax.add_patch(Rectangle((j-.47,gold[j]-.46),.94,.92,fill=False,ec=AM,lw=2.6))
        ax.set_xticks(range(5),["share\nbuyback","CECL\nadoption","KX-4417\nborrow. limit","RV-2093\nfacility","revenue rec.\nstandard"],fontsize=9.3); ax.xaxis.tick_top()
        ax.set_yticks(range(12),docs if k=="dense" else [],fontsize=10.3); ax.set_title(n,fontweight="bold",fontsize=12.5,pad=9,loc="left")
        for s in ax.spines.values(): s.set_visible(False)
    fig.text(.03,.03,"share buyback : seule la recherche dense trouve   |   CECL : les deux échouent   |   KX-4417 : BM25 sépare mieux les codes",fontsize=10.2,color=INK2)
    save(fig,"toy_heatmap")

@figure
def bm25_anatomy():
    fig,axs=plt.subplots(1,3,figsize=(11,4.5),gridspec_kw={"width_ratios":[1.25,1,1]}); fig.subplots_adjust(left=.125,right=.975,top=.71,bottom=.15,wspace=.46)
    title(fig,"BM25 en trois idées","Rareté des mots, saturation des répétitions, correction de la longueur")
    ax=axs[0]; ax.barh([1,0],[1.309,1.309],color=G2,height=.5); ax.barh([1],[1.858],left=[1.309],color=G4,height=.5)
    ax.text(.65,1,"kx\n1,31",ha="center",va="center"); ax.text(.65,0,"kx\n1,31",ha="center",va="center"); ax.text(2.24,1,"4417\n1,86",ha="center",va="center",color="white",fontweight="bold")
    ax.text(3.22,1,"3,17",va="center",fontweight="bold"); ax.text(1.36,0,"1,31",va="center",fontweight="bold")
    ax.set_yticks([1,0],["doc KX-4417","doc KX-4471"],color=INK); ax.set_xlim(0,3.75); ax.set_ylim(-.5,1.5); ax.set_xticks([]); ax.spines[["bottom","left"]].set_visible(False)
    ax.set_title("1. Un mot rare pèse plus",loc="left",fontsize=12.5,fontweight="bold"); ax.set_xlabel("requête « KX-4417 borrowing limit »")
    tf=np.linspace(0,12,200); ax=axs[1]
    ax.plot(tf,tf,color=GR,ls=(0,(4,3)),lw=1.8); ax.text(3.75,3.3,"sans saturation",color=INK2,fontsize=10)
    for k,c in ((1.2,G2),(1.5,G3),(2,G4)): ax.plot(tf,tf*(k+1)/(tf+k),color=c,lw=2.6); ax.text(12.15,12*(k+1)/(12+k),f"$k_1$ = {fr(k,1)}",color=c,va="center",fontsize=10,fontweight="bold")
    ax.set_ylim(0,3.6); ax.set_xlim(0,12); ax.set_yticks([0,1,2,3]); ax.set_xticks([0,5,10]); ax.set_xlabel("occurrences du mot"); ax.grid(axis="y"); ax.set_title("2. La 10e mention compte peu",loc="left",fontsize=12.5,fontweight="bold")
    ax=axs[2]; L=np.linspace(.2,4,200)
    for b,c in ((0,GR),(.75,G3),(1,AM)): 
        y=2.5/(1+1.5*(1-b+b*L)); ax.plot(L,y,color=c,lw=2.6)
    ax.text(3.95,1.06,"b = 0",ha="right",color=INK2,fontsize=10); ax.text(1.75,.86,"b = 0,75",color=G3,fontsize=10,fontweight="bold"); ax.text(3.95,.24,"b = 1",ha="right",color=AM,fontsize=10,fontweight="bold")
    ax.axvline(1,color=GRID,lw=1.2,zorder=0); ax.set_ylim(0,2.1); ax.set_yticks([0,.5,1,1.5,2],["0","0,5","1","1,5","2"]); ax.set_xticks([1,2,3,4]); ax.set_xlabel("longueur / longueur moyenne"); ax.grid(axis="y"); ax.set_title("3. Les longs, pénalisés",loc="left",fontsize=12.5,fontweight="bold")
    save(fig,"bm25_anatomy")

@figure
def rrf():
    fig,axs=plt.subplots(1,2,figsize=(11,4.6),gridspec_kw={"width_ratios":[1.35,1]}); fig.subplots_adjust(left=.13,right=.97,top=.72,bottom=.15,wspace=.2)
    title(fig,"La fusion par les rangs récompense le consensus","À gauche, la requête « KX-4417 borrowing limit » du corpus jouet. À droite, l'effet de la constante k.")
    d=[("KX-4417",1/61,1/61,"1er + 1er"),("KX-4471",1/62,1/62,"2e + 2e"),("RV-2093",1/63,0,"3e, dense seule"),("ASU 2016-13",1/64,0,"4e, dense seule"),("ASC 842",1/65,0,"5e, dense seule")]
    ax=axs[0]
    for i,(n,a,b,l) in enumerate(d):
        ax.barh(-i,a*1000,color=G3,height=.6,label="rang dans la liste dense" if i==0 else None); ax.barh(-i,b*1000,left=a*1000,color=AM,height=.6,label="rang dans la liste BM25" if i==0 else None)
        ax.text((a+b)*1000+.5,-i,f"{fr((a+b)*1000,1)}  ({l})",va="center",fontsize=10.5)
    ax.set_yticks([-i for i in range(5)],[x[0] for x in d],color=INK); ax.set_xlim(0,45); ax.set_xticks([]); ax.spines[["bottom","left"]].set_visible(False); ax.set_xlabel("score RRF × 1 000 (k = 60)"); ax.legend(loc="lower left",bbox_to_anchor=(-.02,.98),ncol=2,fontsize=10.5)
    ax=axs[1]; r=np.arange(1,11)
    for k,c in ((0,TC),(10,AM),(60,G4)):
        y=(k+1)/(k+r); ax.plot(r,y,"-o",color=c,lw=2.4,ms=5); ax.text(10.25,y[-1],f"k = {k}",color=c,fontweight="bold",va="center")
    ax.set_ylim(0,1.05); ax.set_xlim(.7,11.6); ax.set_xticks([1,5,10]); ax.set_yticks([0,.5,1],["0","0,5","1"]); ax.grid(axis="y"); ax.set_xlabel("rang dans la liste"); ax.set_title("Poids relatif au premier rang",loc="left",fontsize=12,color=INK2)
    save(fig,"rrf")

@figure
def two_encoders():
    fig,ax=canvas(11,5.0); title(fig,"Bi-encodeur et cross-encodeur : ce que chacun peut voir")
    ax.text(.35,4.2,"Bi-encodeur : lire séparément, comparer ensuite",fontweight="bold",fontsize=13); ax.text(5.85,4.2,"Cross-encodeur : lire ensemble",fontweight="bold",fontsize=13)
    for x,l,c,e in ((.35,"question",AML,AM),(2.95,"chunk",G1,G3)):
        box(ax,x,.72,2.2,.62,fc=c,ec=e); ax.text(x+1.1,1.03,l,ha="center",va="center"); arrow(ax,(x+1.1,1.36),(x+1.1,1.74))
        box(ax,x,1.76,2.2,.62,fc="white",ec=INK2); ax.text(x+1.1,2.07,"encodeur",ha="center",va="center"); arrow(ax,(x+1.1,2.4),(x+1.1,2.74))
        for i in range(8): ax.add_patch(Rectangle((x+.3+i*.2,2.77),.18,.3,fc=e,alpha=[.9,.35,.65,.2,.8,.5,.3,.7][(i+(x>1)*3)%8],ec="white"))
        arrow(ax,(x+1.1,3.1),(2.75+(-.28 if x<1 else .28),3.52))
    ax.text(2.75,3.68,"cosinus",ha="center",va="center",fontweight="bold",color=G4)
    ax.text(.35,.3,"Vecteurs des chunks calculés une seule fois : quelques ms par requête",fontsize=11,color=INK2,va="center")
    box(ax,5.85,.72,4.8,.62,fc="white"); box(ax,5.95,.79,1.25,.48,fc=AML,ec=AM); box(ax,7.35,.79,3.2,.48,fc=G1,ec=G3); ax.text(6.57,1.03,"question",ha="center",va="center"); ax.text(8.95,1.03,"chunk",ha="center",va="center")
    Q=[6.1,6.5,6.9]; C=[7.7,8.2,8.7,9.2,9.7,10.2]
    box(ax,5.85,1.76,4.8,1.3,fc="white",ec=INK2)
    for i in Q: ax.plot(i,1.98,"o",color=AM,ms=8,zorder=3)
    for j in C: ax.plot(j,2.8,"o",color=G3,ms=8,zorder=3)
    for a,i in enumerate(Q):
        for b,j in enumerate(C): s=(a,b) in((0,1),(2,4)); ax.plot([i,j],[1.98,2.8],color=G4 if s else GR,lw=2.4 if s else .8,alpha=1 if s else .7,zorder=1)
    ax.text(10.5,1.93,"attention croisée",ha="right",fontsize=10,color=INK2)
    arrow(ax,(8.25,1.36),(8.25,1.74)); arrow(ax,(8.25,3.08),(8.25,3.48)); ax.text(8.25,3.66,"score de pertinence",ha="center",va="center",fontweight="bold",color=G4)
    ax.text(5.85,.3,"Rien à précalculer : 50 candidats = 50 lectures, environ 350 ms",fontsize=11,color=INK2,va="center")
    save(fig,"two_encoders")

@figure
def context_card():
    fig,ax=canvas(11,6.35); title(fig,"Ce que le contexte ajoute au chunk 335","Avant indexation, un LLM écrit une notice qui situe le passage. Elle est indexée avec lui.")
    def chunk(y,c=INK2):
        for i,s in enumerate(["| $ 38.9 | $ 44.0 | $ 46.7","additions charged to expense | 34.8 | 30.6 | 20.4","accounts written-off | ( 39.4 ) | ( 35.7 ) | ( 23.1 )","balance at end of year | $ 34.3 | $ 38.9 | $ 44.0"]): ax.text(.55,y-.245*i,s,fontfamily=MONO,fontsize=9.3,va="center",color=c)
    ax.text(.35,5.35,"Avant",fontweight="bold",fontsize=13); box(ax,.35,3.95,5.6,1.22,fc="white",ec=GR); chunk(4.93)
    ax.text(.35,3.55,"Après",fontweight="bold",fontsize=13); box(ax,.35,.45,5.6,2.92,fc="white",ec=G3)
    box(ax,.35,1.62,5.6,1.75,fc=AML,ec=AM)
    L=[[("This chunk discusses the ",0),("allowance for doubtful",1)],[("accounts",1),(" and restricted cash […] as of",0)],[("December 31, 2018",1),(", in the notes to",0)],[("consolidated financial statements for",0)],[("Republic Services Inc.",1),(" for the year ",0),("2014",2),(" […]",0)]]
    for i,l in enumerate(L):
        x=.55
        for s,k in l:
            ax.text(x,3.14-.31*i,s,fontfamily=MONO,fontsize=9.7,va="center",fontweight="bold" if k else "normal",color=[INK,G4,TC][k]); x+=len(s)*.0815*9.7/9.7
    chunk(1.41)
    ax.text(.35,.2,"En rouge, une erreur du LLM : ce « 2014 » est un tiret mal encodé, pas une année.",fontsize=10.5,color=TC,va="center")
    ax.text(6.55,5.35,"Rang du chunk 335 pour la question",fontweight="bold",fontsize=13)
    x0,x1=8.35,10.45; X=lambda r:x0+(r-1)*(x1-x0)/10
    ax.text(X(1),4.92,"1er",ha="center",fontsize=10.5,color=INK2); ax.text(X(10),4.92,"10e",ha="center",fontsize=10.5,color=INK2)
    ax.add_patch(Rectangle((X(10.4),.75),.42,4.05,fc=TCL,ec="none")); 
    for i,(n,b,a) in enumerate((("BM25",11,4),("dense",11,1),("hybride",11,2),("hybride\n+ reranker",11,2))):
        y=4.35-.95*i; ax.text(6.55,y,n,va="center",fontsize=12); ax.plot([X(1),X(10)],[y,y],color=GRID,lw=1.5,zorder=0)
        arrow(ax,(X(11)-.09,y),(X(a)+.13,y),c=G3,lw=2.2); ax.plot(X(11),y,"o",ms=11,mfc="white",mec=TC,mew=2.2); ax.plot(X(a),y,"o",ms=22,color=G4,zorder=4); ax.text(X(a),y-.01,str(a),color="white",ha="center",va="center",fontweight="bold",fontsize=11,zorder=5)
    ax.text(6.55,.45,"Cercle vide : absent du top 10 sans contexte.",fontsize=10.5,color=INK2,va="center")
    save(fig,"context_card")

@figure
def anthropic():
    fig,axs=plt.subplots(1,2,figsize=(11,4.2),sharey=True,gridspec_kw={"width_ratios":[1,1]}); fig.subplots_adjust(left=.235,right=.97,top=.72,bottom=.06,wspace=.1)
    title(fig,"Le même résultat, en relatif puis en absolu","Taux d'échec à 20 passages, chiffres publiés par Anthropic (2024)")
    n=["Embeddings seuls","+ contexte","+ BM25 contextuel","+ reranking"]; v=[5.7,3.7,2.9,1.9]; c=[GR,G2,G3,G4]; y=[3,2,1,0]; red=["","−35 %","−49 %","−67 %"]
    axs[0].barh(y,[x/5.7*100 for x in v],color=c,height=.62); axs[1].barh(y,[100]*4,color="#EDF1EA",height=.62); axs[1].barh(y,v,color=c,height=.62)
    for i in range(4):
        axs[0].text(v[i]/5.7*100+1.5,y[i],red[i] or "référence",va="center",fontweight="bold"); axs[1].text(v[i]+1.5,y[i],f"{fr(v[i],1)} % d'échecs",va="center",fontweight="bold")
        if i: axs[1].text(98,y[i],f"−{fr(5.7-v[i],1)} pts",va="center",ha="right",color=INK2)
    axs[0].set_yticks(y,n,color=INK); axs[0].set_xlim(0,118); axs[1].set_xlim(0,100)
    for a,t in zip(axs,("Rapporté au taux de départ","Rapporté à toutes les questions")): a.set_xticks([]); a.spines[["left","bottom"]].set_visible(False); a.set_title(t,loc="left",fontsize=12.5,fontweight="bold")
    save(fig,"anthropic")

S=pd.read_csv(B2/"summary.csv"); main=S[S.setting=="main"].set_index(["strategy","config"])
CH=["dense","hybrid","hybrid_rerank","contextual_hybrid_rerank"]; CN=["Dense","+ BM25\n(hybride)","+ reranker","+ contexte"]
@figure
def layers():
    fig,ax=plt.subplots(figsize=(11,5.6)); fig.subplots_adjust(left=.07,right=.98,top=.78,bottom=.13)
    title(fig,"Ce que chaque couche ajoute","Part des 1 147 questions dont toutes les preuves sont dans les 10 premiers chunks (pass_all@10), intervalles à 95 %")
    for s,o,cs,lab in (("naive",-.2,[G2,"#7ABF5A",G3,G4],"découpage naïf"),("table_aware",.2,[AML,"#F5CC78","#EDB23F",AM],"un chunk par ligne de tableau")):
        p=0
        for i,c in enumerate(CH):
            r=main.loc[(s,c)]; v=r["pass_all@10"]; ax.bar(i+o,v,width=.36,color=cs[i],label=lab if i==3 else None)
            ax.errorbar(i+o,v,yerr=[[v-r["pass_all@10_lo"]],[r["pass_all@10_hi"]-v]],color=INK,lw=1.3,capsize=3)
            ax.text(i+o,r["pass_all@10_hi"]+.015,fr(v),ha="center",fontweight="bold")
            if i: ax.text(i+o,.035,f"+{fr((v-p)*100,1)} pts",ha="center",fontsize=11,color="white" if s=="naive" and i>1 else INK,fontweight="bold")
            p=v
    ax.set_xticks(range(4),CN,fontsize=12.5,color=INK); ax.set_ylim(0,1.05); ax.set_yticks([0,.25,.5,.75,1],["0","0,25","0,50","0,75","1"]); ax.grid(axis="y"); ax.spines["left"].set_visible(False); ax.legend(loc="upper left",ncol=2,fontsize=11.5,bbox_to_anchor=(0,1.05))
    save(fig,"layers")

@figure
def won_lost():
    t=pd.read_csv(B2/"paired_tests.csv"); fig,ax=plt.subplots(figsize=(11,4.7)); fig.subplots_adjust(left=.245,right=.97,top=.76,bottom=.06)
    title(fig,"Chaque couche fait aussi perdre des questions","Questions qui changent de camp quand on ajoute une couche. Ce sont les seules que le test de McNemar regarde.")
    y=0;T=[];N=["+ BM25 (hybride)","+ reranker","+ contexte"]
    for g,(o,lab) in enumerate(((0,"naïf"),(3,"par ligne"))):
        for i in range(3):
            r=t.iloc[o+i]; ax.barh(y,r.b_only,color=G3 if g==0 else AM,height=.62); ax.barh(y,-r.a_only,color=TC,height=.62)
            ax.text(r.b_only+4,y,f"+{r.b_only}",va="center",fontweight="bold"); ax.text(-r.a_only-4,y,f"−{r.a_only}",va="center",ha="right",fontweight="bold",color=TC)
            ax.text(380,y,f"{1147-r.a_only-r.b_only:,} inchangées".replace(","," "),va="center",ha="right",color=INK2,fontsize=11); T.append((y,f"{lab} : {N[i]}")); y-=1
        y-=.45
    ax.set_yticks([a for a,_ in T],[b for _,b in T],color=INK); ax.axvline(0,color=INK,lw=1.2); ax.set_xlim(-65,385); ax.set_xticks([]); ax.spines[["left","bottom"]].set_visible(False)
    ax.text(-6,.62,"perdues",ha="right",color=TC,fontsize=11); ax.text(4,.62,"gagnées",color=G4,fontsize=11)
    save(fig,"won_lost")

@figure
def latency():
    fig,ax=plt.subplots(figsize=(11,5.2)); fig.subplots_adjust(left=.08,right=.97,top=.8,bottom=.13)
    title(fig,"Qualité et latence de chaque configuration","Découpage naïf, latence médiane de la recherche seule (échelle logarithmique)")
    P=[("bm25","BM25"),("dense","dense"),("hybrid","hybride"),("hybrid_rerank","hybride + reranker")]
    for c,n in P:
        a,b=main.loc[("naive",c)],main.loc[("naive","contextual_"+c)]
        arrow(ax,(a.latency_p50_ms,a["pass_all@10"]+.012),(b.latency_p50_ms,b["pass_all@10"]-.014),c=G2,lw=2)
        ax.plot(a.latency_p50_ms,a["pass_all@10"],"o",ms=13,mfc="white",mec=GR,mew=3); ax.plot(b.latency_p50_ms,b["pass_all@10"],"o",ms=14,color=G4)
        left=c=="bm25"; f=.9 if left else 1.12; rr=c=="hybrid_rerank"; dl=c=="dense"
        ax.text(a.latency_p50_ms*(1 if rr else f),a["pass_all@10"]-(.022 if rr else 0),f"{n}  {fr(a['pass_all@10'])}",va="center",ha="center" if rr else "right" if left else "left",color=INK2,fontsize=11)
        ax.text(b.latency_p50_ms*(1.09 if dl else f),b["pass_all@10"]-(.022 if dl else 0),fr(b["pass_all@10"]),va="center",ha="right" if left else "left",fontweight="bold",color=G4)
    ax.plot([],[],"o",ms=11,mfc="white",mec=GR,mew=3,label="chunks bruts"); ax.plot([],[],"o",ms=11,color=G4,label="chunks contextualisés"); ax.legend(loc="lower center",fontsize=11.5)
    ax.set_xscale("log"); ax.set_xlim(2,1100); ax.set_ylim(.63,.98); ax.set_xticks([3,10,30,100,300,1000],["3 ms","10 ms","30 ms","100 ms","300 ms","1 s"]); ax.minorticks_off(); ax.set_yticks([.7,.8,.9],["0,70","0,80","0,90"]); ax.set_ylabel("pass_all@10"); ax.grid()
    save(fig,"latency")

@figure
def granularity():
    d=pd.read_csv(B2/"pass_by_n_gold.csv"); d=d[(d.setting=="main")&(d.config=="contextual_hybrid_rerank")]
    fig,axs=plt.subplots(1,2,figsize=(11,4.7)); fig.subplots_adjust(left=.05,right=.98,top=.7,bottom=.14,wspace=.12)
    title(fig,"Pourquoi le découpage le plus fin perd","Configuration complète. Plus une question dépend de chunks différents, plus il est facile d'en manquer un.")
    for a,m,t in zip(axs,("n","pass_all@10"),("Combien de chunks par question ?","Succès selon ce nombre (pass_all@10)")):
        for s,o,c in (("naive",-.2,G3),("table_aware",.2,AM)):
            v=d[d.strategy==s].set_index("n_gold_bucket").loc[["1","2","3+"]][m].astype(float).values
            a.bar(np.arange(3)+o,v,width=.37,color=c,label="naïf" if s=="naive" else "un chunk par ligne")
            for i,x in enumerate(v): a.text(i+o,x+max(v)*.015,str(int(x)) if m=="n" else fr(x,2),ha="center",fontweight="bold")
        a.set_xticks(range(3),["1 chunk","2 chunks","3 et plus"],color=INK); a.set_yticks([]); a.spines["left"].set_visible(False); a.set_title(t,loc="left",fontsize=12.5,fontweight="bold",pad=17)
    axs[0].legend(loc="upper right",fontsize=11.5); axs[1].text(1.8,.05,"n = 11",ha="center",fontsize=10.5,color="white")
    save(fig,"granularity")

@figure
def entity():
    fig,ax=plt.subplots(figsize=(11,5)); fig.subplots_adjust(left=.05,right=.8,top=.77,bottom=.14)
    title(fig,"Dire de quelle entreprise on parle","pass_all@10, hybride + reranker, découpage naïf, selon la façon de fournir le nom de l'entreprise")
    p=S[S.strategy=="naive"].set_index(["config","setting"])["pass_all@10"]
    for c,col,l in (("contextual_hybrid_rerank",G4,"chunks contextualisés"),("hybrid_rerank",AM,"chunks bruts")):
        v=[p[(c,s)] for s in ("raw_question","main","company_filter")]; ax.plot(range(3),v,"-o",color=col,lw=3,ms=11)
        for i,x in enumerate(v): ax.text(i,x+(.013 if c[0]=="c" else -.021),fr(x),ha="center",fontweight="bold",color=col)
        ax.text(2.09,v[-1],l,color=col,fontweight="bold",va="center",fontsize=12)
    ax.set_xticks(range(3),["question brute","entreprise ajoutée\nà la question","filtre sur l'entreprise\n(métadonnées)"],color=INK,fontsize=12); ax.set_xlim(-.2,2.05); ax.set_ylim(.77,1); ax.set_yticks([]); ax.spines["left"].set_visible(False)
    save(fig,"entity")

@figure
def failure_modes():
    f=pd.read_csv(B2/"failure_modes.csv"); f=f[f.setting=="main"].set_index(["strategy","config"])
    fig,ax=plt.subplots(figsize=(11,4.7)); fig.subplots_adjust(left=.2,right=.97,top=.71,bottom=.05)
    title(fig,"De quoi sont faits les échecs","Nombre de questions ratées sur 1 147, par cause. Typologie définie après lecture des résultats.")
    M=[("other_company","autre entreprise",TC),("same_company_other_page","bonne entreprise, autre page",AM),("same_page_other_chunk","bonne page, mauvais chunk",GR),("partial","une partie des preuves",G2)]
    R=[("naive","hybrid_rerank","naïf"),("naive","contextual_hybrid_rerank","naïf + contexte"),("table_aware","hybrid_rerank","par ligne"),("table_aware","contextual_hybrid_rerank","par ligne + contexte")]
    Y=[0,-1,-2.35,-3.35]
    for y,(s,c,n) in zip(Y,R):
        l=0
        for m,lab,col in M:
            v=f.loc[(s,c),m]; ax.barh(y,v,left=l,color=col,height=.7,ec=BG,lw=1.5,label=lab if y==0 else None)
            if v>=17: ax.text(l+v/2,y,str(v),ha="center",va="center",fontweight="bold",color="white" if col==TC else INK,fontsize=11)
            l+=v
        ax.text(l+5,y,f"{l} échecs",va="center",fontweight="bold")
    ax.set_yticks(Y,[r[2] for r in R],color=INK,fontsize=12); ax.set_xticks([]); ax.set_xlim(0,505); ax.spines[["left","bottom"]].set_visible(False); ax.legend(ncol=4,loc="lower left",bbox_to_anchor=(-.22,1.0),fontsize=11,columnspacing=1.2,handlelength=1)
    save(fig,"failure_modes")

SY=[("oracle_context","Oracle","les bons chunks, rien d'autre"),("fixed","Pipeline fixe","top 10, une lecture"),("agentic","Agent","jusqu'à 6 appels d'outils"),("cascade","Cascade","fixe, puis agent si doute")]
@figure
def diagnosis():
    d=pd.read_csv(B3/"diagnosis.csv").set_index("system"); fig,axs=plt.subplots(1,4,figsize=(11,4.9)); fig.subplots_adjust(left=.03,right=.97,top=.7,bottom=.12,wspace=.12)
    title(fig,"Où échouent les 100 questions ?","Un carré par question. Le rouge clair domine : les preuves étaient là, la réponse est fausse ou absente.")
    K=[("hit_correct",G3,"preuves complètes, réponse juste"),("miss_correct",AM,"preuve manquante, réponse juste"),("hit_wrong","#E3A48D","preuves complètes, pas de bonne réponse"),("miss_wrong","#8E3517","preuve manquante, pas de bonne réponse")]
    for ax,(s,n,sub) in zip(axs,SY):
        c=[col for k,col,_ in K for _ in range(d.loc[s,k])]
        for i,col in enumerate(c): ax.add_patch(FancyBboxPatch((i%10+.12,9-i//10+.12),.76,.76,boxstyle="round,pad=0,rounding_size=.16",fc=col,ec="none"))
        ok=d.loc[s,"hit_correct"]+d.loc[s,"miss_correct"]; ax.set_xlim(0,10); ax.set_ylim(0,10); ax.set_aspect("equal"); ax.axis("off")
        ax.text(.1,12.0,n,fontsize=13.5,fontweight="bold"); ax.text(.1,11.2,sub,fontsize=10,color=INK2); ax.text(.1,10.25,f"{ok} justes",fontsize=11.5,color=G4,fontweight="bold")
    fig.legend([Rectangle((0,0),1,1,fc=c) for _,c,_ in K],[l for *_,l in K],loc="lower center",ncol=2,fontsize=11,bbox_to_anchor=(.5,.0),handlelength=1,handleheight=1)
    save(fig,"diagnosis")

@figure
def cost():
    s=pd.read_csv(B3/"summary.csv").set_index("system"); fig,ax=plt.subplots(figsize=(11,4.7)); fig.subplots_adjust(left=.08,right=.97,top=.78,bottom=.14)
    title(fig,"Exactitude et coût des quatre systèmes","Exactitude sur 100 questions (intervalle à 95 %) et coût équivalent API pour 1 000 questions")
    for k,n,_ in SY:
        r=s.loc[k]; c=GR if k[0]=="o" else (G4 if k=="fixed" else AM); x=r.usd_per_1000_questions; v=r.exec_accuracy
        ax.errorbar(x,v,yerr=[[v-r.exec_accuracy_lo],[r.exec_accuracy_hi-v]],fmt="o",ms=14,color=c,lw=2.4,capsize=5)
        left=k=="cascade"; x2=x-.2 if left else x+.2; h="right" if left else "left"
        ax.text(x2,v+.012,f"{n}  {fr(v,2)}",fontweight="bold",color=INK,ha=h); ax.text(x2,v-.03,f"{fr(x,2)} $, {fr(r.latency_p50_ms/1000,1)} s, {fr(r.llm_calls_mean,1)} appel{'s' if r.llm_calls_mean>=2 else ''} LLM",fontsize=10.5,color=INK2,ha=h)
    ax.set_xlim(0,11.3); ax.set_ylim(0,.6); ax.set_yticks([0,.2,.4,.6],["0","0,20","0,40","0,60"]); ax.set_xticks([0,2,4,6,8,10]); ax.grid(axis="y"); ax.set_xlabel("dollars pour 1 000 questions"); ax.set_ylabel("exactitude")
    save(fig,"cost")

@figure
def agent_trace():
    fig,ax=canvas(11,5.35); title(fig,"Une question que l'agent perd, appel par appel","Abiomed, page 86 du dossier 2008. Le pipeline fixe répond juste ; l'agent part des mêmes 10 chunks.")
    st=[("keyword_search","cherche","5 candidats,\ntous connus",0),("chunk_read","relit c158","déjà dans\nle contexte",0),("chunk_read","relit c157","déjà dans\nle contexte",0),("semantic_search","cherche","5 candidats,\ntous connus",0),("chunk_read","relit c159","déjà dans\nle contexte",0),("page_read","lit la page","2 nouveaux\nchunks",1)]
    ax.plot([1.1,9.95],[3.2,3.2],color=GR,lw=2.5,zorder=0)
    for i,(t,a,r,ok) in enumerate(st):
        x=1.1+i*1.6; ax.plot(x,3.2,"o",ms=33,color=G3 if ok else "white",mec=G3 if ok else GR,mew=2.5); ax.text(x,3.18,str(i+1),ha="center",va="center",fontweight="bold",fontsize=14,color="white" if ok else INK)
        ax.text(x,3.98,t,ha="center",fontfamily=MONO,fontsize=9.8,fontweight="medium"); ax.text(x,3.7,a,ha="center",fontsize=10.5,color=INK2); ax.text(x,2.72,r,ha="center",va="top",fontsize=11,color=G4 if ok else INK2,fontweight="bold" if ok else "normal",linespacing=1.3)
    arrow(ax,(9.45,3.2),(10.0,3.2),c=TC,lw=2.5); ax.text(10.08,3.2,"budget\népuisé",color=TC,fontweight="bold",va="center",fontsize=11)
    box(ax,.35,.4,5.0,1.15,fc=G1,ec=G3); ax.text(.6,1.2,"Pipeline fixe : 1 appel au LLM",fontweight="bold",va="center"); ax.text(.6,.77,"add(5.6, 5.583)   réponse juste",fontfamily=MONO,fontsize=10,va="center")
    box(ax,5.65,.4,5.0,1.15,fc=TCL,ec=TC); ax.text(5.9,1.2,"Agent : 6 appels d'outils",fontweight="bold",va="center"); ax.text(5.9,.77,"insufficient_context   refus",fontfamily=MONO,fontsize=10,va="center")
    save(fig,"agent_trace")

@figure
def tool_calls():
    p=pd.read_csv(ROOT/"blocks/04-reading/results/process_metrics.csv").set_index("group").loc["all"]; e=pd.read_csv(B3/"exploratory.csv").set_index(["group","level"])
    fig,axs=plt.subplots(1,2,figsize=(11,4.6),gridspec_kw={"width_ratios":[1.35,1]}); fig.subplots_adjust(left=.1,right=.98,top=.72,bottom=.16,wspace=.13)
    title(fig,"Les appels d'outils de l'agent, et la fin de sa boucle","À gauche, ce qu'ont rapporté ses appels d'outils (100 questions). À droite, l'exactitude selon la fin de la boucle.")
    se=p.calls_keyword_search+p.calls_semantic_search; rd=p.calls_chunk_read+p.calls_page_read; su=round(se*(1-p.search_without_new_candidate_share)); ru=round(rd*(1-p.empty_read_share)); ax=axs[0]
    for y,(u,t,a,b) in zip((1,0),((su,int(se),"font apparaître\nde nouveaux candidats","rien\nde neuf"),(ru,int(rd),"","n'ajoutent rien aux preuves"))):
        ax.barh(y,u,color=G3,height=.7); ax.barh(y,t-u,left=u,color="#D9DED6",height=.7); ax.text(u/2,y,f"{u}"+("\n"+a if a else ""),ha="center",va="center",color="white",fontweight="bold",fontsize=11); ax.text(u+(t-u)/2,y,f"{t-u}\n{b}",ha="center",va="center",fontsize=11)
    ax.text(ru/2,-.42,"utiles",ha="center",va="top",fontsize=11,color=G4,fontweight="bold"); ax.set_yticks([1,0],[f"{int(se)}\nrecherches",f"{int(rd)}\nlectures"],color=INK,fontsize=12); ax.set_xticks([]); ax.set_ylim(-.6,1.5); ax.spines[["left","bottom"]].set_visible(False)
    ax=axs[1]
    for i,l in enumerate(("done","tool_budget")):
        r=e.loc[("agent_stop",l)]
        for o,v,c,n in ((-.19,r.fixed_exec_accuracy,G4,"pipeline fixe"),(.19,r.agentic_exec_accuracy,AM,"agent")): ax.bar(i+o,v,width=.35,color=c,label=n if i==0 else None); ax.text(i+o,v+.008,fr(v,2),ha="center",fontweight="bold")
    ax.set_xticks([0,1],["l'agent s'arrête seul\n(71 questions)","budget épuisé\n(29 questions)"],color=INK); ax.set_yticks([]); ax.set_ylim(0,.5); ax.spines["left"].set_visible(False); ax.legend(ncol=2,loc="upper left",fontsize=11)
    save(fig,"tool_calls")

@figure
def signal():
    fig,axs=plt.subplots(1,2,figsize=(11,3.9),sharey=True); fig.subplots_adjust(left=.13,right=.97,top=.66,bottom=.13,wspace=.1)
    title(fig,"Un signal d'escalade utile sépare le juste du faux","À gauche, un signal idéal (illustration). À droite, le contrôle d'ancrage mesuré sur 95 réponses du pipeline fixe.")
    for ax,d,t in zip(axs,([(27,18),(1,49)],[(14,31),(14,36)]),("Signal idéal (fictif)","Contrôle d'ancrage (mesuré)")):
        for y,(a,b) in zip((1,0),d):
            ax.barh(y,a,color=G3,height=.6); ax.barh(y,b,left=a,color="#E3A48D",height=.6); ax.text(a+b+1,y,f"{round(a/(a+b)*100)} % justes",va="center",fontweight="bold")
            if a>3: ax.text(a/2,y,a,ha="center",va="center",color="white",fontweight="bold")
            ax.text(a+b/2,y,b,ha="center",va="center",fontweight="bold")
        ax.set_title(t,loc="left",fontweight="bold",fontsize=12.5); ax.set_xticks([]); ax.set_xlim(0,70); ax.spines[["left","bottom"]].set_visible(False)
    axs[0].set_yticks([1,0],["silencieux :\non garde","déclenché :\non escalade"],color=INK)
    fig.legend([Rectangle((0,0),1,1,fc=c) for c in (G3,"#E3A48D")],["réponse juste","réponse fausse"],loc="lower center",ncol=2,fontsize=11,handlelength=1,handleheight=1)
    save(fig,"signal")

@figure
def systems():
    fig,ax=canvas(11,5.6); title(fig,"Quatre façons de passer des chunks à la réponse","Même générateur partout. Seul change ce qu'on lui donne à lire.")
    def b(x,y,w,t,fc,ec,c=INK,fw="normal"): box(ax,x,y-.32,w,.64,fc=fc,ec=ec); ax.text(x+w/2,y,t,ha="center",va="center",color=c,fontsize=11,fontweight=fw)
    Y=[4.3,3.3,2.2,.95]
    for y,n in zip(Y,("Oracle","Pipeline fixe","Agent","Cascade")): ax.text(.35,y,n,fontweight="bold",fontsize=13,va="center")
    b(2.2,Y[0],2.2,"bons chunks","#EDF1EA",GR); b(8.75,Y[0],1.9,"réponse",G4,G4,"white","bold"); arrow(ax,(4.45,Y[0]),(8.7,Y[0])); ax.text(6.55,Y[0]+.1,"environ 260 tokens",ha="center",va="bottom",fontsize=10,color=INK2)
    b(2.2,Y[1],2.2,"top 10",G1,G3); b(8.75,Y[1],1.9,"réponse",G4,G4,"white","bold"); arrow(ax,(4.45,Y[1]),(8.7,Y[1])); ax.text(6.55,Y[1]+.1,"une lecture, environ 2 500 tokens",ha="center",va="bottom",fontsize=10,color=INK2)
    b(2.2,Y[2],2.2,"top 10",G1,G3); b(5.3,Y[2],2.5,"cherche, lit, juge",AML,AM); b(8.75,Y[2],1.9,"réponse ou refus",G4,G4,"white","bold"); arrow(ax,(4.45,Y[2]),(5.25,Y[2])); arrow(ax,(7.85,Y[2]),(8.7,Y[2]))
    arrow(ax,(7.3,Y[2]+.34),(5.8,Y[2]+.34),c=AM,connectionstyle="arc3,rad=.45"); ax.text(7.45,Y[2]+.45,"6 appels au plus",fontsize=10,color=INK2,va="center")
    b(2.2,Y[3],2.2,"réponse du fixe",G1,G3); b(5.3,Y[3],2.5,"douteuse ?","white",TC,TC,"bold"); arrow(ax,(4.45,Y[3]),(5.25,Y[3]))
    b(8.75,Y[3]+.38,1.9,"agent",AML,AM); b(8.75,Y[3]-.38,1.9,"on la garde",G4,G4,"white","bold"); arrow(ax,(7.85,Y[3]+.08),(8.7,Y[3]+.38)); arrow(ax,(7.85,Y[3]-.08),(8.7,Y[3]-.38)); ax.text(8.2,Y[3]+.42,"oui",fontsize=10,ha="center",color=INK2); ax.text(8.2,Y[3]-.5,"non",fontsize=10,ha="center",color=INK2)
    save(fig,"systems")

@figure
def funnel():
    fig,ax=canvas(11,4.3); title(fig,"Le pipeline complet : un tri large et rapide, puis un tri fin et lent","Découpage naïf. Latences médianes mesurées sur la recherche seule.")
    X=[.35,3.15,5.95,8.75]; H=[2.5,1.7,1.05,.62]; C=[G1,G2,G3,G4]; N=["1 702 chunks","top 50","top 10","le LLM lit"]; D=["dans l'index","candidats","chunks","environ 2 500 tokens"]
    for i in range(4):
        y=1.95-H[i]/2; box(ax,X[i],y,1.9,H[i],fc=C[i],ec="none"); t="white" if i>1 else INK
        if i<3: ax.text(X[i]+.95,1.95+.13,N[i],ha="center",va="center",fontweight="bold",fontsize=14,color=t); ax.text(X[i]+.95,1.95-.2,D[i],ha="center",va="center",fontsize=10.5,color=t)
        else: ax.text(X[i]+.95,1.95,N[i],ha="center",va="center",fontweight="bold",fontsize=14,color=t); ax.text(X[i]+.95,1.42,D[i],ha="center",va="center",fontsize=10.5,color=INK2)
    for i,(a,b) in enumerate((("dense + BM25\n+ fusion RRF","9 ms"),("reranker\n(50 lectures)","+ 345 ms"),("prompt",""))):
        x=X[i]+1.95; arrow(ax,(x,1.95),(x+.8,1.95)); ax.text(x+.42,2.12,a,ha="center",va="bottom",fontsize=8,linespacing=1.15); ax.text(x+.42,1.78,b,ha="center",va="top",fontsize=10,color=TC,fontweight="bold")
    ax.text(.35,.3,"Un chunk absent du top 50 est perdu : le reranker ne peut que réordonner ce qu'on lui donne.",fontsize=11,color=INK2,va="center")
    save(fig,"funnel")

@figure
def layer_economics():
    d=pd.read_csv(B3/"layer_economics.csv"); fig,axs=plt.subplots(1,2,figsize=(11,4.3),sharey=True); fig.subplots_adjust(left=.19,right=.97,top=.7,bottom=.06,wspace=.08)
    title(fig,"Ce que chaque couche rapporte, et ce qu'elle fait attendre","Recherche : 1 147 questions, points de pass_all@10. Agent : 100 questions, points d'exactitude.")
    n=["+ BM25 (hybride)","+ reranker","+ contexte","+ boucle d'agent"]
    for i,x in d.iterrows():
        g=x.gain_points; axs[0].barh(-i,g,color=G3 if g>0 else TC,height=.58); axs[0].text(g+(.4 if g>0 else -.4),-i,("+" if g>0 else "−")+fr(abs(g),1)+" pts",va="center",ha="left" if g>0 else "right",fontweight="bold")
        m=x.latency_p50_ms_added; axs[1].barh(-i,np.log10(m)+.15,color=AM,height=.58); axs[1].text(np.log10(m)+.2,-i,f"+{fr(m/1000,1)} s" if m>1000 else f"+{m:.0f} ms",va="center",fontweight="bold")
    axs[0].axvline(0,color=INK,lw=1.1); axs[0].set_xlim(-20,18); axs[1].set_xlim(0,4.7); axs[0].set_yticks([0,-1,-2,-3],n,color=INK)
    for a,t in zip(axs,("Gain (non significatif pour l'agent)","Latence médiane ajoutée (échelle log)")): a.set_xticks([]); a.spines[["left","bottom"]].set_visible(False); a.set_title(t,loc="left",fontsize=12.5,fontweight="bold")
    save(fig,"layer_economics")

for n in ([a for a in sys.argv[1:] if a!="--en"] or F): F[n]()
for m in dict.fromkeys(MISSING): print("non traduit :",m)
