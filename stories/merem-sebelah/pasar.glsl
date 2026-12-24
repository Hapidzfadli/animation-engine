// Merem Sebelah: pasar malam. Material 150-199; 300+ adalah sisi cermin (aspal basah).
// Konstanta GLOW (posisi, detik padam) ditulis oleh pasar.py di atas berkas ini.
void deform(inout vec3 p, inout vec3 n) {}

// Kilas balik 45,0-47,7 dtk memakai jam cerita yang lebih awal.
float clock() {
    if(sec>=45.0 && sec<45.9) return 1.25+(sec-45.0);
    if(sec>=45.9 && sec<46.8) return 12.4+(sec-45.9);
    if(sec>=46.8 && sec<47.7) return 25.6+(sec-46.8);
    return sec;
}
const float MATI[7]=float[](33.817,29.84,31.60,0.80,2.70,2.95,16.92);
float gelap() {return smoothstep(33.82,34.0,clock());}
float darurat() {return smoothstep(61.2,61.6,sec);}

float puff(vec2 p,vec2 c,vec2 r) {return length((p-c)/r);}
vec3 malam(vec3 d) {
    // Sore cerah ala "Terus, Terus... Hop!", lalu malam biru setelah lampu padam.
    float h = max(0.,d.y);
    float g = gelap();
    vec3 c = mix(vec3(1.28,.82,.5), vec3(.4,.78,.98), smoothstep(.0,.36,h));
    c = mix(c, vec3(.06,.38,.84), smoothstep(.28,.78,h));
    vec2 p = d.xz/max(.1,d.y)*.18;
    float cloud = min(puff(p,vec2(-.42,.18),vec2(.26,.09)), puff(p,vec2(-.3,.24),vec2(.12,.11)));
    cloud = min(cloud, puff(p,vec2(.34,-.3),vec2(.24,.12)));
    cloud = min(cloud, puff(p,vec2(.46,-.24),vec2(.12,.1)));
    cloud = min(cloud, puff(p,vec2(-.1,-.62),vec2(.3,.07)));
    cloud = min(cloud, puff(p,vec2(.05,.55),vec2(.22,.08)));
    cloud += .07*(noise(p*4.)-.5);
    vec3 cumulus = mix(vec3(1.22,1.0,.84), vec3(.98,.88,.92), smoothstep(.8,.95,cloud));
    c = mix(c, cumulus, (1.-smoothstep(.97,1.01,cloud))*smoothstep(.04,.14,h));
    // Matahari turun selama kejar-kejaran: langit makin jingga-ungu sebelum padam.
    float turun = smoothstep(22.,33.8,clock());
    c = mix(c, c*vec3(.78,.62,.95)+vec3(.12,.02,.06)*(1.-smoothstep(.0,.4,h)), .55*turun);
    vec3 sun = normalize(vec3(.856,.24,-.35));
    float sd = length(d-sun);
    c += vec3(1.,.66,.3)*(.7*exp(-sd*6.)+.8*(1.-smoothstep(.05,.054,sd)));
    // Malam: biru jernih, bintang, bulan sabit.
    vec3 n = mix(vec3(.3,.42,.72), vec3(.07,.12,.32), smoothstep(-.02,.6,h));
    vec2 sp = d.xz/max(.08,d.y)*.9;
    vec2 cell = floor(sp*42.);
    vec2 f = fract(sp*42.)-.5;
    n += vec3(.9,.92,1.1)*smoothstep(.985,1.,hash(cell))*smoothstep(.17,.0,length(f))*smoothstep(.12,.4,h);
    vec3 moon = normalize(vec3(-.62,.5,-.6));
    float md = length(d-moon), mo = length(d-moon-vec3(.008,.006,0.));
    n += vec3(1.2,1.12,.95)*(1.-smoothstep(.017,.019,md))*smoothstep(.016,.019,mo);
    n += vec3(.4,.5,.8)*exp(-md*7.)*.6;
    return mix(c, n, g);
}
#define sky malam

vec3 hangat(vec3 p, vec3 n) {
    vec3 sum = vec3(0.);
    float t = clock();
    for(int i=0;i<NGLOW;i++){
        vec4 g = GLOW[i];
        if(t>g.w)continue;
        vec3 d = g.xyz-p;
        float r = length(d);
        float facing = .45+.55*max(0.,dot(n,d/r));
        float flick = .94+.06*sin(sec*31.+float(i)*7.);
        sum += vec3(1.,.66,.34)*GLOWK[i]*facing*flick*(1.5/(1.+.5*r*r)+.18*exp(-r*.3));
    }
    return sum;
}

vec3 kedip(vec3 p, vec3 n) {
    // Lampu darurat merah-biru di ujung lorong (z=-37.5) pada akhir cerita.
    float on = darurat();
    if(on<=0.)return vec3(0.);
    float a = .5+.5*sin(sec*11.);
    vec3 red = vec3(-3.8,3.5,-37.5)-p, blue = vec3(3.8,3.5,-37.5)-p;
    float fr = 30./(8.+dot(red,red)), fb = 30./(8.+dot(blue,blue));
    return on*(vec3(1.6,.12,.1)*a*fr*(.4+.6*max(0.,dot(n,normalize(red))))
             + vec3(.12,.35,1.7)*(1.-a)*fb*(.4+.6*max(0.,dot(n,normalize(blue)))));
}

vec3 dasar(int k, vec3 p, vec3 n, float v) {
    v = hash(floor(p.xz/vec2(30.,7.)+.5)+vec2(sign(p.x)*3.,0.));
    if(k>=230&&k<235){
        int i=k-230;
        return i==0?vec3(.95,.2,.3):i==1?vec3(.2,.7,.95):i==2?vec3(1.,.82,.15):i==3?vec3(.35,.85,.35):vec3(.85,.4,.95);
    }
    if(k==236) return vec3(.1,.4,.85);
    // Pakaian tokoh (baju.py)
    if(k==240) return vec3(.07,.11,.26)*(.92+.08*sin(p.y*60.));
    if(k==241) return vec3(.46,.22,.09);
    if(k==242) return vec3(.97,.95,.9);
    if(k==243) return mix(vec3(.55,.82,.96), vec3(.97,.97,.95), step(.5,fract(p.y*9.)));
    if(k==244) return vec3(.09,.1,.13)*(.9+.1*sin(p.x*70.+p.z*70.));
    if(k==245) return vec3(.0,.44,.48);
    if(k==246) return vec3(.8,.81,.86);
    if(k==247) return vec3(1.,.42,.06);
    if(k==237) return vec3(.82,.14,.2);
    if(k==151) return vec3(.82,.12,.12);
    if(k==152) return vec3(1.,.72,.08);
    if(k==153) return vec3(.1,.38,.82);
    if(k==154) return vec3(.12,.55,.32);
    if(k==155) return mix(vec3(.42,.2,.1), vec3(.78,.47,.24), .45+.25*sin(p.y*3.+p.x*1.7+p.z*2.3)+.1*sin(p.y*40.+p.x*9.));
    if(k==156) return vec3(.13,.135,.16);
    if(k==157) return vec3(.72,.76,.82);
    if(k==159) return vec3(1.,.95,.84);
    if(k==160) return vec3(1.,.53,.07);
    if(k==161) return vec3(.45,.52,.11);
    if(k==162) return vec3(.42,.16,.62);
    if(k==163) return vec3(.97,.96,.92);
    if(k==164) return vec3(.06,.06,.08);
    if(k==165) return vec3(1.,.74,.2);
    if(k==166) return vec3(.02,.02,.03);
    if(k==167) return vec3(.06,.2,.24);
    if(k==168) return vec3(.18,.17,.2);
    if(k==169) {
        vec3 a = mix(vec3(.93,.78,.55), vec3(.55,.75,.7), step(.33,v));
        return mix(a, vec3(.86,.6,.66), step(.7,v));
    }
    if(k==170) return mix(vec3(.62,.22,.12), vec3(.45,.16,.1), v)*(.88+.12*step(.5,fract(p.y*5.+p.z*2.)));
    if(k==171) return vec3(1.,.45,.08);
    if(k==172) return vec3(.15,.38,.85);
    if(k==173) return vec3(1.,.82,.1);
    if(k==174) return vec3(.25,.4,.62);
    if(k==175) return vec3(.86,.12,.15);
    if(k==176) {
        float h = fract(v*.618);
        return h<.2?vec3(.95,.2,.3):h<.4?vec3(.2,.7,.95):h<.6?vec3(1.,.82,.15):h<.8?vec3(.35,.85,.35):vec3(.85,.4,.95);
    }
    if(k==177) return vec3(1.,.99,.975);
    if(k==182) return vec3(.55,.05,.08);
    if(k==183) return vec3(.12,.08,.1);
    if(k==184) return vec3(1.,.86,.18);
    if(k==185) return vec3(1.,.97,.85);
    if(k==186) return vec3(.04,.04,.05);
    if(k==189) return vec3(.62,.25,.1);
    if(k==190) return vec3(.75,.42,.15);
    if(k==193) return vec3(.04,.045,.06);
    if(k==194) return vec3(.9,.95,1.);
    if(k==199) return vec3(.05,.035,.06);
    return vec3(.5);
}

bool menyala(int k) {
    return (k>=200&&k<210)||k==238||k==239||k==178||k==179||k==180||k==181||k==191||k==192||k==195||k==80;
}

vec3 cahaya(int k, vec3 p, float v) {
    float t = clock();
    if(k==80) return malam(normalize(p-eye));
    if(k>=200&&k<210) {
        if(t<MATI[k-200]) return vec3(3.2,1.95,.85);
        return vec3(.09,.08,.08);
    }
    if(k==178) return vec3(2.6,.9,.18)*(.85+.15*sin(sec*23.+p.x*9.));
    if(k==239) return vec3(2.6,.12,.1)*darurat()*(.5+.5*sin(sec*11.))+vec3(.12,.02,.02);
    if(k==238) return vec3(2.4,.1,.08)*step(.0,sin(sec*3.))+vec3(.1,0.,0.);
    if(k==179) return vec3(1.4,.08,.06);
    if(k==180) return vec3(.12,.35,2.6)*darurat()*(.5-.5*sin(sec*11.))+vec3(.02,.02,.12);
    if(k==181) return vec3(1.25,1.38,1.6)*(.92+.08*sin(sec*5.));
    if(k==191) return vec3(2.6,2.4,1.9);
    if(k==192) return t<33.817?vec3(1.35,.82,.4):vec3(.05,.05,.07);
    if(k==195) return vec3(3.,2.4,1.2);
    return vec3(0.);
}

bool mirrorSky=false;
vec3 lantai(vec2 x, vec3 reflection, float slope) {
    vec3 a = texture(field, x*vec2(.31,.31)).xyz-.5;
    vec3 b = texture(field, x*vec2(.05,.07)).xyz-.5;
    float pool = smoothstep(-.12,.2,b.x+.45*a.x+.2*b.y);
    float grit = .5*a.z+.43*a.y+.1*b.z;
    vec3 c = mix(vec3(.2,.25,.36), vec3(.1,.14,.26), gelap())+grit*.056;
    c += vec3(.057,.04,.061)*pool;
    c += hangat(vec3(x.x,0.,x.y), vec3(0.,1.,0.))*.08 + kedip(vec3(x.x,0.,x.y), vec3(0.,1.,0.))*.12;
    float wet = .06+.22*pool+.045*grit+.08*(1.-slope);
    return c+reflection*wet*(mirrorSky?.6:1.);
}

void paint(inout vec3 col,int k,vec3 p,vec3 n,float nl,float a,float grit) {
    if(k<80)return;
    bool mirror = k>=300 && p.y<0.;
    int mat = k>=300?k-300:k;
    if(k==80 && p.y<0.)mirror=true;
    mirrorSky = mat==80;
    vec3 pos = p;
    vec2 street = vec2(0.);
    if(mirror){
        street = mix(eye.xz, p.xz, eye.y/(eye.y-p.y));
        pos.y *= -1.;
        n.y *= -1.;
        vec3 waves = texture(field, street*vec2(.21,.43)).xyz-.5;
        pos.xz += .12*waves.zx;
    }
    float v = 0.;
    vec3 c;
    float g = gelap();
    if(menyala(mat)){
        c = cahaya(mat, pos, v);
        if(mat==80 && !mirror) c = malam(normalize(p-eye));
    } else if(pos.x>200.){
        // Bioskop: gelap, hanya cahaya layar.
        vec3 base = dasar(mat,pos,n,v);
        vec3 toScreen = vec3(300.,6.2,-14.)-pos;
        float sg = 1.4/(1.+.012*dot(toScreen,toScreen))*(.35+.65*max(0.,dot(n,normalize(toScreen))));
        c = base*(vec3(.07,.07,.12)+vec3(.8,.9,1.1)*sg);
    } else {
        vec3 base = dasar(mat,pos,n,v);
        vec3 pt = mirror?vec3(street.x,.003,street.y):p;
        vec3 sc = (solar*vec4(pt,1.)).xyz*.5+.5;
        sc.z -= .0009;
        float direct = 0.;
        for(int i=0;i<4;i++){
            float ang = float(i)*1.5708;
            direct += .25*texture(shade, sc+vec3(cos(ang)*.0004,sin(ang)*.0004,0.));
        }
        // Sore cerah (resep Hop): ambien biru langit, kunci hangat, bayangan kebiruan.
        float l = dot(n, normalize(vec3(.856,.6,-.35)));
        float key = .6*smoothstep(-.28,-.09,l)+.4*smoothstep(.32,.49,l);
        vec3 dusk = mix(vec3(.49,.611,.814), vec3(1.14,.98,.8), key)*mix(vec3(.78,.84,.94), vec3(1.05,1.,.95), direct);
        dusk *= mix(vec3(1.), vec3(.82,.74,.9), smoothstep(22.,33.8,clock()));
        vec3 vv = normalize(eye-pos);
        dusk += vec3(.075,.149,.21)*pow(1.-abs(dot(n,vv)),3.);
        // Malam biru modern: tetap terbaca, bulan sebagai kunci dingin.
        float mk = max(0.,dot(n,normalize(vec3(-.35,.8,-.45))));
        vec3 moon = mix(vec3(.22,.28,.5), vec3(.36,.44,.74), .5+.5*n.y) + vec3(.3,.4,.7)*mk*(.4+.6*direct);
        c = base*(mix(dusk, moon, g) + hangat(pos,n)*mix(.55,1.,g) + kedip(pos,n));
        if(mat==177) c = base*mix(vec3(.96,.95,.95), vec3(.9,.93,1.04), g);  // kelopak = kulit tokoh, tak ikut gelap dunia
        if(mat==167){
            vec3 r = reflect(normalize(pos-eye), n);
            c += mix(vec3(.25,.18,.3), vec3(.03,.04,.08), g)*smoothstep(-.2,.6,r.y);
            c += vec3(1.,.6,.3)*.18*(1.-g)*pow(max(0.,sin(pos.x*7.+sec*3.)*sin(pos.z*6.-sec*2.)),8.);
        }
        if(mat==166||mat==165){
            vec3 r = reflect(normalize(pos-eye), n);
            c += vec3(.5,.45,.6)*pow(max(0.,r.y),6.)*(1.-.7*g);
        }
    }
    float d = distance(eye,p);
    float haze = 1.-exp(-.0045*max(d-20.,0.));
    if(menyala(mat)) haze *= .35;
    if(mat==80) haze = 0.;
    if(pos.x<200.) c = mix(c, mix(vec3(.62,.8,.95)+vec3(.36,.1,.0)*exp(-abs(p.y)*.05), vec3(.2,.27,.48), g), haze);
    // Grading: sedikit lebih jenuh dan kontras.
    float lum = dot(c, vec3(.2126,.7152,.0722));
    c = max(vec3(0.), mix(vec3(lum), c, 1.08));
    if(mirror) c = lantai(street, c, eye.y/length(eye-vec3(street.x,0.,street.y)));
    // Netralkan kabut alpine engine yang diterapkan sesudah hook ini.
    float fogBase = 1.-exp(-mix(.0068,.00153,wide)*max(0.,d-6.));
    float f = min(.6, mix(fogBase, 1.-exp(-.014*d), storm));
    vec3 hz = mix(mix(air, vec3(1.,.745,.671), dawn*.69), vec3(.157,.261,.489), storm);
    col = max(vec3(0.), (c-f*hz)/(1.-f));
}
