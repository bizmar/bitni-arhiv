// Bitni pogovori: imenovalnik (velikonočno jajce na vstopni strani).
// Mark je v uvodih epizod 38–142 pozdravil naključno izžrebanega
// »navideznega poslušalca«. Klik na logotip (ali 3 minute na strani) pokaže
// tak pozdrav. Najprej se izžreba skupina, nato ime: prvič vedno ime, ki je
// bilo res izrečeno (s povezavo na epizodo), potem vse pogosteje tudi katero
// od še neizrečenih imen s seznama, od šestega žreba naprej pol-pol.
(function () {
	"use strict";
	var IMENA = /*IMENA*/[]; // [ime, spol, epizoda, sekunda] iz viri/imenovalnik.json
	var NEIZRECENA = /*NEIZRECENA*/[]; // [ime, spol] iz viri/imena.json
	var MOZNOST = [0, 0.1, 0.2, 0.3, 0.4]; // za neizrečeno ime v prvih žrebih
	var VSA = IMENA.concat(NEIZRECENA);
	var PRIDEVNIKI = ["navidezn", "namišljen", "potencialn", "teoretičn", "naključn"];
	var VISINA = 34, PO_SEKUNDAH = 180;
	var logotip = document.querySelector(".glava-velika .logotip");
	var temen = document.querySelector(".klepet .oblacek.temen");
	if (!logotip || !temen || !IMENA.length) return;
	var mirno = matchMedia("(prefers-reduced-motion: reduce)").matches || !Element.prototype.animate;

	function element(ime, razred, besedilo) {
		var e = document.createElement(ime);
		if (razred) e.className = razred;
		if (besedilo) e.textContent = besedilo;
		return e;
	}
	function nakljucni(a) { return a[Math.floor(Math.random() * a.length)]; }

	var gumb = element("button", "logotip logo-gumb");
	gumb.type = "button";
	gumb.setAttribute("aria-label", "Bitni pogovori");
	logotip.parentNode.insertBefore(gumb, logotip);
	logotip.className = "";
	logotip.alt = "";
	gumb.appendChild(logotip);

	var pozdrav = element("p", "oblacek bel pozdrav"), uvod = element("span"), zreb = element("button", "zreb"), kolut = element("span", "kolut");
	var dokaz = element("p", "dokaz");
	zreb.type = "button";
	zreb.appendChild(kolut);
	pozdrav.append(uvod, " ", zreb);
	dokaz.setAttribute("aria-live", "polite");

	// Kot v iMessage: pozdrav pride od spodaj na mesto zadnjega oblačka, prejšnji
	// se umaknejo navzgor za njegovo višino, vrhnji izgine. Ovoj obdrži svojo
	// višino, zato se vsebina strani ne premakne.
	var stari = [].slice.call(temen.parentNode.querySelectorAll(".oblacek"));
	var sporocila = element("div", "sporocila"), novo = element("div", "novo");
	temen.parentNode.insertBefore(sporocila, stari[0]);
	sporocila.append.apply(sporocila, stari);
	novo.append(pozdrav, dokaz);
	function umakni() {
		var visina = novo.offsetHeight;
		stari.forEach(function (o) {
			o.style.transform = "translateY(" + -visina + "px)";
			o.classList.toggle("mimo", o.offsetTop - visina < -24);
		});
	}
	function prikazi() {
		sporocila.appendChild(novo);
		umakni();
		// Pozdrav se lahko prelomi v dve vrstici (daljše ime, obrnjen telefon).
		if (window.ResizeObserver) new ResizeObserver(umakni).observe(novo);
	}

	var zadnje = "", vrti = false, zrebov = 0, paket = [];
	var kupa = [{ vir: IMENA, vrsta: [] }, { vir: NEIZRECENA, vrsta: [] }];
	function sirina(besedilo) {
		var m = element("span", "zreb-ime", besedilo);
		m.style.cssText = "position:absolute;visibility:hidden";
		document.body.appendChild(m);
		var w = m.offsetWidth;
		m.remove();
		return w + 25;
	}
	function vrstica(ime) {
		var v = element("span");
		v.appendChild(element("span", "zreb-ime", ime));
		return v;
	}
	function premesaj(a) {
		a = a.slice();
		for (var i = a.length - 1; i > 0; i--) {
			var j = Math.floor(Math.random() * (i + 1)), t = a[i];
			a[i] = a[j]; a[j] = t;
		}
		return a;
	}
	// Skupina: 0 izrečena, 1 neizrečena imena. Po uvodnih žrebih v paketih po
	// štiri (dve in dve), da je razmerje res pol-pol in brez dolgih nizov.
	function skupina() {
		var n = zrebov++;
		if (!NEIZRECENA.length) return 0;
		if (n < MOZNOST.length) return Math.random() < MOZNOST[n] ? 1 : 0;
		if (!paket.length) paket = premesaj([0, 0, 1, 1]);
		return paket.pop();
	}
	// Ime se ponovi šele, ko so bila na vrsti vsa iz njegove skupine. Ime, ki je
	// bilo izrečeno v več epizodah (Urška, Hedvika), velja za eno; epizodo izbere žreb.
	function enkratna(a) {
		var bilo = {};
		return a.filter(function (x) { return bilo[x[0]] ? false : (bilo[x[0]] = true); });
	}
	function naslednje() {
		var kup = kupa[skupina()];
		if (!kup.vrsta.length) kup.vrsta = enkratna(premesaj(kup.vir));
		return kup.vrsta.pop();
	}
	function sprozi(e, razred) {
		e.classList.remove(razred);
		void e.offsetWidth;
		e.classList.add(razred);
	}
	function zrebaj() {
		if (vrti) return;
		vrti = true;
		sprozi(gumb, "govori");
		dokaz.textContent = "";
		var izbrano = naslednje(), ime = izbrano[0], z = izbrano[1] === "f";
		uvod.textContent = "Živjo! Pozdravljen" + (z ? "a" : "") + " tudi " + (z ? "naša " : "naš ") +
			nakljucni(PRIDEVNIKI) + (z ? "a poslušalka" : "i poslušalec");
		var trak = zadnje ? [zadnje] : [nakljucni(VSA)[0]];
		for (var i = 0; i < 14 && !mirno; i++) trak.push(nakljucni(VSA)[0]);
		trak.push(ime);
		zreb.setAttribute("aria-label", ime + ". Izžrebaj novo ime");
		function pristani() {
			kolut.replaceChildren(vrstica(ime));
			zreb.style.width = sirina(ime) + "px";
			sprozi(zreb, "pristal");
			if (izbrano[2]) {
				var a = element("a", "", "v epizodi " + izbrano[2]);
				a.href = "/" + izbrano[2] + "?t=" + izbrano[3];
				dokaz.replaceChildren("Res pozdravljen" + (z ? "a " : " "), a);
			}
			zadnje = ime;
			vrti = false;
		}
		if (mirno) {
			pristani();
			if (!novo.parentNode) prikazi();
			return;
		}
		kolut.replaceChildren.apply(kolut, trak.map(vrstica));
		zreb.style.width = Math.max.apply(null, trak.map(sirina)) + "px";
		if (!novo.parentNode) prikazi();
		kolut.animate([{ transform: "translateY(0)" }, { transform: "translateY(" + -VISINA * (trak.length - 1) + "px)" }],
			{ duration: 1500, easing: "cubic-bezier(.12,.7,.1,1)" }).onfinish = pristani;
	}
	gumb.addEventListener("click", zrebaj);
	zreb.addEventListener("click", zrebaj);

	// Po treh minutah se pozdrav pokaže sam. Šteje le čas, ko je zavihek viden;
	// počaka, da je glava na zaslonu, da se med branjem nič ne premakne.
	var sekund = 0;
	var ura = setInterval(function () {
		if (novo.parentNode) return clearInterval(ura);
		if (document.hidden) return;
		sekund += 1;
		if (sekund >= PO_SEKUNDAH && document.querySelector(".glava-velika").getBoundingClientRect().bottom > 200) zrebaj();
	}, 1000);
})();
