// Reads System.Settings key 'L' and checks for the NACL version marker.
// Run this ~2 s after install-loader.js to confirm the write settled.
var s = window.System && window.System.Settings;
if (!s || typeof s.Value !== 'function') { return {error: 'System.Settings not available'}; }
var v = s.Value('L');
if (!v) { return {status: 'missing', version: null, length: 0, preview: ''}; }
var m = /^\/\* NACL v(\d+) \*\//.exec(v);
return {
    status: m ? 'installed' : 'unknown',
    version: m ? parseInt(m[1], 10) : null,
    length: v.length,
    preview: v.substring(0, 30)
};
