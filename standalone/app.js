const $=id=>document.getElementById(id);
const number=id=>$(id).valueAsNumber;
function press(id,val) {
  for (const btn of $(id).querySelectorAll("[data-val]"))
    btn.setAttribute("aria-pressed",btn.dataset.val===val);
}
function group(id,change) {
  for (const btn of $(id).querySelectorAll("[data-val]"))
    btn.onclick=()=>{press(id,btn.dataset.val);change(btn.dataset.val);};
}
const display=preview($("view"));
const custom={name:"Custom board",id:"custom",size:[40,30],holes:[[-16,11,3],[16,11,3],[-16,-11,3],[16,-11,3]]};
boards.sort((a,b)=>Number(!!b.holes.length)-Number(!!a.holes.length)||a.name.localeCompare(b.name));
let selected=boards.find(b=>b.id.includes("ads1115") && b.holes.length)||boards[0];
let source="catalogue", mode, layout="full_wrap", current, imported, activePlan, activeMesh;
let M, engineFailed=false, timer, fileVersion=0;
const approx=(x,y)=>Math.abs(x-y)<1e-6;

// The compact spacing form is used only if it represents every original hole.
function rectangle(holes) {
  if (holes.length!==4) return false;
  const [a,b,m]=holes[0];
  return a && b && [-a,a].every(x=>[-b,b].every(y=>
    holes.some(([u,v,s])=>approx(u,x) && approx(v,y) && s===m)));
}
function readRows() {
  const holes=[];
  for(const row of $("rows").children) {
    const check=row.querySelector("input[type=checkbox]");
    if (check && !check.checked) continue;
    const [x,y]=row.querySelectorAll("input[type=number]");
    holes.push([x.valueAsNumber,y.valueAsNumber,+row.querySelector("select").value]);
  }
  return holes;
}
function readSpacing() {
  const pattern=$("pattern").value;
  const a=pattern==="vertical"?0:number("dx")/2, b=pattern==="horizontal"?0:number("dy")/2;
  if (a<0 || b<0) throw Error("Spacing must be positive.");
  const m=+$("screw").value;
  return (pattern==="four"?[[-a,b],[a,b],[-a,-b],[a,-b]]:[[-a,-b],[a,b]]).map(([x,y])=>[x,y,m]);
}
function addRow([x,y,m,drill,checked]) {
  const row=document.createElement("div");
  row.className="row";
  row.innerHTML='<span></span><input type="number" step="any"><input type="number" step="any"><select>'+$("screw").innerHTML+'</select><button title="Remove hole">×</button>';
  const [ix,iy]=row.querySelectorAll("input");
  ix.value=Number.isFinite(x)?x:""; iy.value=Number.isFinite(y)?y:"";
  row.querySelector("select").value=m;
  row.querySelector("button").onclick=()=>{row.remove();renumber();update();};
  if (drill) {
    const box=document.createElement("input");
    box.type="checkbox"; box.checked=checked;box.title="Include mounting hole";
    row.firstChild.append(box);
    const info=document.createElement("small");
    info.textContent="Ø "+drill+" mm drill"+(checked?"":" · Plated hole");
    row.append(info);
  }
  $("rows").append(row);
}
function renumber() {
  [...$("rows").children].forEach((row,i)=>{
    if(!row.querySelector("input[type=checkbox]")) row.firstChild.textContent=i+1;
    const controls=row.querySelectorAll("input[type=number],select,button");
    controls.forEach((field,j)=>field.setAttribute("aria-label",["X","Y","Screw","Remove"][j]+" hole "+(i+1)));
  });
}
function fillRows(holes) {
  $("rows").replaceChildren();
  holes.forEach(addRow);
  renumber();
}
function patternFields() {
  $("dx").disabled=$("pattern").value==="vertical";
  $("dy").disabled=$("pattern").value==="horizontal";
}
function spacingFields(holes) {
  const match=rectangle(holes);
  $("pattern").value="four";
  $("dx").value=match?round(2*Math.abs(holes[0][0])):"";
  $("dy").value=match?round(2*Math.abs(holes[0][1])):"";
  $("screw").value=holes[0]?.[2]||3;
  patternFields();
}
function setMode(value) {
  mode=value;
  press("mode",mode);
  $("spacing").hidden=mode!=="spacing";
  $("positions").hidden=mode!=="positions";
}
group("mode",value=>{
  if (mode===value) return;
  if (value==="positions") {
    if (Number.isFinite(number("dx")) || Number.isFinite(number("dy"))) {
      try {fillRows(readSpacing());} catch { /* Keep the last valid coordinates. */ }
    }
  } else spacingFields(readRows());
  setMode(value);update();
});
$("add").onclick=()=>{
  addRow([null,null,readRows().at(-1)?.[2]||3]);
  renumber();
  $("rows").lastChild.querySelector("input").focus();
  update();
};
$("rows").oninput=update;
$("pattern").onchange=()=>{patternFields();update();};
for (const key of ["width","height","dx","dy","screw","lift","thickness"]) $(key).oninput=update;
$("wire").onchange=()=>{
  const v=number("lift");
  if (Number.isFinite(v)) $("lift").value=round(Math.max(1,v+($("wire").checked?3:-3)));
  update();
};
group("layout",value=>{layout=value;update();});
function layoutIcons() {
  const portrait=number("width")<=number("height");
  for (const btn of $("layout").children) {
    const type=btn.dataset.val, full=type==="full_wrap", short=type==="short_sides";
    const outline=full?[1,2,50,32]:short?[1,8,50,20]:[8,2,36,26];
    let svg='<rect x="'+outline[0]+'" y="'+outline[1]+'" width="'+outline[2]+'" height="'+outline[3]+'" rx="4"/><rect x="13" y="11" width="26" height="14" rx="2" fill="currentColor" fill-opacity=".16"/>';
    for (const x of [6,16,26,36,46]) for (const y of [6,14,22,30]) {
      if ((full && (x===6||x===46||y===6||y===30)) ||
          (short && (x===6||x===46) && (y===14||y===22)) ||
          (!full && !short && y===6 && x>6 && x<46))
        svg+='<circle cx="'+x+'" cy="'+y+'" r="1.25" fill="currentColor" stroke="none"/>';
    }
    btn.querySelector("svg")?.remove();
    btn.insertAdjacentHTML("afterbegin",'<svg aria-hidden="true" viewBox="0 0 52 36"><g transform="'+(portrait?'translate(26 18) rotate(90) scale(.68) translate(-26 -18)':'')+'">'+svg+'</g></svg>');
  }
}
function loadBoard(board) {
  current=board;
  $("width").value=board?.size[0]??"";
  $("height").value=board?.size[1]??"";
  const holes=board?.holes||[];
  fillRows(holes);spacingFields(holes);
  setMode(source!=="kicad" && rectangle(holes)?"spacing":"positions");
  $("lift").value=(board?.options?.mounting_lift??3)+($("wire").checked?3:0);
  $("thickness").value=board?.options?.depth??3;
  if (source==="catalogue") {
    $("selectedBoard").textContent=board.name;
    $("selectedBoard").title=board.id;
    for (const [id,url] of [["evidence",board.evidence],["holderRecord",board.holder]]) {
      const link=$(id);
      link.hidden=!/^https?:\/\//i.test(url||"");
      if (link.hidden) link.removeAttribute("href");
      else link.href=url;
    }
    const status=board.status==="not_recorded"?"verification status not recorded":board.status.replaceAll("_"," ");
    $("boardInfo").textContent=holes.length?
      holes.length+" mounting points · "+status+". Check your board revision.":board.status==="no_holes"?
      "No mounting holes recorded on this board. Only enter holes if your revision has them.":
      "Mounting pattern unavailable. Enter your measured hole locations or spacing.";
  }
  update();
}
function switchSource(key) {
  source=key;press("source",key);
  $("catalogue").hidden=key!=="catalogue";
  $("kicad").hidden=key!=="kicad";
  loadBoard(key==="catalogue"?selected:key==="custom"?custom:imported);
}
group("source",key=>{if (source!==key) switchSource(key);});
$("restore").onclick=()=>{
  layout="full_wrap";press("layout",layout);$("wire").checked=false;
  if (source==="catalogue") resetFilter();
  switchSource(source);
};
const search=$("search"), list=$("list"), clearFilter=$("clearFilter");
function resetFilter() {
  search.value="";
  clearFilter.hidden=true;
  $("count").textContent=boards.length+" boards";
}
resetFilter();
let results=[], cursor=0;
function highlight() {
  [...list.children].forEach((el,i)=>el.setAttribute("aria-selected",i===cursor));
  if(results.length) {
    search.setAttribute("aria-activedescendant","board-"+cursor);
    list.children[cursor].scrollIntoView({block:"nearest"});
  }
}
function closeList() {
  list.hidden=true;search.setAttribute("aria-expanded","false");
  search.removeAttribute("aria-activedescendant");
}
function choose(board) {
  selected=board;closeList();search.blur();loadBoard(board);
}
function findBoards() {
  const query=search.value.trim().toLowerCase();
  const terms=query.split(/\s+/);
  results=boards.filter(board=>{
    const text=(board.name+" "+board.id).toLowerCase();
    return terms.every(term=>text.includes(term));
  });
  clearFilter.hidden=!search.value;
  $("count").textContent=(query?results.length+" of ":"")+boards.length+" boards";
  search.removeAttribute("aria-activedescendant");
  list.replaceChildren();cursor=0;
  if (!results.length) list.textContent="No matching boards. Try a different name or ID.";
  results.forEach((board,i)=>{
    const btn=document.createElement("button"), detail=document.createElement("small"), id=document.createElement("small");
    btn.id="board-"+i;
    btn.setAttribute("role","option");btn.tabIndex=-1;
    btn.textContent=board.name;
    id.className="oomp-id";
    id.textContent=board.id;
    detail.textContent=(board.size.every(Boolean)?board.size.join(" × ")+" mm":"Size needed")+" · "+
      (board.holes.length?board.holes.length+" mounting holes":"Needs measurements");
    btn.append(id,detail);btn.onmousedown=e=>e.preventDefault();btn.onclick=()=>choose(board);
    list.append(btn);
  });
  list.hidden=false;search.setAttribute("aria-expanded","true");highlight();
}
clearFilter.onmousedown=e=>e.preventDefault();
clearFilter.onclick=()=>{
  resetFilter();
  if (document.activeElement===search) findBoards();
  else search.focus();
};
search.onfocus=findBoards;
search.onclick=()=>{if(list.hidden) findBoards();};
search.oninput=findBoards;
search.onblur=closeList;
search.onkeydown=e=>{
  if (e.key==="Escape") {search.blur();return;}
  if (e.key==="Enter" && results[cursor]) {choose(results[cursor]);return;}
  if (e.key==="ArrowDown"||e.key==="ArrowUp") {
    e.preventDefault();cursor=Math.max(0,Math.min(results.length-1,cursor+(e.key==="ArrowDown"?1:-1)));highlight();
  }
};

async function loadFile(file) {
  if (!file) return;
  const version=++fileVersion;
  imported=null;
  $("fileInfo").textContent="Reading board…";
  loadBoard(null);
  try {
    if (file.size>40*1024*1024) throw Error("Choose a board file under 40 MB.");
    const content=await file.text();
    if (version!==fileVersion) return;
    const parsed=parsePCB(content);
    imported={...parsed,id:file.name.replace(/\.kicad_pcb$/i,"")};
    $("fileInfo").textContent=file.name+" · Edge.Cuts bounding box. Review "+parsed.holes.length+
      " round drills ≥ 2.2 mm. Only checked holes are used."+(parsed.slots?" Skipped "+parsed.slots+" slots or offset drills.":"");
    if (source==="kicad") loadBoard(imported);
  } catch(e) {
    if (version===fileVersion) $("fileInfo").textContent=e.message;
  }
}
$("file").onchange=e=>{loadFile(e.target.files[0]);e.target.value="";};
$("drop").ondragover=e=>e.preventDefault();
$("drop").ondrop=e=>{e.preventDefault();loadFile(e.dataTransfer.files[0]);};

function message(text,status) {
  $("notice").textContent=text;
  $("notice").hidden=!text;
  $("ready").textContent=status;
  $("ready").classList.toggle("ok",!!activeMesh);
}
function update() {
  clearTimeout(timer);
  layoutIcons();
  activePlan=activeMesh=null;
  $("scad").disabled=$("stl").disabled=true;
  try {
    if (!current) throw Error("Choose a .kicad_pcb file to start.");
    const p=plan({width:number("width"),height:number("height"),holes:mode==="positions"?readRows():readSpacing(),
      layout,wire:$("wire").checked,thickness:number("thickness"),lift:number("lift"),options:current.options});
    activePlan=p;
    $("size").textContent=p.size.join(" × ")+" mm";
    $("units").textContent=p.grid.join(" × ");
    $("posts").textContent=p.posts.length;
    $("scad").disabled=false;
    message("","Building mesh…");
    timer=setTimeout(render,65);
  } catch(err) {
    display(null,null);
    for (const id of ["size","units","posts"]) $(id).textContent="—";
    message(err.message,"Needs input");
  }
}
function render() {
  if (!activePlan || (!M && !engineFailed)) return;
  try {
    activeMesh=buildMesh(M,activePlan);
    display(activePlan,activeMesh);
    $("stl").disabled=false;
    message("","Ready to export");
  } catch(err) {
    console.error(err);
    activeMesh=null;
    display(null,null);
    message("Preview and STL unavailable. Download SCAD or try a browser with WebAssembly support.","SCAD only");
  }
}
function download(type,data) {
  const link=document.createElement("a");
  link.href=URL.createObjectURL(new Blob([data],{type:type==="scad"?"text/plain":"model/stl"}));
  const name=current.id.replace(/^electronic_breakout_/,"").replace(/[^a-z0-9_-]/gi,"_").slice(0,130);
  link.download="holder_"+name+"_"+layout+(activePlan.wire?"_wire":"")+"."+type;
  link.click();
  setTimeout(()=>URL.revokeObjectURL(link.href),30000);
}
$("scad").onclick=()=>download("scad",scad(activePlan));
$("stl").onclick=()=>{
  try {download("stl",binarySTL(activeMesh));}
  catch {message("Could not write this STL. Check the dimensions or download SCAD.","SCAD only");}
};
function openCatalogueLink() {
  const params=new URLSearchParams(location.hash.slice(1));
  const board=boards.find(item=>item.id===params.get("board"));
  if (board) {
    selected=board;
    resetFilter();
    const variant=board.styles.find(s=>s.stem===params.get("style"));
    layout=variant?.layout||"full_wrap";
    $("wire").checked=!!variant?.wire;
    source="catalogue";
  }
  press("layout",layout);
  switchSource(source);
}
window.addEventListener("hashchange",openCatalogueLink);
openCatalogueLink();
try {
  const engine=await Module({wasmBinary:Uint8Array.from(atob("{{wasm}}"),c=>c.charCodeAt(0)),locateFile:path=>path});
  engine.setup();
  M=engine.Manifold;
} catch(e) {console.error(e);engineFailed=true;}
clearTimeout(timer);
render();
