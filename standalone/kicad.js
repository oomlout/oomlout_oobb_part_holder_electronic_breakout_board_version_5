// Read KiCad S-expressions as data. Skip top-level routing, zones and embedded assets.
function pcbItems(source) {
  const tokens = /"(?:\\[\s\S]|[^"\\])*"|[()]|[^\s()"]+/gy;
  const whitespace = /[\s\uFEFF]*/y;
  const stack = [], result = [];
  let offset=0, done=false, skip=0;
  while (offset<source.length) {
    whitespace.lastIndex=offset;
    whitespace.exec(source);
    offset=whitespace.lastIndex;
    if (offset===source.length) break;
    tokens.lastIndex=offset;
    const match=tokens.exec(source);
    if (!match || done) throw Error("Malformed KiCad file.");
    offset=tokens.lastIndex;
    const token=match[0];
    if (skip) {
      if (token==="(") skip++;
      if (token===")") skip--;
    } else if (token==="(") {
      if (stack.length>256) throw Error("KiCad file is too deeply nested.");
      stack.push([]);
    } else if (!stack.length) {
      throw Error("Choose a KiCad .kicad_pcb board file.");
    } else if (token===")") {
      const item=stack.pop();
      if (!stack.length) done=true;
      else if (stack.length===1) result.push(item);
      else stack.at(-1).push(item);
    } else {
      if (stack.length===1 && token!=="kicad_pcb") throw Error("Expected a KiCad PCB, not a schematic or footprint.");
      if (stack.length===2 && !stack[1].length && !/^(footprint|module|gr_\w+)$/.test(token)) {
        stack.pop();
        skip=1;
      } else stack.at(-1).push(token.startsWith('"') ? token.slice(1,-1) : token);
    }
  }
  if (!done) throw Error("Incomplete KiCad file.");
  return result;
}

function parsePCB(source) {
  const child=(node,key)=>node.find(a=>Array.isArray(a) && a[0]===key);
  function xy(node) {
    if (!node || !Number.isFinite(+node[1]) || !Number.isFinite(+node[2]))
      throw Error("Missing or invalid KiCad coordinates.");
    return [+node[1],+node[2]];
  }
  const points=[], pads=[];
  let slots=0;
  const tau=Math.PI*2, angle=a=>((a%tau)+tau)%tau;
  function arc(start,mid,end,degrees) {
    const [x,y]=start, [u,v]=end;
    let cx,cy,a,sweep;
    if (mid) {
      // Circle through three points. Include only extrema swept through mid.
      const h=mid[0]-x, k=mid[1]-y, dx=u-x, dy=v-y, det=2*(h*dy-k*dx);
      if (Math.abs(det)<1e-10) throw Error("Invalid Edge.Cuts arc.");
      cx=x+((h*h+k*k)*dy-(dx*dx+dy*dy)*k)/det;
      cy=y+((dx*dx+dy*dy)*h-(h*h+k*k)*dx)/det;
      a=Math.atan2(y-cy,x-cx);
      sweep=angle(Math.atan2(v-cy,u-cx)-a);
      if (angle(Math.atan2(mid[1]-cy,mid[0]-cx)-a)>sweep) sweep-=tau;
      points.push(start,end);
    } else {
      // Legacy gr_arc stores centre, initial point and clockwise angle.
      if (!Number.isFinite(degrees)) throw Error("Missing Edge.Cuts arc angle.");
      cx=x; cy=y; a=Math.atan2(v-cy,u-cx); sweep=degrees*Math.PI/180;
    }
    const r=Math.hypot(u-cx,v-cy);
    for (const t of [a,a+sweep,0,Math.PI/2,Math.PI,3*Math.PI/2]) {
      if (t===a || t===a+sweep || angle(Math.sign(sweep)*(t-a))<=Math.abs(sweep)+1e-9)
        points.push([cx+r*Math.cos(t),cy+r*Math.sin(t)]);
    }
  }
  function outline(node,transform) {
    if (child(node,"layer")?.[1]!=="Edge.Cuts") return;
    const point=key=>transform(xy(child(node,key)));
    switch (node[0].slice(3)) {
      case "line": points.push(point("start"),point("end")); break;
      case "rect": {
        const [x,y]=xy(child(node,"start")), [u,v]=xy(child(node,"end"));
        points.push(transform([x,y]),transform([u,v]),transform([x,v]),transform([u,y]));
        break;
      }
      case "poly":
        for (const pt of (child(node,"pts")||[]).slice(1)) {
          if (pt[0]!=="xy") throw Error("Unsupported polygon on Edge.Cuts. Enter dimensions manually.");
          points.push(transform(xy(pt)));
        }
        break;
      case "circle": arc(point("center"),null,point("end"),360); break;
      case "arc":
        arc(point("start"),child(node,"mid") && point("mid"),point("end"),+child(node,"angle")?.[1]);
        break;
      case "curve": throw Error("Curved Bézier outlines need manual dimensions.");
    }
  }
  for (const item of pcbItems(source)) {
    if (item[0].startsWith("gr_")) { outline(item,p=>p); continue; }
    const at=child(item,"at"), [ox,oy]=xy(at);
    const radians=-(Number(at[3])||0)*Math.PI/180, c=Math.cos(radians), s=Math.sin(radians);
    const transform=([x,y])=>[ox+x*c-y*s,oy+x*s+y*c];
    for (const node of item) {
      if (!Array.isArray(node)) continue;
      if (node[0]?.startsWith("fp_")) outline(node,transform);
      if (node[0]!=="pad" || !["thru_hole","np_thru_hole"].includes(node[2])) continue;
      const drill=child(node,"drill");
      if (!drill) continue;
      if (drill[1]==="oval" || child(drill,"offset")) { slots++; continue; }
      const d=+drill[1];
      if (!(d>=2.2)) continue;
      const [x,y]=transform(xy(child(node,"at")));
      const selected=node[2]==="np_thru_hole" || /mounting.?hole|screw.?hole/i.test(item[1]);
      pads.push([x,y,d,selected]);
    }
  }
  if (!points.length) throw Error("No supported Edge.Cuts outline found. Enter the board size manually.");
  let left=Infinity,right=-Infinity,top=Infinity,bottom=-Infinity;
  for (const [x,y] of points) {
    left=Math.min(left,x); right=Math.max(right,x);
    top=Math.min(top,y); bottom=Math.max(bottom,y);
  }
  const size=[round(right-left),round(bottom-top)];
  if (size.some(n=>!Number.isFinite(n)||n<=0)) throw Error("Check your board’s Edge.Cuts outline.");
  const candidates = new Map();
  for (const [x,y,d,selected] of pads) {
    const u=round(x-(left+right)/2), v=round((top+bottom)/2-y);
    if (Math.abs(u)+d/2>size[0]/2+.0001 || Math.abs(v)+d/2>size[1]/2+.0001) continue;
    const key=u+","+v;
    if (!candidates.has(key) || selected)
      candidates.set(key,[u,v,d>=3.2?3:d>=2.7?2.5:2,d,selected]);
  }
  return {size,holes:[...candidates.values()],slots};
}
