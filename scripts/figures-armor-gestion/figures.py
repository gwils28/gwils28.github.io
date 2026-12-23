"""Figures de la fiche Labo Armor Gestion, tracées depuis les résultats du dépôt, en français et en anglais.

Usage, depuis un dossier de travail où gwils28/contextual-retrieval est cloné sous le nom « l2 » :
    mkdir figs2 && python figures.py [nom_de_figure ...]     (matplotlib, pandas)
Chaque figure sort en deux PNG dans figs2/ (nom.png et nom-en.png), à convertir en WebP pour la fiche.
"""
import json, sys, glob
from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, pandas as pd
from matplotlib import font_manager as fm
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle
OUT=Path("figs2"); POC=Path("l2/deliverable-2-armor-gestion/results/evaluation"); FULL=Path("l2/armor-gestion/results/evaluation")
BG,INK,INK2,GRID="#FBFCFA","#181D16","#5B6656","#E1E6DE"
G1,G2,G3,G4="#E4F2DE","#9FD18A","#54A630","#2E6218"
AM,AML,TC,TCL,GR,GRL="#E59A12","#FBE5B6","#C4552D","#F6DACE","#B5BEB1","#EDF1EA"
for p in glob.glob("/usr/share/fonts/truetype/gfonts/nunito-sans/*.ttf")+glob.glob(str(Path.home()/".local/share/fonts/IBMPlexMono-*.ttf")): fm.fontManager.addfont(p)
MONO=["IBM Plex Mono","DejaVu Sans Mono"]
plt.rcParams.update({"font.family":["Nunito Sans","DejaVu Sans"],"font.size":13,"figure.facecolor":BG,"axes.facecolor":BG,"text.color":INK,
 "axes.edgecolor":GRID,"axes.spines.top":False,"axes.spines.right":False,"xtick.color":INK2,"ytick.color":INK2,"xtick.major.size":0,"ytick.major.size":0,"legend.frameon":False})
LANG="fr"; F={}
def T(fr,en): return fr if LANG=="fr" else en
def num(x,n=2): s=f"{x:.{n}f}"; return s.replace(".",",") if LANG=="fr" else s
def figure(f): F[f.__name__]=f; return f
def canvas(w,h,t,s):
    fig=plt.figure(figsize=(w,h)); ax=fig.add_axes([0,0,1,1]); ax.set_xlim(0,w); ax.set_ylim(0,h); ax.axis("off"); head(fig,t,s); return fig,ax
def head(fig,t,s):
    h=fig.get_figheight(); fig.text(.03,1-.18/h,t,fontsize=18.5,fontweight="bold",va="top"); fig.text(.03,1-.62/h,s,fontsize=12.5,color=INK2,va="top")
def box(ax,x,y,w,h,fc="white",ec=GRID,lw=1.5,r=.09): ax.add_patch(FancyBboxPatch((x+r,y+r),w-2*r,h-2*r,boxstyle=f"round,pad={r},rounding_size={r}",fc=fc,ec=ec,lw=lw))
def arrow(ax,a,b,c=INK2,**k): ax.add_patch(FancyArrowPatch(a,b,arrowstyle="-|>",mutation_scale=15,color=c,lw=1.8,shrinkA=0,shrinkB=0,**k))
def save(fig,n): fig.savefig(OUT/f"{n}{'' if LANG=='fr' else '-en'}.png",dpi=160); plt.close(fig)

@figure
def cases():
    fig,ax=canvas(11,6.9,T("Trois réponses réelles face au garde-fou","Three real answers facing the guardrail"),
        T("Il vérifie d'où vient chaque nombre. Il ne sait pas si c'est le bon.","It checks where each number comes from. It cannot tell whether it is the right one."))
    C=[(T("Bon nombre, mauvaise adresse","Right number, wrong address"),"Comcast 2015",T("Part du réseau câblé dans\nles investissements de 2014 ?","Share of cable distribution\nin 2014 capital spending?"),
        "2047 / 6154",[("2047",T("cité : chunk 2","cited: chunk 2"),T("écrit : chunk 1","written: chunk 1"),AM),("6154",T("cité : chunk 2","cited: chunk 2"),T("écrit : chunk 1","written: chunk 1"),AM)],
        T("Re-cité, puis servi","Re-cited, then served"),T("33 % : juste","33%: right"),G3,G1),
       (T("Nombre sans adresse","Number with no address"),"Comcast 2008",T("Part de l'infrastructure dans\nles investissements de 2008 ?","Share of infrastructure\nin 2008 capital spending?"),
        "1024 / 5545 × 100",[("1024",T("re-cité au bon chunk","re-cited to the right chunk"),"",G3),("100",T("écrit dans aucun chunk","written in no chunk"),"",TC)],
        T("Refusé","Refused"),T("18,5 % : juste, mais refusé","18.5%: right, but refused"),AM,AML),
       (T("Bonne adresse, mauvais nombre","Right address, wrong number"),"Republic Services 2015",T("Trésorerie bloquée / provision\npour créances, fin 2015 ?","Restricted cash / allowance for\ndoubtful accounts, end of 2015?"),
        "100.3 / 38.9",[("100.3",T("trouvé dans son chunk","found in its chunk"),"",G3),("38.9",T("trouvé... au début de 2015","found... at the start of 2015"),T("fin 2015 : 46.7","end of 2015: 46.7"),TC)],
        T("Servi","Served"),T("2,58 au lieu de 2,15 : faux","2.58 instead of 2.15: wrong"),TC,TCL)]
    for i,(t,co,q,p,ops,v,res,c,cl) in enumerate(C):
        x=.33+i*3.5; w=3.34; box(ax,x,.35,w,5.35)
        ax.text(x+.2,5.4,t,fontsize=13.5,fontweight="bold",va="center"); ax.text(x+.2,5.08,co,fontsize=11.5,color=INK2,va="center")
        ax.text(x+.2,4.5,q,fontsize=12,va="center",linespacing=1.35)
        box(ax,x+.2,3.45,w-.4,.55,fc=GRL,ec=GRL); ax.text(x+w/2,3.72,p,fontsize=13,family=MONO,ha="center",va="center")
        for j,(n,a,b,cc) in enumerate(ops):
            y=2.98-j*.72; ax.add_patch(plt.Circle((x+.32,y),.075,fc=cc,ec="none")); ax.text(x+.5,y,n,fontsize=12,family=MONO,va="center",fontweight="bold")
            ax.text(x+1.15,y,a,fontsize=11,color=INK2,va="center")
            if b: ax.text(x+1.15,y-.27,b,fontsize=11,color=cc if cc!=AM else "#9A6200",va="center",fontweight="bold")
        box(ax,x+.2,.55,w-.4,.98,fc=cl,ec=c); ax.text(x+w/2,1.23,v,fontsize=13,fontweight="bold",ha="center",va="center"); ax.text(x+w/2,.86,res,fontsize=11.5,ha="center",va="center")
    save(fig,"cases")

@figure
def gate():
    fig,ax=canvas(11,5.2,T("Le garde-fou : vérifier, re-citer, sinon refuser","The guardrail: check, re-cite, otherwise refuse"),
        T("Aucune étape n'appelle un LLM. Compte sur les 100 mêmes questions, avec chaque générateur.","No step calls an LLM. Counts on the same 100 questions, with each generator."))
    def b(x,y,w,t,s,fc,ec,c=INK,h=.95): box(ax,x,y-h/2,w,h,fc,ec); ax.text(x+w/2,y+(.16 if s else 0),t,ha="center",va="center",fontsize=13,fontweight="bold",color=c); s and ax.text(x+w/2,y-.2,s,ha="center",va="center",fontsize=10.8,color=c)
    y=3.4
    b(.33,y,2.1,T("Réponse","Answer"),T("un calcul sourcé","a sourced calculation"),"white",GR)
    b(3.15,y,2.35,T("1. Vérifier","1. Check"),T("le nombre est-il\u00a0là ?","is the number there?"),G1,G3); b(6.2,y,2.35,T("2. Re-citer","2. Re-cite"),T("est-il ailleurs ?","is it elsewhere?"),AML,AM); b(9.05,y,1.62,T("3. Refuser","3. Refuse"),T("à l'analyste","to the analyst"),TCL,TC)
    arrow(ax,(2.48,y),(3.1,y)); arrow(ax,(5.55,y),(6.15,y)); arrow(ax,(8.6,y),(9.0,y))
    ax.text(5.85,y+.2,T("non","no"),ha="center",fontsize=11,color=INK2); ax.text(8.8,y+.2,T("non","no"),ha="center",fontsize=11,color=INK2)
    for x,c in ((4.32,G3),(7.37,AM)): arrow(ax,(x,y-.52),(x,2.37),c=c); ax.text(x+.12,2.65,T("oui : servie","yes: served"),fontsize=11,color=INK2,va="center")
    rows=[(T("Modèle local, 7B","Local model, 7B"),("49","34","13"),T("4 refus du modèle lui-même","4 refusals by the model itself")),("Claude Sonnet 5.5",("93","1","1"),T("4 refus du modèle, 1 invalide","4 model refusals, 1 invalid"))]
    for j,(n,v,s) in enumerate(rows):
        yy=1.8-j*1.05; box(ax,.33,yy-.45,10.34,.9,fc="white"); ax.text(.55,yy+.13,n,fontsize=13,fontweight="bold",va="center"); ax.text(.55,yy-.19,s,fontsize=10.5,color=INK2,va="center")
        for x,k,c in zip((4.32,7.37,9.86),v,(G4,"#9A6200",TC)): ax.text(x,yy,k,fontsize=24,fontweight="bold",color=c,ha="center",va="center")
    save(fig,"gate")

def outcome(r): return "ref" if r.refusal_model or r.refusal_guardrail else "ok" if r.correct else "ko" if r.wrong_answer else "inv"
@figure
def variants():
    p=pd.read_csv(POC/"per_question.csv"); p["o"]=p.apply(outcome,axis=1); s=pd.read_csv(POC/"summary.csv").set_index(["run","system"])
    fig,axs=plt.subplots(1,2,figsize=(11,5.5)); fig.subplots_adjust(left=.19,right=.97,top=.73,bottom=.17,wspace=.12)
    head(fig,T("Ce que coûte le garde-fou, selon le générateur","What the guardrail costs, depending on the generator"),T("Sort de 100 questions. À droite des barres : réponses servies avec un nombre non sourcé.","Outcome of 100 questions. Right of the bars: answers served with an unsourced number."))
    V=[("fixed",T("sans garde-fou","no guardrail")),("gate_refuse",T("vérifier, refuser","check, refuse")),("gate_recite",T("+ re-citer","+ re-cite")),("gate_full",T("+ régénérer","+ regenerate"))]
    K=[("ok",G3,"white",T("juste","right")),("ko",TC,"white",T("fausse","wrong")),("inv",GR,INK,T("calcul invalide","invalid calculation")),("ref",AML,INK,T("refusée","refused"))]
    for ax,run,t in zip(axs,("qwen","sonnet-low"),(T("Modèle local, 7B","Local model, 7B"),"Claude Sonnet 5.5")):
        ax.set_title(t,loc="left",fontsize=14,fontweight="bold",pad=9)
        for i,(v,_) in enumerate(V):
            c=p[p.arm==f"{run}/{v}"].o.value_counts(); x=0
            for k,col,tc,_l in K:
                n=int(c.get(k,0)); ax.barh(i,n,left=x,color=col,height=.62,edgecolor=BG,lw=1.2)
                if n>=4: ax.text(x+n/2,i,n,ha="center",va="center",color=tc,fontweight="bold",fontsize=12)
                x+=n
            u=round(100*s.loc[(run,v),"unsourced_served_rate"]); ax.text(103,i,u,va="center",fontsize=15,fontweight="bold",color=TC if u else G4)
        ax.set_xlim(0,114); ax.set_ylim(3.5,-.55); ax.set_xticks([]); ax.spines[["bottom","left"]].set_visible(False)
        ax.set_yticks(range(4),[l for _,l in V] if run=="qwen" else [],fontsize=13,color=INK)
    fig.legend([Rectangle((0,0),1,1,color=c) for _,c,_,_ in K],[l for *_,l in K],loc="lower center",ncol=4,bbox_to_anchor=(.55,.02),fontsize=12.5,handlelength=1,handleheight=1)
    save(fig,"variants")

def squares(ax,x0,y0,groups,cols,s=.27,g=.06):
    k=0
    for n,c in groups:
        for _ in range(n): ax.add_patch(FancyBboxPatch((x0+(k%cols)*(s+g)+.03,y0-(k//cols)*(s+g)-s+.03),s-.06,s-.06,boxstyle="round,pad=.03,rounding_size=.05",fc=c,ec="none")); k+=1
@figure
def generators():
    p=pd.read_csv(POC/"per_question.csv"); a,b=(p[p.arm==f"{r}/gate_recite"].set_index("qid").correct.astype(bool) for r in ("qwen","sonnet-low"))
    n=[int((a&b).sum()),int((~a&b).sum()),int((a&~b).sum()),int((~a&~b).sum())]
    fig,ax=canvas(11,4.7,T("Changer de générateur, à recherche égale","Changing the generator, same retrieval"),T("Les 100 mêmes questions, les mêmes passages, le même prompt, le même garde-fou. Un carré par question.","The same 100 questions, passages, prompt and guardrail. One square per question."))
    C=[G4,G3,AM,"#E2A48E"]; squares(ax,.4,3.55,list(zip(n,C)),20)
    L=[T("justes avec les deux","right with both"),T("seulement avec Sonnet","only with Sonnet"),T("seulement avec le 7B","only with the 7B"),T("aucun des deux","with neither")]
    for i in range(4): y=3.35-i*.5; box(ax,7.5,y-.16,.32,.32,fc=C[i],ec=C[i],r=.05); ax.text(8.55,y,n[i],fontsize=19,fontweight="bold",ha="right",va="center"); ax.text(8.75,y,L[i],fontsize=12.5,va="center")
    ax.text(.4,.95,T(f"Modèle local : {n[0]+n[2]} justes sur 100",f"Local model: {n[0]+n[2]} right out of 100"),fontsize=14,fontweight="bold"); ax.text(.4,.52,T("environ 1 $ pour 1 000 questions","about $1 per 1,000 questions"),fontsize=12.5,color=INK2)
    ax.text(5.5,.95,T(f"Sonnet : {n[0]+n[1]} justes sur 100",f"Sonnet: {n[0]+n[1]} right out of 100"),fontsize=14,fontweight="bold",color=G4); ax.text(5.5,.52,T("environ 14 $ pour 1 000 questions","about $14 per 1,000 questions"),fontsize=12.5,color=INK2)
    save(fig,"generators")

@figure
def architecture():
    fig,ax=canvas(11,6.3,T("La chaîne, du rapport PDF au chiffre cité","The chain, from the PDF report to the cited number"),T("20 rapports annuels complets : 5 486 pages, 4 220 tableaux, 21 767 chunks","20 complete annual reports: 5,486 pages, 4,220 tables, 21,767 chunks"))
    def b(x,y,w,t,s,fc="white",ec=GR,c=INK): box(ax,x,y-.5,w,1.0,fc,ec); ax.text(x+w/2,y+.17,t,ha="center",va="center",fontsize=12.8,fontweight="bold",color=c); ax.text(x+w/2,y-.2,s,ha="center",va="center",fontsize=10.5,color=c)
    def lane(y,t,h): box(ax,.25,y-h/2,10.5,h,fc=GRL,ec=GRL); ax.text(.45,y+h/2-.24,t,fontsize=12,color=INK2,fontweight="bold",va="center")
    lane(4.25,T("Une fois par rapport","Once per report"),1.75); lane(1.66,T("À chaque question","For each question"),2.86)
    y=4.08; X=[.45,3.05,5.65,8.25]; w=2.2
    for x,(t,s) in zip(X,[(T("PDF","PDF"),"SEC EDGAR"),("Docling",T("texte et tableaux","text and tables")),("Chunks",T("200 tokens + en-tête","200 tokens + header")),(T("Deux index","Two indexes"),"pgvector, OpenSearch")]): b(x,y,w,t,s,G1,G3)
    for x in X[:3]: arrow(ax,(x+w+.05,y),(x+w+.36,y))
    y=2.15
    for x,(t,s) in zip(X,[(T("Question","Question"),"POST /ask"),(T("Recherche hybride","Hybrid search"),T("150 candidats","150 candidates")),("Reranker",T("20 chunks gardés","20 chunks kept")),(T("Générateur","Generator"),T("écrit le calcul","writes the calculation"))]): b(x,y,w,t,s,"white",G3)
    for x in X[:3]: arrow(ax,(x+w+.05,y),(x+w+.36,y))
    y2=.88
    b(8.25,y2,w,T("Garde-fou","Guardrail"),T("vérifie, re-cite","checks, re-cites"),AML,AM); b(5.65,y2,w,T("Calcul","Calculation"),T("exécuté par du code","run by code"),"white",G3); b(.45,y2,4.8,T("Réponse et cellules citées, ou refus","Answer and cited cells, or refusal"),T("un brouillon sourcé, à relire par l'analyste","a sourced draft, for the analyst to review"),G4,G4,"white")
    arrow(ax,(9.35,1.62),(9.35,1.42)); arrow(ax,(8.2,y2),(7.9,y2)); arrow(ax,(5.6,y2),(5.3,y2))
    arrow(ax,(9.9,3.54),(4.6,2.7),c=GR,connectionstyle="arc3,rad=0")
    save(fig,"architecture")

@figure
def chunking():
    d=pd.read_csv(FULL/"intervals.csv"); fig,ax=plt.subplots(figsize=(11,5.4)); fig.subplots_adjust(left=.07,right=.75,top=.8,bottom=.14)
    head(fig,T("Retrouver toutes les preuves dans 5 486 pages","Finding all the evidence in 5,486 pages"),T("Part des 145 questions dont toutes les preuves sont dans les k premiers chunks, intervalles à 95 %","Share of the 145 questions with all their evidence in the first k chunks, 95% intervals"))
    for s,c,l,dx in (("naive",G4,T("découpage naïf","naive chunking"),-.06),("table_aware",AM,T("un groupe de lignes\npar chunk","one group of rows\nper chunk"),.06)):
        r=[d[(d.system==f"{s}/pooled/hybrid_rrf_rerank")&(d.metric==f"pass_all@{k}")].iloc[0] for k in (5,10,20)]; x=[i+dx for i in range(3)]; m=[q["mean"] for q in r]
        ax.errorbar(x,m,yerr=[[q["mean"]-q.low for q in r],[q.high-q["mean"] for q in r]],color=c,lw=2.8,marker="o",ms=9,capsize=5,elinewidth=1.5)
        for i,(xi,v) in enumerate(zip(x,m)):
            up=dx<0 and i!=1  # à k = 10, la valeur passe sous la courbe pour laisser la place à l'objectif
            ax.text(xi+(-.05 if up else .03),v+.012 if up else v-.014,num(v),ha="right" if up else "left",va="bottom" if up else "top",color=c if c!=AM else "#9A6200",fontweight="bold")
        ax.text(2.27,m[2],l,color=c if c!=AM else "#9A6200",fontweight="bold",va="center",fontsize=13)
    ax.plot([.8,1.08],[.8,.8],color=TC,lw=2.2,ls="--"); ax.text(.78,.8,T("objectif à k = 10 : 0,80","target at k = 10: 0.80"),color=TC,ha="right",va="center",fontsize=12.5,fontweight="bold")
    ax.set_xlim(-.35,2.12); ax.set_ylim(.4,.94); ax.set_xticks(range(3),["k = 5","k = 10","k = 20"],fontsize=13,color=INK); t=[.4,.5,.6,.7,.8,.9]; ax.set_yticks(t,[num(v,1) for v in t]); ax.grid(axis="y",color=GRID); ax.set_axisbelow(True); ax.spines["left"].set_visible(False)
    save(fig,"chunking")

@figure
def outcomes():
    R=[json.loads(l) for l in open(FULL/"generation/naive/fixed.jsonl")]
    def o(r): return "ok" if r["correct"] else "ko" if r["wrong_answer"] else "ref" if r["refusal"] or r["status"]=="insufficient_context" else "inv"
    fig,ax=canvas(11,5.2,T("Sur les rapports complets : où finissent les 145 questions","On full reports: where the 145 questions end up"),T("Un carré par question, pipeline fixe avec Sonnet et garde-fou","One square per question, fixed pipeline with Sonnet and guardrail"))
    K=[("ok",G3,T("justes","right")),("ko",TC,T("fausses, mais sourcées","wrong, but sourced")),("ref",AM,T("refusées","refused")),("inv",GR,T("calculs invalides","invalid calculations"))]
    for x,full,cols,t,s in ((.4,1,17,T("Toutes les preuves retrouvées","All the evidence found"),T("la recherche a fait son travail","retrieval did its job")),(6.6,0,14,T("Preuves incomplètes","Incomplete evidence"),T("il manque au moins un fait","at least one fact is missing"))):
        c={k:sum(1 for r in R if r["pass_all_ctx"]==full and o(r)==k) for k,*_ in K}; n=sum(c.values())
        ax.text(x,4.1,f"{t} : {n}" if LANG=="fr" else f"{t}: {n}",fontsize=14,fontweight="bold",va="center"); ax.text(x,3.78,s,fontsize=11.5,color=INK2,va="center")
        squares(ax,x,3.5,[(c[k],col) for k,col,_ in K],cols if full else 9)
        for i,(k,col,l) in enumerate([q for q in K if c[q[0]]]): 
            xx=x+(i%2)*(2.1 if full else 1.7); yy=.8-(i//2)*.4 if full else 2.1-i*.42; xx=xx if full else x
            box(ax,xx,yy-.12,.24,.24,fc=col,ec=col,r=.04); ax.text(xx+.36,yy,f"{c[k]} {l}",fontsize=12.5,va="center")
    save(fig,"outcomes")

if __name__=="__main__":
    for LANG in ("fr","en"):
        for n in (sys.argv[1:] or F): F[n]()
