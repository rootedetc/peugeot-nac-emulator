// Host-only browser mock. No actual WebSocket, native bridge or device access.
const assert = require('assert');
const fs = require('fs');
const path = require('path');
const vm = require('vm');
const source = fs.readFileSync(path.join(__dirname, '../analysis/browser-probe/websocket-command-app.js'), 'utf8');
function harness() {
    const timers = new Map();
    const sockets = [];
    const reports = [];
    let nextTimer = 0;
    let getterCalls = 0;
    function element(tag) {
        return {tag, style: {}, children: [], disabled: false,
            appendChild(child) { child.parentNode = this; this.children.push(child); },
            removeChild(child) { this.children.splice(this.children.indexOf(child), 1); child.parentNode = null; }};
    }
    class MockSocket {
        constructor(url) { this.url = url; this.readyState = 0; sockets.push(this); }
        close() { this.readyState = 3; if (this.onclose) this.onclose(); }
        send(data) { reports.push(JSON.parse(data)); }
    }
    const context = {document: {body: element('body'), createElement: element},
        location: {protocol: 'data:', origin: 'null', host: ''},
        navigator: {userAgent: 'mock', platform: 'Linux armv7l'},
        WebSocket: MockSocket, console, setTimeout(fn) { timers.set(++nextTimer, fn); return nextTimer; },
        clearTimeout(id) { timers.delete(id); }};
    context.Device = {GetCarBrand() { getterCalls++; return 0; },
        GetHardwareRelease() { getterCalls++; return 'mock-hw'; },
        GetSoftwareRelease() { getterCalls++; return 'mock-fw'; }};
    context.XMLHttpRequest = class {
        open(method, url) { assert(url.startsWith('file:///usr/share/brw/local/')); }
        send() { this.readyState = 4; this.status = 0; this.responseText = ''; this.onreadystatechange(); }
        abort() {}
    };
    context.window = context;
    context.document.getElementById = function (id) {
        function find(node) {
            if (node.id === id) return node;
            for (const child of node.children) { const found = find(child); if (found) return found; }
            return null;
        }
        return find(context.document.body);
    };
    vm.runInNewContext(source, context);
    function poll(request) {
        const first = timers.entries().next().value;
        timers.delete(first[0]); first[1]();
        const socket = sockets[sockets.length - 1];
        assert(socket.url.includes('?command=1&token='));
        socket.readyState = 1;
        socket.onmessage({data: JSON.stringify(request)});
        return socket;
    }
    function send() {
        const socket = sockets[sockets.length - 1];
        assert(socket.url.includes('?report=1&token='));
        socket.readyState = 1; socket.onopen();
        return socket;
    }
    return {context, poll, send, sockets, reports, timers, calls: () => getterCalls};
}
const expected = {'capabilities': 'bridge-inspection', 'bridges': 'bridge-snapshot',
    'device-info': 'device-info', 'inspect-bridge': 'bridge-inspection',
    'export-js': 'javascript-files', 'page-context': 'bridge-inspection'};
for (const action of Object.keys(expected)) {
    const h = harness();
    // Old timestamp deliberately simulates NAC/PC clock skew; server owns TTL.
    h.poll({type: 'command', id: 'a'.repeat(32), action, bridge: 'Testing', expiresAt: 1});
    const socket = h.send();
    const report = h.reports[0];
    assert.strictEqual(report.requestId, 'a'.repeat(32));
    assert.strictEqual(report.action, action);
    assert.strictEqual(report.kind, expected[action]);
    if (action === 'export-js') assert(report.text.includes('no source returned'));
    if (action === 'page-context') assert.strictEqual(JSON.parse(report.text).origin, 'null');
    socket.onmessage({data: JSON.stringify({ok: true, file: 'mock.txt'})});
    assert.strictEqual(h.calls(), ['capabilities', 'bridges', 'device-info'].includes(action) ? 3 : 0);
}
for (const request of [{type: 'idle'}, {type: 'command', id: '../bad', expiresAt: 1}]) {
    const h = harness(); h.poll(request); assert.strictEqual(h.reports.length, 0);
    assert.strictEqual(h.sockets.length, 1);
}
const h = harness();
h.context.Testing = {executeCode() { throw new Error('Forbidden method must never execute'); }};
h.poll({type: 'command', id: 'b'.repeat(32), action: 'execute-code', expiresAt: 1});
h.send();
assert(h.reports[0].text.includes('Rejected unsupported'));
assert.strictEqual(h.calls(), 0);
h.context.__nacCommandStop();
assert.strictEqual(h.timers.size, 1); // Only report timeout remains until acknowledgment.
console.log('PASS: six actions, correlation, skewed clocks, idle/malformed/unsupported commands, stop hook');

function operation(h, name, source, ok = true) {
    h.poll({type: 'command', id: 'c'.repeat(32), action: 'page-context', operation: name,
        source, sourceSha256: 'd'.repeat(64), expiresAt: 1});
    const socket = h.send();
    const reply = JSON.parse(h.reports[h.reports.length - 1].text);
    assert.strictEqual(reply.clientVersion, '2');
    assert.strictEqual(reply.operation, name);
    assert.strictEqual(reply.ok, ok);
    assert.strictEqual(reply.sourceSha256, 'd'.repeat(64));
    socket.onmessage({data: JSON.stringify({ok: true, file: 'mock.txt'})});
    return reply;
}
assert.strictEqual(operation(harness(), 'run-js', 'return probe.context();').value.protocol, 'data:');
assert(operation(harness(), 'run-js', 'throw new Error("synthetic failure");', false).error.includes('synthetic failure'));
operation(harness(), 'run-js', 'var a = {}; a.loop = a; return a;', false);
operation(harness(), 'run-js', 'x'.repeat(2049), false);
operation(harness(), 'unsupported', '', false);
const css = harness();
operation(css, 'apply-css', 'pre {font-size:16px;}');
assert(css.context.document.getElementById('nac-research-style'));
operation(css, 'remove-css', '');
assert.strictEqual(css.context.document.getElementById('nac-research-style'), null);
operation(harness(), 'apply-css', '@import "http://example.invalid/";', false);
const reload = harness();
operation(reload, 'reload-app', '');
const reloadCallback = [...reload.timers.values()].find(fn => fn.toString().includes('reloadButton.onclick'));
assert(reloadCallback); reloadCallback();
assert.strictEqual(reload.sockets[reload.sockets.length - 1].url, 'ws://0xc0a86403/a');
const failedReload = harness();
failedReload.poll({type: 'command', id: 'e'.repeat(32), action: 'page-context', operation: 'reload-app', expiresAt: 1});
failedReload.send().onerror();
failedReload.poll({type: 'command', id: 'f'.repeat(32), action: 'page-context', expiresAt: 1});
failedReload.send().onmessage({data: JSON.stringify({ok: true, file: 'next.txt'})});
assert(![...failedReload.timers.values()].some(fn => fn.toString().includes('reloadButton.onclick')));
console.log('PASS: JS results/errors/cycles/limits, reversible CSS, resource-syntax rejection, reload only after save');
