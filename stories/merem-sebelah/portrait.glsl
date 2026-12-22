// Pencahayaan wajah lembut (resep "Terus, Terus... Hop!"): kunci membungkus, isi langit biru, pantulan hangat.
#define ACTOR_LIGHTING
vec3 accessory(vec2 p,vec3 skin,float who) {return skin;}

vec3 portrait(vec3 base,vec3 n,vec3 view,vec3 local,float who) {
    vec3 key=normalize(vec3(-.57,.71,.58));
    vec3 bounce=normalize(vec3(.28,-.83,.46));
    float nv=sat(dot(n,view));
    float facing=smoothstep(-.63,.87,dot(n,key));
    vec3 lightMix=mix(vec3(.435,.536,.719),vec3(1.041,1.02,.987),facing);
    lightMix+=vec3(.162,.108,.062)*pow(sat(dot(n,bounce)),3.);
    float edge=sat(1.-nv);
    lightMix*=1.-.234*edge*edge;
    lightMix*=1.-.159*smoothstep(.57,1.,-local.y);
    lightMix+=vec3(.075,.107,.159)*pow(sat(dot(n,normalize(vec3(.89,.14,.33)))),4.);
    // Setelah lampu padam: cahaya bulan biru, wajah tetap terbaca.
    lightMix*=mix(vec3(1.),vec3(.7,.78,1.02),gelap());
    vec3 c=base*lightMix;
    c+=smoothstep(.6,.97,base.b)*vec3(.045,.05,.063)*pow(sat(dot(n,normalize(view+key))),18.);
    c+=vec3(.081,.137,.184)*pow(edge,3.)*smoothstep(-.19,.42,n.x);
    return mix(vec3(.068,.072,.133),c,smoothstep(.016,.086,nv+.024*local.y));
}
