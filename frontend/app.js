"use strict";
const $ = id => document.getElementById(id);
let games = [], view = "all", emulator = null, active = null, noticeTimer, busy = false;
const memory = key => JSON.parse(localStorage.getItem("rv-"+key) || "[]");
function remember(key,data) {
  localStorage.setItem("rv-"+key,JSON.stringify(data));
  fetch("preferences/"+key,{method:"POST",body:JSON.stringify(data)}).catch(()=>{});
}
$("options").onclick=()=>{
  $("layout").value=localStorage.rvLayout||"arrows";
  const pads=Array.from(navigator.getGamepads?.()||[]).filter(Boolean);
  $("controllers").textContent=pads.length?pads.map(p=>p.id).join(", "):"Press a button on a connected gamepad to detect it.";
  $("mapping").showModal();
};
$("closeOptions").onclick=()=>$("mapping").close();
$("layout").onchange=()=>localStorage.rvLayout=$("layout").value;
function tell(text) {
  $("notice").textContent = text;
  clearTimeout(noticeTimer);
  noticeTimer = setTimeout(() => $("notice").textContent="",4500);
}
let selected=null;
let compact=false;
const sleeves={
  nova:{description:"Explore a colorful NES platformer and borrow abilities from the enemies you meet."},
  tilt:{description:"Knock your rival off the arena in a homebrew platform fighter for the NES."}
};
function showFeature(game){
  selected=game;
  $("feature").hidden=!game;
  if(!game)return;
  const sleeve=sleeves[game.id];
  $("jacket").style.backgroundImage=game.art?"url("+game.art+")":"none";
  $("featureMeta").textContent=[game.platform,game.genre].filter(Boolean).join("  /  ");
  $("featureName").textContent=game.name;
  $("description").textContent=sleeve?.description || "A cartridge from your local collection.";
  $("primary").textContent=localStorage.getItem("rv-state-jsnes-3.1.0-"+game.sha256)?"Resume game":"Play game";
  for(const row of document.querySelectorAll(".row"))row.classList.toggle("current",row.dataset.id===game.sha256);
}
$("primary").onclick=()=>start(selected,$("primary").textContent==="Resume game");
$("details").onclick=()=>{
  if(!selected)return;
  $("infoTitle").textContent=selected.name;
  $("infoFields").replaceChildren();
  const fields={Platform:selected.platform,Developer:selected.developer,Origin:selected.origin,
    License:selected.license,Size:Math.ceil(selected.size/1024)+" KiB",Engine:"JSNES 3.1.0",
    Source:selected.source,Cartridge:selected.sha256};
  for(const [key,value] of Object.entries(fields)){
    if(!value)continue;
    const term=document.createElement("dt"),definition=document.createElement("dd");
    term.textContent=key;definition.textContent=value;$("infoFields").append(term,definition);
  }
  $("info").showModal();
};
$("closeInfo").onclick=()=>$("info").close();
$("classic").onclick=()=>{compact=!compact;$("classic").setAttribute("aria-pressed",compact);render()};
function render() {
  const favorites=memory("favorites"), recent=memory("recent");
  const entries=games.filter(g=>g.name.toLowerCase().includes($("search").value.toLowerCase())
    && ($("genre").value==="All genres" || $("genre").value===g.genre)
    && (view!=="favorites" || favorites.includes(g.sha256))
    && (view!=="recent" || recent.includes(g.sha256)));
  entries.sort((a,b)=>view==="recent" ? recent.indexOf(a.sha256)-recent.indexOf(b.sha256) : a.name.localeCompare(b.name));
  $("games").classList.toggle("compact",compact);
  $("games").replaceChildren();
  entries.forEach((g,i)=>{
    const row=document.createElement("div"), play=document.createElement("button"), details=document.createElement("span");
    const num=document.createElement("span"), name=document.createElement("b"), sub=document.createElement("small"), fav=document.createElement("button");
    row.className="row"; row.dataset.id=g.sha256; play.className="game"; num.className="number"; fav.className="fav";
    num.textContent=String(i+1).padStart(2,"0"); name.textContent=g.name; sub.textContent="NES · "+(g.genre || "Imported cartridge");
    play.title=[g.developer,g.license].filter(Boolean).join(" · ");
    const art=document.createElement("span");art.className="thumb";art.setAttribute("aria-hidden","true");
    if(g.art)art.style.backgroundImage="url("+g.art+")";
    details.append(name,sub); play.append(num,art,details); play.onclick=()=>start(g);play.onfocus=()=>showFeature(g);
    fav.textContent=favorites.includes(g.sha256)?"★":"☆";fav.setAttribute("aria-label","Favorite "+g.name);
    fav.onclick=()=>{remember("favorites",favorites.includes(g.sha256)?favorites.filter(x=>x!==g.sha256):[...favorites,g.sha256]);render()};
    row.append(play,fav);$("games").append(row);
  });
  $("empty").hidden=!!entries.length;
  $("empty").textContent=view==="favorites"?"Star a cartridge on your shelf to see it here.":view==="recent"?"Games appear here after you play.":"No matching cartridges.";
  $("count").textContent=entries.length+" cartridge"+(entries.length===1?"":"s");
  showFeature(entries.find(g=>g.sha256===selected?.sha256)||entries.find(g=>g.sha256===recent[0])||entries[0]);

}
async function full() {
  try {if (!document.fullscreenElement) await document.documentElement.requestFullscreen(); await screen.orientation.lock("landscape");} catch {}
}
async function start(game,restore=false) {
  if(busy || emulator) return;
  busy=true;full();
  try {
    const response=await fetch("rom/"+game.sha256);
    if(!response.ok) throw Error("Cartridge unavailable");
    const bytes=new Uint8Array(await response.arrayBuffer());
    active=game;$("library").hidden=true;$("player").hidden=false;
    emulator=new jsnes.Browser({container:$("screen"),onError:e=>{tell(String(e));leave(false)}});
    emulator.keyboard.keys={...emulator.keyboard.keys,90:[1,0,"Z"],88:[1,1,"X"],16:[1,2,"Shift"],67:[1,8,"C"]};
    if(localStorage.rvLayout==="wasd") Object.assign(emulator.keyboard.keys,{87:[1,4,"W"],83:[1,5,"S"],65:[1,6,"A"],68:[1,7,"D"]});
    emulator.loadROM(bytes);
    if(restore) await resume();
    remember("recent",[game.sha256,...memory("recent").filter(x=>x!==game.sha256)].slice(0,100));
    $("load").disabled=false;
    $("back").focus();
  } catch(e) {leave(false);tell(e.message)} finally {busy=false}
}
function slot(){return "rv-state-jsnes-3.1.0-"+active.sha256}
function save(){
  if(!emulator)return;
  try {
    const state=JSON.stringify(emulator.nes.toJSON());
    localStorage.setItem(slot(),state);$("load").disabled=false;
    fetch("state/"+active.sha256,{method:"POST",body:state}).catch(()=>{});
    tell("State saved");
  } catch(e){tell("Save failed: "+e.message)}
}
async function resume(){
  try {
    let state=localStorage.getItem(slot());
    if(!state){const r=await fetch("state/"+active.sha256);if(!r.ok)throw Error("No compatible state");state=await r.text()}
    emulator.nes.fromJSON(JSON.parse(state));tell("State restored");
  }catch(e){tell(e.message)}
}
function leave(persist=true){
  if(emulator){if(persist)save();emulator.destroy();emulator=null}
  active=null;$("player").hidden=true;$("library").hidden=false;render();document.querySelector(".game")?.focus();
}
for(const button of document.querySelectorAll("[data-view]"))button.onclick=()=>{
  view=button.dataset.view;$("title").textContent=view==="all"?"Your shelf":button.textContent;
  for(const b of document.querySelectorAll("[data-view]"))b.setAttribute("aria-pressed",b===button);
  render();
};
$("random").onclick=()=>{if(games.length)start(games[Math.floor(Math.random()*games.length)])};
$("genre").onchange=render;$("search").oninput=render;$("save").onclick=save;$("load").onclick=resume;$("back").onclick=()=>leave();
$("touch").onclick=()=>{$("pad").hidden=!$("pad").hidden};
for(const [name,button] of Object.entries({Left:6,Up:4,Down:5,Right:7,Select:2,Start:3,B:1,A:0})){
  const b=document.createElement("button");b.textContent=name;
  b.onpointerdown=e=>{e.preventDefault();b.setPointerCapture(e.pointerId);emulator?.nes.buttonDown(1,button)};
  b.onpointerup=b.onpointercancel=()=>emulator?.nes.buttonUp(1,button);$("pad").append(b);
}
document.addEventListener("keydown",e=>{
  if(emulator && ["Escape","F5","F8"].includes(e.key)){
    e.preventDefault();e.stopImmediatePropagation();if(!e.repeat)({Escape:leave,F5:save,F8:resume}[e.key])();
  }else if(!emulator && ["ArrowUp","ArrowDown"].includes(e.key) && !document.querySelector("dialog[open]") && !["INPUT","SELECT"].includes(document.activeElement.tagName)){
    e.preventDefault();const buttons=[...document.querySelectorAll(".game")];
    buttons[Math.max(0,Math.min(buttons.length-1,buttons.indexOf(document.activeElement)+(e.key==="ArrowUp"?-1:1)))]?.focus();
  }
},true);
addEventListener("resize",()=>emulator?.fitInParent());
document.addEventListener("visibilitychange",()=>{if(emulator){if(document.hidden){save();emulator.stop()}else emulator.start()}});
async function captureMissing(game){
  const r=await fetch("rom/"+game.sha256);
  if(!r.ok)return;
  const rom=new Uint8Array(await r.arrayBuffer());
  const hash=Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256",rom)),x=>x.toString(16).padStart(2,"0")).join("");
  if(hash!==game.sha256)return;
  let pixels;
  const core=new jsnes.NES({emulateSound:false,onFrame:frame=>{pixels=frame}});
  core.loadROM(rom);
  for(let batch=0;batch<12;batch++){
    for(let i=0;i<20;i++)core.frame();
    await new Promise(resolve=>setTimeout(resolve,0));
  }
  if(new Set(pixels).size<3)return;
  const canvas=document.createElement("canvas");canvas.width=256;canvas.height=240;
  const ctx=canvas.getContext("2d"),img=ctx.createImageData(256,240);
  pixels.forEach((v,i)=>{img.data.set([v&255,(v>>8)&255,(v>>16)&255,255],i*4)});
  ctx.putImageData(img,0,0);game.art=canvas.toDataURL();
  const row=document.querySelector('.row[data-id="'+game.sha256+'"] .thumb');
  if(row)row.style.backgroundImage="url("+game.art+")";
  if(selected===game)showFeature(game);
}
async function boot(){
  games=await (await fetch("catalog.json")).json();
  for(const key of ["favorites","recent"]){
    if(localStorage.getItem("rv-"+key)===null){
      try{const r=await fetch("preferences/"+key);if(r.ok)localStorage.setItem("rv-"+key,JSON.stringify(await r.json()))}catch{}
    }
  }
  for(const genre of [...new Set(games.map(g=>g.genre).filter(Boolean))])$("genre").add(new Option(genre));
  render();
  if(document.activeElement===document.body && selected)$("primary").focus({preventScroll:true});
  if(location.search==="?test"){
    const game=games.find(g=>g.id==="tilt");
    const data=new Uint8Array(await (await fetch("rom/"+game.sha256)).arrayBuffer());
    let frames=0, pixels=0;
    const core=new jsnes.NES({emulateSound:false,onFrame:frame=>{frames++;pixels=new Set(frame).size}});
    core.loadROM(data);
    for(let i=0;i<120;i++)core.frame();
    await fetch("setup-result",{method:"POST",body:JSON.stringify({game:game.sha256,frames,colors:pixels})});
    history.replaceState(null,"","./");
  }
  for(const game of games.filter(g=>!g.art && sleeves[g.id]))await captureMissing(game);
  if("serviceWorker" in navigator){await navigator.serviceWorker.register("offline.js");await navigator.serviceWorker.ready}
}
boot().catch(e=>tell("Library could not open: "+e.message));
