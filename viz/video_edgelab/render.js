// node render.js k n fps : el obrero k de n escribe su tramo contiguo como video
const {chromium}=require('playwright'),{spawn}=require('child_process');(async()=>{const k=+process.argv[2],n=+process.argv[3],fps=+process.argv[4];
const b=await chromium.launch({args:['--allow-file-access-from-files']}),p=await b.newPage();p.on('pageerror',e=>{console.log('ERR',e.message);process.exit(1)});await p.goto('file://'+__dirname+'/index.html');await p.evaluate(()=>init());
const T=await p.evaluate(()=>E.fin),N=Math.round(T*fps),a=Math.floor(N*k/n),z=Math.floor(N*(k+1)/n);
const ff=spawn('ffmpeg',['-y','-v','error','-f','image2pipe','-c:v','mjpeg','-framerate',fps,'-i','-','-threads','1','-c:v','libx264','-preset','veryfast','-crf','12','-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709:out_range=tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',`tramo_${k}.mp4`],{stdio:['pipe','inherit','inherit']});
for(let i=a;i<z;i+=6){const q=await p.evaluate(async([i,j,fps])=>{const o=[];for(let f=i;f<j;f++){render(f/fps);const bl=await new Promise(r=>C.toBlob(r,'image/jpeg',.96));const u=new Uint8Array(await bl.arrayBuffer());let s='';for(let c=0;c<u.length;c+=32768)s+=String.fromCharCode.apply(null,u.subarray(c,c+32768));o.push(btoa(s))}return o},[i,Math.min(z,i+6),fps]);
for(const x of q)if(!ff.stdin.write(Buffer.from(x,'base64')))await new Promise(r=>ff.stdin.once('drain',r));if((i-a)%600==0)console.log(k,i-a,'/',z-a)}
ff.stdin.end();await new Promise(r=>ff.on('close',r));await b.close();console.log('listo',k)})()
