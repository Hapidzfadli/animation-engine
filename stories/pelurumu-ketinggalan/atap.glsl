// Pelurumu Ketinggalan: rooftop hotel malam. Material 150-199 (permukaan), 200-229 (menyala), 230-255 (warna & pakaian).
// Konstanta GLOW/HITS/kolam dan fungsi clock() ditulis atap.py di atas berkas ini.
void deform(inout vec3 p, inout vec3 n) {}

bool poolXZ(vec2 q) {return abs(q.x)<PX+.02 && q.y>PZ0-.02 && q.y<PZ1+.02;}
bool eyeUnder() {return eye.y<WY && poolXZ(eye.xz) && eye.y>DEEP-1.;}
float rewind() {return step(9.28,sec)*(1.-step(10.9,sec));}

float puff(vec2 p,vec2 c,vec2 r) {return length((p-c)/r);}
vec3 malam(vec3 d) {
    // Malam kota modern: cakrawala magenta dari lampu kota, zenit biru tua, bintang dan bulan.
    float h = d.y;
    vec3 c = mix(vec3(1.05,.52,.62), vec3(.42,.3,.72), smoothstep(-.02,.2,h));
    c = mix(c, vec3(.1,.14,.42), smoothstep(.16,.62,h));
    c = mix(c, vec3(.04,.06,.2), smoothstep(.55,1.,h));
    vec2 p = d.xz/max(.1,d.y)*.2;
    float cloud = min(puff(p,vec2(-.5,.22),vec2(.3,.07)), puff(p,vec2(.3,-.45),vec2(.34,.08)));
    cloud = min(cloud, puff(p,vec2(.55,.3),vec2(.2,.06)));
    cloud += .08*(noise(p*4.)-.5);
    c = mix(c, vec3(.62,.42,.72), (1.-smoothstep(.9,1.05,cloud))*smoothstep(.03,.15,h)*.55);
    vec2 sp = d.xz/max(.08,d.y)*.9;
    vec2 cell = floor(sp*40.);
    vec2 f = fract(sp*40.)-.5;
    c += vec3(.9,.92,1.1)*smoothstep(.986,1.,hash(cell))*smoothstep(.17,.0,length(f))*smoothstep(.15,.45,h);
    vec3 moon = normalize(vec3(-.5,.42,-.75));
    float md = length(d-moon);
    c += vec3(1.25,1.18,1.)*(1.-smoothstep(.028,.031,md)) + vec3(.35,.4,.7)*exp(-md*6.)*.7;
    if(h<0.) c = mix(c, vec3(.32,.18,.34), smoothstep(0.,-.2,h));
    return c;
}

// ------------------------------------------------------------------ air
float caus(vec3 p) {
    float a = noise(p.xz*.19+vec2(sec*.045,sec*.03)+p.y*.02);
    float b = noise(p.xz*.23-vec2(sec*.035,-sec*.025)-p.y*.02);
    return pow(sat(1.-abs(a-b)*4.), 5.);
}
float wave(vec2 q) {
    float h = .5*noise(q*.17+vec2(sec*.03,sec*.02)) + .25*noise(q*.41-vec2(sec*.06,0.));
    float c = clock();
    for(int i=0;i<NHIT;i++){
        vec3 H = HITS[i];
        float age = c-H.z;
        if(age<0.||age>2.6)continue;
        vec2 dq = q-H.xy;
        float r2 = dot(dq,dq);
        if(r2>64.)continue;
        float r = sqrt(r2);
        float w = r-age*3.2;
        h += .5*exp(-w*w*5.)*exp(-age*1.3)*sin(r*7.-age*15.) + .9*exp(-r2*14.)*exp(-age*9.);
    }
    return h;
}
vec3 waterN(vec2 q, float k) {
    float e = .05;
    float dx = wave(q+vec2(e,0.))-wave(q-vec2(e,0.));
    float dz = wave(q+vec2(0.,e))-wave(q-vec2(0.,e));
    return normalize(vec3(-dx*k,1.,-dz*k));
}
vec3 glints(vec3 X, vec3 r) {
    vec3 s = vec3(0.);
    for(int i=0;i<NGLOW;i++){
        vec3 d = normalize(GLOW[i].xyz-X);
        s += GLOWC[i]*pow(max(0.,dot(r,d)),260.)*2.2*GLOW[i].w;
    }
    return s;
}
// Dilihat dari atas: fragmen di bawah permukaan diwarnai air, permukaan memantulkan langit dan lampu.
vec3 dariAtas(vec3 col, vec3 p) {
    vec3 dir = normalize(p-eye);
    float s = (eye.y-WY)/max(.0001,eye.y-p.y);
    vec3 X = eye+(p-eye)*s;
    float L = length(p-X);
    col = col*exp(-L*vec3(.26,.065,.045)) + vec3(.02,.34,.62)*(1.-exp(-L*.33));
    col += vec3(.35,.62,.78)*caus(p)*exp(-L*.12)*.55;
    vec3 wn = waterN(X.xz, 1.6);
    float F = .02+.98*pow(1.-abs(dot(dir,wn)),5.);
    vec3 r = reflect(dir,wn);
    col = mix(col, malam(r)*.8, F) + glints(X,r);
    float foam = smoothstep(.85,1.4,wave(X.xz)-.4);
    return col + vec3(.85,.95,1.)*foam*.6;
}
// Dilihat dari bawah air: kabut biru, kaustik, jendela Snell di permukaan.
vec3 dariBawah(vec3 col, vec3 p, vec3 n, bool surfaceHit) {
    vec3 dir = normalize(p-eye);
    float L = length(p-eye);
    if(p.y>WY || surfaceHit){
        float s = (WY-eye.y)/max(.0001,p.y-eye.y);
        vec3 X = eye+(p-eye)*s;
        L = length(X-eye);
        vec3 wn = waterN(X.xz, 2.2);
        float cosi = dot(dir,wn);
        if(cosi<.66) col = vec3(.04,.36,.62)+vec3(.25,.45,.55)*caus(X*1.7)*.6;   // pantulan total
        else col = col*.6 + vec3(.5,.8,1.)*pow(caus(X*2.3),2.)*.45 + vec3(.1,.3,.45);
    } else {
        col += vec3(.3,.55,.68)*caus(p)*exp(-L*.08)*(.35+.65*sat(n.y*.5+.5));
    }
    float depth = sat((WY-min(p.y,WY))/5.);
    vec3 fogc = mix(vec3(.05,.42,.7), vec3(.02,.2,.45), depth);
    return col*exp(-L*vec3(.2,.05,.035)) + fogc*(1.-exp(-L*.14));
}

vec3 grade(vec3 col, float sy) {
    float rw = rewind();
    if(rw>0.){
        float l = dot(col,vec3(.299,.587,.114));
        col = mix(col, vec3(l)*vec3(.85,1.,1.25), .6);
        col *= .88+.12*sin(sy*700.+sec*40.);
        col += vec3(.06,0.,.08)*step(.93,fract(sy*6.+sec*3.));
    }
    return col;
}

vec3 langit(vec3 d) {
    vec3 c = malam(d);
    if(eyeUnder()) c = dariBawah(c, eye+d*400., vec3(0.,-1.,0.), d.y>0.);
    vec3 cv = transpose(basis)*d;
    return grade(c, cv.y/max(.01,-cv.z));
}
#define sky langit

// ------------------------------------------------------------------ cahaya
vec3 hangat(vec3 p, vec3 n) {
    vec3 sum = vec3(0.);
    for(int i=0;i<NGLOW;i++){
        vec3 d = GLOW[i].xyz-p;
        float r = length(d);
        float facing = .4+.6*max(0.,dot(n,d/r));
        sum += GLOWC[i]*GLOW[i].w*facing*(1.6/(1.+.45*r*r)+.15*exp(-r*.28));
    }
    return sum;
}
float sirene() {return smoothstep(84.6,85.0,sec);}
vec3 kedip(vec3 p, vec3 n) {
    float on = sirene();
    if(on<=0.||p.y>-15.)return vec3(0.);
    float a = .5+.5*sin(sec*12.);
    vec3 red = POLICE+vec3(-.6,2.4,0.)-p, blue = POLICE+vec3(.6,2.4,0.)-p;
    float fr = 40./(6.+dot(red,red)), fb = 40./(6.+dot(blue,blue));
    return on*(vec3(1.8,.12,.1)*a*fr*(.4+.6*max(0.,dot(n,normalize(red))))
             + vec3(.12,.35,1.9)*(1.-a)*fb*(.4+.6*max(0.,dot(n,normalize(blue)))));
}

vec3 dasar(int k, vec3 p, vec3 n) {
    if(k>=230&&k<235){
        int i=k-230;
        return i==0?vec3(.98,.22,.4):i==1?vec3(.16,.72,.98):i==2?vec3(1.,.8,.12):i==3?vec3(.3,.86,.42):vec3(.72,.36,.98);
    }
    if(k==150){
        float plank = floor(p.z*1.25);
        float g = step(.94,fract(p.z*1.25));
        vec3 w = mix(vec3(.62,.38,.22), vec3(.84,.58,.36), hash(vec2(plank,floor(p.x*.25+plank*.37))));
        return mix(w*(.92+.08*sin(p.x*9.+plank)), vec3(.16,.09,.06), g);
    }
    if(k==151){
        vec2 q = abs(n.y)>.5?p.xz:(abs(n.x)>.5?p.zy:p.xy);
        vec2 f = fract(q*2.6);
        float line = step(f.x,.07)+step(f.y,.07);
        vec3 t = mix(vec3(.08,.55,.82), vec3(.2,.74,.95), hash(floor(q*2.6)));
        if(n.y>.5 && abs(p.x)<.18) t = vec3(.03,.18,.42);         // lajur gelap di dasar
        return mix(t, vec3(.82,.95,1.), sat(line)*.75);
    }
    if(k==152) return vec3(.93,.92,.88);
    if(k==154) return vec3(.98,.97,.95);
    if(k==155) return mix(vec3(.3,.15,.08), vec3(.55,.3,.15), .5+.4*sin(p.y*3.+p.x*1.7+p.z*2.3));
    if(k==156) return vec3(.12,.125,.15);
    if(k==157) return vec3(.78,.8,.86);
    if(k==158) return vec3(1.,.76,.28);
    if(k==159) return vec3(1.,.96,.88);
    if(k==160) return vec3(.05,.05,.06);
    if(k==161) return vec3(.92,.12,.16);
    if(k==162) return mix(vec3(.12,.55,.26), vec3(.32,.78,.3), hash(floor(p.xz*2.)));
    if(k==163) return vec3(.42,.25,.13)*(.85+.15*step(.5,fract(p.y*3.)));
    if(k==164) return vec3(.2,.085,.045)*(.9+.1*sin(p.y*40.));
    if(k==165) return vec3(1.,.72,.24);
    if(k==166) return vec3(.02,.02,.03);
    if(k==167) return vec3(.0,.62,.62);
    if(k==168){
        return step(0.,sin(atan(n.z,n.x)*8.))>.5?vec3(1.,.42,.38):vec3(1.,.97,.92);
    }
    if(k==169){
        return mix(vec3(.2,.22,.36), vec3(.42,.38,.55), hash(floor(p.xz/7.)+3.));
    }
    if(k==170) return vec3(.16,.17,.22);
    if(k==171) return vec3(.97,.97,.98);
    if(k==172) return vec3(.06,.25,.78);
    if(k==173) return mix(vec3(.98,.86,.72), vec3(1.,.93,.82), step(.5,fract(floor(p.x*.5)*.5+floor(p.z*.5)*.5)));
    if(k==174) return mix(vec3(.45,.78,.88), vec3(.62,.86,.96), sat(p.y/24.));
    if(k==175) return vec3(.05,.45,.92);
    if(k==176) return vec3(.88,.96,1.);
    if(k==181) return vec3(1.,.95,.86);
    if(k==183) return vec3(.1,.07,.1);
    if(k==184) return vec3(1.,.84,.16);
    if(k==185) return vec3(.86,.97,1.);
    if(k==186) return vec3(.04,.04,.05);
    if(k==188) return vec3(.3,.55,.62);
    if(k==189) return vec3(.12,.18,.24);
    if(k==177) return vec3(1.,.42,.38);
    if(k==179) return vec3(.1,.7,.75);
    if(k==180) return vec3(.1,.45,.95);
    if(k==190) return vec3(1.,.35,.45);
    if(k==191) return vec3(.55,.9,.2);
    if(k==192) return vec3(.82,.95,1.);
    if(k==193) return vec3(.03,.03,.05);
    if(k==194) return vec3(.9,.97,1.);
    if(k==196) return mix(vec3(1.,.78,.1), vec3(1.,.55,.1), step(.5,fract(p.y*.35+atan(p.z+12.4,p.x+19.6)*.6)));
    if(k==197) return mix(vec3(.97,.98,1.), vec3(.55,.75,.98), step(.5,fract(p.x*1.4)));
    if(k==199) return vec3(.35,.18,.08);
    // Pakaian (busana.py)
    if(k==240) return vec3(.07,.07,.1)*(.9+.1*sin(p.y*70.));          // jas hitam
    if(k==241) return vec3(1.,.74,.2)*(.88+.12*sin(p.x*60.+p.y*50.));  // jas emas
    if(k==242) return vec3(.99,.98,.96);                               // jas pelayan putih
    if(k==243) return vec3(.86,.06,.12);                               // dasi kupu-kupu
    if(k==244) return vec3(.08,.16,.38);                               // seragam polisi
    if(k==245) return vec3(1.,.36,.62);
    if(k==246) return vec3(.0,.72,.7);
    if(k==247) return vec3(.62,.3,.95);
    if(k==248) return vec3(1.,.82,.3)*(.8+.4*step(.7,hash(floor(p.xy*40.))));
    if(k==249) return vec3(.15,.15,.2);
    if(k==250) return vec3(.97,.97,.99);
    if(k==251) return vec3(1.,.93,.9);                                 // pipi menggembung
    return vec3(.5);
}

bool menyala(int k) {return (k>=200&&k<230)||k==178||k==195;}

vec3 cahaya(int k, vec3 p) {
    if(k==200) return vec3(3.0,1.9,.9);
    if(k==201) return vec3(.9,2.4,3.2);
    if(k==202) return vec3(2.6,.5,1.6);
    if(k==203) return vec3(.3,2.0,2.6);
    if(k==204) return vec3(2.8,1.9,.8);
    if(k==205) return vec3(1.6,2.6,2.8);
    if(k==206||k==178) return vec3(2.8,1.1,.2)*(.85+.15*sin(sec*23.+p.x*9.));
    if(k==214) return vec3(2.4,.1,.08)*step(0.,sin(sec*3.+p.x));
    if(k==207) return vec3(2.6,.12,.1)*sirene()*(.5+.5*sin(sec*12.))+vec3(.15,.02,.02);
    if(k==208) return vec3(.12,.35,2.6)*sirene()*(.5-.5*sin(sec*12.))+vec3(.02,.02,.15);
    if(k==209) return vec3(3.,.8,.1)*(.8+.2*sin(sec*7.));
    if(k==210) return vec3(.8,1.8,2.6)*(.6+.4*step(0.,sin(sec*18.)));
    if(k==211) return vec3(2.6,2.2,1.6);
    if(k==212) return vec3(2.6,2.5,2.2);
    if(k==213) return vec3(2.2,.1,.08);
    if(k==215) return vec3(.6,1.2,2.4)*(.8+.2*sin(sec*4.+p.x*30.));
    if(k==195) return vec3(3.,2.4,1.2);
    return vec3(2.);
}

vec3 jendela(vec3 p, vec3 n) {
    // Jendela gedung kota: kisi di muka bangunan, sebagian menyala hangat atau putih kebiruan.
    vec2 q = abs(n.x)>.5?vec2(p.z,p.y):abs(n.z)>.5?vec2(p.x,p.y):vec2(0.);
    if(q==vec2(0.)) return vec3(0.);
    vec2 cell = floor(q*vec2(.55,.42));
    vec2 f = fract(q*vec2(.55,.42));
    float win = step(.18,f.x)*step(f.x,.82)*step(.22,f.y)*step(f.y,.78);
    float h = hash(cell+floor(p.xz/9.)*7.31);
    vec3 lit = h<.12?vec3(.5,.85,1.3):vec3(1.5,1.05,.55);
    return win*step(.42,h)*lit*(.55+.45*hash(cell*1.7));
}

void paint(inout vec3 col,int k,vec3 p,vec3 n,float nl,float a,float grit) {
    if(k<150)return;
    if(dot(n,eye-p)<0.) n=-n;
    vec3 c;
    if(menyala(k)){
        c = cahaya(k,p);
    } else {
        vec3 base = dasar(k,p,n);
        if(p.x>200.){
            // Studio sains: terang dan bersih.
            float l = dot(n, normalize(vec3(-.4,.8,.45)));
            c = base*(mix(vec3(.62,.7,.86), vec3(1.12,1.06,.96), smoothstep(-.3,.6,l)));
            vec3 vv = normalize(eye-p);
            if(k==175){
                vec3 r = reflect(-vv,n);
                c += vec3(.5,.7,1.)*pow(max(0.,r.y),4.)*.5 + vec3(1.)*pow(max(0.,dot(r,normalize(vec3(-.4,.8,.45)))),60.);
            }
            if(k==176) c = mix(c, vec3(1.,1.02,1.05), .3+.4*pow(1.-abs(dot(n,vv)),2.));
        } else {
            vec3 sc = (solar*vec4(p,1.)).xyz*.5+.5;
            sc.z -= .0009;
            float direct = 0.;
            for(int i=0;i<4;i++){
                float ang = float(i)*1.5708;
                direct += .25*texture(shade, sc+vec3(cos(ang)*.0004,sin(ang)*.0004,0.));
            }
            // Malam terang ala video modern: ambien ungu-biru, bulan dingin, lampu untai hangat, kolam biru.
            vec3 L = normalize(vec3(-.4,.75,-.5));
            float mk = max(0.,dot(n,L));
            vec3 amb = mix(vec3(.3,.24,.42), vec3(.42,.46,.74), .5+.5*n.y);
            vec3 moon = vec3(.42,.5,.82)*mk*(.35+.65*direct);
            vec3 vv = normalize(eye-p);
            amb += vec3(.12,.14,.26)*pow(1.-abs(dot(n,vv)),3.);
            c = base*(amb + moon + hangat(p,n) + kedip(p,n));
            if(k==169) c += jendela(p,n);
            if(k==157||k==158||k==165||k==192||k==188||k==171){
                vec3 r = reflect(-vv,n);
                c += (k==158||k==165?vec3(1.,.75,.35):vec3(.7,.75,.95))*(.18*smoothstep(-.1,.8,r.y)+glints(p,r)*.25);
            }
            if(k==166){
                vec3 r = reflect(-vv,n);
                c += vec3(.5,.45,.7)*pow(max(0.,r.y),6.)+glints(p,r)*.3;
            }
            if(k==194||k==185) c = base*.7+vec3(.25,.4,.5)+.4*pow(1.-abs(dot(n,vv)),2.);
            if(k==193) c = base;
        }
    }
    float d = distance(eye,p);
    float haze = 1.-exp(-.0042*max(d-30.,0.));
    if(menyala(k)) haze *= .3;
    if(p.x<200.) c = mix(c, vec3(.46,.3,.5), haze);
    float lum = dot(c, vec3(.2126,.7152,.0722));
    c = max(vec3(0.), mix(vec3(lum), c, 1.1));
    // Netralkan kabut engine yang diterapkan sesudah hook ini.
    float fogBase = 1.-exp(-mix(.0068,.00153,wide)*max(0.,d-6.));
    float f = min(.6, mix(fogBase, 1.-exp(-.014*d), storm));
    vec3 hz = mix(mix(air, vec3(1.,.745,.671), dawn*.69), vec3(.157,.261,.489), storm);
    col = max(vec3(0.), (c-f*hz)/(1.-f));
}

#define SCENE_FINISH
vec3 finish(vec3 col,int k,vec3 p,vec3 n,float dist) {
    if(p.x<200.){
        bool under = p.y<WY-.005 && poolXZ(p.xz) && p.y>DEEP-.3;
        if(eyeUnder()) col = dariBawah(col, p, n, false);
        else if(under && eye.y>WY) col = dariAtas(col, p);
        // Tokoh di dekat kolam mendapat pantulan biru dari air.
        if(k<20 && !eyeUnder()){
            vec2 q = clamp(p.xz, vec2(-PX,PZ0), vec2(PX,PZ1));
            float r = length(p.xz-q);
            col += vec3(.02,.12,.2)*exp(-r*.6)*sat(-n.y*.5+.6)*step(WY,p.y);
            col += kedip(p,n)*.25*(k<20?1.:0.);
        }
    }
    vec4 cs = vp*vec4(p,1.);
    return grade(col, cs.y/max(.01,cs.w));
}
