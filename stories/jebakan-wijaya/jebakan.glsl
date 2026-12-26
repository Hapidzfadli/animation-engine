// Jebakan Wijaya: hutan berkabut, badai, istana, pantai siang, perang jingga, malam api, fajar emas.
void deform(inout vec3 p, inout vec3 n) {}
@SUASANA@
// 0 hutan  1 badai  2 istana  3 pantai siang  4 perang  5 malam  6 fajar emas  7 bukit badai  8 laut senja
const vec3 T_BAWAH[9]=vec3[9](vec3(.62,.86,.72),vec3(.24,.42,.56),vec3(1.1,.6,.35),vec3(.72,.94,1.02),vec3(1.45,.72,.22),vec3(.2,.24,.52),vec3(1.5,.95,.42),vec3(.75,.42,.62),vec3(1.4,.62,.3));
const vec3 T_TENGAH[9]=vec3[9](vec3(.3,.62,.58),vec3(.1,.19,.36),vec3(.8,.36,.42),vec3(.2,.66,.98),vec3(1.05,.32,.2),vec3(.08,.1,.32),vec3(1.05,.6,.5),vec3(.32,.2,.5),vec3(.85,.3,.42));
const vec3 T_ATAS[9]=vec3[9](vec3(.08,.3,.36),vec3(.03,.06,.18),vec3(.3,.18,.45),vec3(.05,.36,.88),vec3(.42,.12,.3),vec3(.025,.035,.16),vec3(.36,.42,.82),vec3(.08,.07,.25),vec3(.26,.18,.5));
const vec3 T_PUNCAK[9]=vec3[9](vec3(.75,.95,.8),vec3(.3,.42,.6),vec3(1.2,.8,.6),vec3(1.1,1.09,1.04),vec3(1.5,.75,.35),vec3(.26,.3,.58),vec3(1.5,1.1,.75),vec3(.85,.5,.7),vec3(1.45,.75,.5));
const vec3 T_PERUT[9]=vec3[9](vec3(.4,.68,.62),vec3(.06,.11,.25),vec3(.6,.3,.45),vec3(.66,.78,1.),vec3(.5,.16,.26),vec3(.08,.1,.3),vec3(.8,.5,.62),vec3(.2,.13,.36),vec3(.5,.22,.42));
const vec3 T_BAYANG[9]=vec3[9](vec3(.3,.46,.5),vec3(.27,.36,.62),vec3(.5,.36,.52),vec3(.56,.6,.86),vec3(.62,.34,.5),vec3(.24,.25,.56),vec3(.62,.44,.62),vec3(.36,.3,.6),vec3(.52,.36,.6));
const vec3 T_TERANG[9]=vec3[9](vec3(1.02,1.12,.72),vec3(.6,.82,1.08),vec3(1.2,.85,.55),vec3(1.2,1.08,.88),vec3(1.5,.86,.42),vec3(.4,.46,.88),vec3(1.6,1.12,.6),vec3(.98,.7,.92),vec3(1.45,.82,.5));
const vec3 T_KABUT[9]=vec3[9](vec3(.42,.72,.64),vec3(.14,.25,.42),vec3(.85,.45,.35),vec3(.68,.88,1.),vec3(1.1,.45,.26),vec3(.13,.16,.42),vec3(1.35,.85,.48),vec3(.42,.28,.5),vec3(1.1,.5,.38));
const float T_TEBAL[9]=float[9](.021,.0075,.004,.0035,.0085,.009,.0095,.0055,.006);
const float T_MATAHARI[9]=float[9](.35,0.,.3,1.,1.2,0.,1.5,0.,1.3);
float puff(vec2 p,vec2 c,vec2 r) {return length((p-c)/r);}
vec3 langit(vec3 d) {
    int w = suasana();
    float h = max(0.,d.y);
    vec3 c = mix(mix(T_BAWAH[w],T_TENGAH[w],smoothstep(0.,.34,h)), T_ATAS[w], smoothstep(.3,.85,h));
    float az = atan(d.x,abs(d.z)+1e-5)*1.6, cl = 9., yy = 0.;
    float badai = (w==1||w==7||w==4)?1.:0.;
    for(int i=0;i<9;i++) {
        float f = float(i);
        vec2 o = vec2(-5.+f*1.21+.4*sin(f*7.)+badai*.3*sin(sec*.35+f), .3+.24*fract(f*.618)+.012*sin(sec*.2+f)-.06*badai);
        for(int q=0;q<4;q++) {
            float g = float(q);
            vec2 c0 = o+vec2(-.27+.18*g,.028*sin(g*2.1+f));
            float u = puff(vec2(az,h), c0, vec2(.17,.062+.022*mod(g+f,2.))*(1.+.55*badai));
            if(u<cl) {cl = u; yy = (h-c0.y)/.07;}
        }
    }
    cl += .1*(noise(vec2(az,h*2.)*.6)-.5);
    if(w!=0) c = mix(c, mix(T_PERUT[w],T_PUNCAK[w],smoothstep(-.75,.1,yy)), 1.-smoothstep(.97,1.01,cl));
    float sd = length(d-normalize(light));
    c += T_MATAHARI[w]*vec3(1.1,.75,.35)*(.34*exp(-sd*4.)+.8*(1.-smoothstep(.07,.076,sd))*(w==0?0.:1.));
    if(w==5) {
        float bulan = length(d-normalize(vec3(-.25,.4,-.88)));
        c += vec3(.95,.95,.86)*(1.-smoothstep(.1,.104,bulan))+vec3(.22,.28,.45)*exp(-bulan*4.5);
        vec2 st = floor(d.xz/max(.2,d.y)*42.);
        c += step(.988,hash(st))*.5*smoothstep(.15,.4,h);
    }
    return c;
}
@DRAMA@
vec3 langitDrama(vec3 d) {
    sorot(); vec3 kb,c=langit(d); suar(eye+d*60.,-d,eye,d,60.,kb);
    int w=suasana();
    c*=mix(vec3(1.),vec3(.66,.6,.8),gelap/.6);
    float s=petir(), az=atan(d.x,-d.z), h=max(0.,d.y), id=floor(sec*1.7), g=9.;
    for(int i=0;i<3;i++) {
        float f=float(i), y=h*(13.+5.*f), a0=hash(vec2(floor(y),id+f)), a1=hash(vec2(floor(y)+1.,id+f));
        float x=-.5+.9*hash(vec2(id,3.))+f*.34*(hash(vec2(id,f))-.2)*(1.4-h)+.15*(mix(a0,a1,fract(y))-.5);
        g=min(g,abs(az-x)*(1.+.7*f));
    }
    c+=s*(vec3(.35,.4,.75)*.55+vec3(1.6,1.7,2.4)*(smoothstep(.014,.004,g)+.3*exp(-g*22.))*smoothstep(.02,.1,h));
    c+=berkas(eye,d,34.)*gelap*.05+kb;
    return sinema(c,eye+d*60.,.3);
}
#define sky langitDrama

vec3 sinarLampu(vec3 p, vec3 n) {
    vec3 c=vec3(0.),l; float d2,s=0.;
@LAMPU@
    c += vec3(1.6,.74,.24)*1.5*s*(.92+.08*sin(sec*11.));
    return c;
}
vec3 warna5(int i) {
    return i==0?vec3(.96,.25,.36):i==1?vec3(.12,.66,.92):i==2?vec3(1.,.78,.12):i==3?vec3(.26,.8,.46):vec3(.62,.38,.94);
}
vec3 dasar(int k, vec3 p, vec3 n, float a) {
    if(k>=230&&k<235) return warna5(k-230);
    if(k==100) {                                                // lantai hutan: jalan setapak, daun gugur
        float r=abs(p.x-1.1*sin(p.z*.045)), u=noise(p.xz*.9)+.5*noise(p.xz*3.1);
        vec3 c=mix(vec3(.62,.44,.28),vec3(.2,.38,.2),smoothstep(2.6,4.2,r+1.2*u));
        vec2 q=floor(p.xz*2.6), f=fract(p.xz*2.6)-.5; float h=hash(q);
        f-=.25*(vec2(hash(q+3.),hash(q+7.))-.5);
        c=mix(c,mix(vec3(.86,.5,.16),vec3(.5,.55,.18),h),step(.62,h)*step(length(f*vec2(1.,1.9)),.28));
        return c*(.82+.25*u*.6);
    }
    if(k==101) {
        float u=noise(p.xz*.35)+.4*noise(p.xz*2.7);
        return mix(vec3(.16,.42,.2),vec3(.42,.66,.24),smoothstep(.3,1.,u))*(.86+.2*step(.5,fract(noise(p.xz*5.)*3.)));
    }
    if(k==102) return mix(vec3(.24,.16,.15),vec3(.47,.31,.22),noise(vec2(sceneLocal.x*5.+sceneLocal.z*5.,p.y*.5)))*mix(vec3(.8,1.15,.75),vec3(1.),smoothstep(.0,2.6,p.y+noise(p.xz)));
    if(k==103) return mix(vec3(.07,.32,.22),vec3(.36,.6,.2),clamp(a*.55+.45*noise(p.xz*1.2+p.y)+.25*n.y,0.,1.));
    if(k==104||k==120) {                                        // bata merah Majapahit
        vec2 q=vec2((abs(n.x)>.5?p.z:p.x)*1.25,p.y*2.6); q.x+=.5*mod(floor(q.y),2.); vec2 r=abs(fract(q)-.5);
        vec3 c0=k==104?mix(vec3(.66,.25,.17),vec3(.88,.42,.25),hash(floor(q))):mix(vec3(.92,.5,.18),vec3(1.,.72,.3),hash(floor(q)));
        return mix(c0,c0*.55,smoothstep(.4,.46,max(r.x*.97,r.y*.94)))*(.9+.15*noise(p.xy*.6+a));
    }
    if(k==105) {                                                // laut berombak, buih di puncak
        float t0=sec, u=noise(p.xz*.55+vec2(t0*.8,-t0*.5))+.5*noise(p.xz*1.5-vec2(t0,t0*.4));
        int w=suasana();
        vec3 dl=w==1?vec3(.03,.13,.24):w==8?vec3(.07,.13,.36):vec3(.02,.4,.6), at=w==1?vec3(.1,.42,.5):w==8?vec3(.34,.3,.62):vec3(.16,.74,.78);
        vec3 c=mix(dl,at,smoothstep(-1.3,1.5,p.y+.8*(u-.7)));
        float b=smoothstep(.05,.012,abs(u-.86))*.55+smoothstep(1.02,1.5,p.y+.75*(u-.6));
        return mix(c,w==8?vec3(1.,.8,.66):vec3(.86,.97,1.),clamp(b,0.,1.)*(w==1?.8:.9));
    }
    if(k==106) {                                                // pasir pantai ke air
        float g=noise(p.xz*1.1)+.4*noise(p.xz*4.); vec3 c=mix(vec3(.96,.8,.52),vec3(.84,.64,.4),.5*g);
        float t0=-17.6+.9*sin(p.x*.2+sec*.9)+.4*sin(p.x*.5-sec*1.3);
        c=mix(c,vec3(.62,.46,.32),smoothstep(t0+3.,t0+.6,p.z));
        vec3 air=mix(vec3(.2,.78,.8),vec3(.04,.4,.7),smoothstep(t0,t0-14.,p.z));
        return mix(mix(c,air,smoothstep(t0+.1,t0-.1,p.z)),vec3(1.),smoothstep(.45,.2,abs(p.z-t0-.2*g)));
    }
    if(k==107) {                                                // layar jung
        float v=fract(sceneLocal.y*.95); vec3 c=a<.3?vec3(.96,.84,.6):a<.55?vec3(.86,.2,.17):a<.8?vec3(.95,.62,.24):vec3(.9,.86,.78);
        return c*(.84+.16*smoothstep(0.,.3,v))*(.9+.16*noise(p.xy*.8));
    }
    if(k==108) return mix(vec3(.3,.15,.1),vec3(.56,.3,.17),noise(vec2(sceneLocal.z*.8,sceneLocal.y*7.)))*(1.-.35*step(.88,fract(sceneLocal.y*1.9)))*(a<.5?vec3(1.):vec3(.85,.9,1.15));
    if(k==109) {                                                // batik kawung cokelat-emas
        vec2 q=fract(vec2(atan(sceneLocal.x,sceneLocal.z)*3.,sceneLocal.y*5.))-.5; float d=min(length(q*vec2(1.,2.)-vec2(0.,.0)),length(q*vec2(2.,1.)));
        return mix(vec3(.96,.72,.34),vec3(.36,.17,.12),smoothstep(.2,.26,abs(d-.3)));
    }
    if(k==110) {                                                // zirah sisik baja
        vec2 q=vec2(atan(sceneLocal.x,sceneLocal.z)*3.5,sceneLocal.y*7.); q.x+=.5*mod(floor(q.y),2.); vec2 r=fract(q)-vec2(.5,.75);
        return mix(vec3(.62,.68,.8),vec3(.22,.24,.36),smoothstep(.42,.56,length(r)));
    }
    if(k==111) return mix(vec3(.86,.17,.14),vec3(1.,.72,.22),step(.93,fract(sceneLocal.y*2.4)));
    if(k==112) return mix(vec3(.15,.34,.76),vec3(1.,.76,.28),step(.93,fract(sceneLocal.y*2.4)));
    if(k==113) return vec3(.42,.27,.2)*(.75+.5*noise(p.xy*9.+p.z*7.));
    if(k==114) return mix(vec3(.62,.13,.15),vec3(.98,.7,.26),step(.9,fract(sceneLocal.y*3.1)));
    if(k==115) return mix(vec3(.3,.26,.4),vec3(.9,.8,.6),step(.7,fract(sceneLocal.x*8.)));
    if(k==116) {
        vec2 q=fract(vec2(atan(sceneLocal.x,sceneLocal.z)*2.6,sceneLocal.y*4.))-.5;
        return mix(vec3(.03,.5,.38),vec3(1.,.76,.26),step(abs(length(q)-.26),.05));
    }
    if(k==117) {
        vec2 q=fract(vec2(atan(sceneLocal.x,sceneLocal.z)*2.6,sceneLocal.y*4.))-.5;
        return mix(vec3(.34,.13,.5),vec3(.95,.58,.24),step(abs(abs(q.x)+abs(q.y)-.3),.05));
    }
    if(k==118) return mix(vec3(.98,.92,.8),vec3(.88,.24,.2),step(.8,fract(atan(sceneLocal.x,sceneLocal.z)*1.9099))*step(.4,a));
    if(k==119) return mix(vec3(.42,.42,.48),vec3(.64,.62,.62),noise(p.xz*1.4+p.y*1.7))*mix(vec3(.8,1.1,.8),vec3(1.),smoothstep(-.2,.7,1.-n.y));
    if(k==121) {
        vec2 q=vec2((abs(n.x)>.5?p.z:p.x)*.42,p.y*.7); q.x+=.5*mod(floor(q.y),2.); vec2 r=abs(fract(q)-.5);
        vec3 c=mix(vec3(.74,.5,.34),vec3(.92,.68,.44),hash(floor(q)))*(.88+.2*noise(p.xy*.9));
        return mix(c,vec3(.42,.24,.2),smoothstep(.44,.48,max(r.x*1.,r.y*.97)));
    }
    if(k==122) {
        float q=p.x/1.5, h=hash(vec2(floor(q),floor(p.z*.2+floor(q)*.37)));
        return mix(vec3(.4,.2,.14),vec3(.56,.3,.19),h)*(1.-.5*step(.47,abs(fract(q)-.5)));
    }
    if(k==123) return vec3(.6,.34,.2)*(.9+.2*n.y);
    if(k==124) return vec3(.16,.1,.13);
    if(k==125) {
        float u=noise(p.xz*.3)+.5*noise(p.xz*1.3); vec3 c=mix(vec3(.74,.47,.27),vec3(.52,.36,.2),smoothstep(.4,1.,u));
        return mix(c,vec3(.4,.46,.18),smoothstep(.85,1.05,noise(p.xz*.17+4.)+.3*u))*(.86+.2*step(.72,noise(p.xz*3.3)));
    }
    if(k==126) return mix(mix(vec3(.2,.42,.4),vec3(.36,.56,.36),noise(p.xz*.05)),vec3(.66,.58,.7),smoothstep(18.,60.,p.y+7.*noise(vec2(atan(p.x,p.z)*20.,p.y*.08))));
    if(k==127) return vec3(1.,.985,.96);
    if(k==130) return mix(vec3(.2,.5,.26),vec3(1.,.76,.28),step(.93,fract(sceneLocal.y*2.4)));
    if(k==132) {
        float r=fract(sceneLocal.x*1.7+sceneLocal.z*1.7);
        return mix(vec3(.42,.16,.13),vec3(.72,.33,.2),smoothstep(0.,.5,r))*(.75+.35*fract(sceneLocal.y*3.));
    }
    if(k==133) return vec3(.98,.96,.9);
    // Pakaian (busana.py)
    if(k==252) return vec3(.8,.85,.92);                                      // helm baja
    if(k==251) return vec3(.96,.76,.36)*(.84+.2*step(.45,fract(length(sceneLocal.xz)*9.)));   // caping anyaman
    if(k==250) return vec3(.22,.13,.4);                                      // toga doktor
    if(k==247) return mix(vec3(.12,.36,.86),vec3(.98,.82,.3),step(.9,fract(sceneLocal.y*3.1)));   // seragam pengawal
    if(k==245) return vec3(.1,.5,.36);                                       // mantel menteri
    if(k==243) return mix(vec3(.98,.95,.86),vec3(.95,.4,.24),step(.5,fract(sceneLocal.y*5.)));    // kaos garis tukang kebun
    if(k==242) return vec3(.97,.98,1.);
    if(k==240) {                                                             // jubah raja: brokat
        vec2 q=fract(vec2(atan(sceneLocal.x,sceneLocal.z)*2.6,sceneLocal.y*4.))-.5;
        return mix(vec3(.78,.07,.17),vec3(1.,.68,.2),step(abs(abs(q.x)+abs(q.y)-.3),.045));
    }
    if(k==241) {                                                             // kostum badut
        float b=mod(floor(atan(sceneLocal.x,sceneLocal.z)*1.27+2.)+floor(sceneLocal.y*3.6),2.);
        return mix(vec3(.96,.2,.55),vec3(.12,.74,.72),b);
    }
    if(k==244) {                                                             // kotak-kotak: serbet dan gaun
        vec2 q=step(.5,fract(sceneLocal.xy*3.2)); return mix(vec3(1.,.96,.94),vec3(.98,.36,.5),.5*(q.x+q.y));
    }
    if(k==248) return vec3(.17,.2,.34);                                                      // celana
    if(k==246) return vec3(.98,.97,.99);
    if(k==249) return vec3(.16,.4,.78);
    if(k==253) return vec3(.78,.5,.26);
    if(k==254) return vec3(.87,.14,.18);
    if(k==255) return vec3(.1,.55,.38);
    if(k==150) {                                                // lantai marmer
        vec2 q = p.xz/1.9; float c0 = mod(floor(q.x)+floor(q.y),2.);
        vec2 r = abs(fract(q)-.5);
        vec3 c = mix(vec3(.93,.72,.5), vec3(.66,.25,.24), c0)*(.92+.12*noise(p.xz*1.1+3.*c0));
        float w = .012+.0016*distance(eye,p);
        return mix(c, vec3(.36,.13,.14), smoothstep(.5-w,.5,max(r.x,r.y))*(1.-smoothstep(20.,50.,distance(eye,p))));
    }
    if(k==151) {                                                // lantai papan gudang
        float q = p.x/1.3; float h = hash(vec2(floor(q),floor(p.z*.22+floor(q)*.37)));
        return mix(vec3(.3,.3,.46),vec3(.42,.42,.58),h)*(1.-.5*step(.47,abs(fract(q)-.5)));
    }
    if(k==140) {                                                // air kolam toska beriak
        vec2 q = p.xz*.9;
        float r = noise(q*1.3+vec2(sec*.7,-sec*.5))+.6*noise(q*2.7-vec2(sec*.9,sec*.3));
        vec3 c = mix(vec3(.02,.36,.42),vec3(.06,.62,.58),smoothstep(.45,1.1,r));
        return mix(c, vec3(.75,1.,.92), smoothstep(.055,.02,abs(r-.86)));
    }
    if(k==141) {                                                // karpet merah bermotif
        vec2 q = p.xz; if(abs(n.z)>.5) q = p.xy; if(abs(n.x)>.5) q = p.zy;
        q = fract(q*.8)-.5; float d = abs(q.x)+abs(q.y);
        vec3 c = mix(vec3(.7,.07,.16),vec3(.52,.04,.14),step(.25,d));
        return mix(c, vec3(.98,.64,.22), step(abs(d-.37),.03)+step(d,.07));
    }
    if(k==142) {                                                // dinding aula: damask merah, lis kayu bawah
        float u = abs(n.x)>.5?p.z:p.x;
        vec2 q = vec2(u*.55,p.y*.42); q.x += .5*mod(floor(q.y),2.); vec2 r = fract(q)-.5;
        float d = length(r*vec2(1.25,1.)), f = .27+.08*cos(4.*atan(r.y,r.x));
        vec3 c = mix(vec3(.3,.17,.4),vec3(.42,.25,.52),smoothstep(f+.02,f-.02,d));
        c = mix(c, vec3(.86,.6,.32), smoothstep(.03,.015,abs(d-f)));
        c *= .86+.2*noise(vec2(u*.4,p.y*.5));
        if(p.y<2.6) c = mix(vec3(.4,.17,.14),vec3(.26,.1,.1),step(.44,max(abs(fract(u*.45)-.5),abs(p.y/2.6-.5)*.98)));
        return abs(p.y-2.7)<.12?vec3(1.,.7,.2):c;
    }
    if(k==143) {                                                // ubin kolam
        vec2 q = fract(vec2((abs(n.x)>.5?p.z:p.x),p.y)*2.)-.5;
        return mix(vec3(.12,.6,.62),vec3(.85,.95,.9),step(.44,max(abs(q.x),abs(q.y))));
    }
    if(k==144) {                                                // bata gudang biru-ungu
        vec2 q = vec2((abs(n.x)>.5?p.z:p.x)*.6,p.y*1.2); q.x += .5*mod(floor(q.y),2.); vec2 r = abs(fract(q)-.5);
        return mix(mix(vec3(.17,.2,.42),vec3(.27,.3,.54),hash(floor(q))),vec3(.07,.1,.3),smoothstep(.43,.47,max(r.x*.98,r.y*.95)));
    }
    if(k==145||k==146) {                                        // papan peti
        float v = fract(sceneLocal.y*3.4+.12*sin(sceneLocal.x*2.));
        vec3 c = k==145?mix(vec3(.56,.26,.12),vec3(.74,.4,.18),noise(vec2(sceneLocal.x*2.,sceneLocal.y*14.))):vec3(.2,.5,.9);
        return c*(1.-.45*step(.9,v));
    }
    if(k==147) {                                                // kaca patri
        vec2 q = vec2(p.z*1.1,p.y*.8); q.x += .5*mod(floor(q.y),2.); vec2 r = fract(q)-.5; float h = hash(floor(q));
        vec3 c = h<.25?vec3(.98,.66,.2):h<.5?vec3(.2,.62,.92):h<.75?vec3(.92,.3,.42):vec3(.3,.78,.56);
        return mix(c, vec3(.1,.06,.1), step(.43,max(abs(r.x),abs(r.y))));
    }
    if(k==152) return vec3(.74,.73,.72)*(.93+.1*noise(p.xz*1.3+p.y));
    if(k==155) return mix(vec3(.5,.26,.12), vec3(.84,.54,.28), .5+.25*sin(p.y*3.+p.x*1.7+p.z*2.3)+.1*sin(p.y*40.+p.x*9.));
    if(k==156) return vec3(.16,.17,.21);
    if(k==157) return vec3(.78,.82,.88);
    if(k==158) return vec3(.98,.7,.26);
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
    if(k==190) {                                                // kulit buaya
        vec2 q = sceneLocal.xz*3.2; q.x += .5*mod(floor(q.y),2.); vec2 r = abs(fract(q)-.5);
        return mix(vec3(.24,.62,.2),vec3(.13,.44,.17),smoothstep(.3,.48,max(r.x,r.y))*.8);
    }
    if(k==191) return vec3(.86,.86,.46)*(1.-.14*step(.8,fract(sceneLocal.z*3.)));
    if(k==193) return vec3(1.,.98,.9);
    if(k==194) return vec3(.07,.035,.05);
    if(k==189) return vec3(.36,.17,.12);
    if(k==192) return vec3(.95,.42,.5);
    return vec3(.5);
}
bool menyala(int k) {return k==80||k==128||k==129||k==131||k==196||k==178||k==195||(k>=197&&k<=199)||(k>=200&&k<216);}
vec3 cahaya(int k, vec3 p) {
    if(k==80) return langit(normalize(p-eye));
    if(k==178) return vec3(3.,1.5,.4);
    if(k==128) return vec3(3.2,1.25,.22);
    if(k==129) return vec3(3.,2.3,.9);
    if(k==131) return suasana()==6?vec3(2.4,1.7,.7):vec3(1.7,.85,.25);
    if(k==196) return vec3(2.6,1.55,.55);
    if(k==195) return vec3(3.,2.5,1.4);
    if(k==200) return vec3(1.35,.42,.06);                        // panah tarikan
    if(k==201) return mix(vec3(1.05,1.03,.95),vec3(2.2,1.9,1.2),(suasana()==5?1.:0.));                      // lampu depan
    if(k==197) return vec3(1.,.3,.2);
    if(k==198) return vec3(2.8,.3,.2);
    if(k==199) return vec3(1.,.96,.82);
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
        vec3 bayang = T_BAYANG[suasana()], terang = T_TERANG[suasana()];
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
        if(k==140) {vec3 rr=reflect(-v,normalize(vec3(.05*sin(p.x*3.+sec*2.),1.,.05*cos(p.z*3.-sec*1.7)))); c = mix(c, langit(vec3(rr.x,abs(rr.y),rr.z)), .1+.35*pow(1.-abs(v.y),4.));}
        if(k==157||k==158) c += base*(.45*pow(max(0.,r.y),4.)+.7*pow(max(0.,dot(r,normalize(sun))),24.));
    }
    
    if(k==105) {vec3 rr=reflect(-v,normalize(n+vec3(.1*sin(p.x*2.+sec*2.),2.,.1*cos(p.z*2.-sec*1.7)))); c = mix(c, langit(vec3(rr.x,abs(rr.y),rr.z)), .12+.45*pow(1.-abs(v.y),5.));}
    float d = distance(eye,p);
    float haze = k==80?0.:1.-exp(-T_TEBAL[suasana()]*max(d-9.,0.)*(suasana()==0?1.25-.5*smoothstep(0.,14.,p.y):1.));
    c = mix(c, T_KABUT[suasana()], haze);
    float lum = dot(c, vec3(.2126,.7152,.0722));
    c = max(vec3(0.), mix(vec3(lum), c, k==80?.9:.8));
    // Netralkan kabut alpine engine yang diterapkan sesudah hook ini.
    float fogBase = 1.-exp(-mix(.0068,.00153,wide)*max(0.,d-6.));
    float f = min(.6, mix(fogBase, 1.-exp(-.014*d), storm));
    vec3 hz = mix(mix(air, vec3(1.,.745,.671), dawn*.69), vec3(.157,.261,.489), storm);
    col = max(vec3(0.), (c-f*hz)/(1.-f));
}

#define SCENE_FINISH
vec3 finish(vec3 col,int k,vec3 p,vec3 n,float dist) {
    if(k==8) col = vec3(.035,.025,.05)+sinarLampu(p,n)*.03;
    return dramatis(col,k,p,n,k>=80&&menyala(k));
}
