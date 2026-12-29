import React from "react";
import {AbsoluteFill, Composition, Easing, Img, OffthreadVideo, Sequence, staticFile, useCurrentFrame, registerRoot} from "remotion";
type Marca={fondo:string;acento:string;acentoClaro:string;texto:string;fuenteTitular:string;fuenteSubtitulo:string;subtitulosY:number;fuenteTitularArchivo?:string;fuenteSubtituloArchivo?:string};
type Plano={archivo:string;desde:number;cuadros:number};
type Palabra={t:string;s:number;e:number;k?:number};
type Evento={inicio:number;fin:number;texto?:string;clave?:boolean;y?:number;ocultaSub?:boolean;src?:string;tipo?:string;nombre?:string;sub?:string;izquierda?:string;derecha?:string;izquierdaTexto?:string;derechaTexto?:string};
type Props={total:number;marca:Marca;planos:Plano[];palabras:Palabra[];claves:string[];titulos:Evento[];tarjetas:Evento[];comparativos:Evento[];clientes:Evento[];cta:Evento[]};
const marca:Marca={fondo:"#182332",acento:"#55CFB5",acentoClaro:"#A9F2E2",texto:"#FFFFFF",fuenteTitular:"Bebas Neue",fuenteSubtitulo:"Montserrat",subtitulosY:1250};
const defaults:Props={total:30,marca,planos:[],palabras:[],claves:[],titulos:[],tarjetas:[],comparativos:[],clientes:[],cta:[]};
const clamp=(v:number)=>Math.min(1,Math.max(0,v));const ease=(v:number)=>Easing.out(Easing.cubic)(clamp(v));
const active=(list:Evento[],t:number)=>list.find(x=>t>=x.inicio&&t<x.fin);
const normal=(s:string)=>s.toLowerCase().normalize("NFD").replace(/[^a-z0-9]/g,"");
const shadow="0 0 24px rgba(0,0,0,.58),0 4px 10px rgba(0,0,0,.9)";
const font=(m:Marca,head:boolean)=>head?`"${m.fuenteTitular}",Impact,Arial,sans-serif`:`"${m.fuenteSubtitulo}",Arial,sans-serif`;
const size=(s:string,max:number,w=868)=>Math.min(max,Math.floor(w/Math.max(1,s.length*.62)));
const Media:React.FC<{src:string;tipo?:string;cover?:boolean}>=({src,tipo,cover})=> {
const style:React.CSSProperties={height:"100%",width:"100%",objectFit:cover?"cover":"contain"};
return tipo==="imagen"||/\.(png|jpe?g|webp)$/i.test(src)?<Img src={staticFile(src)} style={style}/>:<OffthreadVideo muted src={staticFile(src)} style={style}/>;
};
const Box:React.FC<{m:Marca;e:Evento;t:number}>=({m,e,t})=>{
 const p=ease((t-e.inicio)/.28),txt=e.texto??e.nombre??"";return <div style={{position:"absolute",left:72,top:e.y??360,width:868,opacity:p,transform:`translateY(${(1-p)*36}px)`,color:m.texto,fontFamily:font(m,true),fontWeight:800,textShadow:shadow,textAlign:"center",lineHeight:1.02}}>
 <div style={{fontSize:size(txt,e.clave?182:104),color:e.clave?m.acentoClaro:m.texto,whiteSpace:"pre-wrap",overflowWrap:"anywhere"}}>{txt}</div>{e.sub&&<div style={{fontSize:size(e.sub,62),fontFamily:font(m,false),marginTop:12}}>{e.sub}</div>}</div>;
};
const Caption:React.FC<{p:Props;t:number}>=({p,t})=>{
 let groups:Palabra[][]=[],g:Palabra[]=[];p.palabras.forEach((w,i)=>{g.push(w);const n=p.palabras[i+1];if(!n||n.k!==w.k||g.length>=3||/[.,?!;:]$/.test(w.t)||n.s-w.e>.35||g.map(v=>v.t).join(" ").length+1+n.t.length>17){groups.push(g);g=[];}});
 const group=groups.find((x,i)=>t>=x[0].s-.05&&t<Math.min((groups[i+1]?.[0].s??1e6)-.05,x[x.length-1].e+.35));if(!group)return null;
 const enter=ease((t-group[0].s+.05)/.16);
 return <div style={{position:"absolute",top:p.marca.subtitulosY,left:72,width:868,display:"flex",flexWrap:"wrap",justifyContent:"center",alignItems:"baseline",gap:14,opacity:enter,transform:`translateY(${16*(1-enter)}px)`,textShadow:shadow}}>
 {group.map((w,i)=>{const key=p.claves.map(normal).includes(normal(w.t));return <span key={i} style={{fontFamily:font(p.marca,key),fontSize:size(w.t,key?122:64,785),fontWeight:900,color:key?p.marca.acentoClaro:p.marca.texto,lineHeight:1}}>{key?w.t.toUpperCase():w.t}</span>;})}</div>;
};
const Overlay:React.FC<{e:Evento;m:Marca;t:number;kind:"cliente"|"tarjeta"}>=({e,m,t,kind})=>{
 const client=kind==="cliente",dur=Math.min(.25,(e.fin-e.inicio)/2),p=ease((t-e.inicio)/dur),exit=ease((e.fin-t)/dur),x=client?(1-p)*1000-(1-exit)*1000:0;
 return <div style={{position:"absolute",left:client?108:72,top:e.y??(client?250:310),width:client?796:868,opacity:client?1:Math.min(p,exit),transform:`translate(${x}px,${client?0:(1-p)*25}px)`,background:m.fondo,border:`3px solid ${m.acento}`,borderRadius:16,overflow:"hidden",boxShadow:"0 22px 65px rgba(0,0,0,.55)"}}>
 {e.src&&<div style={{height:client?840:470,background:"#111",display:"flex"}}><Media src={e.src} tipo={e.tipo}/></div>}
 <div style={{textAlign:"center",padding:"18px 22px",fontFamily:font(m,true),fontSize:size(e.nombre??e.texto??"",client?55:78,730),fontWeight:800,color:m.texto}}>{e.nombre??e.texto??""}{e.sub&&<div style={{fontFamily:font(m,false),fontSize:35,color:m.acentoClaro,marginTop:8}}>{e.sub}</div>}</div>
 </div>;
};
const Comparison:React.FC<{e:Evento;m:Marca;t:number}>=({e,m,t})=><div style={{position:"absolute",left:72,top:e.y??320,width:868,display:"flex",gap:18,fontFamily:font(m,false),opacity:ease((t-e.inicio)/.28)}}>{[["ANTES",e.izquierda,e.izquierdaTexto],["DESPUÉS",e.derecha,e.derechaTexto]].map(([h,src,txt],i)=><div key={i} style={{width:425,background:m.fondo,border:`3px solid ${i?m.acento:m.texto}`,borderRadius:14,overflow:"hidden",color:m.texto,textAlign:"center",paddingBottom:16}}><div style={{fontSize:38,fontWeight:900,padding:18,color:i?m.acentoClaro:m.texto}}>{h}</div>{src&&<div style={{height:420}}><Media src={src}/></div>}<div style={{fontSize:36,padding:12,fontWeight:700}}>{txt}</div></div>)}</div>;
const Reel:React.FC<Props>=(p)=>{
 const frame=useCurrentFrame(),t=frame/30,client=active(p.clientes,t),card=active(p.tarjetas,t),title=active(p.titulos,t),comp=active(p.comparativos,t),cta=active(p.cta,t);
 const styles=[["fuenteTitular",p.marca.fuenteTitularArchivo,p.marca.fuenteTitular],["fuenteSubtitulo",p.marca.fuenteSubtituloArchivo,p.marca.fuenteSubtitulo]].filter(a=>a[1]).map(a=>`@font-face{font-family:"${a[2]}";src:url("${staticFile(a[1]??"")}")}`).join("\n");
 return <AbsoluteFill style={{background:p.marca.fondo}}><style>{styles}</style>
 {p.planos.map((x,i)=><Sequence key={i} from={x.desde} durationInFrames={x.cuadros}><OffthreadVideo muted src={staticFile(x.archivo)} style={{width:1080,height:1920}}/></Sequence>)}
 {(client||card||comp)&&<AbsoluteFill style={{background:"rgba(0,0,0,.44)"}}/>}
 {p.clientes.map((e,i)=><Sequence key={i} from={Math.round(e.inicio*30)} durationInFrames={Math.max(1,Math.round((e.fin-e.inicio)*30))} layout="none"><Overlay e={{...e,inicio:0,fin:e.fin-e.inicio}} m={p.marca} t={t-e.inicio} kind="cliente"/></Sequence>)}
 {!client&&p.tarjetas.map((e,i)=><Sequence key={i} from={Math.round(e.inicio*30)} durationInFrames={Math.max(1,Math.round((e.fin-e.inicio)*30))} layout="none"><Overlay e={{...e,inicio:0,fin:e.fin-e.inicio}} m={p.marca} t={t-e.inicio} kind="tarjeta"/></Sequence>)}
 {!client&&!card&&comp&&<Sequence from={Math.round(comp.inicio*30)} durationInFrames={Math.max(1,Math.round((comp.fin-comp.inicio)*30))}><Comparison e={{...comp,inicio:0}} m={p.marca} t={t-comp.inicio}/></Sequence>}
 {title&&!client&&!card&&!comp&&<Box e={title} m={p.marca} t={t}/>}
 {cta&&<Box e={{...cta,clave:true,y:cta.y??1050}} m={p.marca} t={t}/>}
 {!(title?.ocultaSub||cta?.ocultaSub)&&<Caption p={p} t={t}/>}
 </AbsoluteFill>;
};
const Root:React.FC=()=> <Composition id="EditorReelsGBA" component={Reel} width={1080} height={1920} fps={30} defaultProps={defaults} durationInFrames={30} calculateMetadata={({props})=>({durationInFrames:Math.max(1,props.total)})}/>;
registerRoot(Root);
