import fs from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath,pathToFileURL} from 'node:url';

const root=path.dirname(fileURLToPath(import.meta.url));
const deps=path.resolve(process.env.RIDE_NODE_MODULES||path.join(root,'node_modules'));
const threeDir=path.join(deps,'three'), tool=path.join(deps,'rolldown/dist/index.mjs');
const manifest=JSON.parse(await fs.readFile(path.join(threeDir,'package.json'),'utf8'));
if(manifest.version!=='0.186.1')throw new Error('須使用 Three.js 0.186.1');
const {rolldown}=await import(pathToFileURL(tool));
const bundle=await rolldown({
 input:path.join(root,'src/main.mjs'),
 platform:'browser',
 resolve:{alias:{three:path.join(threeDir,'build/three.module.js')}},
});
await bundle.write({file:path.join(root,'ride.bundle.js'),format:'iife',minify:true,
 banner:'/* 騎遍福爾摩沙 · Three.js 0.186.1（MIT 授權） */'});
await bundle.close();
await fs.copyFile(path.join(threeDir,'LICENSE'),path.join(root,'THREE_LICENSE.txt'));
console.log('已產出可直接雙擊的本機瀏覽器套件。');
