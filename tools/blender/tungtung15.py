# E15: Tung Tung Sahur (drewniany pień z twarzą i kijem) → wynik/tungtung15.glb + wynik/tungtung.png. Węzły jak w memes15.py, dodatkowo „keule” w prawej dłoni.
import os
_q = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "tiere14.py"), encoding="utf-8").read()
assert _q.rstrip().endswith("\nmain()"); exec(compile(_q.rstrip()[:-6], "tiere14.py", "exec"))
_rura = rura
def rura(n, pts, rad, f, *a, **k):   # jak w tiere14, ale kolor może być funkcją (d, p) jak w ell
    o = len(NODES[n]["v"]); _rura(n, pts, rad, "#ffffff" if callable(f) else f, *a, **k)
    if callable(f): NODES[n]["c"][o:] = [f(p, p) for p in NODES[n]["v"][o:]]
H1,H2,H3="#a75628","#592711","#d78948"
def maser(d,p):
    a=math.atan2(p.x,p.z)
    drift=.038*math.sin(5.1*p.y+3*a)+.009*math.sin(14*p.y+7*a)
    u=a+drift
    ring=.5+.24*math.sin(16*u)+.15*math.sin(31*u+1.4)+.09*math.sin(73*u+3.1)
    shade=(.5+.5*math.sin(92*u+math.sin(18*p.y)))**9
    return misch(misch(lin(H1),lin(H3),ring),lin(H2),.12+.34*shade+.09*hsh(int(p.y*137),int(a*82)))
def pien():
    N=180
    P=[(.442,.055),(.453,.13),(.476,.178),(.51,.207),(.57,.222),(.72,.224),(.94,.222),(1.2,.221),(1.34,.218),(1.386,.212),(1.404,.198),(1.418,.139),(1.424,.055)]
    Q=[]
    for (a,r),(b,s) in zip(P,P[1:]):
        n=max(1,int((b-a+abs(s-r))/.009))
        Q.extend((a+(b-a)*i/n,r+(s-r)*i/n) for i in range(n))
    Q.append(P[-1])
    v=[];col=[]
    for y,r in Q:
        for i in range(N):
            a=2*PI*i/N; x=r*math.sin(a); z=r*math.cos(a)
            def G(cx,cy,w,h):return math.exp(-((abs(x)-cx)/w)**2-((y-cy)/h)**2)
            face=.042*G(.121,.985,.069,.073)+.027*G(.055,.833,.12,.079)+.018*G(.1,1.235,.11,.053)-.033*G(.109,1.111,.08,.085)
            vtx=V((x,y,z+max(0,math.cos(a))**2*face+.0013*math.sin(47*a+2*math.cos(y*7))))
            cc=maser(vtx,vtx)
            if z>0: cc=misch(cc,lin("#471e10"),.52*G(.112,1.106,.084,.093)+.18*G(.154,.938,.023,.052))
            v.append(vtx);col.append(cc)
    M=len(Q)
    add("koerper",v,[[j*N+i,j*N+(i+1)%N,(j+1)*N+(i+1)%N,(j+1)*N+i] for j in range(M-1) for i in range(N)]+[list(range(N))[::-1],[(M-1)*N+i for i in range(N)]],col,"stoff")

def tung():
    node("koerper",(0,.462,0)); node("mund",(0,.925,.252),"koerper")
    for name,e in (("l",1),("r",-1)):
        node("arm_"+name,(.201*e,.935,0),"koerper")
        node("bein_"+name,(.096*e,.485,0))
        node("lid_"+name,(.106*e,1.115,.21),"koerper")
        node("braue_"+name,(.108*e,1.235,.211),"koerper")
    node("keule",(-.327,.478,.128),"arm_r")
    pien()
    for e in (-1,1):
        t="l" if e>0 else "r"
        # Powieki otaczają gałki, źrenice patrzą lekko ku osi twarzy.
        eye=.106*e
        ell("koerper",(eye,1.115,.191),(.101,.113,.083),"#6d3119","stoff",36,22)
        ell("koerper",(eye,1.113,.2),(.092,.099,.085),"#ffeed1","oko",40,28)
        ell("koerper",(.097*e,1.114,.264),(.062,.066,.032),lambda d,p:misch(lin("#1d100b"),lin("#8e5126"),.45+.22*math.sin(31*math.atan2(d.y,d.x))-.25*d.y),"oko",40,26)
        ell("koerper",(.096*e,1.117,.283),(.047,.05,.019),"#100b09","oko",32,18)
        ell("koerper",(.096*e-.018,1.146,.298),(.011,.013,.005),"#fffbed","glanz",14,10)
        ell("koerper",(.096*e+.016,1.095,.302),(.005,.005,.003),"#f3d9b2","glanz",10,8)
        ell("lid_"+t,(eye,1.115,.21),(.101,.11,.099),maser,"stoff",24,20)
        a=[i/18 for i in range(19)]
        rura("braue_"+t,[(e*(.015+.181*u),1.227+.039*math.sin(u*PI)-.015*u,.23-.089*u*u) for u in a],[.008+.015*math.sin(u*PI)**.6 for u in a],"#422017","stoff",14)
        rura("koerper",[(eye+.089*math.cos(PI*u),1.111-.098*math.sin(PI*u),.223+.012*math.sin(PI*u)) for u in a],.007,"#ac602f","stoff",10)
    ell("koerper",(0,1.028,.24),(.041,.092,.047),maser,"stoff",28,20)
    ell("koerper",(0,.981,.271),(.057,.041,.045),maser,"stoff",32,22)
    for e in [-1,1]:
        ell("koerper",(e*.036,.973,.278),(.029,.024,.021),"#a7582a","stoff",20,14)
        ell("koerper",(e*.031,.963,.296),(.012,.008,.007),"#502419","stoff",14,9)
    # Jeden łuk uśmiechu, bez kwadratowej szczęki.
    v=[]; c=[]; faces=[]; U=[i/40*2-1 for i in range(41)]
    def smile(u):return .879+.06*u*u
    for i,u in enumerate(U):
        z=.257-.055*u*u
        for sign in (-1,1):
            v.append(V((.156*u,smile(u)+sign*.034*(1-u*u),z)))
            c.append(lin("#341611"))
        if i:faces.append((2*i-2,2*i,2*i+1,2*i-1))
    add("mund",v,faces,c,"stoff")
    for i in range(-5,6):
        x=i*.023; u=x/.156
        ell("mund",(x,smile(u)+.011*(1-u*u),.259-.055*u*u),(.0126,.017*(1-u*u),.007),"#f5dab2","glanz",13,9,e=.6,rot=(0,.6*u,.54*u))
    for sign in (-1,1):
        rura("mund",[(.156*u,smile(u)+sign*.035*(1-u*u),.255-.054*u*u) for u in U],[.004+.005*(1-u*u) for u in U],"#72331f","stoff",10)
    for name,e in (("l",1),("r",-1)):
        a,b="arm_"+name,"bein_"+name
        rura(a,[(e*.19,.94,0),(e*.247,.91,.01),(e*.27,.816,.027),(e*.297,.694,.012),(e*.309,.62,.043),(e*.323,.527,.103),(e*.327,.489,.124)],[.035,.035,.026,.023,.029,.019,.022],maser,"stoff",18)
        ell(a,(e*.327,.47,.13),(.042,.05,.032),maser,"stoff",24,16)
        for i in range(4):
            x=e*(.293+.021*i)
            if e>0:pts=[(x,.459,.142),(x,.42+i*.002,.161),(x-.007,.392+.003*i,.148)]
            else:pts=[(x,.487,.13),(x,.476,.164),(x+.006,.454,.164),(x+.013,.447,.142)]
            rura(a,pts,[.011]*(len(pts)-1)+[.009],H1,"stoff",10)
        rura(a,[(e*.296,.49,.142),(e*.28,.463,.166),(e*.288,.443,.163)],.014,H1,"stoff",12)
        rura(b,[(e*.096,.492,0),(e*.105,.374,.018),(e*.109,.27,.03),(e*.11,.195,.011),(e*.108,.075,0)],[.042,.034,.027,.035,.022],maser,"stoff",18)
        ell(b,(e*.108,.05,.049),(.061,.049,.107),maser,"stoff",30,18)
        ell(b,(e*.108,.032,.122),(.075,.03,.067),maser,"stoff",24,16)
        for i in range(5):ell(b,(e*(.059+i*.026),.025,.18-i*.009),(.017-.001*i,.019,.031-i*.002),"#be7438","stoff",16,12)
    # Kij skierowany ku ziemi, ręka obejmuje wąski uchwyt.
    def grip(u):return (-.327-.238*u,.473-.411*u,.13+.194*u)
    rura("keule",[grip(u) for u in [-.2,-.16,-.1,.12,.36,.66,.85,.96,1]],[.036,.036,.022,.024,.035,.054,.062,.059,.044],lambda d,p:misch(lin("#68371a"),lin("#d1843f"),.45+.25*math.sin(p.x*182+p.y*54)+.18*math.sin(p.z*263+p.y*124)),"stoff",26)
    for i in range(5):
        u=-.13+.055*i
        rura("keule",[grip(u),grip(u+.041)],.0265,"#512917","stoff",14)

def licht():
    sc = bpy.context.scene; cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = "ORTHO"; cam.data.ortho_scale = 5.0; cam.location = (0, -9, 1.55); cam.rotation_euler = (math.radians(85), 0, 0)
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"]; bg.inputs["Color"].default_value = lin("#bcd6e6"); bg.inputs["Strength"].default_value = .75
    for rot, e in (((50, 0, -35), 2.6), ((65, 0, 120), 1.2)): L = bpy.data.lights.new("s", "SUN"); L.energy = e; L.angle = .2; o = bpy.data.objects.new("s", L); sc.collection.objects.link(o); o.rotation_euler = [math.radians(a) for a in rot]
    sc.render.engine = "CYCLES"; sc.cycles.samples = 24; sc.render.resolution_x, sc.render.resolution_y = 1100, 480; sc.view_settings.view_transform = "Standard"; sc.render.filepath = os.path.abspath("wynik/tungtung.png"); bpy.ops.render.render(write_still=True)
bpy.ops.wm.read_factory_settings(use_empty=True); os.makedirs("wynik", exist_ok=True); wys = [material(n, r) for n, r in MATS]
tung(); root, obj = zbuduj("tungtung15", 1.5, wys)
for o in obj:
    if "lid_" in o.name: o.scale = (.001,) * 3
for k, yaw in enumerate((0, PI / 2, PI, -PI / 4)):
    q = root if k == 0 else kopia(root, obj); q.location = (-1.8 + 1.2 * k, 0, 0); q.rotation_euler.z = yaw
licht()
