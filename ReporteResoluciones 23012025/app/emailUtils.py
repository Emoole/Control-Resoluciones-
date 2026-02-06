# app/email_utils.py
import os
import base64
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail, Attachment, FileContent, FileName, FileType, Disposition
from dotenv import load_dotenv



# Cargar variables del .env al importar el módulo
load_dotenv("config/config.env")

def enviar_reporte_email(destinatarios, asunto, cuerpo, archivo_adjunto, cc=None):
    mensaje = Mail(
        from_email=os.getenv("EMAIL_FROM"),
        to_emails=destinatarios,
        subject=asunto,
        html_content=cuerpo
    )

    # Agregar copia si se envía
    if cc:
        mensaje.cc = cc if isinstance(cc, list) else [cc]

    # Adjuntar archivo
    with open(archivo_adjunto, "rb") as f:
        data = f.read()

    encoded = base64.b64encode(data).decode()

    adjunto = Attachment(
        FileContent(encoded),
        FileName(os.path.basename(archivo_adjunto)),
        FileType("application/excel"),  # o excel, csv, etc.
        Disposition("attachment")
    )

    mensaje.attachment = adjunto

    try:
        sg = SendGridAPIClient(os.getenv("SENDGRID_API_KEY"))
        sg.send(mensaje)
        print("Correo enviado con SendGrid")
        #loggin.info("\n Correo enviado con SendGrid")
    except Exception as e:
        print("Error enviando correo:", e)
        #loggin.exception("Error enviando correo:")
        raise
        