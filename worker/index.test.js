import { test } from 'node:test';
import assert from 'node:assert/strict';
import worker from './index.js';
const request = (path, init={}) => new Request(`https://unit.test${path}`, init);
test('health endpoint returns service status', async () => {
 const res=await worker.fetch(request('/api/health'),{}); const data=await res.json();
 assert.equal(res.status,200); assert.equal(data.ok,true);
});
test('unknown route is JSON 404', async () => {
 const res=await worker.fetch(request('/missing'),{}); assert.equal(res.status,404);
});
test('translate rejects invalid JSON', async () => {
 const res=await worker.fetch(request('/api/translate',{method:'POST',body:'{' }),{AI:{run(){}}});
 assert.equal(res.status,400);
});
test('translate rejects oversized input', async () => {
 const res=await worker.fetch(request('/api/translate',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({text:'x'.repeat(5001),source:'en',target:'hi'})}),{AI:{run(){}}});
 assert.equal(res.status,413);
});
test('translate rejects unknown language codes', async () => {
 const res=await worker.fetch(request('/api/translate',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({text:'hello',source:'xx',target:'hi'})}),{AI:{run(){}}});
 assert.equal(res.status,422);
});
test('same-language request returns original text without model call', async () => {
 const res=await worker.fetch(request('/api/translate',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({text:'hello',source:'en',target:'en'})}),{AI:{run(){throw Error('must not run')}}});
 const data=await res.json(); assert.equal(data.translation,'hello'); assert.equal(data.unchanged,true);
});
