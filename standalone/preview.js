// Orthographic software rasterizer. The canvas displays the same triangles as the STL,
// including undercuts, without needing a GPU or a WebGL context.
function preview(canvas) {
  const ctx=canvas.getContext("2d"), layer=document.createElement("canvas");
  const buffer=layer.getContext("2d");
  let mesh, part, az=-.55, el=.81, zoom=1, dragging, frame, pcb=false;
  const limit=(v,lo,hi)=>Math.min(hi,Math.max(lo,v));
  function draw() {
    frame=0;
    const w=canvas.clientWidth, h=canvas.clientHeight;
    const ratio=Math.min(dragging?1:2,2200/w,2000/h);
    canvas.width=layer.width=Math.round(w*ratio);
    canvas.height=layer.height=Math.round(h*ratio);
    if (!mesh || !w || !h) return;
    const W=canvas.width,H=canvas.height;
    const ca=Math.cos(az),sa=Math.sin(az),ce=Math.cos(el),se=Math.sin(el);
    const [sx,sy,sz]=part.size, [cx,cy]=part.centre;
    const flat=Math.abs(ce)<.0001;
    const scale=ratio*zoom*Math.min(
      w*.79/(sx*Math.abs(ca)+sy*Math.abs(sa)),
      (h-(h<450?(flat?150:104):flat?198:165))/(Math.abs(se)*(sx*Math.abs(sa)+sy*Math.abs(ca))+sz*ce)
    );
    const project=(x,y,z)=>{
      x-=cx; y-=cy; z-=sz/2;
      const d=x*sa+y*ca;
      return [W/2+scale*(x*ca-y*sa), H/2-scale*(d*se+z*ce),scale*(z*se-d*ce)];
    };
    const {vertices:v,triangles:f}=mesh;
    const projected=new Float64Array(v.length);
    for(let i=0;i<v.length;i+=3) projected.set(project(v[i],v[i+1],v[i+2]),i);
    const img=buffer.createImageData(W,H), rgba=img.data;
    const depth=new Float32Array(W*H).fill(-Infinity);
    for(let i=0;i<f.length;i+=3) {
      const a=3*f[i],b=3*f[i+1],c=3*f[i+2];
      const x=projected[a],y=projected[a+1],z=projected[a+2];
      const u=projected[b]-x,t=projected[b+1]-y,j=projected[b+2]-z;
      const m=projected[c]-x,n=projected[c+1]-y,k=projected[c+2]-z;
      const det=u*n-t*m;
      if(det>=-1e-9) continue;
      const xmin=Math.max(0,Math.ceil(x+Math.min(0,u,m))), xmax=Math.min(W-1,Math.floor(x+Math.max(0,u,m)));
      const ymin=Math.max(0,Math.ceil(y+Math.min(0,t,n))), ymax=Math.min(H-1,Math.floor(y+Math.max(0,t,n)));
      const nx=j*n-t*k,ny=u*k-j*m,nz=-det,length=Math.hypot(nx,ny,nz);
      const light=(-.45*nx+.72*ny+.51*nz)/length;
      const surface=Math.abs(v[a+2]-v[b+2])+Math.abs(v[c+2]-v[b+2])<1e-6;
      const shade=surface?1:.56+.31*light;
      for(let py=ymin;py<=ymax;py++) for(let px=xmin;px<=xmax;px++) {
        const q=((px-x)*n-(py-y)*m)/det, r=(u*(py-y)-t*(px-x))/det;
        if(q< -1e-8 || r< -1e-8 || q+r>1.00000001) continue;
        const d=z+q*j+r*k, ix=py*W+px;
        if(d<=depth[ix]) continue;
        depth[ix]=d;
        const value=shade*(1.1-.09*px/W-.13*py/H);
        const offset=ix*4;
        rgba[offset]=Math.max(0,25*value-20);
        rgba[offset+1]=177*value;
        rgba[offset+2]=183*value+4;
        rgba[offset+3]=255;
      }
    }
    // Contact shading and a narrow highlight along exposed edges.
    const step=Math.max(2,Math.round(scale*.45));
    for(let i=0;i<depth.length;i++) {
      const z=depth[i];
      if (z===-Infinity) continue;
      let occ=0;
      for (const off of [-1,1,W,-W]) for (const radius of [step,step*3]) {
        const delta=depth[i+off*radius]-z;
        if (delta>radius*1.3) occ+=.065;
      }
      const light=depth[i-W]<z-3 || depth[i-1]<z-3 ? 40 : 0;
      const o=i*4;
      for(let ch=o;ch<o+3;ch++) rgba[ch]=rgba[ch]*(1-occ)+light;
    }
    buffer.putImageData(img,0,0);
    ctx.save();
    ctx.shadowColor="rgba(17,57,70,.24)";
    ctx.shadowBlur=ratio*(flat?6:15);
    ctx.shadowOffsetY=ratio*(flat?3:12);
    ctx.drawImage(layer,0,0);
    ctx.restore();
    ctx.scale(ratio,ratio);
    function point(x,y,z) {
      const p=project(x,y,z);
      return [p[0]/ratio,p[1]/ratio];
    }
    if (pcb) {
      const a=part.width/2,b=part.height/2;
      ctx.save();
      ctx.beginPath();
      for (const [x,y] of [[-a,b],[a,b],[a,-b],[-a,-b]]) ctx.lineTo(...point(x,y,sz));
      ctx.closePath();
      for (const [x,y,m] of part.holes) {
        const [px,py]=point(x,y,sz), radius=(m+.2)/2*scale/ratio;
        ctx.moveTo(px+radius,py);
        ctx.ellipse(px,py,radius,radius*Math.abs(se),0,0,2*Math.PI);
      }
      ctx.fillStyle="rgba(249,199,86,.68)";
      ctx.fill("evenodd");
      ctx.strokeStyle="#794f09";ctx.lineWidth=1.5;ctx.setLineDash([5,3]);ctx.stroke();
      ctx.restore();
    }
    if (flat && az===0 && zoom<=1.05) {
      ctx.save();
      ctx.font="12px Segoe UI, sans-serif"; ctx.textAlign="center";
      ctx.strokeStyle="#70868c";ctx.fillStyle="#3c565c";
      function dimension(span,label,offset){
        const end=span*scale/(2*ratio);
        ctx.beginPath();ctx.moveTo(-end,offset);ctx.lineTo(end,offset);
        for(const dir of [-1,1]) {ctx.moveTo(dir*end,offset-4);ctx.lineTo(dir*end,offset+4);}
        ctx.stroke();ctx.fillText(label+" mm",0,offset-6);
      }
      ctx.translate(w/2,h/2);
      dimension(sx,sx,-sy*scale/ratio/2-12);
      ctx.rotate(-Math.PI/2);
      dimension(sy,sy,-sx*scale/ratio/2-12);
      ctx.restore();
    }
    // Axis indicator shares the camera transform.
    if (w<540 && flat) return;
    ctx.save();ctx.translate(49,h-92);
    ctx.lineWidth=2;ctx.font="bold 11px Segoe UI";ctx.textAlign="center";
    for(const [x,y,label,color] of [[ca,-sa*se,"X","#cc625c"],[-sa,-ca*se,"Y","#24876b"],[0,-ce,"Z","#527db5"]]){
      if(Math.hypot(x,y)<.2) continue;
      ctx.strokeStyle=ctx.fillStyle=color;
      ctx.beginPath();ctx.moveTo(0,0);ctx.lineTo(x*23,y*23);ctx.stroke();
      ctx.fillText(label,x*34,y*34+4);
    }
    ctx.restore();
  }
  function refresh() { if(!frame) frame=requestAnimationFrame(draw); }
  function magnify(factor) {
    zoom=factor?limit(zoom*factor,.3,4):1;
    $("scale").textContent=Math.round(zoom*100)+"%";
    refresh();
  }
  function rotate(dx,dy) {
    az+=dx; el=limit(el+dy,-Math.PI/2,Math.PI/2);
    press("views","");refresh();
  }
  canvas.onpointerdown=e=>{
    canvas.setPointerCapture(e.pointerId);
    dragging=[e.clientX,e.clientY];
  };
  canvas.onpointermove=e=>{
    if (!dragging) return;
    rotate((e.clientX-dragging[0])*.009,(e.clientY-dragging[1])*.009);
    dragging=[e.clientX,e.clientY];
  };
  canvas.onlostpointercapture=()=>{dragging=null;refresh();};
  canvas.onkeydown=e=>{
    const delta={ArrowLeft:[-.1,0],ArrowRight:[.1,0],ArrowUp:[0,-.1],ArrowDown:[0,.1]}[e.key];
    if (delta) {e.preventDefault();rotate(...delta);}
  };
  canvas.onwheel=e=>{e.preventDefault();magnify(Math.exp(-e.deltaY*.001));};
  $("plus").onclick=()=>magnify(1.2);
  $("minus").onclick=()=>magnify(1/1.2);
  $("fit").onclick=()=>magnify(0);
  $("overlay").onchange=e=>{pcb=e.target.checked;refresh();};
  group("views",mode=>{
    az=mode==="iso"?-.55:0;
    el=mode==="iso"?.81:mode==="top"?Math.PI/2:-Math.PI/2;
    magnify(0);
  });
  press("views","iso");
  new ResizeObserver(refresh).observe(canvas);
  return (p,m)=>{part=p;mesh=m;refresh();};
}
