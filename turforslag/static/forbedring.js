// Progressiv forbedring for alle sider (AR-18, UX-DR21, UX-DR22–25, NFR-2).
// Ren ES5 uten avhengigheter. Lastes med defer. Alt virker uten denne fila,
// og feil her stopper aldri siden.
// «Nytt forslag» (FR-7, 1.11): skjemaet sendes med fetch og headeren X-Fragment: 1, og
// fetch følger PRG-redirecten til fragmentet (HTML, aldri JSON). Rotelementet ([data-tittel])
// byttes, document.title settes, fokus går til ny h1, og kartet startes med YNAKart.start.
// Feiler hentingen, sendes skjemaet som vanlig.
(function () {
  "use strict";

  // Sperre mot dobbeltinnsending: første submit merker skjemaet og setter
  // aria-disabled på knappen. Senere submit på samme skjema stoppes.
  // Knappen er ikke disabled, så den beholder fokus.
  function vedInnsending(hendelse) {
    var stoppet = false;
    try {
      var skjema = hendelse.target;
      if (!(skjema instanceof HTMLFormElement) || hendelse.defaultPrevented) {
        return;
      }
      if (skjema.hasAttribute("data-sendes")) {
        hendelse.preventDefault();
        return;
      }
      skjema.setAttribute("data-sendes", "");
      var knapp =
        hendelse.submitter ||
        skjema.querySelector('button:not([type]), button[type="submit"], input[type="submit"]');
      if (knapp) {
        knapp.setAttribute("aria-disabled", "true");
      }
      if (skjema.hasAttribute("data-nytt-forslag") && window.fetch && window.DOMParser && window.FormData) {
        hendelse.preventDefault();
        stoppet = true;
        hentForslag(skjema);
      }
    } catch (feil) {
      // Feiler stille: skjemaet sendes som vanlig. Er innsendingen alt stoppet for
      // fragmentbyttet, sendes det her uten submit-hendelse.
      if (stoppet) {
        hendelse.target.submit();
      }
    }
  }

  // Henter nytt forslag som HTML-fragment og bytter det inn (FR-7, UX-DR22–25).
  // Det gamle forslaget dempes (aria-busy, side.css), knappen beholder fokus, og
  // lasteteksten leses opp i live-regionen utenfor beholderen. Selve byttet meldes ikke.
  function hentForslag(skjema) {
    var gammel = skjema.closest("[data-tittel]");
    var status = document.querySelector("[data-lastestatus]");
    var byttet = false;
    if (!gammel) {
      skjema.submit();
      return;
    }
    gammel.setAttribute("aria-busy", "true");
    if (status) {
      status.textContent = skjema.getAttribute("data-lastetekst") || "";
    }
    fetch(skjema.action, {
      method: "POST",
      body: new FormData(skjema),
      headers: { "X-Fragment": "1" },
      credentials: "same-origin"
    })
      .then(function (svar) {
        if (!svar.ok) {
          throw svar;
        }
        return svar.text();
      })
      .then(function (html) {
        var dokument = new DOMParser().parseFromString(html, "text/html");
        var ny = dokument.querySelector("[data-tittel]");
        if (!ny || !gammel.parentNode) {
          throw new Error("Svaret har ikke noe forslag.");
        }
        ny = document.importNode(ny, true);
        gammel.parentNode.replaceChild(ny, gammel);
        byttet = true;
        if (status) {
          status.textContent = "";
        }
        document.title = ny.getAttribute("data-tittel");
        var kart = ny.querySelector("[data-kart]");
        if (kart && window.YNAKart) {
          window.YNAKart.start(kart);
        }
        var overskrift = ny.querySelector("h1");
        if (overskrift) {
          overskrift.focus();
        }
      })
      .catch(function () {
        if (!byttet) {
          // Vanlig innsending uten submit-hendelse, så sperren ikke stopper den.
          skjema.submit();
        }
      });
  }

  // Siden kan komme tilbake fra nettleserens hurtigbuffer (Tilbake-knappen).
  // Da slippes sperren, så skjemaet kan sendes igjen.
  function vedVisning(hendelse) {
    try {
      if (!hendelse.persisted) {
        return;
      }
      // «Vis passord»: nettleseren kan gjenopprette avkrysningen, så feltets type følger den.
      document.querySelectorAll(".vis-passord input").forEach(function (boks) {
        var felt = boks.parentNode.parentNode.querySelector("input[id]");
        if (felt) {
          felt.type = boks.checked ? "text" : "password";
        }
      });
      document.querySelectorAll("form[data-sendes]").forEach(function (skjema) {
        skjema.removeAttribute("data-sendes");
        skjema.querySelectorAll('[aria-disabled="true"]').forEach(function (knapp) {
          knapp.removeAttribute("aria-disabled");
        });
      });
    } catch (feil) {
      // Feiler stille.
    }
  }

  // Melding etter navigering (tabindex="-1" og data-fokus) får fokus ved innlasting;
  // ellers får h1 fokus.
  function giFokus() {
    try {
      var element = document.querySelector("[data-fokus]");
      if (element) {
        element.focus();
        return;
      }
      // Full sideinnlasting (UX-DR25): fokus til h1 når ingenting annet har fokus
      // (feltet med feil, autofokus) og adressen ikke peker på et anker.
      var aktiv = document.activeElement;
      // Nettleseren gir autofocus fokus etter at skriptet har kjørt, så den sjekkes i DOM.
      if (!location.hash && !document.querySelector("[autofocus]") && (!aktiv || aktiv === document.body)) {
        var overskrift = document.querySelector('main h1[tabindex="-1"]');
        if (overskrift) {
          overskrift.focus({ preventScroll: true });
        }
      }
    } catch (feil) {
      // Feiler stille.
    }
  }

  // «Vis passord» (FR-14, 2.1): en avkrysningsboks under hvert passordfelt bytter mellom
  // type="password" og type="text". Uten JS står feltet som vanlig passordfelt.
  function visPassord() {
    try {
      document.querySelectorAll('input[type="password"]').forEach(function (felt) {
        var etikett = document.createElement("label");
        etikett.className = "vis-passord";
        var boks = document.createElement("input");
        boks.type = "checkbox";
        boks.addEventListener("change", function () {
          felt.type = boks.checked ? "text" : "password";
        });
        etikett.appendChild(boks);
        etikett.appendChild(document.createTextNode("Vis passord"));
        felt.parentNode.appendChild(etikett);
      });
    } catch (feil) {
      // Feiler stille.
    }
  }

  // Teller for fritekstønsket (FR-4, UX-DR9, AR-18): «{n} / 200 tegn» og én opplesning i en
  // aria-live-region når grensen passeres. Tegnene telles som på serveren (domene/onske.py):
  // \r\n blir \n, mellomrom først og sist fjernes, og et emoji er ett tegn. Uten JS vises ingen
  // teller, og grensen sjekkes ved innsending.
  function antallTegn(tekst) {
    // Mellomrom først og sist som i Python str.strip() (ikke JS-regex \s, som avviker for noen tegn).
    var rom = "[\t-\r\x1c-\x20\x85\xa0\u1680\u2000-\u200a\u2028\u2029\u202f\u205f\u3000]";
    var renset = tekst
      .replace(/\r\n/g, "\n")
      .replace(/\r/g, "\n")
      .replace(new RegExp("^" + rom + "+|" + rom + "+$", "g"), "");
    if (Array.from) {
      return Array.from(renset).length;
    }
    return renset.replace(/[\uD800-\uDBFF][\uDC00-\uDFFF]/g, "_").length;
  }

  function onskeTeller() {
    try {
      var felt = document.querySelector("textarea[data-onske]");
      if (!felt) {
        return;
      }
      var maks = 200;
      var teller = document.createElement("p");
      teller.className = "hjelpetekst caption";
      teller.id = felt.id + "-teller";
      var region = document.createElement("p");
      region.className = "skjult-tekst";
      region.setAttribute("aria-live", "polite");
      var hint = document.getElementById(felt.id + "-hint");
      var rad = hint || felt;
      rad.parentNode.insertBefore(teller, rad.nextSibling);
      teller.parentNode.insertBefore(region, teller.nextSibling);
      felt.setAttribute("aria-describedby", (felt.getAttribute("aria-describedby") || "") + " " + teller.id);
      var varslet = false;
      // stille: bare tellerteksten oppdateres (første kjøring og gjenopprettet tekst), så en
      // skjermleser ikke får opplesning av en region som nettopp er satt inn.
      var oppdater = function (stille) {
        var n = antallTegn(felt.value);
        teller.textContent = n + " / " + maks + " tegn";
        if (n > maks && !varslet) {
          varslet = true;
          if (stille !== true) {
            region.textContent = "Ønsket kan ha høyst " + maks + " tegn.";
          }
        } else if (n <= maks && varslet) {
          varslet = false;
          region.textContent = "";
        }
      };
      felt.addEventListener("input", function () {
        oppdater(false);
      });
      // Nettleseren kan gjenopprette teksten etter at skriptet har kjørt (tilbake-knappen).
      window.addEventListener("pageshow", function () {
        oppdater(true);
      });
      oppdater(true);
    } catch (feil) {
      // Feiler stille.
    }
  }

  // Kartet på Søk (FR-4, FR-6): klikk på en prikk eller etikett setter «Startpunkt»-feltet uten
  // sidelasting og markerer valgt prikk; klikk på valgt prikk nullstiller til «Alle startpunkt».
  // Endring i nedtrekksfeltet oppdaterer prikken. Uten JS er prikkene vanlige lenker (?startpunkt=).
  function startpunktKart() {
    try {
      var felt = document.getElementById("startpunkt");
      var lenker = document.querySelectorAll(".sok-kart a[data-startpunkt]");
      if (!felt || felt.tagName !== "SELECT" || !lenker.length) {
        return;
      }
      var speil = function () {
        Array.prototype.forEach.call(lenker, function (lenke) {
          var valgt = lenke.getAttribute("data-startpunkt") === felt.value;
          if (valgt) {
            lenke.setAttribute("aria-current", "true");
          } else {
            lenke.removeAttribute("aria-current");
          }
          lenke.setAttribute("class", valgt ? "sok-kart-lenke sok-kart-valgt" : "sok-kart-lenke");
        });
      };
      Array.prototype.forEach.call(lenker, function (lenke) {
        lenke.addEventListener("click", function (hendelse) {
          try {
            var id = lenke.getAttribute("data-startpunkt");
            hendelse.preventDefault();
            felt.value = felt.value === id ? "" : id;
            felt.dispatchEvent(new Event("change", { bubbles: true }));
            felt.focus();
          } catch (feil) {
            window.location.href = lenke.getAttribute("href");
          }
        });
      });
      felt.addEventListener("change", speil);
      window.addEventListener("pageshow", speil);
      speil();
    } catch (feil) {
      // Feiler stille: lenkene virker som vanlige lenker.
    }
  }

  // Bare for testene i tests/js/: i Node finnes «module», i nettleseren gjør dette ingenting.
  if (typeof module !== "undefined" && module.exports) {
    module.exports = { antallTegn: antallTegn };
  }

  document.addEventListener("submit", vedInnsending);
  window.addEventListener("pageshow", vedVisning);
  giFokus();
  visPassord();
  onskeTeller();
  startpunktKart();
})();
