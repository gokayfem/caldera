// @surface marble
// Slipped breccia with secondary calcite veins and a flush polished face.
Surface surface(vec2 p){
    vec2 cut=vec2(p.x+.38*sin(TAU*p.y)*.19,p.y);
    vec2 v=cut+.097*drift(cut,3.)+.019*drift(cut,13.)+.005*drift(p,32.);
    Cell g=vor(v,vec2(4.,3.),.95);
    Cell cracks=vor(v+.025*drift(v,6.),vec2(10.,8.),1.);
    float w=fb(v,9.)+.32*fb(p,48.);
    float grain=fb(p,125.);
    float calc=1.-ss(.009,.032+.023*ss(-.33,.36,w),g.edge+.008*grain);
    float glaze=1.-ss(.002,.013,cracks.edge+.003*grain);
    float cirrus=bell((pn(v,vec2(5.,2.))+.42*w+.09*grain)*14.);
    float vein=max(calc,glaze*.68)*.93+cirrus*.28;
    float vugs=ss(.12,.42,fb(v,vec2(21.,10.))-.22*w);
    vec3 pigment=ink(vec3(.245,.063,.056),vec3(.62,.271,.193),.2+g.seed*.36+w*.52+pores*.75);
    pigment=ink(pigment,vec3(.78,.505,.408),.29*bell(g.edge*13.)+.14*vugs);
    pigment=ink(pigment,vec3(.975,.878,.74),vein*(.83+.23*w+.14*grain));
    return Surface(pigment*(1.+local*.54+.079*grain+.022*sand),.5+.055*w+.023*vein+.006*sand+.035*pores,.22+.058*w-.09*vein+.038*sand+.14*pores,0.);
}
// @surface hammer
// Planishing depressions. Each tool impression has its own tilt and a raised shoulder.
Surface surface(vec2 p){
    vec2 f=vec2(23.,25.);
    vec2 q=p+.003*drift(p,31.);
    vec2 z=q*f; float h=0.,peak=0.,tilt=0.,pressure=0.;
    for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){
        vec2 k=vec2(i,j);vec3 t=hash32(mod(floor(z)+k,f));
        vec2 d=fract(z)-k-.5-.75*(t.xy-.5);
        float r=length(d*vec2(1.,.91)) / (.51+.21*t.z);
        float footprint=sq(max(1.-r*r,0.));
        h+=footprint*(.76+.25*t.y+.46*dot(d,t.xz-.5));
        peak+=bell((r-.91)*7.)*.65;
        tilt+=footprint*(t.z-.5);pressure+=footprint;
    }
    float fine=fb(p,53.)+.34*pores;
    float soot=ss(.12,.42,fb(p,3.)+.31*fine);
    vec3 c=ink(vec3(.69,.292,.159),vec3(1.,.666,.448),.71+.27*fine+.39*tilt-.58*soot);
    return Surface(c*(1.+local*.29+.031*sand),.65-.39*h+.036*peak+.027*fine+.007*sand+.05*pores,.25+.073*fine+.09*soot-.046*pressure+.03*sand,.994-.14*soot);
}
// @surface oxide
Surface surface(vec2 p){
    vec2 w=p+.086*drift(p,3.);
    float f=fb(w,vec2(6.,4.))+.49*fb(w,20.)+.21*fb(p,93.);
    float streak=fb(w,vec2(87.,8.));
    float oxide=ss(-.14,.024,f+.1*streak+.21*pores);
    float scale=fb(p,115.)+.21*sand;
    float azurite=ss(-.02,.39,fb(w+.711,6.)+.32*scale+.13*streak);
    vec3 green=ink(vec3(.09,.23,.203),vec3(.415,.729,.617),.26+.44*f+.46*azurite+.25*scale);
    vec3 cu=ink(vec3(.274,.109,.068),vec3(.937,.552,.336),ss(-.32,-.62+.7,-f-.39+scale*.15));
    vec3 c=ink(cu,green,oxide)*(1.+local*.36+.13*streak+.058*sand);
    return Surface(c,.37+.17*oxide+.08*f+.036*scale+.011*sand+.048*pores,.28+.45*oxide+.1*scale+.09*streak,1.-.99*oxide);
}
// @surface tile
Surface surface(vec2 p){
    vec2 u=p+.006*drift(p,7.)+.0016*drift(p,54.);
    vec2 g=u*6.;vec2 d=fract(g)-.5;
    vec3 t=hash32(mod(floor(g),6.));
    float e=-rectDist(d,vec2(.484),.052);
    float face=ss(-.004,.011,e), bezel=ss(-.013,.064,e);
    float pool=fb(p,18.)+.27*pn(p,213.);
    float angle=dot(d,t.xy-.5);
    vec3 body=ink(vec3(.02,.132,.174),vec3(.124,.588,.593),.055+.58*t.z+.17*pool+.06*pores);
    body*=1.-.21*bell((e-.036)*19.);
    vec3 cement=vec3(.507,.502,.433)*(.86+.31*pool+.28*sand);
    float h=mix(.14+.061*sand,.642+angle*.24+.032*pool+.012*pores,bezel);
    return Surface(mix(cement,body*(1.+local*.23+.02*sand),face),h,mix(.83,.145+.105*pool+.056*t.y,face),0.);
}
// @surface plaster
Surface surface(vec2 p){
    vec2 v=p+.034*drift(p,4.);
    float lime=fb(v,4.)+.39*fb(v,16.);
    float trowel=fb(v,vec2(6.,17.));
    float sandgrains=fb(p,64.)+.23*sand;
    float pit=ss(.39,.62,sandgrains-.13*trowel+.32*pores);
    float lip=bell(trowel*14.)*.54+ss(.02,.10,trowel)*.33;
    float h=.44+.16*lime+.058*lip+.11*sandgrains-.14*pit+.074*pores;
    vec3 c=ink(vec3(.48,.208,.118),vec3(.91,.589,.386),.38+lime*.48+lip*.09);
    return Surface(c*(1.+local*.63+.135*sandgrains-.29*pit),h,.7-.11*lip+.09*sandgrains+.056*lime,0.);
}
// @surface cedar
Surface surface(vec2 p){
    float t=p.x*9.+.013*fb(p,vec2(27.,3.));
    float board=hash11(mod(floor(t),9.));
    float joint=min(fract(t),1.-fract(t));
    float width=ss(.019,.07,joint);
    vec2 q=p+vec2(.006*fb(p,vec2(9.,3.))+.001*fb(p,25.),0.);
    float fibre=fb(q,vec2(109.,8.))+.24*pn(q,vec2(440.,21.));
    float charred=ss(.25,.62,fibre+.19*fb(q,7.));
    float shine=ss(.17,.4,fb(q,vec2(45.,3.)));
    vec3 c=ink(vec3(.049,.042,.035),vec3(.288,.245,.217),.14+.24*board+.38*fibre+.15*shine);
    c*=mix(.21,1.,ss(.01,.058,joint))*(1.-.38*charred);
    return Surface(c*(1.+.28*local),.12+.51*width+.081*fibre-.11*charred+.016*sand+.036*pores,.45+.235*charred+.15*fibre-.14*shine,0.);
}
// @surface brass
Surface surface(vec2 p){
    float brush=pn(p,vec2(4.,743.))+.5*pn(p,vec2(34.,968.));
    float wear=fb(p,6.)+.43*fb(p,52.);
    float thin=ss(.56,.77,pn(p,vec2(11.,515.)));
    vec3 c=ink(vec3(.715,.422,.157),vec3(1.,.828,.435),.72+.35*wear+.13*brush);
    return Surface(c*(1.+.051*local+.025*sand),.5+.099*brush+.042*sand-.18*thin+.032*wear,.302+.104*brush+.165*wear+.17*thin,.986);
}
// @surface celadon
Surface surface(vec2 p){
    vec2 q=p+.0032*drift(p,31.)+.019*drift(p,6.);
    Cell a=vor(q,14.,1.);Cell b=vor(q+.0012*drift(p,51.),26.,.98);
    float threads=1.-ss(.012,.036,a.edge);
    float fine=(1.-ss(.002,.028,b.edge))*(.34+.53*ss(-.01,.34,fb(p,6.)));
    float cobweb=max(threads,fine);
    float mood=fb(p,5.);
    float freckles=ss(.45,.71,pn(p,143.)+.35*pn(p,80.));
    vec3 c=ink(vec3(.128,.228,.166),vec3(.482,.626,.457),.275+.097*a.seed+.36*mood+.09*fb(p,48.));
    c=mix(c,vec3(.108,.125,.074),cobweb*.71+freckles*.23);
    return Surface(c*(1.+.28*local),.5+.15*mood+.011*pn(p,180.)-.062*cobweb+.008*pores,.135+.049*mood+.055*cobweb+.016*sand,0.);
}
// @surface glass
// Cylindrical ribs. A small radius in the valleys keeps transmitted light continuous.
Surface surface(vec2 p){
    vec2 flow=vec2(p.x+.00028*pn(p,vec2(8.,4.)),p.y);
    float t=fract(flow.x*24.)*2.-1.;
    float lens=sqrt(max(0.,1.-.996*t*t));
    float arc=mix(lens,.086+2.72*(1.-abs(t)),ss(.92,1.,abs(t)));
    float stria=fb(flow,vec2(110.,4.));
    vec3 c=vec3(.965,.915,.828)*(1.+.031*local+.014*stria);
    return Surface(c,.158+.67*arc+.017*stria+.004*pores,.075+.037*stria+.008*sand+.024*pores,0.);
}
// @surface walnut
Surface surface(vec2 p){
    vec2 d=fract(p-vec2(.343,.68)+.5)-.5;
    vec2 e=fract(p-vec2(.81,.18)+.5)-.5;
    d*=vec2(5.,9.);e*=vec2(7.,12.);
    float bed=gauss(d)+gauss(e);
    float curl=pn(p,vec2(2.,3.));
    vec2 q=p;
    q.y+=.029*curl+.006*pn(p,vec2(2.,11.))+.11*d.y*gauss(d)+.068*e.y*gauss(e);
    float fibre=fb(q,vec2(6.,105.));
    float ring=q.y*23.+pn(q,vec2(2.,12.))*.79+.18*fb(q,vec2(6.,40.))+.35*bed;
    float spring=.5+.5*cos(TAU*ring);
    float late=pow(spring,4.);
    float annual=fb(q,vec2(3.,29.));
    float vessels=ss(.32,.75,pn(q,vec2(31.,489.))+.44*pn(q,vec2(5.,130.)));
    float black=gauss(d*3.4)+gauss(e*4.);
    vec3 c=ink(vec3(.182,.072,.035),vec3(.663,.348,.164),.425+.39*annual+.17*fibre+.08*spring-.21*late-.24*bed+.08*curl);
    c*=1.-.25*vessels-.63*black;
    return Surface(c*(1.+.31*local+.035*sand),.53+.083*fibre+.041*annual-.17*vessels-.074*late-.17*black+.022*pores,.328+.064*fibre+.19*vessels+.038*late+.031*sand,0.);
}
// @surface basket
Surface surface(vec2 p){
    vec2 q=p+.0016*drift(p,8.);
    vec2 n=vec2(18.,26.);
    vec2 u=q*n;
    vec2 x=fract(u)-.5;
    vec2 id=mod(floor(u),n);
    vec2 arc=cos(3.14159265*(u-.5));
    float w=arc.x*arc.y;
    float stake=(1.-ss(.301,.403,abs(x.x)))*(.8+.20*cos(x.x*6.28));
    float strip=(1.-ss(.41,.478,abs(x.y)))*(.89+.11*cos(x.y*6.28));
    float a=stake*(.54+.28*w);
    float b=strip*(.56-.28*w);
    vec2 f=vec2(pn(q,vec2(435.,11.)),pn(q,vec2(13.,498.)));
    float t=ss(-.048,.048,b-a);
    float reed=mix(f.x,f.y,t);
    float tone=mix(hash11(id.x+31.),hash11(id.y+23.),t);
    float h=max(a,b);
    vec3 c=ink(vec3(.24,.105,.044),vec3(.847,.578,.291),.19+.35*tone+.18*reed+.15*t+.107*fb(p,7.));
    return Surface(c*(.45+.55*ss(.06,.54,h))*(1.+local*.22+.052*sand),.05+h+.022*reed+.008*sand+.014*pores,.477+.12*reed+.06*pores+.084*sand,0.);
}
// @surface linen
Surface surface(vec2 p){
    vec2 q=p+.0014*drift(p,38.)+.001*drift(p,10.);
    vec2 coord=q*74.;
    vec2 uv=fract(coord)-.5;
    vec2 wave=cos(3.14159265*(coord-.5));
    vec2 slub=vec2(pn(q,vec2(98.,9.)),pn(q,vec2(9.,82.)));
    vec2 width=abs(uv)*(.97+.173*slub);
    vec2 yarn=sqrt(max(vec2(0.),1.-width*width*4.46));
    float twist=wave.x*wave.y;
    vec2 h=yarn*(.50+.25*vec2(twist,-twist));
    float t=ss(-.07,.07,h.y-h.x);
    float top=max(h.x,h.y);
    float fibre=mix(cos(TAU*(q.x*301.+q.y*119.)),cos(TAU*(q.y*308.-q.x*128.)),t);
    float b=mix(slub.x,slub.y,t);
    float fuzz=.31*pn(p,578.)+.62*sand;
    vec3 c=ink(vec3(.46,.325,.232),vec3(.96,.879,.718),.405+.19*t+.26*b+.23*fuzz+.11*fb(p,5.));
    return Surface(c*(.63+.37*ss(.06,.53,top))*(1.+.21*local),.085+top+.037*fibre+.092*fuzz+.035*b+.029*pores,.779+.09*fuzz+.071*b,0.);
}
// @surface terry
Surface surface(vec2 p){
    vec2 q=p+.0017*drift(p,12.)+.0007*drift(p,86.);
    float pile=.0,fleck=.0;
    for(int j=0;j<2;j++){
        vec2 v=q+vec2(.347,.876)*float(j);
        Cell a=vor(v,vec2(79.,67.),.72);
        float angle=a.seed*TAU+pn(p,6.)*.85;
        vec2 c=vec2(cos(angle),sin(angle));
        vec2 d=mat2(c.x,c.y,-c.y,c.x)*a.offset;
        float w=length(d*vec2(1.4,.82));
        float yarn=bell((w-.325)*7.6)*(.87+.16*a.seed);
        yarn*=1.-ss(.395,.636,a.r);
        if(yarn>pile)fleck=a.seed-.5;
        pile=max(pile,yarn);
    }
    float b=fb(p,13.)+.43*fb(p,51.);
    float fibre=.46*pn(p,442.)+.54*sand;
    float h=.268+.414*pile+.167*b+.106*fibre+.029*pores;
    vec3 c=vec3(.935,.878,.794)*(.83+.144*pile+.054*fleck+.063*b+.064*fibre+.19*local);
    return Surface(c,h,.82+.092*fibre-.105*pile,0.);
}
// @surface basalt
// Shear by an integer number of periods, then fault along beds of unequal scale.
Surface surface(vec2 p){
    vec2 q=vec2(p.x,p.y-p.x)+.069*drift(p,4.)+.009*drift(p,23.);
    float field=fb(q,vec2(4.,7.)), fold=abs(fb(q,vec2(4.,17.)));
    float bed=1.-abs(pn(q,vec2(3.,10.))+.35*pn(q,vec2(12.,26.)));
    Cell g=vor(q,vec2(5.,8.),.97);
    Cell a=vor(q+.012*drift(q,14.),vec2(13.,26.),1.);
    float ridge=pow(max(.0,g.edge),.51);
    float fault=ss(.004,.093,g.edge);
    float r=fb(q,vec2(31.,78.))+.34*fb(p,150.);
    float vein=1.-ss(0.,.023,a.edge+.018*r);
    float flake=ss(.27,.35,r+.2*pores);
    float h=.19+.22*field+.18*bed+.11*ridge+.166*fault+.111*g.seed*fault+.069*r-.13*fold-.061*vein+.033*pores+.008*sand;
    vec3 c=ink(vec3(.113,.105,.093),vec3(.428,.388,.308),.28+.37*field+.29*g.seed+.32*r-.23*fold);
    c*=.56+.44*fault;
    c=mix(c,vec3(.146,.158,.166),.34*ss(.06,.38,fb(p,3.))+.29*vein);
    return Surface(c*(1.+.17*flake+.31*local+.095*sand),h,.676+.156*r+.057*vein+.089*sand-.087*bed,0.);
}
// @surface wetrock
Surface surface(vec2 p){
    vec2 q=p+.049*drift(p,4.);
    q.y+=.084*sin(TAU*p.x);
    Cell g=vor(q,vec2(6.,10.),1.);
    float grit0=fb(q,vec2(12.,26.));
    float wear=fb(q,vec2(4.,7.));
    float edge=ss(.0,.21,g.edge);
    float shelf=pow(edge,.74)*(.52+.44*g.seed);
    float granular=fb(p,69.)+.32*fb(p,220.);
    float wet=ss(-.184,.08,.44*edge-.38+wear*.73+.46*grit0);
    float h=.283+.342*shelf+.193*wear+.115*grit0+.051*granular+.009*sand+.04*pores;
    vec3 c=ink(vec3(.075,.07,.062),vec3(.327,.314,.286),.225+.15*edge+.19*g.seed+.365*grit0+.31*granular);
    c*=.817+.183*edge-.28*wet;
    return Surface(c*(1.+.43*local+.108*sand),h,mix(.515,.114,wet)+.112*granular+.024*sand,0.);
}
// @surface moss
Surface surface(vec2 p){
    vec2 q=p+.027*drift(p,6.);
    Cell c=vor(q,9.,1.);
    float mound=1.-ss(.16,.73,c.r);
    float f=fb(q,6.)+.41*fb(q,23.);
    float bed=ss(-.255,.205,.77*f+.54*mound-.16);
    float flecks=fb(p,94.);
    float tips=0.;
    for(int i=0;i<3;i++){
        Cell bud=vor(p+vec2(.169,.387)*float(i),132.,.96);
        float t=bud.seed*TAU;
        vec2 v=mat2(cos(t),sin(t),-sin(t),cos(t))*bud.offset;
        float b=gauss(v*vec2(6.8,2.4))*(.69+.47*bud.seed);
        tips=max(tips,b);
    }
    float fresh=ss(-.09,.491,f+.52*flecks+.23*tips);
    vec3 under=ink(vec3(.08,.074,.035),vec3(.326,.342,.097),.21+.75*flecks+.36*tips);
    vec3 growth=ink(vec3(.157,.229,.045),vec3(.622,.698,.175),.115+.48*fresh+.22*flecks+.29*tips);
    vec3 pigment=ink(under,growth,bed);
    return Surface(pigment*(.88+.38*local+.153*sand+.15*tips),.165+.34*bed+.127*mound+.123*f+.109*flecks+.096*tips+.017*sand+.033*pores,.723+.14*flecks-.17*tips+.092*sand,0.);
}
// @surface leaf
Surface surface(vec2 p){
    float x=p.x-.5+.019*sin(TAU*p.y)+.004*pn(p,4.);
    float a=abs(fract(x+.5)-.5);
    float rib=bell(a*92.);
    float f=fb(p,6.);
    float y=p.y+.023*f-.81*a+.61*a*a+.003*fb(p,46.);
    float stripes=y*9.+.21*sin(x*TAU);
    float mid=sin(stripes*3.14159265);
    float crown=bell(mid*7.5)*(1.-ss(.31,.5,a));
    float wrinkle=abs(mid)*.97;
    vec2 u=vec2(p.x,y);
    float fine=bell(sin(3.14159*6.*stripes+.59*pn(u,22.))*3.);
    float web=1.-ss(.0,.075,vor(p+.002*drift(p,29.),78.,.96).edge);
    float grain=fb(u,vec2(47.,112.));
    float tone=.188+.36*f+.195*grain+.16*ss(.49,.72,wrinkle)+.129*fine+.065*web;
    vec3 c=ink(vec3(.04,.154,.076),vec3(.264,.473,.126),tone);
    c=ink(c,vec3(.718,.793,.321),.57*rib+.26*crown*(1.-rib));
    float h=.316+.29*rib+.127*crown+.111*wrinkle+.089*f+.026*grain+.019*web+.024*fine+.024*pores;
    return Surface(c*(1.+.284*local+.048*sand),h,.295+.11*grain+.044*web+.041*sand+.08*rib,0.);
}
// @surface fern
// Each generation of fronds has its own wrapped jittered grid and leaf count.
Surface surface(vec2 p){
    float f=fb(p,16.);
    float h=.14+.052*f;
    vec3 c=ink(vec3(.033,.074,.034),vec3(.176,.243,.071),.21+.53*f);
    for(int k=0;k<4;k++){
        float band=float(k);
        vec2 n=vec2(3.+mod(band,2.));
        vec2 u=p*n+vec2(.361,.569)*band;
        for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){
            vec2 o=vec2(i,j);
            vec3 s=hash32(mod(floor(u)+o,n)+band*11.);
            vec2 v=fract(u)-o-.5-(s.xy-.5)*.886;
            float t=TAU*s.z;
            v=mat2(cos(t),sin(t),-sin(t),cos(t))*v;
            float y=v.y/(.522+.25*s.x);
            if(abs(y)>1.)continue;
            float x0=v.x-.071*sin(y*3.+s.y*4.);
            float x=abs(x0);
            float w=(.143+.138*s.z)*pow(max(.001,1.-y*y),.47)*(.945-.28*y);
            if(x>w+.015)continue;
            float span=x/max(.01,w);
            float b=(y+1.-x*.689-.094*span*span)*(9.+floor(3.*s.y))+.213*sign(x0);
            float phase=abs(fract(b+.5)-.5);
            float r=phase/max(.031,.411*sqrt(max(.001,1.-span*span))*(.82+.14*sin(span*12.+3.)));
            float leaflet=(1.-ss(.87,1.1,r))*(1.-ss(.89,1.,span));
            float stem=1.-ss(.004,.009,x*(1.+.53*y));
            float coverage=max(stem,leaflet)*(1.-ss(.95,1.,abs(y)));
            float rib=bell(phase*23.);
            vec3 blade=ink(vec3(.054,.145,.041),vec3(.507,.657,.16),.042+.17*band/3.+.20*s.z+.22*y+.13*span+.12*rib+.34*stem+.11*f);
            c=mix(c,blade*(1.-.22*min(1.,r)),coverage);
            h=mix(h,.305+.145*band+.083*stem+.061*rib-.086*min(1.,r)+.051*y,coverage);
        }
    }
    return Surface(c*(1.+.29*local+.049*sand),h+.013*f+.013*pores,.476+.065*f+.081*sand,0.);
}
// @surface cast
Surface surface(vec2 p){
    float f=fb(p,vec2(5.,4.))+.34*fb(p,61.);
    float grit0=pn(p,490.)*.46+fb(p,117.);
    float formwork=pn(p,vec2(49.,2.))+.47*pn(p,vec2(115.,7.));
    Cell g=vor(p+.001*drift(p,70.),33.,.9);
    float hole=(1.-ss(.061,.145,g.r/(.418+g.seed*.917)))*ss(.58,.73,g.seed);
    Cell a=vor(p,89.,1.);
    hole=max(hole,.58*(1.-ss(.04,.189,a.r))*ss(.48,.8,a.seed));
    float aggregate=ss(.34,.62,grit0);
    float h=.511+.07*f+.046*grit0-.337*hole+.013*formwork+.021*sand+.061*pores;
    vec3 c=ink(vec3(.448,.422,.368),vec3(.807,.784,.708),.46+.39*f+.243*grit0+.072*formwork);
    c*=1.-.391*hole-.148*aggregate;
    return Surface(c*(1.+.34*local+.065*sand),h,.59+.092*f+.18*hole+.117*grit0+.091*sand,0.);
}
// @surface slate
Surface surface(vec2 p){
    vec2 q=p+.016*drift(p,6.)+.005*drift(p,26.)+.0015*drift(p,83.);
    Cell g=vor(q,vec2(3.,4.),.84);
    float variation=fb(p,44.)+.38*fb(p,132.);
    float edge=g.edge+.006*variation;
    float stone=ss(.006,.027,edge);
    float flank=ss(.011,.067,edge);
    float cleave=fb(q,vec2(6.,14.));
    float layer=.43+.17*g.seed+.076*cleave+.044*variation+.027*pores+.046*dot(g.offset,g.offset.yx);
    float h=mix(.186+.082*variation+.024*sand,layer-.093*(1.-flank),stone);
    float water=ss(.07,.19,fb(p,4.)-.59*cleave-.172*g.seed+.163)*stone;
    vec3 joint=vec3(.527,.471,.368)*(1.+.487*variation);
    vec3 c=ink(vec3(.136,.128,.119),vec3(.348,.345,.323),.32+.41*g.seed+.35*cleave+.22*variation);
    c=mix(joint,c*(.96-.25*water),stone);
    return Surface(c*(1.+.29*local+.065*sand),mix(h,.508,.21*water),mix(.58,.103,water)+.074*variation+.034*sand,0.);
}
// @surface terrazzo
// The fracture in a chip is determined by the angular bisector of neighbouring grains.
vec3 inclusion(float t){
    if(t<.19)return vec3(.194,.159,.125);
    if(t<.35)return vec3(.462,.274,.158);
    if(t<.54)return vec3(.887,.824,.687);
    if(t<.74)return vec3(.604,.516,.407);
    if(t<.84)return vec3(.756,.452,.191);
    return vec3(.977,.935,.878);
}
Surface surface(vec2 p){
    float b=fb(p,6.);
    float fleck=fb(p,137.);
    vec3 c=ink(vec3(.478,.333,.224),vec3(.837,.707,.537),.56+.24*b+.178*fleck+.123*pores);
    float hard=0.;
    for(int i=0;i<3;i++){
        float k=float(i);
        vec2 q=p+.0016*drift(p,48.)+.00031*drift(p,143.);
        Cell chip=vor(q+.158*k,(i==0?123.:(i==1?47.:19.)),1.);
        float size=hash11(chip.seed*213.41);
        float outline=mix(chip.edge,.57-chip.r,.29);
        float threshold=mix(.39,.04,size);
        float t=ss(threshold-.031,threshold+.047,outline);
        t*=ss(.09+.187*k,.18+.187*k,hash11(chip.seed*317.21));
        t*=ss(.018,.079,chip.edge);
        vec3 fragment=inclusion(chip.seed)*(1.+.105*fleck+.087*(size-.5));
        c=mix(c,fragment,t*(.75+.107*k));
        hard=max(hard,t);
    }
    return Surface(c*(1.+.19*local+.047*sand),.468+.038*b+.039*fleck+.067*hard+.017*sand+.027*pores,.393+.078*fleck+.033*sand-.143*hard,0.);
}
// @surface pebbles
Surface surface(vec2 p){
    vec2 q=p+.021*drift(p,4.);
    Cell g=vor(q,vec2(7.,10.),.91);
    float fine=fb(q,46.)+.33*fb(p,134.);
    float radius=length(g.offset);
    float borderR=g.edge-.012+.011*fine;
    float stone=ss(.001,.052,borderR);
    float convex=sqrt(max(.001,1.-sq(radius/(radius+max(.001,borderR)*.71))));
    float h=.073+.025*fine+(.566+.216*g.seed)*convex*stone+.016*pores;
    float f=fb(q+g.seed,vec2(13.,7.));
    float stripe=bell((f-.17)*36.)*ss(.59,.78,hash11(g.seed*51.));
    vec3 c=ink(vec3(.105,.1,.086),vec3(.648,.602,.526),.047+.92*sq(g.seed)+.096*f+.114*fine);
    c*=mix(vec3(.873,.916,.997),vec3(1.1,.899,.766),hash11(g.seed*78.));
    c=ink(c,vec3(.736,.685,.548),.376*stripe);
    c=mix(vec3(.089,.074,.051),c,stone);
    return Surface(c*(1.+.027*sand+.212*local),h,mix(.656,.419-.216*convex,stone)+.112*fine+.035*sand,0.);
}
// @surface steel
Surface surface(vec2 p){
    float mill=pn(p,vec2(591.,9.))+.43*pn(p,vec2(295.,3.));
    float f=fb(p,4.)+.52*fb(p,33.);
    float chip=ss(.549,.797,pn(p,286.)+.105*sand+.38*f);
    float scrape=ss(.672,.817,pn(p+vec2(0.,p.x),vec2(7.,528.))+.268*f);
    float hair=ss(.672,.89,pn(p+vec2(.011*sin(TAU*p.y),0.),vec2(602.,19.))+.279*mill+.21*f);
    float expose=sat(.818*chip+.62*hair+.417*scrape);
    vec3 c=ink(vec3(.089,.079,.064),vec3(.252,.247,.233),.317+.671*f+.16*mill);
    c=ink(c,vec3(.604,.559,.499),expose);
    return Surface(c*(1.+.218*local+.067*sand),.5+.074*mill+.065*f+.039*sand-.184*expose+.025*pores,.382+.146*f+.106*mill-.156*expose+.053*sand,.772+.204*expose);
}
// @surface water
// Surface normals carry the motion of the spring. No painted highlights in the colour map.
Surface surface(vec2 p){
    vec2 q=p+.054*drift(p,3.);
    float swell=pn(q,vec2(3.,8.));
    float crest=pn(q+.021*drift(p,6.),vec2(8.,19.));
    float ripples=pn(q,vec2(11.,42.));
    float capillary=pn(p,vec2(24.,74.));
    float roll=sin(TAU*(p.x*4.+p.y*7.+.234*pn(p,5.)));
    float h=.5+.174*swell+.122*crest+.073*roll+.042*ripples+.016*capillary;
    vec3 c=vec3(.471,.822,.799)*(1.+.06*local+.032*swell);
    return Surface(c,h,.046+.016*ripples+.016*pores,0.);
}
