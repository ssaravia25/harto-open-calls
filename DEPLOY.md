# Dashboard visible para el cliente · opciones de despliegue

El dashboard es **un solo HTML estático** (`dashboard/index.html`, generado por
`build_dashboard.py` desde `data/calls.json` + `data/sources.json`).
Sin servidor, sin base de datos, sin coste de infraestructura propio:
se puede alojar gratis en cualquiera de estas opciones.

## Opciones (de más simple a más completa)

1. **Cloudflare Pages (recomendada, 0 €)** — hosting estático gratuito con
   ancho de banda generoso, dominio `*.pages.dev` incluido y *deploy hooks*
   (webhook): cada chequeo diario regenera el HTML y un POST al hook
   republica el dashboard. Permite proteger con Cloudflare Access
   (login por email) si se quiere que solo lo vea el cliente.
2. **Netlify (0 € en su plan gratuito)** — igual de simple: drag & drop o
   repo Git, *build hooks* por webhook para republicar tras el chequeo diario.
   Protección con contraseña solo en planes de pago.
3. **Vercel (0 € en plan Hobby)** — también sirve y es lo que Sergio mencionó;
   deploy por Git o CLI y *deploy hooks*. Ojo: el plan Hobby es para uso
   personal/no comercial según sus términos, y la protección con contraseña
   es de pago. Para un dashboard de cliente, Cloudflare/Netlify encajan mejor
   en coste y términos.
4. **GitHub Pages (0 €)** — si los datos ya viven en un repo GitHub de Sergio:
   cada commit del chequeo diario republica solo. Sin webhook extra.
   Todo el repo sería público salvo plan de pago (Pages privado).

## Flujo propuesto

1. Chequeo diario (cron de Muse, ~08:00 Europe/Madrid): revisa las fuentes,
   actualiza `data/calls.json`, regenera `dashboard/index.html`.
2. Publicación: POST al *deploy hook* (webhook) de Cloudflare Pages/Netlify/
   Vercel, o commit si es GitHub Pages. El cliente siempre ve la última versión
   en la misma URL.
3. Aviso a Sergio en el chat de Harto solo con novedades: calls nuevas,
   urgentes (≤48 h) y cierres en ≤14 días.

## Pendiente para desplegar

- Elegir plataforma y cuenta (Sergio): Cloudflare Pages recomendado.
- Decidir visibilidad: URL pública no indexada vs. acceso restringido
  (Cloudflare Access con el email del cliente).
- Al crear el proyecto, guardar el deploy hook como secreto (no en el repo)
  para que el chequeo diario pueda republicar vía webhook.
