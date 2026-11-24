// Installs the NACL v3 auto-reconnect loader into System.Settings key 'L'.
// Run via run-install-loader.ps1 which also verifies after a settle delay.
var L = "/* NACL v3 */(function(){var d=document,h=(typeof H!='undefined'&&H)?H:'';d.documentElement.style.background='#0b0e14';d.body.style.cssText='margin:0;background:#0b0e14';d.body.innerHTML='<style>@-webkit-keyframes p{50%{opacity:1;-webkit-transform:scale(1.2)}}#s{position:absolute;top:50%;left:0;right:0;margin-top:-6px;text-align:center;font-size:0}#s i{display:inline-block;width:12px;height:12px;margin:0 6px;border-radius:6px;background:#2f7fc4;opacity:.25;-webkit-animation:p 1.2s infinite}#s i+i{-webkit-animation-delay:.2s}#s i+i+i{-webkit-animation-delay:.4s}</style><div id=s><i></i><i></i><i></i></div>';function c(){var ws,t,ok=false;function r(){if(ok)return;ok=true;clearTimeout(t);if(ws){ws.onmessage=ws.onclose=ws.onerror=null;try{ws.close()}catch(x){}}setTimeout(c,2000)}t=setTimeout(r,10000);try{ws=new WebSocket('ws://'+h);ws.onmessage=function(e){if(ok)return;clearTimeout(t);try{eval(e.data);ok=true}catch(x){r()}};ws.onclose=r;ws.onerror=r}catch(x){r()}}c()}());";
var s = window.System && window.System.Settings;
if (!s || typeof s.SetValue !== 'function') { return {error: 'System.Settings not available'}; }
s.SetValue('L', L);
if (typeof s.Save === 'function') { s.Save(); }
return {stored: true, length: L.length};
