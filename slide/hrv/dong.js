const fs=require('fs');const F='node_modules/@fontsource-variable/archivo/files/';
const face=(s,r)=>`@font-face{font-family:Archivo;font-weight:100 900;font-stretch:62% 125%;src:url(data:font/woff2;base64,${fs.readFileSync(F+`archivo-${s}-standard-normal.woff2`).toString('base64')}) format("woff2");unicode-range:${r}}`;
const g=['gsap.min.js','DrawSVGPlugin.min.js'].map(f=>fs.readFileSync('node_modules/gsap/dist/'+f,'utf8').replace(/\/\/# source.*/,'')).join('\n');
let h=fs.readFileSync('src.html','utf8').replace('/*FONT*/',()=>face('vietnamese','U+0102-0103,U+0110-0111,U+0128-0129,U+0168-0169,U+01A0-01A1,U+01AF-01B0,U+0300-0301,U+0303-0304,U+0308-0309,U+0323,U+0329,U+1EA0-1EF9,U+20AB')+face('latin','U+0000-00FF,U+2000-206F')).replace('/*GSAP*/',()=>g);
fs.writeFileSync('hrv.html',h);console.log(h.length);
