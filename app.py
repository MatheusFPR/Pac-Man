import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Mundo Aberto de Blocos 3D",
    page_icon="🧱",
    layout="wide",
)

st.markdown(
    """
    <style>
        .block-container {
            padding-top: 1rem;
            padding-bottom: 0.5rem;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("🧱 Mundo Aberto de Blocos 3D")
st.caption(
    "Clique na tela para travar o mouse e olhar | WASD/Setas para andar | Espaço para pular | "
    "Botão esquerdo: bater ou segurar para quebrar bloco | Botão direito: interagir ou colocar bloco"
)

GAME_HTML = """
<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8" />
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; user-select: none; }
    body {
      background: #0f172a;
      color: #f8fafc;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      overflow: hidden;
    }
    #game-container {
      position: relative;
      width: 100%;
      height: 640px;
      border-radius: 12px;
      overflow: hidden;
      border: 2px solid #1e293b;
    }
    #crosshair {
      position: absolute;
      top: 50%;
      left: 50%;
      width: 18px;
      height: 18px;
      transform: translate(-50%, -50%);
      pointer-events: none;
      z-index: 10;
    }
    #crosshair::before, #crosshair::after {
      content: "";
      position: absolute;
      background: rgba(255, 255, 255, 0.95);
      box-shadow: 0 0 3px rgba(0, 0, 0, 0.9);
    }
    #crosshair::before { top: 8px; left: 0; width: 18px; height: 2px; }
    #crosshair::after { left: 8px; top: 0; width: 2px; height: 18px; }
    #hud {
      position: absolute;
      top: 14px;
      left: 14px;
      background: rgba(15, 23, 42, 0.82);
      border: 1px solid rgba(148, 163, 184, 0.25);
      padding: 10px 14px;
      border-radius: 10px;
      font-size: 13px;
      line-height: 1.55;
      z-index: 10;
      pointer-events: none;
    }
    #status-banner {
      position: absolute;
      bottom: 18px;
      left: 50%;
      transform: translateX(-50%);
      background: rgba(15, 23, 42, 0.88);
      border: 1px solid rgba(250, 204, 21, 0.5);
      color: #fde047;
      padding: 8px 18px;
      border-radius: 999px;
      font-size: 13px;
      z-index: 10;
      pointer-events: none;
      opacity: 0;
      transition: opacity 0.2s ease;
    }
    #status-banner.show { opacity: 1; }
    #break-bar-wrap {
      position: absolute;
      top: calc(50% + 20px);
      left: 50%;
      transform: translateX(-50%);
      width: 74px;
      height: 6px;
      background: rgba(0, 0, 0, 0.6);
      border-radius: 4px;
      overflow: hidden;
      display: none;
      z-index: 10;
      pointer-events: none;
    }
    #break-bar {
      width: 0%;
      height: 100%;
      background: #4ade80;
    }
    #pause-overlay {
      position: absolute;
      inset: 0;
      background: rgba(9, 13, 22, 0.75);
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      gap: 12px;
      z-index: 20;
      cursor: pointer;
    }
    #pause-overlay button {
      background: #22c55e;
      color: #052e16;
      border: none;
      padding: 12px 24px;
      border-radius: 8px;
      font-weight: 700;
      font-size: 15px;
      cursor: pointer;
    }
  </style>
</head>
<body>
  <div id="game-container">
    <div id="crosshair"></div>
    <div id="break-bar-wrap"><div id="break-bar"></div></div>
    <div id="hud">
      <div><strong>Alvo:</strong> <span id="target-label">Nenhum</span></div>
      <div><strong>Interações:</strong> <span id="interact-count">0</span></div>
      <div><strong>Mobs:</strong> Porco, Galinha, Vaca (com rosto)</div>
    </div>
    <div id="status-banner"></div>
    <div id="pause-overlay">
      <h2>Clique para explorar o mundo aberto</h2>
      <p style="color:#cbd5e1;font-size:14px;">Mouse olha ao redor • Botão esquerdo bate/quebra • Botão direito interage/coloca bloco</p>
      <button id="start-btn" type="button">Entrar no Mundo</button>
    </div>
  </div>

  <script src="https://unpkg.com/three@0.160.0/build/three.min.js"></script>
  <script>
    const container = document.getElementById("game-container");
    const targetLabel = document.getElementById("target-label");
    const interactCountEl = document.getElementById("interact-count");
    const statusBanner = document.getElementById("status-banner");
    const breakBarWrap = document.getElementById("break-bar-wrap");
    const breakBar = document.getElementById("break-bar");
    const pauseOverlay = document.getElementById("pause-overlay");
    const startBtn = document.getElementById("start-btn");

    const scene = new THREE.Scene();
    scene.background = new THREE.Color(0x7dd3fc);
    scene.fog = new THREE.FogExp2(0x7dd3fc, 0.016);

    const camera = new THREE.PerspectiveCamera(
      75,
      container.clientWidth / container.clientHeight,
      0.1,
      180
    );

    const renderer = new THREE.WebGLRenderer({ antialias: true });
    renderer.setSize(container.clientWidth, container.clientHeight);
    renderer.shadowMap.enabled = true;
    container.appendChild(renderer.domElement);

    const hemiLight = new THREE.HemisphereLight(0xffffff, 0x4d7c0f, 0.95);
    scene.add(hemiLight);

    const dirLight = new THREE.DirectionalLight(0xfffbeb, 1.15);
    dirLight.position.set(24, 38, 18);
    dirLight.castShadow = true;
    scene.add(dirLight);

    const BLOCK_SIZE = 1;
    const blockGeo = new THREE.BoxGeometry(BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE);

    const materials = {
      grass: new THREE.MeshLambertMaterial({ color: 0x22c55e }),
      dirt: new THREE.MeshLambertMaterial({ color: 0x854d0e }),
      stone: new THREE.MeshLambertMaterial({ color: 0x64748b }),
      wood: new THREE.MeshLambertMaterial({ color: 0xa16207 }),
      chest: new THREE.MeshLambertMaterial({ color: 0xd97706 }),
      lever: new THREE.MeshLambertMaterial({ color: 0xef4444 })
    };

    const blocks = [];
    const mobs = [];

    function terrainHeight(x, z) {
      return Math.round(
        Math.sin(x * 0.14) * Math.cos(z * 0.14) * 2.2 +
        Math.sin(x * 0.06 + z * 0.05) * 1.4
      );
    }

    function addBlock(x, y, z, type, interactiveKind = null) {
      const mesh = new THREE.Mesh(blockGeo, materials[type]);
      mesh.position.set(x, y, z);
      mesh.castShadow = true;
      mesh.receiveShadow = true;
      mesh.userData = {
        isBlock: true,
        type,
        hp: type === "stone" ? 1.2 : 0.65,
        interactiveKind,
        toggled: false
      };
      scene.add(mesh);
      blocks.push(mesh);
      return mesh;
    }

    // Mundo aberto amplo de 56x56 blocos com colinas suaves
    const WORLD_RADIUS = 28;
    for (let x = -WORLD_RADIUS; x <= WORLD_RADIUS; x++) {
      for (let z = -WORLD_RADIUS; z <= WORLD_RADIUS; z++) {
        const h = terrainHeight(x, z);
        addBlock(x, h, z, "grass");
      }
    }

    // Posiciona jogador em área aberta olhando para frente
    const startX = 0;
    const startZ = 8;
    camera.position.set(startX, terrainHeight(startX, startZ) + 2.1, startZ);

    // Alguns blocos e objetos interativos espalhados pelo mundo aberto
    addBlock(4, terrainHeight(4, 2) + 1, 2, "wood");
    addBlock(6, terrainHeight(6, 1) + 1, 1, "stone");
    addBlock(2, terrainHeight(2, -3) + 1, -3, "chest", "chest");
    addBlock(-3, terrainHeight(-3, -4) + 1, -4, "lever", "lever");

    // Criação dos animais com rosto detalhado e traços característicos
    function createMob(kind, customPos = null) {
      const group = new THREE.Group();

      let bodyColor = 0xf472b6;
      let faceColor = 0xf9a8d4;
      let w = 0.85, h = 0.65, d = 1.1;

      if (kind === "porco") {
        bodyColor = 0xf472b6;
        faceColor = 0xfbcfe8;
        w = 0.82; h = 0.62; d = 1.08;
      } else if (kind === "galinha") {
        bodyColor = 0xf8fafc;
        faceColor = 0xffffff;
        w = 0.46; h = 0.52; d = 0.56;
      } else if (kind === "vaca") {
        bodyColor = 0x78350f;
        faceColor = 0x92400e;
        w = 0.96; h = 0.9; d = 1.32;
      }

      const bodyMat = new THREE.MeshLambertMaterial({ color: bodyColor });
      const headMat = new THREE.MeshLambertMaterial({ color: faceColor });
      const eyeMat = new THREE.MeshLambertMaterial({ color: 0x090d16 });
      const whiteMat = new THREE.MeshLambertMaterial({ color: 0xf8fafc });
      const snoutMat = new THREE.MeshLambertMaterial({ color: 0xf43f5e });
      const beakMat = new THREE.MeshLambertMaterial({ color: 0xfacc15 });
      const combMat = new THREE.MeshLambertMaterial({ color: 0xef4444 });
      const hornMat = new THREE.MeshLambertMaterial({ color: 0xe2e8f0 });

      // Corpo
      const body = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), bodyMat);
      body.position.y = h * 0.72;
      body.castShadow = true;
      group.add(body);

      // Manchas na vaca
      if (kind === "vaca") {
        const spot1 = new THREE.Mesh(new THREE.BoxGeometry(w * 0.35, h * 0.45, d * 0.35), whiteMat);
        spot1.position.set(w * 0.34, h * 0.82, -d * 0.1);
        group.add(spot1);

        const spot2 = new THREE.Mesh(new THREE.BoxGeometry(w * 0.35, h * 0.4, d * 0.3), whiteMat);
        spot2.position.set(-w * 0.34, h * 0.68, d * 0.15);
        group.add(spot2);
      }

      // Cabeça (no eixo +Z, que é a frente do modelo)
      const headSize = kind === "galinha" ? 0.36 : w * 0.68;
      const headY = h * 1.18;
      const headZ = d * 0.5 + headSize * 0.35;

      const head = new THREE.Mesh(new THREE.BoxGeometry(headSize, headSize, headSize), headMat);
      head.position.set(0, headY, headZ);
      head.castShadow = true;
      group.add(head);

      // Olhos (esclera branca + pupila escura) na frente da cabeça
      const eyeSize = Math.max(0.06, headSize * 0.18);
      const pupilSize = eyeSize * 0.65;
      const eyeX = headSize * 0.28;
      const eyeY = headY + headSize * 0.12;
      const eyeZ = headZ + headSize * 0.5 + 0.01;

      for (const side of [-1, 1]) {
        const sclera = new THREE.Mesh(new THREE.BoxGeometry(eyeSize, eyeSize, 0.02), whiteMat);
        sclera.position.set(side * eyeX, eyeY, eyeZ);
        group.add(sclera);

        const pupil = new THREE.Mesh(new THREE.BoxGeometry(pupilSize, pupilSize, 0.03), eyeMat);
        pupil.position.set(side * eyeX, eyeY, eyeZ + 0.01);
        group.add(pupil);
      }

      // Detalhes específicos da cara de cada animal
      if (kind === "porco") {
        // Focinho rosado com narinas
        const snout = new THREE.Mesh(new THREE.BoxGeometry(headSize * 0.55, headSize * 0.38, 0.14), snoutMat);
        snout.position.set(0, headY - headSize * 0.14, headZ + headSize * 0.5 + 0.05);
        group.add(snout);

        for (const side of [-1, 1]) {
          const nostril = new THREE.Mesh(new THREE.BoxGeometry(0.04, 0.06, 0.03), eyeMat);
          nostril.position.set(side * headSize * 0.12, headY - headSize * 0.14, headZ + headSize * 0.5 + 0.12);
          group.add(nostril);
        }

        // Orelhas
        for (const side of [-1, 1]) {
          const ear = new THREE.Mesh(new THREE.BoxGeometry(0.14, 0.18, 0.12), bodyMat);
          ear.position.set(side * headSize * 0.42, headY + headSize * 0.52, headZ - 0.02);
          group.add(ear);
        }
      } else if (kind === "galinha") {
        // Bico amarelo e crista vermelha
        const beak = new THREE.Mesh(new THREE.BoxGeometry(0.14, 0.1, 0.14), beakMat);
        beak.position.set(0, headY - 0.04, headZ + headSize * 0.5 + 0.06);
        group.add(beak);

        const comb = new THREE.Mesh(new THREE.BoxGeometry(0.09, 0.14, 0.18), combMat);
        comb.position.set(0, headY + headSize * 0.54, headZ);
        group.add(comb);
      } else if (kind === "vaca") {
        // Focinho claro + chifres + orelhas
        const muzzle = new THREE.Mesh(new THREE.BoxGeometry(headSize * 0.72, headSize * 0.34, 0.12), whiteMat);
        muzzle.position.set(0, headY - headSize * 0.22, headZ + headSize * 0.5 + 0.05);
        group.add(muzzle);

        for (const side of [-1, 1]) {
          const horn = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.18, 0.1), hornMat);
          horn.position.set(side * headSize * 0.45, headY + headSize * 0.52, headZ);
          group.add(horn);
        }
      }

      // 4 pernas
      const legGeo = new THREE.BoxGeometry(w * 0.2, h * 0.46, w * 0.2);
      const legOffsets = [
        [-w * 0.3, h * 0.23, d * 0.32],
        [w * 0.3, h * 0.23, d * 0.32],
        [-w * 0.3, h * 0.23, -d * 0.32],
        [w * 0.3, h * 0.23, -d * 0.32]
      ];
      for (const [lx, ly, lz] of legOffsets) {
        const leg = new THREE.Mesh(legGeo, bodyMat);
        leg.position.set(lx, ly, lz);
        group.add(leg);
      }

      const spawnX = customPos ? customPos.x : (Math.random() - 0.5) * 28;
      const spawnZ = customPos ? customPos.z : (Math.random() - 0.5) * 28;
      const baseY = terrainHeight(Math.round(spawnX), Math.round(spawnZ)) + 0.5;

      group.position.set(spawnX, baseY, spawnZ);
      group.rotation.y = Math.random() * Math.PI * 2;

      group.userData = {
        isMob: true,
        kind,
        hp: kind === "galinha" ? 2 : kind === "porco" ? 4 : 6,
        moveTimer: Math.random() * 2 + 0.8,
        walking: false,
        speed: kind === "galinha" ? 1.9 : 1.15
      };

      group.traverse((child) => {
        child.userData.mobRoot = group;
      });

      scene.add(group);
      mobs.push(group);
    }

    // Coloca animais próximos ao spawn para você vê-los logo de cara
    createMob("porco", { x: 2.5, z: 2.5 });
    createMob("galinha", { x: -2.2, z: 3.0 });
    createMob("vaca", { x: 0.2, z: 1.2 });

    // E mais animais espalhados pelo mundo aberto
    for (let i = 0; i < 3; i++) createMob("porco");
    for (let i = 0; i < 3; i++) createMob("galinha");
    for (let i = 0; i < 3; i++) createMob("vaca");

    // Controle de câmera em primeira pessoa pelo mouse
    let yaw = 0;
    let pitch = -0.04;
    const euler = new THREE.Euler(0, 0, 0, "YXZ");
    euler.set(pitch, yaw, 0, "YXZ");
    camera.quaternion.setFromEuler(euler);

    function lockPointer() {
      renderer.domElement.requestPointerLock?.();
    }

    startBtn.addEventListener("click", lockPointer);
    pauseOverlay.addEventListener("click", lockPointer);

    document.addEventListener("pointerlockchange", () => {
      const locked = document.pointerLockElement === renderer.domElement;
      pauseOverlay.style.display = locked ? "none" : "flex";
    });

    document.addEventListener("mousemove", (e) => {
      if (document.pointerLockElement !== renderer.domElement) return;
      const sensitivity = 0.0022;
      yaw -= e.movementX * sensitivity;
      pitch -= e.movementY * sensitivity;
      const maxPitch = Math.PI / 2 - 0.05;
      pitch = Math.max(-maxPitch, Math.min(maxPitch, pitch));
      euler.set(pitch, yaw, 0, "YXZ");
      camera.quaternion.setFromEuler(euler);
    });

    const keys = {};
    let velY = 0;
    let grounded = true;

    window.addEventListener("keydown", (e) => { keys[e.code] = true; });
    window.addEventListener("keyup", (e) => { keys[e.code] = false; });

    const raycaster = new THREE.Raycaster();
    const centerNDC = new THREE.Vector2(0, 0);
    const REACH = 6.5;

    function getAimTarget() {
      raycaster.setFromCamera(centerNDC, camera);
      const targets = [...blocks, ...mobs.flatMap((m) => m.children)];
      const hits = raycaster.intersectObjects(targets, false);
      if (hits.length === 0 || hits[0].distance > REACH) return null;

      const hit = hits[0];
      if (hit.object.userData.mobRoot) {
        return { kind: "mob", mob: hit.object.userData.mobRoot, point: hit.point, normal: hit.face?.normal };
      }
      return { kind: "block", block: hit.object, point: hit.point, normal: hit.face?.normal };
    }

    let bannerTimeout = null;
    function showStatus(msg) {
      statusBanner.textContent = msg;
      statusBanner.classList.add("show");
      clearTimeout(bannerTimeout);
      bannerTimeout = setTimeout(() => statusBanner.classList.remove("show"), 1800);
    }

    let leftMouseDown = false;
    let breakingBlock = null;
    let breakProgress = 0;
    let interactCount = 0;

    function swingHit() {
      const target = getAimTarget();
      if (!target) return;

      if (target.kind === "mob") {
        const mob = target.mob;
        mob.userData.hp -= 1;

        const forward = new THREE.Vector3(0, 0, -1).applyQuaternion(camera.quaternion);
        mob.position.x += forward.x * 0.55;
        mob.position.z += forward.z * 0.55;

        if (mob.userData.hp <= 0) {
          showStatus(`Você derrotou um(a) ${mob.userData.kind}!`);
          scene.remove(mob);
          const idx = mobs.indexOf(mob);
          if (idx !== -1) mobs.splice(idx, 1);
          setTimeout(() => createMob(mob.userData.kind), 3500);
        } else {
          showStatus(`Acertou ${mob.userData.kind} (HP: ${mob.userData.hp})`);
        }
      }
    }

    function interactRightClick() {
      const target = getAimTarget();
      if (!target) return;

      interactCount += 1;
      interactCountEl.textContent = String(interactCount);

      if (target.kind === "mob") {
        const kind = target.mob.userData.kind;
        const falas = {
          porco: "Porco olha para você: Oinc! Oinc!",
          galinha: "Galinha olha para você: Có-có-ricó!",
          vaca: "Vaca olha para você: Muuu!"
        };
        showStatus(falas[kind] || "Interagiu com o animal!");
        return;
      }

      if (target.kind === "block") {
        const blk = target.block;
        if (blk.userData.interactiveKind === "chest") {
          blk.userData.toggled = !blk.userData.toggled;
          blk.scale.y = blk.userData.toggled ? 0.82 : 1.0;
          showStatus(blk.userData.toggled ? "Abriu o baú!" : "Fechou o baú!");
        } else if (blk.userData.interactiveKind === "lever") {
          blk.userData.toggled = !blk.userData.toggled;
          blk.material.color.setHex(blk.userData.toggled ? 0x22c55e : 0xef4444);
          showStatus(blk.userData.toggled ? "Alavanca LIGADA!" : "Alavanca DESLIGADA!");
        } else if (target.normal) {
          const px = Math.round(blk.position.x + target.normal.x);
          const py = Math.round(blk.position.y + target.normal.y);
          const pz = Math.round(blk.position.z + target.normal.z);
          addBlock(px, py, pz, "dirt");
          showStatus("Colocou um bloco de terra!");
        }
      }
    }

    renderer.domElement.addEventListener("mousedown", (e) => {
      if (document.pointerLockElement !== renderer.domElement) return;
      if (e.button === 0) {
        leftMouseDown = true;
        swingHit();
      } else if (e.button === 2) {
        interactRightClick();
      }
    });

    window.addEventListener("mouseup", (e) => {
      if (e.button === 0) {
        leftMouseDown = false;
        breakingBlock = null;
        breakProgress = 0;
        breakBarWrap.style.display = "none";
      }
    });

    renderer.domElement.addEventListener("contextmenu", (e) => e.preventDefault());

    function updatePlayer(dt) {
      const speed = 7.0;
      const forward = new THREE.Vector3(0, 0, -1).applyAxisAngle(new THREE.Vector3(0, 1, 0), yaw);
      const right = new THREE.Vector3(1, 0, 0).applyAxisAngle(new THREE.Vector3(0, 1, 0), yaw);

      const move = new THREE.Vector3();
      if (keys["KeyW"] || keys["ArrowUp"]) move.add(forward);
      if (keys["KeyS"] || keys["ArrowDown"]) move.sub(forward);
      if (keys["KeyD"] || keys["ArrowRight"]) move.add(right);
      if (keys["KeyA"] || keys["ArrowLeft"]) move.sub(right);

      if (move.lengthSq() > 0) {
        move.normalize().multiplyScalar(speed * dt);
        camera.position.x += move.x;
        camera.position.z += move.z;
      }

      const groundY = terrainHeight(Math.round(camera.position.x), Math.round(camera.position.z)) + 2.1;

      if (keys["Space"] && grounded) {
        velY = 6.5;
        grounded = false;
      }

      velY -= 16 * dt;
      camera.position.y += velY * dt;

      if (camera.position.y <= groundY) {
        camera.position.y = groundY;
        velY = 0;
        grounded = true;
      }
    }

    function updateBreaking(dt) {
      const target = getAimTarget();
      if (!target) {
        targetLabel.textContent = "Nenhum";
        breakingBlock = null;
        breakProgress = 0;
        breakBarWrap.style.display = "none";
        return;
      }

      if (target.kind === "mob") {
        targetLabel.textContent = `${target.mob.userData.kind.toUpperCase()} (HP ${target.mob.userData.hp})`;
        breakBarWrap.style.display = "none";
        return;
      }

      const blk = target.block;
      targetLabel.textContent = `Bloco: ${blk.userData.type}`;

      if (leftMouseDown) {
        if (breakingBlock !== blk) {
          breakingBlock = blk;
          breakProgress = 0;
        }
        breakProgress += dt;
        breakBarWrap.style.display = "block";
        const ratio = Math.min(1, breakProgress / blk.userData.hp);
        breakBar.style.width = `${ratio * 100}%`;

        blk.position.x += (Math.random() - 0.5) * 0.03;

        if (breakProgress >= blk.userData.hp) {
          scene.remove(blk);
          const bIdx = blocks.indexOf(blk);
          if (bIdx !== -1) blocks.splice(bIdx, 1);
          showStatus(`Quebrou bloco de ${blk.userData.type}!`);
          breakingBlock = null;
          breakProgress = 0;
          breakBarWrap.style.display = "none";
        }
      } else {
        breakBarWrap.style.display = "none";
      }
    }

    function updateMobs(dt) {
      for (const mob of mobs) {
        mob.userData.moveTimer -= dt;
        if (mob.userData.moveTimer <= 0) {
          mob.userData.walking = !mob.userData.walking;
          mob.userData.moveTimer = Math.random() * 2.5 + 1;
          if (mob.userData.walking) {
            mob.rotation.y = Math.random() * Math.PI * 2;
          }
        }

        if (mob.userData.walking) {
          const step = mob.userData.speed * dt;
          mob.position.x += Math.sin(mob.rotation.y) * step;
          mob.position.z += Math.cos(mob.rotation.y) * step;
          mob.position.x = Math.max(-WORLD_RADIUS + 2, Math.min(WORLD_RADIUS - 2, mob.position.x));
          mob.position.z = Math.max(-WORLD_RADIUS + 2, Math.min(WORLD_RADIUS - 2, mob.position.z));
        }

        mob.position.y = terrainHeight(Math.round(mob.position.x), Math.round(mob.position.z)) + 0.5;
      }
    }

    let lastTime = performance.now();
    function animate(now) {
      const dt = Math.min(0.05, (now - lastTime) / 1000);
      lastTime = now;

      updatePlayer(dt);
      updateBreaking(dt);
      updateMobs(dt);

      renderer.render(scene, camera);
      requestAnimationFrame(animate);
    }

    requestAnimationFrame(animate);
  </script>
</body>
</html>
"""

components.html(GAME_HTML, height=660, scrolling=False)
