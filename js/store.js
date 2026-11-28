// 저장소 어댑터: Firebase(Firestore + Google 로그인) 또는 로컬(브라우저 저장).
// 앱은 db.doc(path).get/set/delete, db.collection(name).get 만 사용합니다.
// firebase-config.js 에 apiKey 가 있으면 Firebase 모드, 없으면 로컬 모드로 동작합니다.
'use strict';
(function () {
  const FB_VER = '10.14.1';
  const FB = `https://www.gstatic.com/firebasejs/${FB_VER}`;
  const BASE_DOC = 'base/items';   // 품목 기준 데이터 (JSON 문자열로 저장: Firestore는 중첩 배열을 지원하지 않음)

  const wrap = (id, data) => (data == null ? null : { id, data });

  /* ---------- 로컬 모드 ---------- */
  function localDb() {
    const P = 'mm:';
    const read = k => { try { const v = localStorage.getItem(P + k); return v == null ? null : JSON.parse(v); } catch (e) { return null; } };
    const write = (k, v) => { localStorage.setItem(P + k, JSON.stringify(v)); };
    const remove = k => { try { localStorage.removeItem(P + k); } catch (e) {} };
    const keys = () => { const o = []; try { for (let i = 0; i < localStorage.length; i++) { const k = localStorage.key(i); if (k.startsWith(P)) o.push(k.slice(P.length)); } } catch (e) {} return o; };
    return {
      doc: path => ({
        get: async () => wrap(path.split('/').pop(), read(path)),
        set: async v => write(path, v),
        delete: async () => remove(path),
      }),
      collection: name => ({
        get: async () => keys().filter(k => k.startsWith(name + '/') && k.split('/').length === 2)
          .map(k => wrap(k.split('/')[1], read(k))).filter(Boolean),
      }),
    };
  }

  /* ---------- Firebase 모드 ---------- */
  async function firebaseDb(cfg) {
    const [{ initializeApp }, A, F] = await Promise.all([
      import(`${FB}/firebase-app.js`), import(`${FB}/firebase-auth.js`), import(`${FB}/firebase-firestore.js`),
    ]);
    const app = initializeApp(cfg);
    const auth = A.getAuth(app), fs = F.getFirestore(app);
    const user = await new Promise(res => { const off = A.onAuthStateChanged(auth, u => { off(); res(u); }); });
    const db = {
      doc: path => {
        const ref = F.doc(fs, path);
        return {
          get: async () => { const s = await F.getDoc(ref); return s.exists() ? wrap(s.id, s.data()) : null; },
          set: v => F.setDoc(ref, v),
          delete: () => F.deleteDoc(ref),
        };
      },
      collection: name => ({
        get: async () => (await F.getDocs(F.collection(fs, name))).docs.map(d => wrap(d.id, d.data())),
      }),
    };
    return {
      db, user,
      signIn: () => A.signInWithPopup(auth, new A.GoogleAuthProvider()).then(() => location.reload()),
      signOut: () => A.signOut(auth).then(() => location.reload()),
    };
  }

  /* ---------- 기준 데이터 / 초기 시나리오 ---------- */
  async function loadBase(db, mode) {
    if (mode === 'firebase') {
      const d = await db.doc(BASE_DOC).get();
      return d && d.data.json ? JSON.parse(d.data.json) : null;
    }
    return fetch('data/items.json').then(r => r.json());
  }
  // data/items.json 과 seed/scenarios.json 을 저장소에 올립니다. 기존 시나리오는 같은 id만 덮어씁니다.
  async function uploadSeed(db, { base = true, scenarios = true } = {}) {
    if (base) {
      const file = await fetch('data/items.json').then(r => r.json());
      await db.doc(BASE_DOC).set({ json: JSON.stringify(file), asof: file.info?.asof || '', uploadedAt: new Date().toISOString() });
    }
    if (scenarios) {
      const sc = await fetch('seed/scenarios.json').then(r => r.json());
      for (const [id, v] of Object.entries(sc)) await db.doc('scenarios/' + id).set(v);
    }
  }

  async function init() {
    const cfg = window.FIREBASE_CONFIG;
    if (cfg && cfg.apiKey) {
      const fb = await firebaseDb(cfg);
      return { mode: 'firebase', ...fb, loadBase: () => loadBase(fb.db, 'firebase'), uploadSeed: o => uploadSeed(fb.db, o) };
    }
    const db = localDb();
    // 로컬 모드 첫 실행 시 기존 시나리오를 넣어 둡니다.
    if (!(await db.collection('scenarios').get()).length) { try { await uploadSeed(db, { base: false }); } catch (e) {} }
    return { mode: 'local', db, user: null, loadBase: () => loadBase(db, 'local'), uploadSeed: o => uploadSeed(db, o) };
  }

  window.Store = { init };
})();
