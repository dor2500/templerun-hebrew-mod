(function () {
  const DATA = window.TR_DATA;
  const state = {
    worldId: localStorage.getItem('tr_world') || 'golden',
    charId: localStorage.getItem('tr_char') || 'spongebob',
    active: JSON.parse(localStorage.getItem('tr_upgrades') || '{"horse":true,"slowmo":false,"jetpack":false,"hoverboard":true,"magnet":true,"shield":false,"doubleJump":true,"turbo":false,"coinRain":true,"wings":true,"x100":true,"noFall":true}'),
    running: false,
    paused: false,
    score: 0,
    dist: 0,
    lane: 0,
    targetX: 0,
    y: 0,
    vy: 0,
    jumps: 0,
    slideT: 0,
    hoverUsed: false,
    t: 0,
  };

  function saveState() {
    localStorage.setItem('tr_world', state.worldId);
    localStorage.setItem('tr_char', state.charId);
    localStorage.setItem('tr_upgrades', JSON.stringify(state.active));
  }

  window.showScreen = function (name) {
    document.querySelectorAll('.screen').forEach(el => el.classList.remove('active'));
    document.getElementById('hud').classList.remove('active');
    if (name === 'hud') {
      document.getElementById('hud').classList.add('active');
    } else {
      document.getElementById('screen-' + name).classList.add('active');
    }
    updateMenuStatus();
  };

  function getWorld() { return DATA.worlds.find(w => w.id === state.worldId) || DATA.worlds[0]; }
  function getChar() { return DATA.characters.find(c => c.id === state.charId) || DATA.characters[0]; }

  function updateMenuStatus() {
    const w = getWorld(), c = getChar();
    const el = document.getElementById('menu-status');
    if (el) el.textContent = `דמות: ${c.name} | עולם: ${w.name}`;
  }

  // Three.js Setup
  const wrap = document.getElementById('canvas-wrap');
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(62, window.innerWidth / window.innerHeight, 0.1, 220);
  const renderer = new THREE.WebGLRenderer({ antialias: true });
  renderer.setSize(window.innerWidth, window.innerHeight);
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  wrap.appendChild(renderer.domElement);

  const hemi = new THREE.HemisphereLight(0xffffff, 0x332211, 0.9);
  scene.add(hemi);
  const dirLight = new THREE.DirectionalLight(0xfff0cc, 0.85);
  dirLight.position.set(12, 24, 16);
  scene.add(dirLight);

  // Player + Horse + Hoverboard + Shield + Jetpack group
  const playerGroup = new THREE.Group();
  scene.add(playerGroup);
  let bodyMesh, headMesh, legL, legR, horseGroup, shieldMesh, boardMesh, jetGroup;

  function buildPlayer() {
    while (playerGroup.children.length) playerGroup.remove(playerGroup.children[0]);
    const ch = getChar();
    const bodyGeo = ch.square ? new THREE.BoxGeometry(0.9, 1.0, 0.65) : new THREE.BoxGeometry(0.75, 0.95, 0.45);
    bodyMesh = new THREE.Mesh(bodyGeo, new THREE.MeshLambertMaterial({ color: ch.body }));
    bodyMesh.position.y = 1.15;
    playerGroup.add(bodyMesh);

    const headGeo = ch.square ? new THREE.BoxGeometry(0.7, 0.6, 0.6) : new THREE.SphereGeometry(0.36, 12, 10);
    headMesh = new THREE.Mesh(headGeo, new THREE.MeshLambertMaterial({ color: ch.head }));
    headMesh.position.y = 1.95;
    playerGroup.add(headMesh);

    const legGeo = new THREE.BoxGeometry(0.28, 0.7, 0.3);
    const legMat = new THREE.MeshLambertMaterial({ color: ch.pants });
    legL = new THREE.Mesh(legGeo, legMat); legL.position.set(-0.2, 0.35, 0);
    legR = new THREE.Mesh(legGeo, legMat); legR.position.set(0.2, 0.35, 0);
    playerGroup.add(legL, legR);

    // 3D Horse
    horseGroup = new THREE.Group();
    const hBody = new THREE.Mesh(new THREE.BoxGeometry(0.95, 0.85, 2.1), new THREE.MeshLambertMaterial({ color: 0x7c461c }));
    hBody.position.y = 1.05;
    const hNeck = new THREE.Mesh(new THREE.BoxGeometry(0.45, 0.85, 0.55), new THREE.MeshLambertMaterial({ color: 0x6b3a14 }));
    hNeck.position.set(0, 1.65, -0.85); hNeck.rotation.x = 0.35;
    const hHead = new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.42, 0.75), new THREE.MeshLambertMaterial({ color: 0x5c3010 }));
    hHead.position.set(0, 1.95, -1.25);
    const hMane = new THREE.Mesh(new THREE.BoxGeometry(0.18, 0.75, 0.2), new THREE.MeshLambertMaterial({ color: 0x1e140c }));
    hMane.position.set(0, 1.75, -0.58);
    horseGroup.add(hBody, hNeck, hHead, hMane);
    for (const [lx, lz] of [[-0.32, -0.75], [0.32, -0.75], [-0.32, 0.75], [0.32, 0.75]]) {
      const hl = new THREE.Mesh(new THREE.BoxGeometry(0.22, 0.75, 0.22), new THREE.MeshLambertMaterial({ color: 0x5c3010 }));
      hl.position.set(lx, 0.38, lz);
      horseGroup.add(hl);
    }
    playerGroup.add(horseGroup);

    // Shield
    shieldMesh = new THREE.Mesh(
      new THREE.SphereGeometry(1.45, 16, 12),
      new THREE.MeshBasicMaterial({ color: 0x00f0ff, wireframe: true, transparent: true, opacity: 0.45 })
    );
    shieldMesh.position.y = 1.25;
    playerGroup.add(shieldMesh);

    // Hoverboard
    boardMesh = new THREE.Mesh(
      new THREE.BoxGeometry(0.95, 0.12, 2.0),
      new THREE.MeshLambertMaterial({ color: 0xff2a85 })
    );
    boardMesh.position.y = 0.08;
    playerGroup.add(boardMesh);

    // Jetpack
    jetGroup = new THREE.Group();
    const tankMat = new THREE.MeshLambertMaterial({ color: 0xd0d4dc });
    const t1 = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.16, 0.7, 8), tankMat);
    t1.position.set(-0.2, 1.2, 0.36);
    const t2 = t1.clone(); t2.position.x = 0.2;
    const flame = new THREE.Mesh(new THREE.ConeGeometry(0.22, 0.6, 8), new THREE.MeshBasicMaterial({ color: 0xff7b00 }));
    flame.rotation.x = Math.PI; flame.position.set(0, 0.65, 0.36);
    jetGroup.add(t1, t2, flame);
    playerGroup.add(jetGroup);
  }

  // World Geometry Pool
  const worldGroup = new THREE.Group();
  scene.add(worldGroup);
  const SEG_LEN = 12;
  const NUM_SEGS = 14;
  let segments = [];
  let coins = [];
  let obstacles = [];
  let trains = [];
  let waterPlane;

  function applyWorldTheme() {
    const w = getWorld();
    scene.background = new THREE.Color(w.sky);
    scene.fog = new THREE.Fog(w.fog, 32, 130);
    if (waterPlane) waterPlane.material.color.setHex(w.water);
  }

  function clearWorld() {
    while (worldGroup.children.length) worldGroup.remove(worldGroup.children[0]);
    segments = []; coins = []; obstacles = []; trains = [];
    const w = getWorld();
    waterPlane = new THREE.Mesh(
      new THREE.PlaneGeometry(300, 300),
      new THREE.MeshBasicMaterial({ color: w.water })
    );
    waterPlane.rotation.x = -Math.PI / 2;
    waterPlane.position.set(0, -3.2, -60);
    worldGroup.add(waterPlane);
  }

  function spawnSegment(zPos, safe) {
    const w = getWorld();
    const g = new THREE.Group();
    g.position.z = zPos;

    const floor = new THREE.Mesh(
      new THREE.BoxGeometry(6.8, 0.8, SEG_LEN),
      new THREE.MeshLambertMaterial({ color: w.floor })
    );
    floor.position.y = -0.4;
    g.add(floor);

    const wallGeo = new THREE.BoxGeometry(0.6, 1.2, SEG_LEN);
    const wallMat = new THREE.MeshLambertMaterial({ color: w.wall });
    const wL = new THREE.Mesh(wallGeo, wallMat); wL.position.set(-3.6, 0.2, 0);
    const wR = new THREE.Mesh(wallGeo, wallMat); wR.position.set(3.6, 0.2, 0);
    g.add(wL, wR);

    // Accent strip (neon / road line / tracks)
    const strip = new THREE.Mesh(
      new THREE.BoxGeometry(0.22, 0.05, SEG_LEN - 2),
      new THREE.MeshBasicMaterial({ color: w.accent })
    );
    strip.position.y = 0.02;
    g.add(strip);

    // Coins
    const coinCount = state.active.coinRain ? 6 : 2;
    const cLane = (Math.floor(Math.random() * 3) - 1) * 2.1;
    const cMat = new THREE.MeshBasicMaterial({ color: 0xffd700 });
    const cGeo = new THREE.CylinderGeometry(0.32, 0.32, 0.1, 10);
    for (let i = 0; i < coinCount; i++) {
      const c = new THREE.Mesh(cGeo, cMat);
      c.rotation.x = Math.PI / 2;
      c.position.set(cLane, state.active.jetpack ? 5.2 : 0.85, zPos - i * 1.8);
      worldGroup.add(c);
      coins.push(c);
    }

    // Obstacles or Trains
    if (!safe && Math.random() < 0.72) {
      const laneX = (Math.floor(Math.random() * 3) - 1) * 2.1;
      if (w.trains && Math.random() < 0.65) {
        const tr = new THREE.Mesh(
          new THREE.BoxGeometry(1.85, 2.5, 9.5),
          new THREE.MeshLambertMaterial({ color: Math.random() < 0.5 ? 0xd93829 : 0x2574c9 })
        );
        tr.position.set(laneX, 1.25, zPos);
        tr.userData = { laneX, isTrain: true, speed: 10 + Math.random() * 6 };
        worldGroup.add(tr);
        trains.push(tr);
      } else {
        const high = Math.random() < 0.35; // slide under if high, jump over if low
        const obs = new THREE.Mesh(
          new THREE.BoxGeometry(1.8, high ? 1.0 : 1.1, 0.9),
          new THREE.MeshLambertMaterial({ color: high ? 0x3b2814 : 0xcc3311 })
        );
        obs.position.set(laneX, high ? 1.85 : 0.55, zPos);
        obs.userData = { laneX, high };
        worldGroup.add(obs);
        obstacles.push(obs);
      }
    }

    worldGroup.add(g);
    segments.push(g);
  }

  function startRun() {
    applyWorldTheme();
    buildPlayer();
    clearWorld();
    state.running = true;
    state.paused = false;
    state.score = 0;
    state.dist = 0;
    state.lane = 0;
    state.targetX = 0;
    state.y = 0;
    state.vy = 0;
    state.jumps = 0;
    state.slideT = 0;
    state.hoverUsed = false;
    playerGroup.position.set(0, 0, 0);

    for (let i = 0; i < NUM_SEGS; i++) {
      spawnSegment(-i * SEG_LEN, i < 3);
    }
    renderHudPowers();
    showScreen('hud');
  }

  function renderHudPowers() {
    const box = document.getElementById('hud-powers');
    box.innerHTML = '';
    for (const id of ['horse', 'slowmo', 'jetpack', 'shield', 'turbo']) {
      const u = DATA.upgrades.find(x => x.id === id);
      const b = document.createElement('button');
      b.className = 'power-btn' + (state.active[id] ? ' on' : '');
      b.textContent = `${u.icon} ${u.name.split(' ')[0]}`;
      b.onclick = () => { state.active[id] = !state.active[id]; saveState(); renderHudPowers(); };
      box.appendChild(b);
    }
  }

  // Controls
  function moveLane(dir) {
    if (!state.running || state.paused) return;
    state.lane = Math.max(-1, Math.min(1, state.lane + dir));
    state.targetX = state.lane * 2.1;
  }
  function doJump() {
    if (!state.running || state.paused) return;
    const maxJ = state.active.doubleJump ? 2 : 1;
    if (state.jumps < maxJ) {
      state.vy = 14.5;
      state.jumps++;
      state.slideT = 0;
    }
  }
  function doSlide() {
    if (!state.running || state.paused) return;
    state.slideT = 0.65;
    if (state.y > 0) state.vy = -18;
  }

  window.addEventListener('keydown', e => {
    if (e.key === 'ArrowLeft' || e.key === 'a') moveLane(1); // RTL-natural or screen-left? Standard: Left moves -X
    if (e.key === 'ArrowRight' || e.key === 'd') moveLane(-1);
    if (e.key === 'ArrowUp' || e.key === 'w' || e.key === ' ') doJump();
    if (e.key === 'ArrowDown' || e.key === 's') doSlide();
  });

  let sx = 0, sy = 0;
  window.addEventListener('touchstart', e => { sx = e.touches[0].clientX; sy = e.touches[0].clientY; }, { passive: true });
  window.addEventListener('touchend', e => {
    const dx = e.changedTouches[0].clientX - sx;
    const dy = e.changedTouches[0].clientY - sy;
    if (Math.abs(dx) > Math.abs(dy) && Math.abs(dx) > 25) moveLane(dx > 0 ? 1 : -1);
    else if (Math.abs(dy) > 25) { if (dy < 0) doJump(); else doSlide(); }
  }, { passive: true });

  // Menus UI
  function buildMenus() {
    const shop = document.getElementById('shop-list');
    shop.innerHTML = '';
    DATA.upgrades.forEach(u => {
      const on = !!state.active[u.id];
      const div = document.createElement('div');
      div.className = 'card';
      div.innerHTML = `<div class="card-info"><div class="card-name">${u.icon} ${u.name}</div><div class="card-desc">${u.desc}</div></div>
        <button class="card-action ${on ? 'active' : ''}">${on ? 'פעיל ✓' : 'הפעל (חינם)'}</button>`;
      div.querySelector('button').onclick = () => { state.active[u.id] = !state.active[u.id]; saveState(); buildMenus(); };
      shop.appendChild(div);
    });

    const chars = document.getElementById('chars-list');
    chars.innerHTML = '';
    DATA.characters.forEach(c => {
      const eq = state.charId === c.id;
      const hex = '#' + c.body.toString(16).padStart(6, '0');
      const div = document.createElement('div');
      div.className = 'card';
      div.innerHTML = `<div class="swatch" style="background:${hex}"></div>
        <div class="card-info"><div class="card-name">${c.name}</div><div class="card-desc">${c.desc}</div></div>
        <button class="card-action ${eq ? 'active' : ''}">${eq ? 'פעיל כעת' : 'בחר'}</button>`;
      div.querySelector('button').onclick = () => { state.charId = c.id; saveState(); buildMenus(); buildPlayer(); };
      chars.appendChild(div);
    });

    const worlds = document.getElementById('worlds-list');
    worlds.innerHTML = '';
    DATA.worlds.forEach(w => {
      const eq = state.worldId === w.id;
      const hex = '#' + w.accent.toString(16).padStart(6, '0');
      const div = document.createElement('div');
      div.className = 'card';
      div.innerHTML = `<div class="swatch" style="background:${hex}"></div>
        <div class="card-info"><div class="card-name">${w.name}</div><div class="card-desc">${w.desc}</div></div>
        <button class="card-action ${eq ? 'active' : ''}">${eq ? 'נבחר ✓' : 'בחר'}</button>`;
      div.querySelector('button').onclick = () => { state.worldId = w.id; saveState(); applyWorldTheme(); buildMenus(); };
      worlds.appendChild(div);
    });
  }

  document.getElementById('btn-play').onclick = startRun;
  document.getElementById('btn-retry').onclick = startRun;
  document.getElementById('btn-shop').onclick = () => { buildMenus(); showScreen('shop'); };
  document.getElementById('btn-chars').onclick = () => { buildMenus(); showScreen('chars'); };
  document.getElementById('btn-worlds').onclick = () => { buildMenus(); showScreen('worlds'); };
  document.getElementById('btn-pause').onclick = () => { state.running = false; showScreen('menu'); };
  document.getElementById('btn-update').onclick = () => {
    window.location.href = 'https://github.com/dor2500/templerun-hebrew-mod/releases/latest';
  };

  // Game Loop
  let last = performance.now();
  function loop(now) {
    requestAnimationFrame(loop);
    const rawDt = Math.min(0.05, (now - last) / 1000);
    last = now;
    const dt = state.running && state.active.slowmo ? rawDt * 0.5 : rawDt;
    state.t += dt;

    if (state.running && !state.paused) {
      let speed = 22 + Math.min(18, state.dist * 0.015);
      if (state.active.horse) speed *= 1.35;
      if (state.active.turbo) speed *= 1.5;
      if (state.active.jetpack) speed *= 1.4;

      const dz = speed * dt;
      state.dist += dz;
      state.score += Math.floor(dz * (state.active.x100 ? 100 : 1));

      // Move player X & Y
      playerGroup.position.x += (state.targetX - playerGroup.position.x) * Math.min(1, dt * 14);
      if (state.active.jetpack) {
        state.y += (4.8 - state.y) * Math.min(1, dt * 6);
        state.vy = 0;
      } else {
        state.vy -= 38 * dt;
        state.y += state.vy * dt;
        if (state.y <= 0) { state.y = 0; state.vy = 0; state.jumps = 0; }
      }
      playerGroup.position.y = state.y + (state.active.horse ? 0.85 : 0);

      if (state.slideT > 0) {
        state.slideT -= dt;
        playerGroup.scale.y = 0.52;
      } else {
        playerGroup.scale.y = 1.0;
      }

      // Visual toggles
      horseGroup.visible = !!state.active.horse;
      shieldMesh.visible = !!state.active.shield;
      boardMesh.visible = !!state.active.hoverboard && !state.hoverUsed && !state.active.horse;
      jetGroup.visible = !!state.active.jetpack;
      legL.rotation.x = Math.sin(state.t * 16) * 0.7;
      legR.rotation.x = -Math.sin(state.t * 16) * 0.7;

      // Scroll world
      for (const s of segments) {
        s.position.z += dz;
        if (s.position.z > SEG_LEN) {
          s.position.z -= NUM_SEGS * SEG_LEN;
        }
      }
      // Respawn segments cleanly if needed
      let minZ = 0;
      for (const s of segments) if (s.position.z < minZ) minZ = s.position.z;

      for (let i = coins.length - 1; i >= 0; i--) {
        const c = coins[i];
        c.position.z += dz;
        c.rotation.z += dt * 4;
        if (state.active.magnet && c.position.z > -10 && c.position.z < 2) {
          c.position.x += (playerGroup.position.x - c.position.x) * dt * 12;
          c.position.y += (playerGroup.position.y + 1 - c.position.y) * dt * 12;
        }
        if (Math.abs(c.position.z) < 1.2 && Math.abs(c.position.x - playerGroup.position.x) < 1.3 && Math.abs(c.position.y - (playerGroup.position.y + 0.9)) < 1.8) {
          state.score += state.active.x100 ? 500 : 10;
          worldGroup.remove(c);
          coins.splice(i, 1);
        } else if (c.position.z > 8) {
          c.position.z -= NUM_SEGS * SEG_LEN;
          c.position.x = (Math.floor(Math.random() * 3) - 1) * 2.1;
          c.position.y = state.active.jetpack ? 5.2 : 0.85;
        }
      }

      const checkHit = (obj, halfZ, topY, botY) => {
        if (Math.abs(obj.position.z) < halfZ && Math.abs(obj.position.x - playerGroup.position.x) < 1.1) {
          const pBot = state.y;
          const pTop = state.y + (state.slideT > 0 ? 0.9 : 2.1);
          if (pBot < topY && pTop > botY) {
            if (state.active.shield || state.active.horse || state.active.jetpack) return false;
            if (state.active.hoverboard && !state.hoverUsed) { state.hoverUsed = true; obj.position.z = -90; return false; }
            if (state.active.wings) { state.y = 4.5; state.vy = 8; obj.position.z = -90; return false; }
            return true;
          }
        }
        return false;
      };

      for (const o of obstacles) {
        o.position.z += dz;
        const top = o.userData.high ? 2.35 : 1.1;
        const bot = o.userData.high ? 1.35 : 0;
        if (checkHit(o, 0.9, top, bot)) {
          state.running = false;
          document.getElementById('over-score').textContent = state.score.toLocaleString();
          showScreen('over');
          break;
        }
        if (o.position.z > 8) { o.position.z -= NUM_SEGS * SEG_LEN; }
      }

      for (const tr of trains) {
        tr.position.z += dz + tr.userData.speed * dt;
        if (checkHit(tr, 4.8, 2.5, 0)) {
          state.running = false;
          document.getElementById('over-score').textContent = state.score.toLocaleString();
          showScreen('over');
          break;
        }
        if (tr.position.z > 14) { tr.position.z -= NUM_SEGS * SEG_LEN; }
      }

      document.getElementById('hud-score').textContent = state.score.toLocaleString();
      document.getElementById('hud-sub').textContent = `🪙 99,999,999 | ${Math.floor(state.dist)} מ'`;
    } else {
      playerGroup.rotation.y += dt * 0.7;
    }

    camera.position.set(playerGroup.position.x * 0.45, playerGroup.position.y + 4.2, 7.6);
    camera.lookAt(playerGroup.position.x * 0.6, playerGroup.position.y + 1.4, -10);
    renderer.render(scene, camera);
  }

  window.addEventListener('resize', () => {
    camera.aspect = window.innerWidth / window.innerHeight;
    camera.updateProjectionMatrix();
    renderer.setSize(window.innerWidth, window.innerHeight);
  });

  applyWorldTheme();
  buildPlayer();
  clearWorld();
  for (let i = 0; i < NUM_SEGS; i++) spawnSegment(-i * SEG_LEN, true);
  updateMenuStatus();
  requestAnimationFrame(loop);
})();
