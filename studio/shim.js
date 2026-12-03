// Local stand-in for claude.ai's page capabilities (db, assets, user), backed by studio/server.py.
(function(){
  const j = async (method, url, body) => { const r = await fetch(url, {method, headers: body instanceof Blob ? {'Content-Type': body.type || 'application/octet-stream'} : {'Content-Type':'application/json'}, body: body===undefined ? undefined : (body instanceof Blob ? body : JSON.stringify(body))}); const t = await r.json().catch(()=>({})); if (!r.ok) throw {code: t.code || 'unavailable', message: t.message || r.statusText}; return t; };
  const enc = encodeURIComponent;
  const snap = docs => ({ docs: docs.map(d => { const data = Object.freeze(d.data); return {id: d.id, exists: true, data: () => data, metadata: {fromCache:false, hasPendingWrites:false}}; }), size: docs.length, empty: !docs.length, metadata: {fromCache:false, hasPendingWrites:false}, docChanges: () => [] });
  function poll(fetcher, next, error){ let last = null, stop = false;
    const tick = async () => { if (stop) return; try { const v = await fetcher(); const s = JSON.stringify(v); if (s !== last){ last = s; next(v); } } catch(e){ } if (!stop) setTimeout(tick, 2000); };
    tick(); return () => { stop = true; }; }
  function query(path, order){ return {
    orderBy(f, dir){ return query(path, {f, dir: dir || 'asc'}); }, where(){ return this; }, limit(){ return this; },
    get: async () => snap(await j('GET', `/api/col?path=${enc(path)}${order?`&order=${enc(order.f)}&dir=${order.dir}`:''}`)),
    onSnapshot(next, error){ return poll(async () => await j('GET', `/api/col?path=${enc(path)}${order?`&order=${enc(order.f)}&dir=${order.dir}`:''}`), v => next(snap(v)), error); },
  }; }
  function docRef(path){ return { id: path.split('/').pop(), path,
    get: async () => { const r = await j('GET', `/api/doc?path=${enc(path)}`); const data = r.data; return {id: path.split('/').pop(), exists: r.exists, data: () => data, metadata:{fromCache:false,hasPendingWrites:false}}; },
    set: d => j('PUT', `/api/doc?path=${enc(path)}`, d), update: d => j('PATCH', `/api/doc?path=${enc(path)}`, d), delete: () => j('DELETE', `/api/doc?path=${enc(path)}`),
    onSnapshot(next){ return poll(async () => await j('GET', `/api/doc?path=${enc(path)}`), r => next({id: path.split('/').pop(), exists: r.exists, data: () => r.data, metadata:{fromCache:false,hasPendingWrites:false}})); },
    collection: sub => collection(path + '/' + sub) }; }
  function collection(path){ return Object.assign(query(path), { path,
    doc: id => docRef(path + '/' + (id || Math.random().toString(36).slice(2, 12))),
    add: async d => { const r = await j('POST', `/api/col?path=${enc(path)}`, d); return docRef(path + '/' + r.id); } }); }
  const db = { doc: docRef, collection };
  const assets = {
    upload: async (blob, opts) => { const pid = decodeURIComponent((location.hash || '').slice(1)) || 'misc'; const b = opts && opts.type && blob.type !== opts.type ? new Blob([blob], {type: opts.type}) : blob;
      return j('POST', `/api/upload?pid=${enc(pid)}&name=${enc(blob.name || 'file')}`, b); },
    delete: async id => j('DELETE', `/api/upload?id=${enc(id)}`), list: async () => ({assets: [], usage: {}}) };
  const user = { isOwner: () => true, canEdit: () => true, can: () => true, id: async () => 'local', me: async () => ({id:'local', name:'You'}) };
  window.claude = { use: async name => ({db, assets, user})[name] || null };
})();
