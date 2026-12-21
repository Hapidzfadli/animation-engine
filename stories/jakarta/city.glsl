// Stylized tropical afternoon. Materials 300+ are the mirrored side of the street.
void deform(inout vec3 p, inout vec3 n) {}

float puff(vec2 p,vec2 c,vec2 r) {return length((p-c)/r);}
vec3 senja(vec3 d) {
    float h = max(0.,d.y);
    vec3 c=mix(vec3(1.21,.85,.54),vec3(.34,.792,.985),smoothstep(.0,.39,h));
    c=mix(c,vec3(.046,.389,.851),smoothstep(.29,.75,h));
    vec2 p=d.xy/max(.1,-d.z);
    float cloud=min(puff(p,vec2(-.31,.51),vec2(.24,.088)),
                    puff(p,vec2(-.187,.56),vec2(.095,.118)));
    cloud=min(cloud,puff(p,vec2(-.098,.521),vec2(.056,.065)));
    cloud=min(cloud,puff(p,vec2(-.106,.479),vec2(.129,.03)));
    cloud=min(cloud,puff(p,vec2(.29,.392),vec2(.172,.154)));
    cloud=min(cloud,puff(p,vec2(.162,.379),vec2(.113,.061)));
    cloud=min(cloud,puff(p,vec2(.242,.33),vec2(.228,.035)));
    cloud=min(cloud,puff(p,vec2(.157,.823),vec2(.165,.034)));
    cloud=min(cloud,puff(p,vec2(.214,.854),vec2(.071,.061)));
    cloud+=.066*(noise(p*.84)-.5)+.019*(noise(p*2.7)-.5);
    vec3 cumulus=mix(vec3(1.18,1.05,.888),vec3(.98,.929,.932),smoothstep(.84,.93,cloud));
    cumulus=mix(cumulus,vec3(.77,.839,.94),.68*smoothstep(.42,.49,-p.y+.93)*step(.47,p.y));
    c=mix(c,cumulus,1.-smoothstep(.983,1.006,cloud));
    float s=length(p-vec2(-.122,.259));
    return c+vec3(1.,.705,.307)*(.6*exp(-s*8.)+.66*(1.-smoothstep(.047,.049,s)));
}
#define sky senja

vec3 lamp(int k) {
    if(k==90)return vec3(2.8,1.46,.52);
    if(k==91)return vec3(.29,1.38,1.86);
    if(k==92)return vec3(2.42,.105,.18);
    if(k==93)return vec3(1.92,.29,.94);
    if(k==94)return vec3(1.5,1.69,1.85);
    if(k==95)return vec3(.12,1.69,.97);
    return vec3(1.98,.62,.07);
}

vec3 kantor(int k,vec3 p,vec3 n){
    float id=float(k-100);
    float u=abs(n.x)>.707?p.z:p.x;
    vec2 tile=vec2(u/(1.55+.26*mod(id,3.)),p.y/(2.1+.17*mod(id,4.)));
    vec2 cell=floor(tile), f=fract(tile);
    float pane=hash(cell+id*135.);
    float band=hash(vec2(id,cell.y));
    float key=dot(n,normalize(vec3(-.72,.25,.6)));
    vec3 lo=mix(vec3(.06,.182,.39),vec3(.035,.335,.455),hash(vec2(id,2.)));
    vec3 hi=mix(vec3(.235,.69,.919),vec3(.258,.821,.815),hash(vec2(id,5.)));
    float angle=.49+.28*key+.2*smoothstep(5.,39.,p.y);
    vec3 glass=mix(lo,hi,angle);
    glass*=.8+.11*band+.11*pane+.075*f.y;
    vec3 reflected=reflect(normalize(p-eye),n);
    float line=sin(reflected.x*16.+reflected.z*8.+p.y*.053+id);
    glass+=vec3(.105,.145,.152)*smoothstep(.39,.45,line);
    glass+=vec3(.17,.155,.115)*smoothstep(.9,.94,line);
    float glint=smoothstep(.87,.98,dot(n,normalize(vec3(-.78,.0,.48))));
    glass=mix(glass,vec3(1.17,.83,.54),.79*glint);
    if(abs(n.y)>.67)return vec3(.68,.81,.909);
    if(f.x<.045||f.y<.087)glass*=.672;
    if(f.y>.95)glass+=vec3(.087,.124,.129);
    if(mod(id,3.)<.5&&mod(cell.x,4.)==0.&&f.x<.19)glass+=vec3(.25,.269,.26);
    if(pane>.91 && f.x>.08 && f.y>.21 && f.y<.81)glass=mix(glass,vec3(1.,.85,.69),.55);
    return glass;
}

vec3 city(int k, vec3 p, vec3 n,float grit) {
    if(k==80)return senja(normalize(p-eye));
    if(k>=100 && k<120)return kantor(k,p,n);
    if(k>=90 && k<100)return lamp(k);
    vec3 c=vec3(.13,.17,.27);
    vec3 v=normalize(eye-p);
    float edge=pow(1.-abs(dot(n,v)),3.);
    if(k==81)c=vec3(.065,.084,.142);
    if(k==82)c=vec3(.23,.31,.4);
    if(k==83)c=vec3(.73,.79,.84);
    if(k==84){
        float stripe=fract(.1*p.x+.20*p.y+.11*p.z+1.13*n.x+.14*n.z);
        c=vec3(.035,.124,.236)+vec3(.12,.28,.37)*smoothstep(-.08,.73,n.y);
        c+=vec3(.12,.20,.21)*(step(.68,stripe)-step(.855,stripe));
        c+=vec3(.071,.148,.24)*edge;
    }
    if(k==85)c=vec3(.977,.205,.168);
    if(k==86)c=vec3(.051,.586,.92);
    if(k==87)c=vec3(.035,.42,.31);
    if(k==88)c=vec3(.98,.58,.079);
    if(k==89)c=vec3(.45,.245,.149);
    if(k==120)c=mix(vec3(.032,.26,.25),vec3(.43,.74,.163),smoothstep(.36,.6,n.y-.38*n.x));
    if(k==121)c=vec3(1.,.949,.808);
    if(k==122)c=vec3(1.39,.72,.04)+vec3(.16,.28,.048)*n.x;
    if(k==123)c=vec3(.037,.042,.081);
    if(k==124)c=vec3(1.29,.73,.28);
    if(k==125)c=vec3(.26,.114,.202);
    if(k==126)c=vec3(1.14,.21,.078);
    if(k==127)c=vec3(.096,.675,.68);
    if(k==128)c=vec3(.25,.47,.73);
    if(k==129)c=vec3(1.19,.99,.63);
    if(k==130)c=vec3(.28,.36,.48)*(.84+.2*step(.047,fract(p.z*.77))*step(.035,fract(p.x*.77)));
    if(k==131)c=vec3(.865,.906,.925);
    if(k==132)c=vec3(.035,.255,.384);
    if(k==133)c=vec3(1.12,.529,.038);
    if(k==134){
        vec3 r=reflect(-v,n);
        c=mix(vec3(.033,.102,.216),vec3(.221,.567,.79),smoothstep(-.3,.85,r.y));
        float mark=fract(r.x*.78+r.z*.46+p.y*.39);
        c+=vec3(.18,.29,.32)*((step(.155,mark)-step(.242,mark))+.74*(step(.269,mark)-step(.301,mark)));
        c+=vec3(.06,.12,.15)*step(.54,n.y);
    }
    if(k==135)c=mix(vec3(.031,.38,.32),vec3(.45,.78,.24),smoothstep(-.18,.23,abs(n.y)-.39-.3*n.x));
    if(k==136)return vec3(.105,.138,.203);
    if(k==137)c=vec3(.015,.604,.597)*(.92+.08*cos(97.*p.y+4.*p.x));
    if(k==139 || k==140 || k==141){
        vec3 leather=k==139?vec3(.694,.282,.146):k==140?vec3(.914,.496,.237):vec3(1.17,.915,.578);
        float wrap=smoothstep(-.58,.76,dot(n,normalize(vec3(-.54,.77,.58))));
        c=leather*mix(vec3(.54,.57,.76),vec3(1.,.943,.896),wrap);
        return c+.08*edge+.029*grit;
    }
    if(k==138){
        vec3 r=reflect(-v,n);
        float line=.5+.5*cos(11.*r.y+2.4*r.x);
        return mix(vec3(.51,.26,.103),vec3(1.41,1.031,.432),.52*line+.48*sat(.63+n.y));
    }
    float l=dot(n,normalize(vec3(-.79,.74,.46)));
    float key=.6*smoothstep(-.28,-.09,l)+.4*smoothstep(.32,.49,l);
    vec3 ambient=mix(vec3(.49,.611,.814),vec3(1.11,1.01,.86),key);
    if(k==120 || k==135)ambient+=.13;
    if(k==134||k==86||k==83||k==85||k==133)ambient+=vec3(.079,.094,.111);
    c*=ambient;
    if(k==84 || k==86 || k==85 || k==83 || k==88 || k==133){
        c+=vec3(.09,.123,.14)*step(.33,dot(n,vec3(-.19,.76,-.39)));
        c+=vec3(.8,.69,.489)*pow(max(0.,dot(reflect(-v,n),normalize(vec3(-.68,.72,-.31)))),19.);
        c+=vec3(.12,.14,.156)*smoothstep(.34,.48,n.y);
    }
    if(k!=121&&k!=122)c+=edge*vec3(.075,.149,.21);
    c+=vec3(.024,.014,.009)*grit;
    return c;
}

vec3 road(vec2 x,vec3 reflection,float slope) {
    vec3 a=texture(field,x*vec2(.27,.45)).xyz-.5;
    vec3 b=texture(field,x*vec2(.042,.127)).xyz-.5;
    float pool=smoothstep(-.19,.23,b.x+.48*a.x+.2*b.y);
    float grit=.5*a.z+.43*a.y+.1*b.z;
    float dist=length(eye.xz-x);
    float wet=.048+.15*pool+.045*grit+.073*(1.-slope);
    vec3 c=vec3(.202,.254,.362)+grit*.056;
    float lane=abs(x.x);
    float white=0.;
    if(abs(lane-9.3)<.108 || (abs(lane-4.8)<.096 && mod(x.y,8.)<3.85))white=.82;
    if(x.y<-.3 && x.y>-4.6 && mod(x.x+.39,1.1)<.65 && lane<9.2)white=1.;
    if(abs(x.y-.52)<.17 && lane<9.2)white=1.;
    if(abs(lane-.19)<.07 && (x.y>0. || x.y< -5.))c=vec3(.88,.52,.091);
    c=mix(c,vec3(.826,.894,.936)+grit*.17,white*.88);
    c+=vec3(.191,.124,.048)*exp(-sq((x.x+3.)*.145));
    c+=vec3(.057,.04,.061)*pool;
    return c+reflection*wet*(1.-.44*white)*(.84+.28*smoothstep(5.,22.,dist));
}

void paint(inout vec3 col,int k,vec3 p,vec3 n,float nl,float a,float grit) {
    if(k<80)return;
    if(k==80 && p.y<0.)k=380;
    bool mirror=k>=300 && p.y<0.;
    int mat=k>=300?k-300:k;
    vec3 pos=p;
    vec2 street=vec2(0.);
    if(mirror){
        street=mix(eye.xz,p.xz,eye.y/(eye.y-p.y));
        pos.y*=-1.;
        n.y*=-1.;
        vec3 waves=texture(field,street*vec2(.13,.51)).xyz-.5;
        pos.y+=waves.y*.94+waves.x*.62;
        pos.xz+=.17*waves.zx;
    }
    vec3 c=city(mat,pos,n,grit);
    if ((mat==91 || mat==92) && abs(pos.x)<1.45 &&
        ((abs(pos.z+6.51)<.6 && pos.y>3.9) || (abs(pos.z-28.3)<.45 && pos.y>1.8))) {
        float beacon=.5+.5*sin(sec*12.0+3.14159*step(0.,pos.x));
        c*=.24+1.88*smoothstep(.25,.88,beacon);
    }
    float d=distance(eye,p);
    float haze=1.-exp(-.0063*max(d-12.,0.));
    if(mat==121 || mat==122)haze*=.22;
    if(mat==80)haze=0.;
    c=mix(c,vec3(.582,.814,.959)+vec3(.36,.102,.008)*exp(-abs(p.y)*.052),haze);
    if(mirror)c=road(street,c,eye.y/length(eye-vec3(street.x,0.,street.y)));
    if(mirror || (mat>80 && (mat<90||mat>=120))){
        vec3 pt=mirror?vec3(street.x,.003,street.y):p;
        vec3 sc=(solar*vec4(pt,1.)).xyz*.5+.5;
        sc.z-=.00078;
        float direct=0.;
        for(int sunTap=0;sunTap<5;sunTap++){
            float ang=float(sunTap)*1.25664;
            direct+=.2*texture(shade,sc+vec3(cos(ang)*.00035,sin(ang)*.00035,0.));
        }
        c*=mix(vec3(.736,.822,.921),vec3(1.05,1.,.95),direct);
        if(!mirror&&p.y<4.2&&abs(p.x)<10.&&mat!=136&&mat!=123){
            c+=vec3(.198,.133,.061)*smoothstep(.37,.56,dot(n,vec3(-.52,.751,-.59)));
        }
        if(mirror)c+=vec3(.101,.067,.044)*direct;
    }
    if(!mirror && pos.x>9.9 && pos.x<16.8 && pos.y<2.28 && pos.z< -5. && pos.z> -14.){
        for(int j=-1;j<2;j++){
            vec3 at=vec3(12.34+float(j)*1.59,2.01,-9.51+float(j)*1.74);
            float r=length(at-pos);
            c+=vec3(.352,.181,.039)*exp(-r*1.02);
        }
    }
    // Neutralise the alpine aerial perspective applied after the scene hook.
    float tr=exp(-mix(.0068,.00153,wide)*max(0.,d-6.));
    col=(c-(1.-tr)*air)/tr;
}
