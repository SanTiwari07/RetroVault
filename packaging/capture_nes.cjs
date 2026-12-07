// Render only cartridge video. Call with the verified JSNES distribution, ROM and frame index.
const fs = require("node:fs");
const [engine, path, frameText, sha, output] = process.argv.slice(2);
const rom = fs.readFileSync(path);
if (require("node:crypto").createHash("sha256").update(rom).digest("hex") !== sha)
    throw Error("Cartridge checksum mismatch");
const { NES } = require(require("node:path").resolve(engine));
let frame;
const nes = new NES({emulateSound:false, onFrame:values => {frame=values}});
nes.loadROM(new Uint8Array(rom));
for(let i=0;i<Number(frameText);i++) nes.frame();
if(!frame || new Set(frame).size<3) throw Error("Blank capture");
const rgb=Buffer.alloc(frame.length*3);
frame.forEach((v,i)=>{rgb[i*3]=v&255;rgb[i*3+1]=(v>>8)&255;rgb[i*3+2]=(v>>16)&255});
fs.writeFileSync(output,Buffer.concat([Buffer.from("P6\n256 240\n255\n"),rgb]));
