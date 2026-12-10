(() => {
  const { cartas, mensagemFinal } = window.JOGO;
  const CHAVE = "cartas-progresso";
  const $ = (id) => document.getElementById(id);

  // ---------- Progresso (guardado no telemóvel) ----------
  let encontradas = new Set(JSON.parse(localStorage.getItem(CHAVE) || "[]"));
  const guardar = () => localStorage.setItem(CHAVE, JSON.stringify([...encontradas]));

  function atualizarHud() {
    $("progresso").textContent = `Cartas: ${encontradas.size} / ${cartas.length}`;
  }

  function reiniciar() {
    if (!confirm("Apagar o progresso e começar de novo?")) return;
    encontradas.clear();
    guardar();
    atualizarHud();
    $("fim").hidden = true;
  }

  // ---------- Entidades AR (uma por carta) ----------
  const cena = $("cena");
  const ALTURA = 88 / 63; // proporção de uma carta de jogar (largura = 1)

  cartas.forEach((carta, i) => {
    const alvo = document.createElement("a-entity");
    alvo.setAttribute("mindar-image-target", `targetIndex: ${i}`);
    alvo.innerHTML = `
      <a-plane width="1.08" height="${ALTURA + 0.08}" position="0 0 -0.01"
               material="color: ${carta.cor}; opacity: 0.35; transparent: true"></a-plane>
      <a-torus radius="0.25" radius-tubular="0.02" position="0 0 0.3" color="${carta.cor}"
               animation="property: rotation; to: 0 360 0; loop: true; dur: 3000; easing: linear"></a-torus>`;

    alvo.addEventListener("targetFound", () => mostrarPista(i));
    alvo.addEventListener("targetLost", esconderPista);
    cena.appendChild(alvo);
  });

  // ---------- Pistas ----------
  function mostrarPista(i) {
    const carta = cartas[i];
    $("pista-titulo").textContent = carta.nome;
    $("pista-texto").textContent = carta.pista;
    $("pista").style.borderColor = carta.cor;
    $("pista").hidden = false;
    $("dica").hidden = true;
    if (navigator.vibrate) navigator.vibrate(80);

    if (!encontradas.has(i)) {
      encontradas.add(i);
      guardar();
      atualizarHud();
      if (encontradas.size === cartas.length) {
        setTimeout(() => {
          $("fim-texto").textContent = mensagemFinal;
          $("fim").hidden = false;
        }, 2500);
      }
    }
  }

  function esconderPista() {
    $("pista").hidden = true;
    $("dica").hidden = false;
  }

  // ---------- Arranque ----------
  async function comecar() {
    const erro = $("erro");
    erro.hidden = true;

    const resp = await fetch("targets.mind", { method: "HEAD" }).catch(() => null);
    if (!resp || !resp.ok) {
      erro.textContent = "Falta o ficheiro targets.mind (ver README).";
      erro.hidden = false;
      return;
    }

    try {
      await cena.systems["mindar-image-system"].start();
      document.documentElement.classList.add("ar-ativo");
      arrumarCamadas();
      $("inicio").hidden = true;
      $("hud").hidden = false;
      $("dica").hidden = false;
      atualizarHud();
      if (new URLSearchParams(location.search).has("debug")) iniciarDebug();
    } catch (e) {
      erro.textContent = "Não foi possível abrir a câmara. Confirma as permissões do browser.";
      erro.hidden = false;
      console.error(e);
    }
  }

  // Camadas explícitas: vídeo da câmara (0) < cena 3D transparente (1) < interface (10+)
  function arrumarCamadas() {
    const video = document.querySelector("video");
    if (video) {
      video.setAttribute("playsinline", "");
      video.muted = true;
      video.style.zIndex = "0";
      video.style.display = "block";
      video.play().catch(() => {});
    }
    const canvas = cena.canvas;
    if (canvas) {
      canvas.style.zIndex = "1";
      canvas.style.background = "transparent";
    }
    if (cena.renderer) cena.renderer.setClearColor(0x000000, 0);
  }

  // Diagnóstico no ecrã (abrir com ?debug no fim do endereço)
  function iniciarDebug() {
    const caixa = document.createElement("pre");
    caixa.id = "debug";
    document.body.appendChild(caixa);
    const atualizar = () => {
      const v = document.querySelector("video");
      const cs = v && getComputedStyle(v);
      const r = v && v.getBoundingClientRect();
      const gl = cena.renderer && cena.renderer.getContext();
      const meio = document.elementFromPoint(innerWidth / 2, innerHeight / 2);
      caixa.textContent = [
        `videos: ${document.querySelectorAll("video").length}`,
        v ? `video: ${v.videoWidth}x${v.videoHeight} ready=${v.readyState} paused=${v.paused}` : "video: NENHUM",
        v ? `css: display=${cs.display} vis=${cs.visibility} op=${cs.opacity} z=${cs.zIndex} pos=${cs.position}` : "",
        v ? `rect: ${Math.round(r.left)},${Math.round(r.top)} ${Math.round(r.width)}x${Math.round(r.height)}` : "",
        v ? `pai: ${v.parentElement && v.parentElement.tagName}` : "",
        `canvas alpha: ${gl ? gl.getContextAttributes().alpha : "?"}`,
        `no centro: ${meio ? meio.tagName + (meio.id ? "#" + meio.id : "") + "." + meio.className : "?"}`,
        `fundo html: ${getComputedStyle(document.documentElement).backgroundColor}`,
        `fundo body: ${getComputedStyle(document.body).backgroundColor}`,
        `ecrã: ${innerWidth}x${innerHeight}`,
        navigator.userAgent.replace(/.*\) /, "").slice(0, 60),
      ].join("\n");
    };
    atualizar();
    setInterval(atualizar, 1000);
  }

  $("btn-comecar").addEventListener("click", comecar);
  $("btn-reiniciar").addEventListener("click", reiniciar);
  $("btn-fim-reiniciar").addEventListener("click", reiniciar);
  atualizarHud();
})();
