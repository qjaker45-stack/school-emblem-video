import React,{useLayoutEffect,useRef} from 'react';
import {AbsoluteFill,Audio,Composition,cancelRender,continueRender,delayRender,registerRoot,staticFile,useCurrentFrame} from 'remotion';
import {frames,gate,gateFrame,shots,music} from './plan';
import {draw} from './draw';

const images=new Map<string,Promise<HTMLImageElement>>();
function load(file?:string){
  if(!file)return Promise.resolve(undefined);
  if(!images.has(file)){
    const img=new Image();
    img.src=staticFile(file);
    images.set(file,img.decode().then(()=>img));
  }
  return images.get(file)!;
}

function Film(){
  const f=useCurrentFrame();
  const ref=useRef<HTMLCanvasElement>(null);
  useLayoutEffect(()=>{
    const handle=delayRender('Load campus photo');
    const i=f>=gateFrame?shots.length:shots.filter(s=>s.from<=f).length-1;
    let active=true;
    Promise.all([load((shots[i]??gate).file),load(i===shots.length?gate.clean:undefined)])
      .then(([photo,clean])=>{
        if(active && ref.current)draw(ref.current.getContext('2d')!,f,i,photo,clean);
        continueRender(handle);
      }).catch(cancelRender);
    return ()=>{active=false;};
  },[f]);
  return <AbsoluteFill style={{background:'#031726'}}>
    <canvas ref={ref} width={1920} height={1080}/>
    {music && <Audio src={staticFile(music)}/>}
  </AbsoluteFill>;
}
registerRoot(()=> <Composition id="School" width={1920} height={1080} fps={30}
  durationInFrames={frames} component={Film}/>);
