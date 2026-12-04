// Regenerates site/assets/origins-map.json (simplified North Atlantic map + British Isles inset).
// Run from a scratch folder with: npm i world-atlas@2.0.2 topojson-client@3.1.0 d3-geo@3.1.1, then node gen_origins_map.mjs
// and copy map.json to site/assets/origins-map.json.
import fs from 'fs';import {feature,mesh,merge} from 'topojson-client';import {geoMercator,geoPath,geoGraticule10} from 'd3-geo';
const t=JSON.parse(fs.readFileSync('node_modules/world-atlas/countries-50m.json'));
const land=feature(t,t.objects.land),borders=mesh(t,t.objects.countries,(a,b)=>a!==b);
const R=(s)=>s.replace(/-?\d+\.\d+/g,m=>Math.round(+m)).replace(/L(-?\d+),(-?\d+)(?=L\1,\2)/g,'');
function mk(w,h,bbox){const box={type:'Feature',geometry:{type:'Polygon',coordinates:[[[bbox[0],bbox[1]],[bbox[0],bbox[3]],[bbox[2],bbox[3]],[bbox[2],bbox[1]],[bbox[0],bbox[1]]]]}};
 const p=geoMercator().fitExtent([[0,0],[w,h]],box);const path=geoPath(p);
 // clip
 p.clipExtent([[-2,-2],[w+2,h+2]]);
 return {p,land:R(path(land)||''),borders:R(path(borders)||'')}}
const main=mk(1000,520,[-84,34,17,62]);const ins=mk(300,330,[-11,49.6,2.2,59.2]);
const REG={ulster:[-6.7,54.7],lowlands:[-3.8,55.8],nescot:[-2.6,57.3],swales:[-3.4,51.7],hebrides:[-5.8,57.2],seeng:[0.3,51.3],emid:[-1.3,53.3],wmid:[-2.2,52.5],neng:[-2.4,54.6],quebec:[-72.5,46.8],acadia:[-64.5,45.5],swiss:[8.2,46.8],france:[2.4,46.6],bavaria:[11.5,48.0],belgium:[4.5,50.6],denmark:[9.5,56.1]};
const pts={},ipts={};for(const[k,ll]of Object.entries(REG)){pts[k]=main.p(ll).map(v=>+v.toFixed(1));ipts[k]=ins.p(ll).map(v=>+v.toFixed(1))}
const insBox=[[-11,49.6],[2.2,59.2]].map(ll=>main.p(ll).map(v=>+v.toFixed(1)));
const out={main:{w:1000,h:520,land:main.land,borders:main.borders,pts},inset:{w:300,h:330,land:ins.land,borders:ins.borders,pts:ipts},insBox};
fs.writeFileSync('map.json',JSON.stringify(out));console.log(JSON.stringify(out).length,pts,insBox);
