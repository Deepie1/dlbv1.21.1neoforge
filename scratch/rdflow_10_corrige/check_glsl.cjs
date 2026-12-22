const fs = require('fs');
const glslang = require('/tmp/glsl-npm/node_modules/@webgpu/glslang')();
let f = fs.readFileSync(process.argv[2], 'utf8')
 .replace('#version 300 es', '#version 310 es')
 .replace(/uniform sampler2D u_image(\d);/g, (_, n) => `layout(set=0,binding=${n}) uniform sampler2D u_image${n};`)
 .replace(/uniform int u_int(\d);/g, (_, n) => `layout(set=1,binding=${n}) uniform Block${n} { int u_int${n}; };`);
try { glslang.compileGLSL(f, 'fragment'); }
catch (e) { console.error(e); process.exit(1); }
