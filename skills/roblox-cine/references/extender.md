# Extender: extra.js y piezas nuevas

Antes de programar, revisa `ropero.md` (prendas, `trazo`, `pieza`) y `lugares.md` (`cosas`, `formas`): casi todo sale de ahí sin código.

`extra.js` va en la carpeta del proyecto y se carga solo. Sirve para lo que `historia.json` no alcanza a decir. Prueba siempre con `E cuadros <proyecto> --planos <id> --por 5`.

## Un plano con algo especial

```js
window.EXTRA = {
  abrazo: {
    // una vez, al armar el plano: crea objetos y devuélvelos
    armar(vivo, ctx) {
      const k = EST.Kit(4), g = new THREE.Group();
      k.esf(0.06, "#ff5a7a", 0, 0, 0, { rug: 0.3 }); k.fin(g); vivo.add(g);
      return { bola: g };
    },
    // en cada instante. t = segundos dentro del plano. Corre después de la actuación automática
    acto(t, ctx, tt) {
      const { sofi } = ctx.personas;                        // personajes por su nombre
      EST.brazo(sofi, "L", { U: [-0.1, -0.5, 0.8], D: [0.3, 0.2, 0.9], Y: [0, 1, 0] });
      ctx.dat.bola.position.set(0.2, 1 + 0.1 * Math.sin(t * 3), 0.6);
    },
    // cambia la cámara ya calculada: { pos, mira, fov, lente, foco }
    camara(t, c, ctx) { c.pos[0] += 0.2 * Math.sin(t); return c; }
  }
};
```

Usa solo `t` y `tt` para animar, nunca `Date.now()` ni `Math.random()`: cada cuadro se dibuja por separado y tiene que salir igual. Para azar fijo, `EST.azar(semilla)`.

Medidas: metros. Una persona mide 1.46 m; la cara está a 1.2 m. La cámara mira desde +z hacia −z. El derecho del personaje queda a la derecha de la pantalla cuando mira a la cámara.

## Control fino de un personaje

- `c.pose({ armL, armR, legL, legR, head, chest, lean, bob, noGround })`. Brazos: `[adelante(−)/atrás(+), giro, abrir(+), codo]`. Piernas igual, con rodilla. Cabeza y pecho: `[abajo(+), lado, inclinar]`.
- `EST.brazo(c, "R"|"L", { U, D, N | Y })`: apunta el brazo (`U`), el antebrazo (`D`), la palma (`N`) o el mango del objeto (`Y`). El codo se acomoda solo para que la muñeca no quede torcida.
- `EST.alcanza(c, "R"|"L", punto, { polo, palma, k })`: lleva la mano a un punto del mundo (`THREE.Vector3`); hombro y codo se acomodan solos. `polo` hacia dónde apunta el codo, `k` de 0 a 1 mezcla con la pose. Mide desde el hombro: alcanza 0.36 m en un adulto.
- `EST.GESTO.miGesto = ({ F, S }) => ({ R: [x, y, z, polo], L: [...] })`: manos apoyadas en el propio cuerpo. `F` es hasta dónde llega la ropa por delante y `S` por el costado, así sale bien con camiseta o abrigo. `EST.CONTACTO` hace lo mismo entre dos personas. Están en `motor/contacto.js`.
- **Choques:** el motor ensaya el plano y corrige solo. Una malla suelta que no deba empujar a nadie (una capa, un moño): `malla.userData.suelta = 1`.
- **Caminar:** `RBX.P.walk(t, v)` y `RBX.P.run(t, v)`, con `v` en unidades por segundo (m/s ÷ 0.28 ÷ escala). El pie que pisa queda fijo en el suelo. No muevas a nadie sin caminar: se ve como estatua. Para una criatura propia de dos piernas usa `RBX.P.paso(fase, { L, D, H, m, p, h })`: da el ángulo de cadera y rodilla de cada pierna (la otra va en `fase + 0.5`). `L` medio paso, `D` parte del ciclo que pisa (0.62), `H` cuánto levanta el pie, `m` y `p` largo de muslo y pierna, `h` alto de la cadera (un poco menos que `m + p`). El cuerpo avanza `2·L/D` por ciclo. Con tobillo, `punta: 0, talon: 0` y gira el pie `-(cadera + rodilla)`.
- `RBX.mixPose(a, b, 0..1)` mezcla poses. `c.setExpression("smile")`, `c.setBlink(true)`, `c.llorar(1, tt)`, `c.mojar(1, tt)`.
- Dónde quedó algo en el mundo: `c.neck.getWorldPosition(new THREE.Vector3())`; sirve `neck`, `chest`, `body`, `handL`, `handR`, `kneeL`. Para que una pieza del Kit brille: `{ emi: 3 }`. Una malla suelta que brilla: `new THREE.MeshBasicMaterial({ color: new THREE.Color(4, 4, 5) })`; valores sobre 1 dan resplandor.
- Perro: `ctx.animales.canela.pr.pose({ fase, amp, galope, cabeza, cola, orejas, sentado, echado, triste, lengua })`.

## Piezas nuevas

`EST.Kit(n)` construye con color y material por pieza: `caja(ancho, alto, fondo, color, x, y, z, {r, rug, t})`, `cil`, `esf`, `cono`, `tubo(puntos, radio, color)`, `torno(perfil, color)`, `img(ancho, alto, dibujar, x, y, z, giro)`, `txt`, y al final `fin(grupo)`. Materiales `t`: `tela, punto, cuero, madera, metal, concreto, hoja, corteza`. Correas, hebillas, placas y bufandas: `EST.CORREA`.

- **Accesorio:** `EST.ACC.miGorro = (c, o) => { … c.neck.add(grupo) }`. Unidades de la cabeza: centro en y 0.68, radio 0.70, tope 1.34 (1 unidad = 0.28 m).
- **Objeto que se agarra:** copia uno parecido de `motor/manos.js` (`rosa` si es de mango, `vaso` si es redondo) y agrega su garra en `GAR`.
- **Prenda con opciones:** en `motor/ropero.js`, `prenda("nombre", "qué es", { color: "#...", ... }, (c, o) => { ... })`. La validación y el catálogo la conocen solos. `manto()` hace telas con forro y orilla; con `c`, la tela sigue a las piernas. Estampado nuevo: `E.PATRON`; símbolo: `E.SIMBOLO` en `motor/telas.js`. Peinado: `RBX.PELOS` en `motor/pelos.js`. Expresión: `E.CARA` en `motor/caras.js` y su postura en `EMO`, en `motor/historia.js`. Mueble: `E.MUEBLE` en `motor/muebles.js`.
- **Personaje:** `REPARTO.miPersonaje = { … }`, igual que en `motor/reparto.js`.
- **Lugar:** `EST.LUGARES.miLugar = (g, op) => { …; return { luz: { base: "atardecer" } } }`. Mira uno parecido en `motor/lugares1.js` a `lugares3.js`. Si el suelo no es plano, devuelve `alt: (x, z) => altura`.
- **Detalles del suelo:** `EST.DETALLES.miLugar = (g, op, info) => { … }` en `motor/detalles.js`.
- **Escenario:** `ESCENARIOS["mi-lugar-de-noche"] = { lugar, op, luz, cam, marca: [0, 0.3] }`.

Si la pieza sirve para otros videos, pásala a su archivo en `motor/`. El catálogo se actualiza solo.

## Un guion totalmente a mano

`node scripts/render.mjs video mi-guion.js` acepta un archivo que defina `window.GUION = { fps, planos }`. Solo para casos muy raros: se pierde el director automático, el sonido y la revisión.
