import {clamp, cut, group, mix, ramp, smooth} from './geometry';
import {light, pencil} from './light';
import {shots, letters, fall, finish, motto, gate, gateFrame} from './plan';

type C = CanvasRenderingContext2D;
const paths = shots.map(s=>group(s.lines));
const font = '"Noto Serif CJK SC","SimSun","Microsoft YaHei",serif';
const W=1920, H=1080;

// Stand-in scenery for the example only. Production shots use the photo branch.
function illustration(c:C, index:number) {
  const colors = ['#8e6354','#376d79','#466479','#805445'];
  const sky=c.createLinearGradient(0,20,0,H);
  sky.addColorStop(0,colors[index%4]); sky.addColorStop(1,'#041c30');
  c.fillStyle=sky; c.fillRect(0,0,W,H);
  c.fillStyle='#ffe4b5'; c.beginPath(); c.arc(1460,329,73,0,2*Math.PI); c.fill();
  for(let i=0;i<4;i++){
    c.fillStyle='rgba(1,27,46,.27)';
    c.beginPath(); c.moveTo(0,H);
    for(let x=0;x<=W;x+=12)c.lineTo(x,555+i*90+90*Math.sin(x/207+i)+43*Math.sin(x/80+i));
    c.lineTo(W,H); c.fill();
  }
  c.strokeStyle='#a8b9b9'; c.lineWidth=10; c.lineJoin='round';
  if(index===0){
    c.fillStyle='#152e39'; c.fillRect(743,600,434,480);
    c.fill(paths[0].path); c.stroke(paths[0].path);
    c.fillStyle='#c09361';
    for(let i=0;i<7;i++)c.fillRect(780+55*i,647,27,210);
  }else if(index===1){
    c.stroke(paths[1].path); c.lineWidth=2;
    for(let i=0;i<35;i++)c.strokeRect((i*311)%W,785+(i*69)%287,35+i*5,1);
  }else if(index===2){
    c.strokeStyle='#193949'; c.lineWidth=62; c.stroke(paths[2].path);
    c.strokeStyle='#85999e'; c.lineWidth=9; c.stroke(paths[2].path);
    c.fillStyle='#b0dae82a'; c.fillRect(0,540,W,H/2);
  }else{
    c.fillStyle='#222d39'; c.fillRect(300,0,1320,194);
    for(const x of [385,1445])c.fillRect(x,170,90,H);
    c.strokeStyle='#b49060'; c.lineWidth=3; c.strokeRect(325,18,1270,157);
  }
}

function backdrop(c:C, f:number, index:number, im?:HTMLImageElement, clean?:HTMLImageElement){
  c.save();
  if(!im)illustration(c,index);
  else{
    const [[a,b,x],[d,e,y]]=(shots[index]??gate).matrix??[[1,0,0],[0,1,0]];
    c.setTransform(a,d,b,e,x,y); c.drawImage(im,0,0);
    if(clean){
      for(const {source:[sx,sy,size],start} of letters){
        c.save(); c.resetTransform(); c.beginPath();
        c.rect(sx-size*.65,sy-size*.65,size*1.3,size*1.3); c.clip();
        c.setTransform(a,d,b,e,x,y); c.globalAlpha=ramp(f,start-6,start);
        c.drawImage(clean,0,0); c.restore();
      }
    }
  }
  c.restore();
  c.fillStyle='rgba(0,16,25,.25)'; c.fillRect(0,0,W,H);
  const g=c.createRadialGradient(900,380,0,960,540,1050);
  g.addColorStop(0,'#12576a'); g.addColorStop(1,'#020f1c');
  c.save(); c.globalAlpha=ramp(f,finish,finish+22); c.fillStyle=g; c.fillRect(0,0,W,H); c.restore();
}

function gateName(c:C,f:number,hasPhoto:boolean,metal:CanvasGradient){
  for(const {source:s,target:t,text,start,outline} of letters){
    const p=ramp(f,start,start+fall), bend=4*p*(1-p);
    const x=mix(s[0],t[0],p)+(t[0]-s[0])*.06*bend, y=mix(s[1],t[1],p)-12*bend;
    const size=mix(s[2],t[2],p);
    c.save(); c.translate(x,y); c.rotate(mix(s[3],t[3],p)); c.scale(1-.035*bend,1+.06*bend);
    c.globalAlpha=hasPhoto?ramp(f,start-7,start):1;
    c.font='bold '+size+'px '+font; c.textAlign='center'; c.textBaseline='middle';
    c.shadowBlur=6; c.shadowColor='#061a27'; c.shadowOffsetY=3;
    c.fillStyle=f>=finish?metal:p===1?'#f5ffff':'#ffd989';
    if(outline){c.scale(size/1000,size/1000);c.fill(new Path2D(outline),'evenodd');}
    else c.fillText(text,0,0);
    c.restore();
    light(c,x,y,85,'255,196,88',.47*ramp(f,start-7,start)*(1-ramp(f,start,start+12)));
  }
}

export function draw(c:C,f:number,index:number,im?:HTMLImageElement,clean?:HTMLImageElement){
  c.clearRect(0,0,W,H); backdrop(c,f,index,im,clean);
  const ink=new Path2D();
  let tip: {x:number;y:number}|undefined;
  for(const [i,shot] of shots.entries()){
    const start=shot.from+(i?1:12), end=(shots[i+1]?.from??gateFrame)-5;
    if(f<start)break;
    if(f>=end){ink.addPath(paths[i].path);continue;}
    const r=clamp((f-start)/(end-start));
    const live=cut(paths[i],.76*r+.24*smooth(r)); ink.addPath(live.path); tip=live;
  }
  const x=430+1100*ramp(f,finish,finish+61);
  const metal=c.createLinearGradient(x-150,510,x+150,570);
  ['#e4c48e','#ffe3ad','#fffef5','#ffdfab','#e4c48e'].forEach((color,i)=>metal.addColorStop(i/4,color));
  c.save(); c.lineJoin=c.lineCap='round'; c.shadowColor='#001625'; c.shadowBlur=6; c.shadowOffsetY=4;
  c.lineWidth=11; c.strokeStyle='#00182799'; c.stroke(ink);
  c.lineWidth=7; c.strokeStyle=f<finish?'#f3ffff':metal; c.stroke(ink); c.restore();
  if(tip)pencil(c,tip.x,tip.y,f,1);
  if(f>=gateFrame)gateName(c,f,!!im,metal);
  if(f>=finish){
    c.save(); c.globalAlpha=ramp(f,finish+19,finish+46);
    c.font='52px '+font; c.textAlign='center'; c.fillStyle='#ffebc7';
    c.fillText(motto,960,992,1660); c.restore();
  }
}
