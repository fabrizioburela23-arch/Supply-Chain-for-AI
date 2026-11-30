# 📣 Comunicados — Khipus como medio de comunicación (plan, 2026-11-30)

Pedido de Fabrizio: «que pueda hacer lo mismo con WhatsApp o con lo que hay en Composio, no solo informe PDF: texto,
gráficos… si a cada persona que pone dinero le mando un email cada que yo diga, o le programo a un agente para mandarles».

## Ya hecho (2026-11-29)
- Informe en PDF del servidor (`core/report_pdf.py`) con textos, cifras, tablas, gráficos de línea/barras y fuentes.
- «✉️ Enviar por correo» (botón del informe) y herramienta del chat `email_report`: PDF adjunto por TU Gmail (proxy de
  Composio a la API de Gmail). Siempre pendiente → clic + PIN → decisión `connectors.execute` en el libro.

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
