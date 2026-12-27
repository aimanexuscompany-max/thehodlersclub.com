"""Guías de autocustodia: cómo guardarlo, billeteras frías y cómo guardar las palabras. Investigación: docs/investigacion/2026-12-26-billeteras/."""
A = lambda u, t: f'<a href="{u}">{t}</a>'
p = lambda *x: "".join(f'<p class="lectura">{k}</p>' for k in x)
H = lambda t, i: f'<h2 class="sub" id="{i}">{t}</h2>'
S = lambda t: f'<h3 class="sub3">{t}</h3>'
ul = lambda *x: '<ul class="lectura">' + "".join(f"<li>{k}</li>" for k in x) + "</ul>"
ol = lambda *x: '<ol class="lectura">' + "".join(f"<li>{k}</li>" for k in x) + "</ol>"
def tabla(nombre, cab, *filas, clase="ficha"): return f'<div class="tabla {clase}" tabindex="0" role="region" aria-label="{nombre}"><table><thead><tr>' + "".join(f'<th scope="col">{c}</th>' for c in cab) + "</tr></thead><tbody>" + "".join("<tr>" + "".join((f'<th scope="row">{c}</th>' if i == 0 else f'<td data-n="{cab[i]}">{c}</td>') for i, c in enumerate(f)) + "</tr>" for f in filas) + "</tbody></table></div>"
letrero = lambda n, alt: f'<img class="letrero-g" src="/img/neon/{n}.jpg" width="800" height="800" alt="{alt}" loading="lazy">'
FRIAS, SEMILLA, GUARDAR = "/aprende/billeteras-frias-ledger-trezor/", "/aprende/como-guardar-las-12-o-24-palabras/", "/aprende/como-guardar-bitcoin/"
CAJA = lambda x: f'<div class="aviso-g">{x}</div>'
AVISO = CAJA('<p><b>Si compraste una Trezor en CryptoBilis desde marzo de 2026,</b> pasa tus bitcoins cuanto antes a una billetera de confianza con palabras nuevas, aunque el aparato parezca normal.</p><p><b>Si le compraste una Ledger a un revendedor</b> y tienes dudas, no la uses para crear ni para escribir palabras, y haz lo mismo con lo que tengas en ella. Las palabras que pasaron por un aparato alterado pueden estar copiadas. Sigue las instrucciones de ' + A("https://support.ledger.com/article/Update-on-the-Hardware-Implant-Incident-Investigation", "Ledger") + ' o de ' + A("https://trezor.io/blog/news/our-cryptobilis-investigation-what-we-found-and-what-weve-changed", "Trezor") + ', entrando tú a su página.</p>') + CAJA('<p><b>Si tus palabras las creó una COLDCARD,</b> mira qué versión tenía el día que las creaste. Están en riesgo las de una Mk2 o Mk3 entre la 4.0.1 y la 4.1.9, una Mk4 o Mk5 anterior a la 5.6.0 y una Q anterior a la 1.5.0Q. La línea Edge tiene otros números. Hay una excepción para quien usó dados y cumple todos los requisitos.</p><p>Actualizar el aparato no arregla las palabras viejas, pero hay que hacerlo antes de crear las nuevas. El orden es este: comprueba que puedes recuperar la billetera vieja, instala la versión corregida, crea palabras nuevas, guárdalas y compruébalas, haz un envío de prueba y, cuando llegue, pasa el resto, también lo que tengas con frase secreta. Guarda el respaldo viejo hasta el final. Los pasos están en la ' + A("https://coldcard.com/security/migrate", "guía oficial") + ', y si no estás seguro, síguela.</p>') + '<p class="lectura">Nadie del club ni de esas empresas te va a escribir para pedirte las palabras.</p>'

guardar = (letrero("cajafuerte", "Letrero de neón con la forma de una caja fuerte")
+ p("Hay dos formas. Dejarlo en una casa de cambio, que lo guarda por ti, o guardarlo tú. Las dos tienen riesgos, y conviene saber cuáles son antes de escoger.")
+ H("Si lo dejas en una casa de cambio", "casa-de-cambio")
+ p("Es lo más fácil. Entras con tu correo y una contraseña, y si se te olvida te ayudan a recuperarla. Pero los bitcoins los tiene la empresa. Si le roban, quiebra o te bloquea la cuenta, dependes de ella.",
    f'En octubre de 2026 a Binance le robaron unos 6.300 millones de dólares. {A("https://www.theblock.co/newsletters/the-daily/2026-10-31-binance-hack-more-crypto-news-432243","Dijo que lo cubría todo")}.',
    "Si los dejas ahí, usa una contraseña que no tengas en ningún otro sitio y activa la verificación en dos pasos con una aplicación, no con mensajes de texto.")
+ H("Si lo guardas tú", "guardarlo-tu")
+ p("A eso le dicen autocustodia. La mayoría de las billeteras te da 12 o 24 palabras (las Trezor nuevas, 20), y con ellas se mueven tus bitcoins. Quien las tenga se los puede llevar. Si pierdes todos tus respaldos y se te daña la billetera, nadie te los puede devolver.")
+ ul("<b>Billetera caliente:</b> una aplicación en el teléfono o la computadora. Es gratis y sirve para montos pequeños, como el efectivo que llevas encima. Su punto débil es que vive en un aparato conectado a internet.",
     f'<b>Billetera fría:</b> un aparatito aparte que guarda la clave y firma los envíos sin que la clave salga de ahí. {A(FRIAS,"Ledger y Trezor son de las más conocidas")}.')
+ H("¿Cuál te conviene?", "cual")
+ ul("<b>Estás empezando y tienes poco.</b> Una billetera en el teléfono alcanza. Aprende con ella a enviar, a recibir y a guardar las palabras.",
     f'<b>Ya tienes una cantidad que te dolería perder.</b> Ahí vale la pena una billetera fría y {A(SEMILLA,"guardar las palabras en acero")}.',
     "<b>Todavía no tienes dónde guardar unas palabras con seguridad.</b> Puedes esperar. Unas palabras mal guardadas pueden ser más riesgo que una casa de cambio seria.")
+ H("Cómo pasarlos a tu billetera", "pasos")
+ ol("Compra la billetera en la página del fabricante, no a un revendedor.",
     "Antes de crear las palabras, sigue las instrucciones del fabricante y ponle la versión más nueva de su programa.",
     "Anota las palabras que te muestre, en orden. Tienen que salir de ella, en ese momento.",
     "Comprueba que las anotaste bien con la función del propio aparato.",
     "Pide en ella una dirección para recibir. En la casa de cambio, escoge la red Bitcoin, pega la dirección y revisa que sea igual, completa, a la que muestra la pantalla del aparato.",
     "Manda una cantidad pequeña.",
     "Cuando aparezca en tu billetera, vuelve a revisar la dirección y manda el resto.",
     f'Guarda las palabras {A(SEMILLA,"lejos del aparato")}.')
+ p("Nunca borres una billetera que tenga fondos para probar si las palabras sirven.")
+ f'<p class="fuentes">Fuentes: {A("https://bitcoin.org/en/secure-your-wallet","bitcoin.org")} · {A("https://help.blockstream.com/education/security/custody-basics/how-does-bitcoin-custody-work","Blockstream, cómo funciona la custodia")} · {A("https://www.theblock.co/newsletters/the-daily/2026-10-31-binance-hack-more-crypto-news-432243","The Block, sobre Binance")}.</p>')

frias = (letrero("billetera", "Letrero de neón con la forma de una billetera fría, con su pantalla y dos botones")
+ p("Una billetera fría es un aparatito que guarda la clave de tus bitcoins y firma los envíos sin sacarla de ahí. Los bitcoins no están adentro, están en la red. Lo que el aparato cuida es la clave para moverlos.",
    "También le dicen cartera fría, <i>cold wallet</i> o <i>hardware wallet</i>. No ganamos nada si compras una: aquí no hay enlaces de afiliado.")
+ H("¿Y si se pierde o se daña?", "si-se-pierde")
+ p(f'Con el respaldo completo los recuperas. Consigues otra billetera compatible, escribes en ella tus palabras y tus bitcoins vuelven a aparecer. Lo mismo si la empresa cierra. Si le pusiste una frase secreta o usas varias claves, también necesitas eso. Por eso {A(SEMILLA,"las palabras importan más que el aparato")}.',
    "Fíjate en el formato. Las listas de 12 o 24 palabras las leen casi todas las marcas. Las de 20, que usan las Trezor nuevas, no.")
+ H("Ledger y Trezor, lado a lado", "ledger-y-trezor")
+ tabla("Ledger y Trezor", ["", "Ledger", "Trezor"],
   ["Modelos y precio", "Nano S Plus US$69 · Nano X US$99 · Nano Gen5 US$179 · Flex US$249 · Stax US$399", "Safe 3 US$39 · Safe 5 US$79 · Safe 7 US$179, en oferta hasta el 5 de enero"],
   ["¿Se puede revisar su programa?", "Una parte. El sistema del aparato tiene partes cerradas", "Sí, es de código abierto"],
   ["¿Solo para Bitcoin?", "No, pero puedes instalarle solo la aplicación de Bitcoin", "Sí, hay una versión que solo maneja Bitcoin"],
   ["Conexión", "Cable. Bluetooth en todas menos la Nano S Plus. NFC en Gen5, Flex y Stax", "Cable. Bluetooth solo en la Safe 7"],
   ["Palabras", "Crea 24. También recupera listas estándar de otras billeteras", "Crea 20 en los modelos nuevos. También recupera de 12 y 24"])
+ p(f'Ledger tiene además un servicio opcional, {A("https://www.ledger.com/academy/what-is-ledger-recover","Ledger Recover")}, que guarda pedazos cifrados de tu clave en tres empresas y te los devuelve si demuestras quién eres. A mucha gente no le gustó que eso fuera posible. Si no lo activas, no se usa.',
    "Que el programa sea abierto quiere decir que cualquiera lo puede revisar. Ayuda, pero no es garantía. El de COLDCARD era público y pasó cinco años con un fallo grave sin que nadie lo viera.")
+ H("Otras que se usan para Bitcoin", "otras")
+ tabla("Otras billeteras frías", ["Marca", "Precio", "Qué tiene de particular"],
   ["BitBox02", "desde US$152", "De código abierto, con una versión solo para Bitcoin"],
   ["Jade Plus, de Blockstream", "desde US$118", "De código abierto. Puede firmar con códigos QR, sin cable"],
   ["COLDCARD Mk5", "US$219", "Solo Bitcoin, para gente con experiencia. Lee abajo lo que pasó en 2026"],
   ["Passport Prime", "US$349", "De código abierto. También guarda archivos y otras claves"],
   ["Bitkey", "US$250", "No te da palabras: usa tres claves y necesitas dos"],
   ["SeedSigner", "menos de US$50 en piezas", "La armas tú. Olvida la clave cada vez que se apaga"],
   ["Keystone 3 Pro", "US$149", "Suspendió los envíos en octubre de 2026. Lee abajo por qué"])
+ '<p class="chico" style="margin-top:12px">Precios de las páginas oficiales al 26 de diciembre de 2026. Varias están en oferta de fin de año.</p>'
+ H("Qué ha fallado", "que-ha-fallado")
+ p("Ninguna marca se salva. Esto es lo más serio que encontramos:")
+ ul(f'<b>Aparatos con un chip espía (2026).</b> Alguien abrió billeteras originales y les escondió un chip antes de que llegaran al comprador. Copiaba las palabras de la pantalla y las mandaba por la red del teléfono, sin tocar el sistema ni el chip de seguridad. {A("https://www.bleepingcomputer.com/news/security/ledger-confirms-hardware-wallet-spy-implant-behind-crypto-thefts/","Ledger confirmó robos")} con aparatos vendidos por CryptoBilis, un revendedor del sudeste asiático, y después informó de {A("https://support.ledger.com/article/Update-on-the-Hardware-Implant-Incident-Investigation","otros en Berlín y en Dubái")}. Dice que no hay ningún caso confirmado comprado en su propia página. Trezor encontró {A("https://trezor.io/blog/news/our-cryptobilis-investigation-what-we-found-and-what-weve-changed","tres Safe 5 alteradas")}, también de CryptoBilis, y no tiene reportes de pérdidas.',
     f'<b>COLDCARD (2026).</b> Un error que venía desde marzo de 2021 hacía que las palabras creadas en el aparato fueran más fáciles de adivinar. {A("https://bitcoinops.org/en/newsletters/2026/12/18/","Robaron al menos 1.778 bitcoins")} sin tocar los aparatos.',
     f'<b>Keystone (2026).</b> Le robaron la clave con la que se comprueba que un aparato es original, así que una copia falsa podía pasar por buena. {A("https://decrypt.co/381983/bitcoin-wallet-keystone-devices-destroyed-stolen-key","Anunció que destruiría 18.835 sin vender")}.',
     f'<b>Datos de clientes.</b> A Ledger le robaron en 2020 {A("https://www.ledger.com/blog/update-efforts-to-protect-your-data-and-prosecute-the-scammers","nombres, teléfonos y direcciones de unas 272.000 personas")}. En 2026 hubo filtraciones en proveedores de {A("https://unchainedcrypto.com/ledger-says-yotpo-breach-reached-some-customer-order-records/","Ledger")} y de {A("https://trezor.io/blog/news/data-breach-at-trezor-shipping-partner-skladon","Trezor")}. Con esos datos mandan cartas y correos falsos.',
     f'<b>Trezor One y Model T.</b> En 2020, {A("https://blog.kraken.com/product/security/kraken-identifies-critical-flaw-in-trezor-hardware-wallets","Kraken demostró")} que con el aparato en la mano se le podía sacar la clave. Son los modelos viejos.')
+ AVISO
+ H("Cómo comprarla sin caer en una estafa", "comprar")
+ ol("<b>Cómprala en la página del fabricante.</b> Escribe tú la dirección, sin entrar por anuncios. Evita los revendedores, las usadas y las gangas: las del chip espía se conseguían casi a mitad de precio.",
     "<b>Si ya trae las palabras escritas, no la uses.</b> Las tiene que generar el aparato delante de ti.",
     "<b>Haz la comprobación de autenticidad</b> que explica el fabricante. Sirve, pero no lo detecta todo: el chip espía de 2026 no cambiaba nada de lo que se comprueba.",
     f'<b>Descarga la aplicación desde la página oficial.</b> En 2026 un músico contó que perdió 5,9 bitcoins por {A("https://www.theblock.co/news/regulation/2026-04-12-g-love-loses-btc-fake-ledger-397155","una aplicación falsa de Ledger en la App Store")}.',
     "<b>Tus palabras solo se escriben en el aparato.</b> Nunca en el teléfono, en la computadora ni en una página.",
     "<b>Nadie te las va a pedir.</b> Ni por correo, ni por carta, ni por teléfono, aunque sepan tu nombre y qué modelo compraste.")
+ H("La «palabra 25» y las varias firmas", "avanzado")
+ p("A muchas billeteras les puedes añadir una frase secreta tuya, que llaman palabra 25 o <i>passphrase</i>. Esa frase abre otra billetera, que empieza vacía. Lo que ya tenías sigue en la primera, sin esa protección, hasta que lo muevas.", "Si alguien encuentra tus palabras, sin la frase no llega a lo que guardaste en la segunda. Pero si la olvidas o la escribes con una letra distinta, tú tampoco. Antes de mandarle dinero, comprueba que puedes cerrarla, volver a abrirla y ver la misma dirección. Guarda la frase exacta aparte.",
    "También se pueden usar varias claves, por ejemplo tres, y pedir dos para mover los fondos. Sirve para cantidades grandes o para repartir el control en una familia. Es más seguro frente a un robo y más fácil de enredar, así que no es para empezar.")
+ H("Quién no la necesita todavía", "quien-no")
+ p("Si tienes el equivalente a lo que llevarías en el bolsillo, una billetera en el teléfono es suficiente. Para decidir, piensa cuánto guardas, cada cuánto lo mueves y si tienes dónde conservar una copia de las palabras.")
+ f'<p class="fuentes">Más fuentes: {A("https://shop.ledger.com/pages/hardware-wallets-comparison","modelos de Ledger")} · {A("https://www.ledger.com/academy/topics/ledgersolutions/is-ledger-open-source","qué partes de Ledger son abiertas")} · {A("https://trezor.io/compare","modelos de Trezor")} · {A("https://trezor.io/learn/supported-assets/bitcoin/bitcoin-only-firmware-on-trezor","Trezor solo Bitcoin")} · {A("https://blog.coinkite.com/coldcard-postmortem-published/","informe de COLDCARD")} · {A("https://www.ledger.com/academy/topics/ledgersolutions/best-practices-to-securely-buy-ledger-signer","cómo comprar, según Ledger")} · {A("https://trezor.io/learn/security-privacy/personal-security-standards/scams-and-phishing","estafas, según Trezor")}.</p>')

semilla = (letrero("capsula", "Letrero de neón con la forma de una cápsula de acero con tapa de rosca")
+ p("Cuando estrenas una billetera, te da una lista de palabras. Quien tenga esa lista puede llevarse tus bitcoins sin tener el aparato ni saber tu PIN. Y si se te daña la billetera, es lo que te deja recuperarlos.",
    "Por eso hay que cuidarla de dos cosas a la vez: de que alguien la encuentre y de que se destruya.")
+ H("Papel o acero", "papel-o-acero")
+ p("El papel sirve para empezar. Pero se quema, se moja y la tinta se borra con los años.",
    "Por eso existen piezas de acero inoxidable, que resisten mejor el fuego y el agua. Vienen en forma de placa o de cápsula, como una cápsula del tiempo. Muchas cuestan entre 60 y 150 dólares.",
    f'Un cuarto en llamas {A("https://www.nist.gov/el/fire-research-division-73300/firegov-fire-service/fire-dynamics","puede llegar a unos 1.000 °C")}. El acero inoxidable de estas piezas {A("https://bssa.org.uk/bssa_articles/melting-temperature-range-for-stainless-steels/","se funde por encima de los 1.370 °C")}. Pero no basta con que no se derrita. Si la pieza se dobla y se le caen las letras, perdiste las palabras igual.')
+ letrero("placa", "Letrero de neón con la forma de una placa metálica con doce casillas")
+ H("Qué tipo aguanta más", "que-tipo")
+ p(f'Jameson Lopp, cofundador de Casa, una empresa de custodia, lleva años probándolas: las quema con un soplete a 1.093 °C, las mete en ácido y las aplasta con una prensa. {A("https://jlopp.github.io/metal-bitcoin-storage-reviews/","Ha probado 75")}. La A es la mejor nota.')
+ tabla("Resultados de las pruebas de Jameson Lopp", ["Tipo", "Ejemplo", "Fuego", "Corrosión", "Prensa"],
   ["Placa que se marca con puntos", "Blockplate, Steelwallet, Seedplate", "A", "A", "A"],
   ["Placa con letras a golpe de martillo", "Coldbit Steel", "A", "A", "A"],
   ["Placa de titanio", "Cryptotag Zeus", "A", "A", "A"],
   ["Cápsula con letras sueltas", "Cryptosteel Capsule", "A", "A", "B"],
   ["Arandelas en un tornillo, hecha en casa", "SAFU Ninja", "A", "A", "B"],
   ["Letras sueltas en rieles", "Billfodl", "C", "A", "D"], clase="justa notas-l")
+ p("Su conclusión es que mientras menos piezas tenga, mejor. También avisa que no uses ninguna en la que el fabricante pueda llegar a conocer tus palabras. La de Trezor, Keep Metal, es una placa de puntos, pero no está en su lista.",
    "Tampoco aquí ganamos nada si compras una.")
+ H("Cómo grabarlas", "como-grabarlas")
+ ul("Hazlo tú, en un lugar sin cámaras. Nunca mandes a grabar tus palabras a un taller ni las escribas en una página para que te hagan la placa.",
     "Pon el número de cada palabra. El orden importa.",
     f'Escríbelas enteras si caben. Si tu billetera usa la lista estándar en inglés, que se llama BIP39, {A("https://github.com/bitcoin/bips/blob/master/bip-0039.mediawiki","bastan las cuatro primeras letras")} de cada una, y si la palabra es más corta va completa. En otros formatos no la abrevies, salvo que el fabricante diga que se puede. Abreviarlas tampoco las esconde: quien las encuentre las puede completar.',
     "Antes de comprar, mira que la pieza sirva para tu formato. Las Trezor nuevas usan 20 palabras, y algunas placas llevan números en vez de letras.",
     "Practica antes en una pieza que te sobre y revisa que se lea bien.")
+ letrero("cajafuerte", "Letrero de neón con la forma de una caja fuerte")
+ H("Dónde guardarlas", "donde")
+ ul("<b>Dos copias en dos lugares.</b> Si están juntas, el mismo incendio se lleva las dos. Más de dos ya es darle más oportunidades a un ladrón.",
     "<b>Lejos del aparato.</b> Si alguien encuentra los dos juntos, no le falta nada.",
     f'<b>En un banco,</b> la caja de seguridad protege bien de un robo en casa, pero dependes de su horario. En Estados Unidos, {A("https://www.fdic.gov/resources/deposit-insurance/financial-products-not-insured","la FDIC no asegura lo que hay adentro")}.',
     "<b>No tan escondidas que ni tú las encuentres.</b> Que otra persona de confianza sepa dónde buscar.")
+ H("Lo que no se hace", "lo-que-no")
+ ul("Tomarles una foto, aunque la borres después.", "Guardarlas en la nube, en el correo, en una nota del teléfono o en un gestor de contraseñas.", "Imprimirlas. La impresora puede guardar una copia.", "Escribirlas en una página o en una aplicación «para comprobarlas».", "Contarle a la gente que las tienes en tu casa.")
+ H("¿Y si las parto en dos mitades?", "mitades")
+ p(f'No conviene. Si pierdes una mitad, ese respaldo ya no sirve. Y quien encuentre la otra tiene {A("https://blog.lopp.net/how-to-back-up-a-seed-phrase/","mucho más fácil adivinar el resto")}.',
    f'Si quieres repartirlas, usa un método hecho para eso. Las Trezor nuevas pueden crear, por ejemplo, tres listas y {A("https://trezor.io/guides/backups-recovery/advanced-wallets/multi-share-backup-on-trezor","pedir dos cualquiera para recuperar")}. Con una sola no se puede hacer nada. Si antes tenías una lista completa, esa sigue abriendo todo.')
+ H("Comprueba que sirven", "comprobar")
+ p("Hazlo antes de meter dinero, y otra vez de vez en cuando. Se hace en el propio aparato, sin borrar nada:")
+ ul(f'<b>Ledger:</b> instala la aplicación {A("https://github.com/LedgerHQ/app-recovery-check","Recovery Check")} y escribe las palabras en el aparato.',
     f'<b>Trezor Safe:</b> en Trezor Suite, entra a los ajustes del dispositivo, busca {A("https://trezor.io/guides/backups-recovery/general-standards/check-backup-on-trezor-safe-3","Check backup")} y escribe las palabras en el aparato. Si tienes la vieja Model One, usa la comprobación {A("https://trezor.io/guides/backups-recovery/general-standards/advanced-recovery-on-model-one","avanzada")}, para no escribirlas en la computadora.',
     f'<b>BitBox:</b> en los ajustes del aparato, {A("https://support.bitbox.swiss/recovery-words-seed/how-to-view-recovery-words-seed-on-bitbox02","Show recovery words")} te las muestra para compararlas.')
+ p("Esto no comprueba la frase secreta. Si usas una, revisa aparte que puedes volver a abrir esa billetera. Y nunca borres una que tenga fondos para hacer la prueba.")
+ H("Que tu familia las pueda encontrar", "familia")
+ p("Si te pasa algo y nadie sabe que existen, esos bitcoins se quedan ahí para siempre. Deja una carta que diga que tienes Bitcoin, qué billetera usas, dónde están las palabras y a quién pedirle ayuda. En la carta no van las palabras ni la frase secreta.",
    "Repasen los pasos juntos al menos una vez, y cambia la carta si mueves algo de lugar.")
+ H("Le pasó a alguien", "le-paso-a-alguien")
+ p(f'Mark Frauenfelder tenía 7,4 bitcoins. Anotó las 24 palabras y el PIN en un papel naranja y lo dejó en un cajón. Pensaba grabarlas en metal. {A("https://www.wired.com/story/i-forgot-my-pin-an-epic-tale-of-losing-dollar30000-in-bitcoin/","Según contó en WIRED")}, antes de hacerlo hubo una limpieza en la casa y el papel terminó en la basura. No recordaba el PIN. Pasó meses sin poder entrar, hasta que consiguió ayuda para sacarle la clave a su Trezor, que era de las viejas. Tuvo suerte.')
+ f'<p class="fuentes">Más fuentes: {A("https://jlopp.github.io/metal-bitcoin-storage-reviews/how","cómo hace las pruebas Lopp")} · {A("https://support.bitbox.swiss/en_US/store-recovery-words-securely","cómo guardarlas, según BitBox")} · {A("https://support.bitbox.swiss/en_US/prepare-bitcoins-for-your-heirs","la herencia, según BitBox")} · {A("https://trezor.io/learn/security-privacy/personal-security-standards/understanding-trezor-wallet-backups-12-20-or-24-words","12, 20 o 24 palabras, según Trezor")} · {A("https://github.com/satoshilabs/slips/blob/master/slip-0039.md","el método de las partes, SLIP39")}.</p>')

TEXTO = {"guardar": guardar, "frias": frias, "semilla": semilla}
