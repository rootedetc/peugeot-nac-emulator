// Removes the NACL loader from System.Settings key 'L'.
// Wait ~2 s then run verify-loader.js to confirm it is gone.
var s = window.System && window.System.Settings;
if (!s || typeof s.SetValue !== 'function') { return {error: 'System.Settings not available'}; }
if (typeof s.Remove === 'function') {
    s.Remove('L');
} else {
    s.SetValue('L', '');
}
if (typeof s.Save === 'function') { s.Save(); }
return {removed: true};
