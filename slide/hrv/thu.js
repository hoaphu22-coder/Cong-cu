const {chromium}=require('playwright'),fs=require('fs');(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1920,height:1080}});p.on('pageerror',e=>console.log('ERR',e.message));
p.setDefaultTimeout(4000);const net=[];p.on('request',r=>/^http/.test(r.url())&&net.push(r.url()));
const B=()=>p.evaluate(()=>[__b(),+__TL.time().toFixed(2)]);
await p.goto('file://'+__dirname+'/hrv.html');await p.waitForTimeout(6000);console.log('tự chạy',await B());
await p.mouse.click(600,600);await p.mouse.click(600,600);await p.waitForTimeout(4000);console.log('bấm đúp =1 bước',await B());
await p.mouse.move(1200,500);await p.mouse.down();await p.mouse.move(700,500,{steps:5});await p.mouse.up();await p.waitForTimeout(4000);console.log('vuốt',await B());
for(const c of ['trang','cat']){await p.click(`[data-c=${c}]`);await p.waitForTimeout(550);if(c=='trang')await p.screenshot({path:'son.png'});await p.waitForTimeout(1500);await p.screenshot({path:c+'.png'})}console.log('sau đổi màu',await B());
await p.keyboard.press('ArrowLeft');await p.waitForTimeout(500);console.log('lui',await B());
await p.mouse.move(900,900);await p.click('#bSua');await p.click('#bToi');console.log('sửa, tới',await B(),await p.textContent('#vt'));
await p.fill('[data-k=phu]','Chữ đã sửa thử');await p.fill('[data-k=g3]','843');await p.screenshot({path:'sua.png'});
const h=await p.evaluate(()=>__luu());fs.writeFileSync('luu.html',h);await p.click('#bXong');
await p.goto('file://'+__dirname+'/luu.html');await p.waitForTimeout(6000);console.log('mở lại',await B(),await p.textContent('[data-k=phu]'),await p.textContent('[data-k=g3]'),h.length);
await p.click('#bDS',{force:true});console.log('ds',await p.textContent('#ds'));console.log('mạng',net.length);
await p.goto('file://'+__dirname+'/hrv.html?t=10.4');await p.waitForTimeout(300);
console.log(await p.evaluate(()=>{const R=[...document.querySelectorAll('h1,.phu,.mau p,.mau button,.ban b,.ban .n,.ban .d span:last-child,.ghi,.so,#than')].map(e=>{let r;if(e.matches('.phu,.ghi,.ban b,.mau p,h1')){const g=document.createRange();g.selectNodeContents(e);r=g.getBoundingClientRect()}else r=(e.id=='than'?document.querySelector('#sonA'):e).getBoundingClientRect();return[e.textContent.slice(0,20)||e.id||e.dataset.c,r]});const o=[];R.forEach(([a,x],i)=>{if(x.right>1900||x.bottom>1070)o.push('tràn '+a);R.slice(i+1).forEach(([c,y])=>{if(x.left<y.right-2&&y.left<x.right-2&&x.top<y.bottom-14&&y.top<x.bottom-14)o.push(a+' x '+c)})});return o}));
await b.close()})()
