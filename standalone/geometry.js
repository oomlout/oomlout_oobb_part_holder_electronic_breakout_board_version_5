// Match components/oobb_holder_electronic_breakout/layouts.py and the 3dpr cutters.
// Coordinates are millimetres, centred on the PCB, +Y up.
const pitch = 15, edge = 7, facets = 50;
const screws = {2: [1.35, 3, .85], 2.5: [1.55, 3.45, 1], 3: [1.8, 3.6, 1.9]};
const round = n => +n.toFixed(6);
function plan({width, height, holes, layout, wire, thickness, lift, options = {}}) {
  if (![width,height].every(v => v >= 3 && v <= 500))
    throw Error("Enter a board width and height between 3 and 500 mm.");
  if (!(thickness >= 2 && thickness <= 30 && lift >= 1 && lift <= 50))
    throw Error("Use a 2–30 mm plate and a 1–50 mm standoff.");
  if (!holes.length) throw Error("Add mounting holes to generate a holder.");
  if (holes.length > 100) throw Error("Select up to 100 mounting holes.");
  const half = [width/2, height/2], posts = [];
  const bounds = [-width/2-3, width/2+3, -height/2-3, height/2+3];
  function include(x,y,r) {
    bounds[0] = Math.min(bounds[0], x-r);
    bounds[1] = Math.max(bounds[1], x+r);
    bounds[2] = Math.min(bounds[2], y-r);
    bounds[3] = Math.max(bounds[3], y+r);
  }
  for (const [x,y,m] of holes) {
    const i = posts.length+1, radius = m+.75;
    if (!Number.isFinite(x) || !Number.isFinite(y) || !screws[m])
      throw Error("Complete the coordinates and screw size for hole "+i+".");
    if (Math.abs(x)+m/2+.1 > width/2+1e-6 || Math.abs(y)+m/2+.1 > height/2+1e-6)
      throw Error("Hole "+i+" needs more clearance from the board edge.");
    const [bore,head,sink] = screws[m];
    for (const [u,v,r,,h] of posts)
      if (Math.hypot(u-x,v-y) < Math.max(radius+r,head+h)+.01)
        throw Error("Hole "+i+" is too close to another standoff.");
    posts.push([x,y,radius,bore,head,sink]);
    half[0] = Math.max(half[0],Math.abs(x)+radius);
    half[1] = Math.max(half[1],Math.abs(y)+radius);
    include(x,y,radius+1.5);
  }
  const portrait = width <= height, cross = portrait ? 0 : 1;
  const extra = [options.breakout_pcb_width_extra||0,options.breakout_pcb_height_extra||0];
  const shift = [options.shift_wire_hole_x||0,options.shift_wire_hole_y||0];
  const grid = half.map((h,i) => Math.max(3,1+Math.ceil((2*h+13+Math.max(0,extra[i])-1e-9)/pitch)));
  const cuts = [];
  function cut(x,y,r) {
    if (!cuts.some(([u,v,s]) => u===x && v===y && s===r)) cuts.push([x,y,r]);
  }
  if (wire) {
    const room = half[cross]+Math.max(16.8,6+Math.abs(shift[cross]))+.5;
    grid[cross] = Math.max(grid[cross], Math.ceil(room/7.5+3));
    const [dx,dy] = grid.map(n => (n-3)*7.5);
    for (const sign of grid[1-cross]>=6 ? [-1,1] : [1]) {
      const x = portrait ? dx : sign*dx, y = portrait ? sign*dy : dy;
      include(x,y,22);
      cut(x+shift[0],y+shift[1],6);
      for (const a of [-7.5,7.5]) for (const b of [-15,15])
        cut(x+(portrait?-b:a), y+(portrait?a:b),1.8);
    }
  }
  const sides = layout==="full_wrap" ? [0,1,2,3] :
    layout==="short_sides" ? (portrait?[2,3]:[0,1]) : (portrait?[1]:[3]);
  const axes = grid.map((n,i) => {
    const axis = Array.from({length:n},(_,j)=>(j-(n-1)/2)*pitch);
    let inner = axis.filter(p=>Math.abs(p) <= [width,height][i]/2+1e-9);
    if (inner.length<2) inner = [...axis].sort((a,b)=>Math.abs(a)-Math.abs(b)).slice(0,2);
    bounds[2*i] = sides.includes(2*i) ? axis[0]-edge : Math.min(bounds[2*i],Math.min(...inner)-edge);
    bounds[2*i+1] = sides.includes(2*i+1) ? axis.at(-1)+edge : Math.max(bounds[2*i+1],Math.max(...inner)+edge);
    return axis;
  });
  const [left,right,bottom,top] = bounds.map(round);
  const stations = [];
  for (const x of axes[0]) for (const y of axes[1]) {
    if (x<left+edge || x>right-edge || y<bottom+edge || y>top-edge) continue;
    if (sides.some(i => [x-left,right-x,y-bottom,top-y][i]===edge)) {
      stations.push([x,y]);
      cut(x,y,3.25);
    }
  }
  for (const [x,y] of stations) for (const [dx,dy] of [[pitch,0],[0,pitch]])
    if (stations.some(([u,v])=>u===x+dx && v===y+dy)) cut(x+dx/2,y+dy/2,1.8);
  for (const [x,y,r] of cuts) for (const [u,v,s] of posts)
    if (Math.hypot(x-u,y-v) < r+s+.01) throw Error("A plate hole intersects a standoff.");
  const corners = [[left+edge,bottom+edge],[left+edge,top-edge],[right-edge,bottom+edge],[right-edge,top-edge]];
  return {width,height,holes,layout,wire,thickness,lift,grid,cuts,posts,corners,
    size:[round(right-left),round(top-bottom),round(thickness+lift)], centre:[(left+right)/2,(top+bottom)/2]};
}

function scad(p) {
  const rows = a => "[\n  "+a.map(row=>JSON.stringify(row)).join(",\n  ")+"\n]";
  return `// OOBB breakout holder, ${p.layout}${p.wire?" with wire adapter":""}
// PCB ${p.width} x ${p.height} mm. Origin at PCB centre, +Y up.
// Plate stations are precomputed. Regenerate after changing the PCB envelope.
$fn = ${facets};
plate = ${p.thickness};
lift = ${p.lift};
corner_radius = ${edge};
corners = ${rows(p.corners)};
// x, y, through radius
cutouts = ${rows(p.cuts)};
// x, y, post radius, bore radius, countersink radius, countersink depth
posts = ${rows(p.posts)};

difference() {
  union() {
    hull() for (c = corners)
      translate(c) cylinder(h=plate, r=corner_radius);
    for (p = posts)
      translate([p[0],p[1],plate]) cylinder(h=lift, r=p[2]);
  }
  for (c = cutouts)
    translate([c[0],c[1],-1]) cylinder(h=plate+2, r=c[2]);
  for (p = posts) translate([p[0],p[1],0]) {
    translate([0,0,-1]) cylinder(h=plate+lift+2, r=p[3]);
    cylinder(h=p[5], r1=p[4], r2=p[3]);
  }
}
`;
}

// Keep the browser solids and the text CAD on the same precomputed plan.
function buildMesh(M,p) {
  const resources = [];
  function own(object) { resources.push(object); return object; }
  function cylinder(x,y,z,h,r,r2=r) {
    const solid = own(M.cylinder(h,r,r2,facets));
    return own(solid.translate([x,y,z]));
  }
  try {
    const t = p.thickness;
    const plate = own(M.hull(p.corners.map(([x,y])=>cylinder(x,y,0,t,edge))));
    const solids = [plate], cutters = p.cuts.map(([x,y,r])=>cylinder(x,y,-1,t+2,r));
    for (const [x,y,r,bore,head,sink] of p.posts) {
      solids.push(cylinder(x,y,t,p.lift,r));
      cutters.push(cylinder(x,y,-1,t+p.lift+2,bore),cylinder(x,y,0,sink,head,bore));
    }
    const final = own(M.difference([own(M.union(solids)),...cutters]));
    if (final.status()!=="NoError" || final.isEmpty()) throw Error("Invalid mesh");
    const mesh = final.getMesh();
    return {vertices:mesh.vertProperties.slice(), triangles:mesh.triVerts.slice()};
  } finally {
    for (const part of resources.reverse()) part.delete();
  }
}

function binarySTL({vertices:v,triangles:f}) {
  const buffer = new ArrayBuffer(84+50*f.length/3), data = new DataView(buffer);
  data.setUint32(80,f.length/3,true);
  let pos = 84;
  function put(x) { data.setFloat32(pos,x,true); pos+=4; }
  for (let i=0;i<f.length;i+=3) {
    const a=f[i]*3, b=f[i+1]*3, c=f[i+2]*3;
    const u=v[b]-v[a], w=v[b+1]-v[a+1], h=v[b+2]-v[a+2];
    const x=v[c]-v[a], y=v[c+1]-v[a+1], z=v[c+2]-v[a+2];
    const nx=w*z-h*y, ny=h*x-u*z, nz=u*y-w*x, length=Math.hypot(nx,ny,nz);
    if (!length) throw Error("Degenerate mesh triangle");
    put(nx/length); put(ny/length); put(nz/length);
    for (const j of [a,b,c]) { put(v[j]); put(v[j+1]); put(v[j+2]); }
    pos+=2;
  }
  return buffer;
}
