**Criterio de evidencia usado**
- **Evidencia observada (según informe):** 12 proyectos activos en 7 días pidiendo “WhatsApp → Sheets → PDF”, presupuesto USD 150–400, ES/PT. 8 gigs Fiverr de inventario/plantillas a USD 35–60.
- **Hipótesis:** negocios 1–5 personas pierden pedidos en el chat y pagan por un flujo “llave en mano”, no por una plantilla suelta.
- **Dato no verificado:** volumen histórico total, conversión real, límites vigentes de planes gratuitos y tipo de cambio ARS/USD. Ajustar precios en ARS al día de publicación.

---

# 1) MOTOR 1 — Producto Digital 24/7

## Mejora aprobada
Convertir la oportunidad 2.1 en producto 24/7: **“PedidoPro — Pedidos de WhatsApp a Google Sheets + PDF”**.  
Formato: Google Sheets + Apps Script + plantilla PDF + video + guía 1 página + página de venta Canva.  
**No usar para datos clínicos.** Solo administración: pedidos, clientes, catálogo, pagos y entregas.

## Estructura exacta del Google Sheets
Crear 10 pestañas, en este orden:

| Pestaña | Para qué sirve | Columnas / campos exactos |
|---|---|---|
| `00_LEEME` | Instrucciones, licencia y descargo | Versión, fecha, pasos 1-5, licencia, soporte, aviso “no datos clínicos” |
| `01_CONFIG` | Configuración del negocio | Negocio, Moneda, WhatsApp, Email, Logo URL, Prefijo pedido, Estado automatización, Hora corte, Mensaje confirmación |
| `02_CATALOGO` | Productos/servicios | SKU, Producto, Precio, Stock, Activo, Categoría, Notas |
| `03_PEDIDOS` | Registro maestro | ID, Fecha/Hora, Cliente, Teléfono, Dirección, Items, Cantidad, Precio unitario, Total, Estado pedido, Estado pago, Método pago, Link PDF, Notas, Origen |
| `04_CLIENTES` | Base administrativa | Teléfono, Nombre, Dirección, Último pedido, Total histórico, Etiqueta, Consentimiento contacto |
| `05_MENSAJES` | Textos listos | Código, Momento, Texto ES, Texto PT/EN, Activo |
| `06_PDF_ORDEN` | Plantilla de orden | Logo, Negocio, ID pedido, Fecha, Cliente, Detalle, Total, Condiciones, Pie |
| `07_LOG` | Control de automatización | Timestamp, Evento, Pedido ID, Resultado, Error, Reintento |
| `08_DASHBOARD` | KPIs simples | Pedidos hoy, Pendientes, Ventas del día, Ticket promedio, Top 5 productos, Stock bajo |
| `09_SOPORTE` | FAQ y errores comunes | Pregunta, Solución, Link video, Contacto |

**Flujo de 3 pasos:** cliente escribe por WhatsApp → flujo Typebot/ManyChat/Make carga pedido en `03_PEDIDOS` → Apps Script genera PDF desde `06_PDF_ORDEN` y envía confirmación.  
**Aviso:** verificar límites gratuitos vigentes de Typebot/ManyChat/Make/WhatsApp. **Dato no verificado.**

## Páginas Canva para página de venta
6 páginas:
1. **Portada:** “PedidoPro — Pedidos de WhatsApp a Sheets + PDF”.
2. **Antes/después:** chat desordenado vs. pedido ordenado con PDF.
3. **Qué incluye:** Sheet 10 pestañas, script, PDF, mensajes ES/PT, video, guía.
4. **Cómo funciona:** 3 pasos desde el celular.
5. **Precio/CTA:** USD 79 / ARS referencia 79.000.
6. **FAQ/descargo:** no garantiza ventas, no datos clínicos, licencia 1 negocio.

---

## Ficha lista — Español

**Título:** PedidoPro — Pedidos de WhatsApp a Google Sheets + PDF (No-Code)  
**Subtítulo:** Registrá pedidos, generá orden en PDF y confirmá por WhatsApp sin instalar otra app.

**Incluye:**
- Google Sheet con 10 pestañas: configuración, catálogo, pedidos, clientes, mensajes, PDF, log, dashboard y soporte.
- Script/automatización base para generar PDF de orden.
- Plantilla de mensajes ES/PT.
- Video de 10 min y guía de 1 página.
- 7 días de soporte por errores de implementación.

**Para quién:** negocios de 1–5 personas que venden por WhatsApp y quieren ordenar pedidos, stock y confirmaciones.  
**No incluye:** app nativa, ERP, pagos automáticos, campañas masivas/spam, datos clínicos ni garantía de ventas.  
**Requisitos:** cuenta Google, WhatsApp Business, catálogo y una cuenta Typebot/ManyChat/Make según plan gratuito vigente. Verificar límites. **Dato no verificado.**  
**Precio:** USD 79 pago único. Referencia ARS: 79.000, ajustar al tipo de cambio del día. Cotización no verificada.  
**Licencia:** 1 negocio. No reventa.  
**Entrega:** link de copia + video + PDF, automático 24/7.  
**Descargo:** no garantiza resultados financieros. Resultados pasados no garantizan resultados futuros. No usar para datos clínicos; Turnia solo administrativo.

---

## Ficha lista — English

**Title:** PedidoPro — WhatsApp Orders to Google Sheets + PDF (No-Code)  
**Subtitle:** Capture orders, generate a PDF order, and send WhatsApp confirmations without installing another app.

**Includes:**
- Google Sheet with 10 tabs: setup, catalog, orders, customers, messages, PDF, log, dashboard, support.
- Base script/automation to generate order PDFs.
- ES/PT message templates.
- 10-min video + 1-page guide.
- 7 days support for implementation errors.

**Who it’s for:** 1–5 person businesses selling via WhatsApp that need organized orders, stock, and confirmations.  
**Not included:** native app, ERP, automatic payments, mass/spam campaigns, clinical data, or sales guarantees.  
**Requirements:** Google account, WhatsApp Business, catalog, and a Typebot/ManyChat/Make account under the current free plan. Check current limits. **Unverified data.**  
**Price:** USD 79 one-time. ARS reference: 79,000; update using the day’s exchange rate. Exchange rate unverified.  
**License:** 1 business. No resale.  
**Delivery:** copy link + video + PDF, automated 24/7.  
**Disclaimer:** no financial results guaranteed. Past results do not guarantee future results. Do not use for clinical data; Turnia is administrative only.

---

## Checklist de publicación desde el celular
1. Crear el Sheet maestro en Google Sheets app.
2. Duplicar las 6 páginas Canva desde el celular.
3. Grabar demo de 2–3 min con grabador de pantalla: WhatsApp → Sheet → PDF.
4. Subir producto a Gumroad o link de pago simple.
5. Publicar ficha ES/EN.
6. Responder solo consultas reales; no enviar mensajes masivos.

---

# 2) MOTOR 2 — Propuesta Comercial B2B

**Proyecto detectado:** “Automatizar pedidos de WhatsApp a Google Sheets + PDF”.  
**Precio sugerido:** USD 250 fijo. Referencia ARS: 250.000, ajustar al tipo de cambio del día. Cotización no verificada.  
**Plazo:** 48–72 horas hábiles desde accesos, catálogo y aprobación.

## Propuesta completa — Español
**Asunto:** Pedidos de WhatsApp → Google Sheets + PDF | Entrega 48–72h | USD 250

Hola [Nombre]:

Vi tu proyecto **“[título del proyecto]”** y entiendo que necesitás recibir pedidos por WhatsApp, guardarlos en una planilla y generar una orden o confirmación sin depender de un sistema pesado. Trabajo con un flujo no-code: WhatsApp Business + Typebot/ManyChat + Google Sheets + PDF automático. Lo entrego funcionando y documentado, no solo una plantilla.

**Alcance propuesto:**
1. Configurar flujo simple de captura de pedido por WhatsApp: producto, cantidad, datos de entrega y confirmación.
2. Crear o adaptar Google Sheet con pestañas: `CONFIG`, `CATALOGO`, `PEDIDOS`, `CLIENTES`, `MENSAJES`, `PDF_ORDEN`, `LOG`, `DASHBOARD`.
3. Generar PDF de orden automático con logo y datos del pedido.
4. Configurar mensaje de confirmación al cliente y aviso interno al negocio.
5. Entregar video de 5–10 min + guía de 1 página.
6. Incluir 1 ronda de ajustes menores dentro del alcance.
7. Incluir 7 días de soporte por errores de implementación.

**Plazo:** 48–72 horas hábiles desde que recibo accesos, catálogo y aprobación del alcance. Si el cliente demora en entregar materiales, el plazo se corre.

**Precio:** USD 250 fijo. Referencia ARS: 250.000, ajustar al tipo de cambio del día. Cotización no verificada.  
**Forma de pago:** 50% anticipo y 50% contra entrega, o hito único según la plataforma.

**Necesito de tu lado:** número de WhatsApp Business, catálogo con SKU/producto/precio, logo, cuenta Google y decisiones de mensajes.

**No incluye:** app nativa, integración con ERP, pagos automáticos, campañas masivas/spam, datos clínicos ni garantía de ventas.  
**Criterio de aceptación:** pedido de prueba registrado en el Sheet, PDF generado y mensaje de confirmación enviado.

Si te sirve, coordinamos una llamada de 10 min o me compartís el catálogo y arranco.  
Saludos,  
**[Tu nombre]** — Especialista en automatización administrativa con Sheets + WhatsApp.  
Portafolio/caso anónimo: [link]. Resultados pasados no garantizan resultados futuros.

---

## Versión breve — English
**Subject:** WhatsApp orders → Google Sheets + PDF | 48–72h | USD 250

Hi [Name],

I saw your project **“[project title]”**. I build a no-code flow: WhatsApp Business + Typebot/ManyChat + Google Sheets + automatic PDF. You get a working, documented system, not just a template.

**Deliverables:** WhatsApp order capture flow; Google Sheet with `CONFIG`, `CATALOGO`, `PEDIDOS`, `CLIENTES`, `MENSAJES`, `PDF_ORDEN`, `LOG`, `DASHBOARD`; automatic PDF order; customer confirmation and internal alert; 5–10 min video + 1-page guide; 1 minor revision; 7 days support for implementation errors.

**Timeline:** 48–72 business hours after access, catalog, and scope approval.  
**Price:** USD 250 fixed. ARS reference: 250,000; update using the day’s exchange rate. Exchange rate unverified.  
**Payment:** 50% upfront, 50% on delivery, or one milestone per platform.

**Client provides:** WhatsApp Business number, catalog, logo, Google account, message decisions.  
**Not included:** native app, ERP, automatic payments, mass/spam campaigns, clinical data, or sales guarantees.  
**Acceptance test:** test order saved in Sheet, PDF generated, confirmation message sent.

If useful, we can do a 10-min call or you can share the catalog and I’ll start.  
Best,  
**[Your name]** — Administrative automation with Sheets + WhatsApp.  
Portfolio/anonymous case: [link]. Past results do not guarantee future results.

---

## Uso correcto en plataformas
- **Workana/Upwork/Freelancer:** copiar y adaptar solo en proyectos publicados que pidan esto.
- **LinkedIn:** usar solo si la persona publicó la necesidad o te contactó primero. **No enviar en frío ni hacer spam.**
- **No prometer** “30% menos pedidos perdidos” ni ventas garantizadas. El caso anónimo se muestra como referencia, no como garantía.
- **No guardar datos clínicos** en Turnia ni en el Sheet. Si el cliente es clínica, limitar a administración: turnos, pagos, recordatorios administrativos.