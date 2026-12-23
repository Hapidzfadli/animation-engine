// Pencahayaan wajah malam: kunci hangat dari lampu untai, isi ungu langit kota, pantulan biru kolam dari bawah.
#define ACTOR_LIGHTING
vec3 accessory(vec2 p,vec3 skin,float who) {return skin;}

vec3 portrait(vec3 base,vec3 n,vec3 view,vec3 local,float who) {
    vec3 key=normalize(vec3(-.57,.71,.58));
    vec3 bounce=normalize(vec3(.28,-.83,.46));
    float nv=sat(dot(n,view));
    float facing=smoothstep(-.63,.87,dot(n,key));
    vec3 lightMix=mix(vec3(.64,.62,.8),vec3(1.1,1.04,.97),facing);
    lightMix+=vec3(.06,.16,.24)*pow(sat(dot(n,bounce)),2.);
    float edge=sat(1.-nv);
    lightMix*=1.-.234*edge*edge;
    lightMix*=1.-.159*smoothstep(.57,1.,-local.y);
    lightMix+=vec3(.1,.1,.2)*pow(sat(dot(n,normalize(vec3(.89,.14,.33)))),4.);
    vec3 c=base*lightMix;
    c+=smoothstep(.6,.97,base.b)*vec3(.045,.05,.063)*pow(sat(dot(n,normalize(view+key))),18.);
    c+=vec3(.12,.1,.22)*pow(edge,3.)*smoothstep(-.19,.42,n.x);
    return mix(vec3(.07,.06,.14),c,smoothstep(.016,.086,nv+.024*local.y));
}
