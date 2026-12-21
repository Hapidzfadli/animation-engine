// Soft wrap key, blue skylight, warm dashboard return, cap and chin occlusion.
#define ACTOR_LIGHTING
vec3 accessory(vec2 p,vec3 skin,float who) {
    if(who!=13. && who!=14.)return skin;
    vec2 q=vec2(abs(p.x),p.y);
    vec2 o=q-vec2(.148,-.014);
    float temple=smoothstep(.174,.357,q.x);
    float side=abs(q.y+.021-.042*temple);
    float band=mix(.124,.048,temple)-side;
    float hole=length(o*vec2(.86,1.))-.099;
    float seam=min(hole,band);
    vec3 leather=mix(vec3(.064,.072,.128),vec3(.176,.209,.287),smoothstep(-.06,.071,p.y));
    leather+=.065*smoothstep(.7,.96,cos(p.x*31.+p.y*14.));
    leather+=vec3(.28,.31,.29)*exp(-sq((seam-.007)*289.));
    skin*=1.-.22*exp(-sq((seam+.005)*90.));
    return mix(skin,leather,smoothstep(-.003,.002,seam));
}

vec3 portrait(vec3 base,vec3 n,vec3 view,vec3 local,float who) {
    vec3 key=normalize(vec3(-.57,.71,.58));
    vec3 bounce=normalize(vec3(.28,-.83,.46));
    float nv=sat(dot(n,view));
    float diffuse=dot(n,key);
    float facing=smoothstep(-.63,.87,diffuse);
    vec3 lightMix=mix(vec3(.435,.536,.719),vec3(1.041,1.02,.987),facing);
    lightMix+=vec3(.162,.108,.062)*pow(sat(dot(n,bounce)),3.);
    float edge=sat(1.-nv);
    lightMix*=1.-.234*edge*edge;
    float y=local.y;
    float cap=who==16.?.29:who==14.?.405:1.15;
    float shadow=smoothstep(cap-.385,cap+.08,y+.095*local.x);
    lightMix*=mix(vec3(1.),vec3(.604,.687,.778),shadow);
    lightMix*=1.-.159*smoothstep(.57,1.,-y);
    lightMix+=vec3(.075,.107,.159)*pow(sat(dot(n,normalize(vec3(.89,.14,.33)))),4.);
    vec3 c=base*lightMix;
    float matte=smoothstep(.6,.97,base.b);
    c+=matte*vec3(.045,.05,.063)*pow(sat(dot(n,normalize(view+key))),18.);
    c+=vec3(.081,.137,.184)*pow(edge,3.)*smoothstep(-.19,.42,n.x);
    return mix(vec3(.068,.072,.133),c,smoothstep(.016,.086,nv+.024*y));
}
