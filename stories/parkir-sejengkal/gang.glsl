// Gang sempit: satu tempat, empat suasana (siang, senja, malam, pagi). Material 150-199, 200-215 menyala, 230-255 warna.
void deform(inout vec3 p, inout vec3 n) {}

#define WAKTU @WAKTU@
#define LEBAR @LEBAR@
vec4 waktu() {                                                  // bobot siang, senja, malam, pagi
    vec3 b = WAKTU, l = LEBAR;
    float s = smoothstep(b.x-l.x,b.x+l.x,sec), m = smoothstep(b.y-l.y,b.y+l.y,sec), p = smoothstep(b.z-l.z,b.z+l.z,sec);
    return vec4(1.-s, s*(1.-m), m*(1.-p), p);
}
vec3 pilih(vec3 a,vec3 b,vec3 c,vec3 d) {vec4 w=waktu();return a*w.x+b*w.y+c*w.z+d*w.w;}
float puff(vec2 p,vec2 c,vec2 r) {return length((p-c)/r);}
vec3 langit(vec3 d) {
    float h = max(0.,d.y);
    vec4 w = waktu();
    vec3 bawah = pilih(vec3(.72,.92,1.02), vec3(1.25,.62,.3), vec3(.17,.25,.5), vec3(1.2,.95,.72));
    vec3 tengah = pilih(vec3(.24,.62,.98), vec3(.96,.42,.5), vec3(.07,.12,.33), vec3(.5,.8,.98));
    vec3 atas = pilih(vec3(.05,.33,.86), vec3(.36,.25,.62), vec3(.025,.045,.17), vec3(.16,.5,.92));
    vec3 c = mix(mix(bawah,tengah,smoothstep(0.,.34,h)), atas, smoothstep(.3,.85,h));
    // Awan gembul berlapis: tepi terang, perut berwarna.
    float az = atan(d.x,-d.z)*1.6, cl = 9., yy = 0.;
    for(int i=0;i<9;i++) {
        float f = float(i);
        vec2 o = vec2(-5.+f*1.21+.4*sin(f*7.), .34+.2*fract(f*.618)+.012*sin(sec*.2+f));
        for(int q=0;q<4;q++) {
            float g = float(q);
            vec2 c0 = o+vec2(-.27+.18*g,.028*sin(g*2.1+f));
            float u = puff(vec2(az,h), c0, vec2(.17,.062+.022*mod(g+f,2.)));
            if(u<cl) {cl = u; yy = (h-c0.y)/.07;}
        }
    }
    cl += .1*(noise(vec2(az,h*2.)*.6)-.5);
    vec3 puncak = pilih(vec3(1.1,1.08,1.02), vec3(1.25,.72,.55), vec3(.24,.3,.55), vec3(1.15,1.03,.93));
    vec3 perut = pilih(vec3(.68,.76,.98), vec3(.66,.36,.6), vec3(.1,.14,.33), vec3(.86,.82,.95));
    c = mix(c, mix(perut,puncak,smoothstep(-.75,.1,yy)), 1.-smoothstep(.97,1.01,cl));
    float sd = length(d-normalize(light));
    c += pilih(vec3(1.,.85,.5),vec3(1.4,.7,.3),vec3(0.),vec3(1.2,.8,.45))*(.32*exp(-sd*4.)+.7*(1.-smoothstep(.06,.066,sd)));
    float bulan = length(d-normalize(vec3(-.22,.42,-.88)));
    c += w.z*(vec3(.95,.95,.86)*(1.-smoothstep(.085,.089,bulan))+vec3(.2,.26,.42)*exp(-bulan*5.));
    vec2 st = floor(d.xz/max(.2,d.y)*42.);
    c += w.z*step(.988,hash(st))*.5*smoothstep(.15,.4,h);
    return c;
}
#define sky langit
const vec3 LAMPU[5] = vec3[5](vec3(-3.7,6.1,-4.5),vec3(-3.7,6.1,9.),vec3(-3.7,6.1,-18.),vec3(-3.7,6.1,-32.),vec3(-3.7,6.1,-46.));
vec3 sinarLampu(vec3 p, vec3 n) {                               // genangan cahaya hangat di malam hari
    vec4 w = waktu();
    float on = w.z+.3*w.y;
    if(on<.01) return vec3(0.);
    float s = 0.;
    for(int i=0;i<5;i++) {
        vec3 l = LAMPU[i]-p; float d2 = dot(l,l);
        s += (.25+.75*max(0.,dot(n,l/sqrt(d2))))/(1.+.05*d2+.0011*d2*d2);
    }
    return vec3(1.5,.82,.32)*1.9*s*on;
}
vec3 warna5(int i) {
    return i==0?vec3(.96,.25,.36):i==1?vec3(.12,.66,.92):i==2?vec3(1.,.78,.12):i==3?vec3(.26,.8,.46):vec3(.62,.38,.94);
}
vec3 dasar(int k, vec3 p, vec3 n, float a) {
    if(k>=230&&k<235) return warna5(k-230);
    // Pakaian (busana.py)
    if(k==240) return vec3(.055,.06,.085)*(.9+.1*sin(p.x*70.+p.z*70.));
    if(k==241) return mix(vec3(.12,.72,.5),vec3(.98,.95,.85),step(.62,fract(sceneLocal.y*4.2)));   // kaos garis
    if(k==242) return vec3(1.,.93,.78);                                                      // koko krem
    if(k==243) {                                                                             // batik cokelat-emas
        vec2 q=vec2(atan(sceneLocal.x,sceneLocal.z)*4.2,sceneLocal.y*7.); q.x+=.5*mod(floor(q.y),2.); vec2 r=fract(q)-.5; float d=length(r);
        return d<.12?vec3(1.,.8,.3):d<.3&&d>.21?vec3(.95,.68,.25):vec3(.42,.16,.3);
    }
    if(k==244) {                                                                             // daster bunga
        vec2 q=vec2(atan(sceneLocal.x,sceneLocal.z)*3.2,sceneLocal.y*5.); q.x+=.5*mod(floor(q.y),2.); vec2 r=fract(q)-.5;
        float d=length(r), f=.26+.09*cos(5.*atan(r.y,r.x));
        return d<.1?vec3(1.,.82,.2):d<f?vec3(1.,.96,.92):vec3(.98,.32,.5);
    }
    if(k==245) {                                                                             // sarung kotak
        vec2 q=vec2(atan(sceneLocal.x,sceneLocal.z)*2.6,sceneLocal.y*6.);
        float g=step(.6,fract(q.x))+step(.6,fract(q.y));
        return mix(vec3(.12,.36,.62),vec3(.08,.18,.4),g*.5)+step(.93,fract(q.x*2.))*.35;
    }
    if(k==247) return sceneLocal.y>.52&&sceneLocal.y<.72?vec3(1.,.95,.85):vec3(.16,.48,.95);                  // kaos biru strip
    if(k==248) return vec3(.17,.2,.34);                                                      // celana
    if(k==246) return vec3(.98,.97,.99);
    if(k==249) return vec3(.2,.5,.85);
    if(k==250) return vec3(.98,.97,.95);
    if(k==252) return vec3(.93,.93,.95);
    if(k==253) return vec3(.78,.5,.26);
    if(k==254) return vec3(.87,.14,.18);
    if(k==255) return vec3(.1,.55,.38);
    if(k==251) return vec3(.14,.62,.55);
    if(k==150) {                                                // paving blok gang
        vec2 q = p.xz*vec2(1.7,3.4); q.x += .5*mod(floor(q.y),2.);
        vec2 r = abs(fract(q)-.5);
        float h1 = hash(floor(q));
        vec3 c = mix(vec3(.62,.52,.5), vec3(.8,.68,.58), h1);
        c = mix(c, vec3(.86,.42,.32), step(.86,h1)*.7);
        c *= .93+.14*noise(p.xz*.9);
        float w = .03+.0022*distance(eye,p);
        c = mix(c, vec3(.3,.22,.3), max(smoothstep(.5-w,.5,r.x),smoothstep(.5-w*2.,.5,r.y))*(1.-smoothstep(18.,46.,distance(eye,p))));
        return c;
    }
    if(k==151) return vec3(.22,.24,.3)+step(abs(p.z-13.5),.1)*step(.4,fract(p.x*.25))*vec3(.7,.66,.4);
    if(k==152) return vec3(.74,.73,.72)*(.93+.1*noise(p.xz*1.3+p.y));
    if(k==155) return mix(vec3(.5,.26,.12), vec3(.84,.54,.28), .5+.25*sin(p.y*3.+p.x*1.7+p.z*2.3)+.1*sin(p.y*40.+p.x*9.));
    if(k==156) return vec3(.16,.17,.21);
    if(k==157) return vec3(.78,.82,.88);
    if(k==158) return vec3(1.,.72,.16);
    if(k==159) return vec3(1.,.96,.88);
    if(k==160) return vec3(.055,.055,.075);
    if(k==161) return vec3(.88,.13,.15);
    if(k==162) return mix(vec3(.16,.56,.24), vec3(.42,.76,.22), a*.6+.4*noise(p.xz*2.+p.y));
    if(k==163) return vec3(.44,.27,.16);
    if(k==165) return mix(vec3(.96,.68,.2), vec3(.72,.42,.1), step(.5,fract((p.z+p.y+p.x)*4.)));
    if(k==166) return vec3(.02,.02,.03);
    if(k==168) return mix(vec3(.5,.66,.86), vec3(.66,.62,.84), a)*(.92+.12*step(.5,fract(p.y*.42))*step(.3,fract((p.x+p.z)*.3)));
    if(k==169||k==167) {                                        // tembok plester, bata terkelupas, sapuan kuas
        vec3 c = a<.17?vec3(1.,.77,.4):a<.34?vec3(.4,.78,.74):a<.5?vec3(.98,.58,.5):a<.67?vec3(.55,.66,.95):a<.84?vec3(.99,.9,.68):vec3(.62,.8,.45);
        float u = abs(n.x)>.5?p.z:p.x;
        c *= .9+.13*noise(vec2(u*.35,p.y*1.6)+a)+.05*noise(vec2(u*3.,p.y*.4));
        c *= mix(.72,1.,smoothstep(0.,1.3,p.y+.6*noise(vec2(u*.8,a))));  // lembap di kaki tembok
        float lepas = smoothstep(.63,.645,noise(vec2(u,p.y)*.021+a*7.)+.1*(1.-smoothstep(0.,2.5,p.y)));
        vec2 q = vec2(u*1.5,p.y*3.2); q.x += .5*mod(floor(q.y),2.);
        vec2 r = abs(fract(q)-.5);
        vec3 bata = mix(mix(vec3(.78,.32,.2),vec3(.93,.47,.28),hash(floor(q))), vec3(.86,.78,.7), smoothstep(.42,.46,max(r.x*.97,r.y*.93)));
        return mix(c,bata,lepas);
    }
    if(k==164) {                                                // genteng
        float r = fract(p.z*1.6), y = fract(p.y*2.4+.12*sin(p.z*10.));
        return mix(vec3(.62,.2,.13),vec3(.95,.42,.22),smoothstep(0.,.5,r)*(1.-.5*smoothstep(.7,1.,r)))*(.7+.4*smoothstep(0.,.35,y));
    }
    if(k==170) return vec3(.075,.07,.11);
    if(k==171) return vec3(.12,.42,.88);
    if(k==172) return vec3(.95,.95,.94);
    if(k==173) return vec3(.87,.14,.18);
    if(k==174) return vec3(.1,.55,.38);
    if(k==175) return vec3(.7,.74,.8);
    if(k==176) return vec3(1.,.47,.08);
    if(k==177) return vec3(.08,.66,.68);
    if(k==183) return vec3(.11,.09,.13);
    if(k==184) return vec3(1.,.8,.1);
    if(k==185) {                                                // kertas bergaris, tepi halaman terbaca
        vec3 c = mix(vec3(1.,.97,.87), vec3(.98,.88,.76), step(.02,mod(a+.001,.3)));
        return c*(n.y<.5?.78+.22*step(.5,fract(a*1.67)):1.);
    }
    if(k==186) return vec3(.05,.05,.07);
    if(k==187) {                                                // halaman raksasa: garis dan coretan utang
        vec3 c = mix(vec3(1.,.97,.86), vec3(1.,.86,.84), step(.5,a));
        if(abs(n.y)>.5) {
            float z = p.z*.75, w = .014+.0016*distance(eye,p);
            c = mix(c, vec3(.4,.62,.95), .55*(1.-smoothstep(w,w*2.,abs(fract(z)-.5)))*(1.-smoothstep(.15,.4,w)));
        } else c *= mix(.72,.86,step(.5,a));
        return c;
    }
    if(k==188) return vec3(.12,.24,.36);
    if(k==189) return vec3(.72,.4,.26);
    if(k==190) return vec3(.55,.56,.62);
    if(k==192) return vec3(.55,.85,.4);
    return vec3(.5);
}
bool menyala(int k) {return k==80||k==196||k==178||k==195||(k>=200&&k<216);}
vec3 cahaya(int k, vec3 p) {
    if(k==80) return langit(normalize(p-eye));
    if(k==178) return vec3(3.,1.5,.4);
    if(k==196) return mix(vec3(1.,.95,.8),vec3(2.8,1.9,.8),waktu().z+.7*waktu().y);
    if(k==195) return vec3(3.,2.5,1.4);
    if(k==200) return vec3(1.35,.42,.06);                        // panah tarikan
    if(k==201) return mix(vec3(1.05,1.03,.95),vec3(2.2,1.9,1.2),waktu().z);                      // lampu depan
    if(k==202) return vec3(1.05,.07,.06);                        // lampu belakang
    if(k==203) return vec3(.1,.5,1.15);                          // panah jepitan
    if(k==204) return vec3(1.02,.98,.9);                         // kartu
    if(k==205) return vec3(.95,.2,.24);                          // kartu A
    if(k==206) return vec3(.08,.52,.98);                         // kartu B
    if(k==207) return vec3(1.3,.95,.12);                         // hitungan
    if(k==208) return vec3(.09,.07,.12);
    if(k==209) return vec3(.13,.7,.36);
    return vec3(1.);
}

void paint(inout vec3 col,int k,vec3 p,vec3 n,float nl,float a,float grit) {
    if(k<80)return;
    a = sceneSeed;
    if(k==187&&dot(n,eye-p)<0.) n = -n;
    vec3 c;
    vec3 v = normalize(eye-p);
    if(menyala(k)) {
        c = cahaya(k,p);
    } else {
        vec3 base = dasar(k,p,n,a);
        vec3 sc = (solar*vec4(p,1.)).xyz*.5+.5;
        sc.z -= .0009;
        float direct = 0.;
        for(int i=0;i<4;i++){
            float ang = float(i)*1.5708;
            direct += .25*texture(shade, sc+vec3(cos(ang)*.0005,sin(ang)*.0005,0.));
        }
        float l = dot(n, normalize(light));
        float key = .5*smoothstep(-.1,.02,l)+.5*smoothstep(.28,.4,l);
        vec3 bayang = pilih(vec3(.46,.55,.9), vec3(.52,.36,.66), vec3(.13,.18,.44), vec3(.54,.6,.88));
        vec3 terang = pilih(vec3(1.2,1.08,.88), vec3(1.38,.82,.52), vec3(.3,.4,.8), vec3(1.24,1.04,.8));
        vec3 light = mix(bayang, terang, key*direct);
        light += sinarLampu(p,n);
        light *= .93+.09*n.y;
        light += vec3(.07,.12,.17)*pow(1.-abs(dot(n,v)),3.);
        c = base*light;
        vec3 r = reflect(-v,n);
        if(k==188) c = mix(c, langit(r.y>0.?r:vec3(r.x,-r.y*.3,r.z))*.8, .25+.6*pow(1.-abs(dot(n,v)),2.));
        if(k>=170&&k<=177) {                                     // cat mobil mengilap
            float f = .06+.5*pow(1.-abs(dot(n,v)),4.);
            c = mix(c, langit(vec3(r.x,max(.05,r.y),r.z)), f*step(-.1,r.y));
            c += vec3(1.,.92,.8)*pow(max(0.,dot(r,normalize(sun))),70.)*.9*direct;
        }
        if(k==157||k==158) c += base*(.45*pow(max(0.,r.y),4.)+.7*pow(max(0.,dot(r,normalize(sun))),24.));
    }
    
    if(k==188) {vec4 w=waktu(); float on=step(.42,hash(floor(p.zy*vec2(.5,.36)+a*9.)));
        c = mix(c, vec3(1.45,.88,.34)*(.75+.35*noise(p.zy)), on*(.9*w.z+.35*w.y)*step(.55,a));}
    float d = distance(eye,p);
    float haze = k==80?0.:1.-exp(-.0042*max(d-26.,0.));
    if(k!=80) c = mix(c, pilih(vec3(.6,.8,1.),vec3(1.05,.55,.42),vec3(.12,.18,.4),vec3(1.05,.92,.82)), haze);
    float lum = dot(c, vec3(.2126,.7152,.0722));
    c = max(vec3(0.), mix(vec3(lum), c, 1.1));
    // Netralkan kabut alpine engine yang diterapkan sesudah hook ini.
    float fogBase = 1.-exp(-mix(.0068,.00153,wide)*max(0.,d-6.));
    float f = min(.6, mix(fogBase, 1.-exp(-.014*d), storm));
    vec3 hz = mix(mix(air, vec3(1.,.745,.671), dawn*.69), vec3(.157,.261,.489), storm);
    col = max(vec3(0.), (c-f*hz)/(1.-f));
}

#define SCENE_FINISH
vec3 finish(vec3 col,int k,vec3 p,vec3 n,float dist) {
    if(k==8) return vec3(.035,.025,.05)+sinarLampu(p,n)*.03;
    return col;
}
