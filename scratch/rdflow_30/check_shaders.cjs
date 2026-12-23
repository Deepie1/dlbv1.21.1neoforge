const fs=require('fs');
const glslang=require('/tmp/glsl-npm/node_modules/@webgpu/glslang')();
const all=new Set();let total=0;
for(const path of process.argv.slice(2)){
 const w=JSON.parse(fs.readFileSync(path,'utf8'));
 for(const n of w.nodes)if(n.type==='GLSLShader'){all.add(n.widgets_values[0]);total++;}
}
let i=0;
for(let f of all){
 f=f.replace('#version 300 es','#version 310 es')
  .replace(/uniform sampler2D u_image(\d);/g,(_,n)=>`layout(set=0,binding=${n}) uniform sampler2D u_image${n};`)
  .replace(/uniform int u_int(\d);/g,(_,n)=>`layout(set=1,binding=${n}) uniform Block${n} { int u_int${n}; };`);
 try{glslang.compileGLSL(f,'fragment');}catch(e){console.error('Shader failed',i,e);process.exit(1)}
 i++;
}
console.log(`PASS syntax ${i} unique shaders (${total} nodes) after adaptation to ES 3.10; not a runtime test`);
