type C=CanvasRenderingContext2D
const TAU=2*Math.PI
export function light(c:C,x:number,y:number,r:number,rgb:string,k:number,aspect=1){
 if(k<=0)return
 c.save();c.translate(x,y);c.scale(1,aspect);c.globalCompositeOperation='lighter'
 let grad=c.createRadialGradient(0,0,0,0,0,r)
 for(const [p,w] of [[0,1],[.15,.68],[.4,.27],[.7,.065],[1,0]])grad.addColorStop(p,'rgba('+rgb+','+(k*w)+')')
 c.fillStyle=grad;c.fillRect(-r,-r,r*2,r*2);c.restore()
}
export function pencil(c:C,x:number,y:number,f:number,power:number){
 const s=1+.11*Math.cos(f*.26)
 c.save();c.globalAlpha=power
 light(c,x,y,91,'39,180,255',.41)
 light(c,x,y,35*s,'130,245,255',.89)
 light(c,x,y,75,'130,221,255',.56,.025)
 light(c,x,y,19,'255,255,255',1,2.5)
 c.beginPath();c.fillStyle='#fff';c.arc(x,y,5.7*s,0,TAU);c.fill();c.restore()
}
