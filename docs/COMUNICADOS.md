# 📣 Comunicados — Khipus como medio de comunicación (plan, 2026-11-30)

Pedido de Fabrizio: «que pueda hacer lo mismo con WhatsApp o con lo que hay en Composio, no solo informe PDF: texto,
gráficos… si a cada persona que pone dinero le mando un email cada que yo diga, o le programo a un agente para mandarles».

## Ya hecho (2026-11-29)
- Informe en PDF del servidor (`core/report_pdf.py`) con textos, cifras, tablas, gráficos de línea/barras y fuentes.
- «✉️ Enviar por correo» (botón del informe) y herramienta del chat `email_report`: PDF adjunto por TU Gmail (proxy de
  Composio a la API de Gmail). Siempre pendiente → clic + PIN → decisión `connectors.execute` en el libro.

## Hecho (2026-12-04) — fases 1, 3 y 4 (canal: Gmail)
- `core/comms.py`: tablas `comm_lists` (nombre, miembros, consentimiento) y `comm_programs` (qué informar, lista, día
  y hora UTC, estado, próxima/última vuelta y resultado). `core/comms_api.py`: /api/comms/* (todo lo que guarda o
  envía con PIN y policy.change comms.list / comms.program / comms.send — nombres y cantidades, nunca correos).
- Envío: el MISMO PDF por el Gmail del dueño, a sí mismo con la lista en **Bcc**, pie «responde BAJA».
- Chat: `send_to_list` («mándalo a Inversionistas») → pendiente → confirmación con PIN (connectors_api.confirm).
- Agente: hilo propio cada 5 min (`comms.start`), pregunta a Khipu, si hay «cifra no verificada» o error NO envía y lo
  anota en `last_result`. Tope diario COMMS_DAILY_MAX (200). Ventana «📣 Comunicados» (Herramientas → Invertir).
- Falta: WhatsApp (número aparte + plantillas de Meta), baja automática leyendo respuestas «BAJA».

## Fases siguientes (cada una desplegable sola)
1. **Contactos y listas** («Inversionistas», «Socios»): nombre + canal (correo / WhatsApp / Slack) + consentimiento.
   Viven en Postgres por dueño; el chat las usa por nombre («manda esto a mis inversionistas»).
2. **Canales**: Gmail (hecho) → WhatsApp (Composio `whatsapp`, requiere WhatsApp Business) → Slack/Teams/Telegram.
   Mismo contenido adaptado: PDF adjunto en correo; resumen corto + imagen del gráfico en WhatsApp.
3. **Envío a una lista**: una sola confirmación con PIN muestra destinatarios, canal y contenido; cada envío queda en el
   libro; tope por día; enlace para darse de baja.
4. **Agente de comunicados programado** (como los agentes de cartera): «cada lunes 8:00 manda a Inversionistas el
   resumen de la cartera X». Se aprueba UNA vez con PIN (aprobación permanente, revocable); cada envío deja decisión y
   copia; si los datos fallan o hay cifras sin verificar, NO envía y avisa. Reloj: el hilo de agentes (no core/scheduler).
5. **Respuestas**: leer las respuestas de los destinatarios (Gmail/WhatsApp) y resumirlas en Khipus.

## Reglas
- Nunca órdenes de dinero por estos canales. Siempre «Información, no recomendación personalizada».
- Mandar a terceros = dato personal: consentimiento y baja obligatorios.
- Ojo regulatorio: enviar análisis a quienes ponen dinero puede ser «asesoría»; revisar con un abogado antes de escalar.
