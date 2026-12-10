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
      $("inicio").hidden = true;
      $("hud").hidden = false;
      $("dica").hidden = false;
      atualizarHud();
    } catch (e) {
      erro.textContent = "Não foi possível abrir a câmara. Confirma as permissões do browser.";
      erro.hidden = false;
      console.error(e);
    }
  }

  $("btn-comecar").addEventListener("click", comecar);
  $("btn-reiniciar").addEventListener("click", reiniciar);
  $("btn-fim-reiniciar").addEventListener("click", reiniciar);
  atualizarHud();
})();
