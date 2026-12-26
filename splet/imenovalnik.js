// Bitni pogovori: imenovalnik (velikonočno jajce na vstopni strani).
// Mark je v uvodih epizod 38–142 pozdravil naključno izžrebanega
// »navideznega poslušalca«. Klik na logotip (ali 3 minute na strani) pokaže
// tak pozdrav. Najprej se izžreba skupina, nato ime: prvič vedno ime, ki je
// bilo res izrečeno (s povezavo na epizodo), potem vse pogosteje tudi katero
// od še neizrečenih imen s seznama, od šestega žreba naprej pol-pol.
(function () {
	"use strict";
	var IMENA = [["Jerneja","f","40",19],["Jure","m","41",21],["Eva","f","42",20],["Justina","f","43",33],["Vanja","f","44",18],["Julija","f","45",17],["Alojzija","f","48",19],["Hedvika","f","49",24],["Sanja","f","49",24],["Robi","m","49",24],["Viktorija","f","50",18],["Ana Marija","f","51",30],["Tatjana","f","52",25],["Luka","m","53",18],["Vita","f","55",18],["Dušana","f","56",15],["Nejc","m","57",15],["Marcel","m","59",19],["Suzana","f","60",24],["Ajda","f","61",28],["Rozalija","f","64",17],["Erna","f","65",20],["Gabrijela","f","66",25],["Nino","m","67",29],["Metka","f","68a",22],["Hasan","m","69",19],["Sabina","f","70",36],["Elvis","m","71",19],["Maj","m","72",18],["Rene","m","73",19],["Dejan","m","74",17],["Alen","m","76",25],["Izidor","m","77",28],["Domen","m","78",24],["Aleks","m","79",20],["Darja","f","80",38],["Magdalena","f","81",10],["Jolanda","f","82",20],["Larisa","f","83",23],["Sonja","f","84",16],["Tomislav","m","85",103],["Brina","f","86",26],["Miloš","m","87",23],["Benjamin","m","88",20],["Antonija","f","89",18],["Zvonka","f","90",25],["Gordana","f","91",20],["Albin","m","92",19],["Matilda","f","93",28],["Ema","f","94",19],["Urška","f","95",20],["Bogdan","m","97",20],["Hedvika","f","98",21],["Iztok","m","99",49],["Tjaša","f","100",30],["Ivan","m","101",19],["Kristina","f","102",20],["Ladislav","m","103",15],["Jani","m","104",21],["Irena","f","105",18],["Avgust","m","106",19],["Slavka","f","108",16],["Petra","f","109",17],["Katarina","f","110",21],["Jože","m","112",18],["Damjan","m","113",15],["Patrik","m","114",21],["Iva","f","115",31],["Alja","f","116",19],["Urška","f","118",20],["Miroslav","m","121",52],["Bojan","m","122",16],["Nik","m","123",17],["Milica","f","124",34],["Natalija","f","128",17],["Ferdinand","m","131",24],["Jasna","f","131",24],["Miha","m","134",25],["Polona","f","136",21],["Terezija","f","137",16],["Mirko","m","138",22],["Oskar","m","140",20],["Ivanka","f","142",47]]; // [ime, spol, epizoda, sekunda] iz viri/imenovalnik.json
	var NEIZRECENA = [["Franc","m"],["Janez","m"],["Anton","m"],["Jožef","m"],["Marko","m"],["Andrej","m"],["Marjan","m"],["Peter","m"],["Matej","m"],["Milan","m"],["Tomaž","m"],["Branko","m"],["Aleš","m"],["Stanislav","m"],["Robert","m"],["Boštjan","m"],["Rok","m"],["Matjaž","m"],["Gregor","m"],["Martin","m"],["Igor","m"],["Boris","m"],["David","m"],["Dušan","m"],["Alojz","m"],["Jan","m"],["Uroš","m"],["Žiga","m"],["Blaž","m"],["Mitja","m"],["Simon","m"],["Darko","m"],["Klemen","m"],["Matic","m"],["Žan","m"],["Drago","m"],["Primož","m"],["Jernej","m"],["Aleksander","m"],["Štefan","m"],["Miran","m"],["Gašper","m"],["Roman","m"],["Denis","m"],["Tadej","m"],["Anže","m"],["Aljaž","m"],["Jaka","m"],["Vladimir","m"],["Srečko","m"],["Slavko","m"],["Jakob","m"],["Janko","m"],["Borut","m"],["Matija","m"],["Zoran","m"],["Tilen","m"],["Danijel","m"],["Stanko","m"],["Mihael","m"],["Goran","m"],["Marijan","m"],["Sašo","m"],["Vinko","m"],["Jurij","m"],["Matevž","m"],["Vid","m"],["Filip","m"],["Rudolf","m"],["Viktor","m"],["Urban","m"],["Andraž","m"],["Leon","m"],["Tim","m"],["Zvonko","m"],["Zdravko","m"],["Pavel","m"],["Dragan","m"],["Danilo","m"],["Mark","m"],["Samo","m"],["Edvard","m"],["Rajko","m"],["Zlatko","m"],["Gorazd","m"],["Sandi","m"],["Erik","m"],["Kristjan","m"],["Maks","m"],["Emil","m"],["Sebastjan","m"],["Ludvik","m"],["Josip","m"],["Franci","m"],["Vojko","m"],["Gal","m"],["Ciril","m"],["Silvo","m"],["Lovro","m"],["Željko","m"],["Damir","m"],["Timotej","m"],["Aljoša","m"],["Damijan","m"],["Frančišek","m"],["Dominik","m"],["Božidar","m"],["Daniel","m"],["Anej","m"],["Leopold","m"],["Silvester","m"],["Viljem","m"],["Niko","m"],["Nikola","m"],["Stojan","m"],["Karel","m"],["Mario","m"],["Saša","m"],["Davorin","m"],["Vincenc","m"],["Valentin","m"],["Tine","m"],["Lan","m"],["Grega","m"],["Franjo","m"],["Aleksandar","m"],["Mladen","m"],["Kristijan","m"],["Vlado","m"],["Davor","m"],["Zdenko","m"],["Bogomir","m"],["Sebastijan","m"],["Karl","m"],["Jasmin","m"],["Ivo","m"],["Stjepan","m"],["Ernest","m"],["Maksimiljan","m"],["Rado","m"],["Nenad","m"],["Valter","m"],["Ervin","m"],["Edin","m"],["Bor","m"],["Enej","m"],["Petar","m"],["Nikolaj","m"],["Ignac","m"],["Metod","m"],["Sergej","m"],["Renato","m"],["Radovan","m"],["Adolf","m"],["Senad","m"],["Bruno","m"],["Tian","m"],["Mirsad","m"],["Slobodan","m"],["Albert","m"],["Bernard","m"],["Joško","m"],["Rudi","m"],["Samir","m"],["Vito","m"],["Marija","f"],["Ana","f"],["Maja","f"],["Mojca","f"],["Mateja","f"],["Nataša","f"],["Nina","f"],["Barbara","f"],["Andreja","f"],["Jožica","f"],["Jožefa","f"],["Katja","f"],["Anja","f"],["Frančiška","f"],["Ivana","f"],["Milena","f"],["Tanja","f"],["Alenka","f"],["Tina","f"],["Vesna","f"],["Majda","f"],["Martina","f"],["Sara","f"],["Špela","f"],["Nika","f"],["Helena","f"],["Anica","f"],["Dragica","f"],["Nada","f"],["Angela","f"],["Olga","f"],["Danica","f"],["Marjeta","f"],["Simona","f"],["Zdenka","f"],["Lidija","f"],["Vida","f"],["Marta","f"],["Janja","f"],["Neža","f"],["Ljudmila","f"],["Veronika","f"],["Silva","f"],["Lara","f"],["Darinka","f"],["Karmen","f"],["Stanislava","f"],["Anita","f"],["Štefanija","f"],["Aleksandra","f"],["Maša","f"],["Brigita","f"],["Elizabeta","f"],["Jana","f"],["Cvetka","f"],["Monika","f"],["Lucija","f"],["Nevenka","f"],["Lea","f"],["Klara","f"],["Kaja","f"],["Jasmina","f"],["Slavica","f"],["Marjana","f"],["Renata","f"],["Branka","f"],["Lana","f"],["Pavla","f"],["Zala","f"],["Saša","f"],["Tamara","f"],["Vera","f"],["Bernarda","f"],["Klavdija","f"],["Danijela","f"],["Erika","f"],["Bojana","f"],["Romana","f"],["Mira","f"],["Manca","f"],["Teja","f"],["Jelka","f"],["Valentina","f"],["Sandra","f"],["Mirjana","f"],["Laura","f"],["Hana","f"],["Valerija","f"],["Tadeja","f"],["Ines","f"],["Mihaela","f"],["Maruša","f"],["Nuša","f"],["Breda","f"],["Ida","f"],["Patricija","f"],["Ksenija","f"],["Živa","f"],["Karolina","f"],["Julijana","f"],["Albina","f"],["Vlasta","f"],["Marjetka","f"],["Pia","f"],["Amalija","f"],["Neja","f"],["Melita","f"],["Marina","f"],["Zofija","f"],["Ljubica","f"],["Cecilija","f"],["Marinka","f"],["Emilija","f"],["Marica","f"],["Nadja","f"],["Polonca","f"],["Urša","f"],["Karin","f"],["Taja","f"],["Tea","f"],["Nastja","f"],["Zoja","f"],["Damjana","f"],["Milka","f"],["Doroteja","f"],["Marijana","f"],["Ela","f"],["Nives","f"],["Jelena","f"],["Štefka","f"],["Dušanka","f"],["Tinkara","f"],["Andrejka","f"],["Rebeka","f"],["Marjanca","f"],["Stanka","f"],["Lilijana","f"],["Gaja","f"],["Irma","f"],["Mia","f"],["Mirjam","f"],["Tia","f"],["Zlatka","f"],["Lina","f"],["Žana","f"],["Miroslava","f"],["Iris","f"],["Ivica","f"],["Daša","f"],["Blanka","f"],["Zora","f"],["Hermina","f"],["Liljana","f"],["Anka","f"],["Alma","f"]]; // [ime, spol] iz viri/imena.json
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
