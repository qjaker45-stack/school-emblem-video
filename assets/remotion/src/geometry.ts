type V=number[]
export const clamp=(x:number)=>Math.min(1,Math.max(0,x)), mix=(a:number,b:number,t:number)=>a+(b-a)*t
export const smooth=(x:number)=>clamp(x)**2*(3-2*clamp(x)), ramp=(x:number,a:number,b:number)=>smooth((x-a)/(b-a))
function curve(c:V[]){
 const points=[c[0]],length=[0],path=new Path2D()
 path.moveTo(c[0][0],c[0][1])
 for(const v of c.slice(1)){
  const a=points[points.length-1]
  if(v.length===2){points.push(v);path.lineTo(v[0],v[1])}
  else {
   path.bezierCurveTo(v[0],v[1],v[2],v[3],v[4],v[5])
   const n=Math.max(5,Math.ceil(Math.hypot(v[4]-a[0],v[5]-a[1])*2))
   for(let k=1;k<=n;k++){
    const t=k/n,s=1-t
    points.push([0,1].map(i=>s*s*s*a[i]+3*s*s*t*v[i]+3*s*t*t*v[i+2]+t*t*t*v[i+4]))
   }
  }
 }
 for(let k=1;k<points.length;k++)length.push(length[k-1]+Math.hypot(points[k][0]-points[k-1][0],points[k][1]-points[k-1][1]))
 return {points,length,path,L:length[length.length-1]}
}
export function group(lines:V[][]){
 const curves=lines.map(curve),path=new Path2D()
 curves.forEach(c=>path.addPath(c.path))
 return {curves,path,L:curves.reduce((s,c)=>s+c.L,0)}
}
export function cut(g:ReturnType<typeof group>,t:number){
 const path=new Path2D()
 let d=g.L*clamp(t)
 for(const c of g.curves){
  if(d>c.L){path.addPath(c.path);d-=c.L;continue}
  let p=c.points[0];path.moveTo(p[0],p[1])
  for(let k=1;k<c.length.length;k++){
   const q=c.points[k]
   if(d<=c.length[k]){
    const r=(d-c.length[k-1])/(c.length[k]-c.length[k-1]||1)
    const x=mix(p[0],q[0],r),y=mix(p[1],q[1],r);path.lineTo(x,y);return {path,x,y}
   }
   path.lineTo(q[0],q[1]);p=q
  }
 }
 const end=g.curves[g.curves.length-1].points
 return {path:g.path,x:end[end.length-1][0],y:end[end.length-1][1]}
}
