(function () {
  "use strict";

  // Menu móvel
  var toggle = document.querySelector(".menu-toggle");
  var menu = document.getElementById("menu");
  if (toggle && menu) {
    toggle.addEventListener("click", function () {
      var aberto = menu.classList.toggle("aberto");
      toggle.setAttribute("aria-expanded", aberto ? "true" : "false");
    });
  }

  // Botões de copiar
  document.querySelectorAll("[data-copiar]").forEach(function (botao) {
    botao.addEventListener("click", function () {
      var alvo = document.querySelector(botao.getAttribute("data-copiar"));
      if (!alvo) return;
      var texto = alvo.innerText || alvo.textContent || "";
      var feito = function () {
        var antes = botao.textContent;
        botao.textContent = "Copiado";
        botao.setAttribute("data-estado", "feito");
        setTimeout(function () {
          botao.textContent = antes;
          botao.removeAttribute("data-estado");
        }, 1800);
      };
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(texto).then(feito, function () {
          botao.textContent = "Seleccione e copie";
        });
      } else {
        var area = document.createElement("textarea");
        area.value = texto;
        document.body.appendChild(area);
        area.select();
        try { document.execCommand("copy"); feito(); } catch (e) { botao.textContent = "Seleccione e copie"; }
        document.body.removeChild(area);
      }
    });
  });

  // Filtros das fontes
  var filtros = document.querySelectorAll("[data-filtro]");
  var fontes = document.querySelectorAll(".fonte");
  if (filtros.length && fontes.length) {
    var aplicar = function (valor) {
      var visiveis = 0;
      fontes.forEach(function (f) {
        var mostra = valor === "todas" ||
          f.getAttribute("data-nivel") === valor ||
          f.getAttribute("data-regiao") === valor;
        f.classList.toggle("oculto", !mostra);
        if (mostra) visiveis++;
      });
      var contador = document.getElementById("contador-fontes");
      if (contador) contador.textContent = visiveis;
      filtros.forEach(function (b) {
        b.setAttribute("aria-pressed", b.getAttribute("data-filtro") === valor ? "true" : "false");
      });
    };
    filtros.forEach(function (botao) {
      botao.addEventListener("click", function () { aplicar(botao.getAttribute("data-filtro")); });
    });
  }

  // Marcar link actual no menu
  var aqui = location.pathname.replace(/index\.html$/, "");
  document.querySelectorAll("nav.menu a").forEach(function (a) {
    var destino = new URL(a.href, location.origin).pathname.replace(/index\.html$/, "");
    if (destino === aqui) a.setAttribute("aria-current", "page");
  });
})();
