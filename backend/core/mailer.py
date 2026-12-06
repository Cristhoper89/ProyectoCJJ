import smtplib
from datetime import datetime
from email.mime.image import MIMEImage
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from html import escape
from pathlib import Path

from core.config import settings

# Configuración de la cuenta de Gmail
GMAIL_USER = settings.GMAIL_USER
GMAIL_PASS = settings.GMAIL_PASS
GMAIL_USER = settings.GMAIL_USER
GMAIL_PASS = settings.GMAIL_PASS

# Logo real del software (se incrusta en el correo como imagen adjunta)
# Primero se busca dentro del backend (funciona también en Docker);
# si no está, se usa el logo del frontend.
LOGO_CID = "logo-lacabana"
_RUTAS_LOGO = (
    Path(__file__).resolve().parent / "assets" / "logo.png",
    Path(__file__).resolve().parents[2] / "frontend" / "static" / "img" / "logo.png",
)
LOGO_RUTA = next((ruta for ruta in _RUTAS_LOGO if ruta.is_file()), _RUTAS_LOGO[0])


# Logo del encabezado: usa la imagen real; si no existe, deja el monograma LC
def _marca_html() -> str:
    if LOGO_RUTA.is_file():
        return (
            f'<img src="cid:{LOGO_CID}" alt="La Cabaña" width="180" '
            'style="display:block; width:180px; max-width:180px; height:auto; '
            'border:0; outline:none; text-decoration:none;">'
        )

    return (
        '<table role="presentation" cellpadding="0" cellspacing="0" border="0"><tr>'
        '<td align="center" width="58" height="58" style="width:58px; height:58px; '
        'background-color:#1D1A17; border:1px solid #D8A85B; border-radius:50%; '
        "color:#D8A85B; font-family:'Manrope', Arial, sans-serif; font-size:19px; "
        'font-weight:700; letter-spacing:1px; line-height:58px; text-align:center;">LC</td>'
        '</tr></table>'
        '<div style="margin-top:16px; font-family:\'Manrope\', Arial, sans-serif; '
        'font-size:19px; font-weight:700; letter-spacing:7px; text-transform:uppercase; '
        'color:#F5F5F5;">La Cabaña</div>'
    )


# Plantilla visual compartida por los correos de código
# (mismos colores, tipografía y estilo del sistema)
def _plantilla_correo_codigo(titulo: str, mensaje: str, etiqueta: str, codigo: str, nota: str, resumen: str) -> str:
    anio = datetime.now().year

    return f"""<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <meta name="color-scheme" content="dark">
    <meta name="supported-color-schemes" content="dark">
    <title>La Cabaña</title>
</head>
<body style="margin:0; padding:0; background-color:#15120F;">

    <!-- Texto de vista previa en la bandeja de entrada -->
    <div style="display:none; max-height:0; overflow:hidden; mso-hide:all;">{resumen}</div>

    <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="background-color:#15120F;">
        <tr>
            <td align="center" style="padding:44px 14px;">

                <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="width:100%; max-width:540px; background-color:#32281F; border:1px solid #45382E; border-radius:18px;">

                    <!-- Barra superior dorada -->
                    <tr>
                        <td style="height:5px; background-color:#D8A85B; border-radius:18px 18px 0 0; font-size:0; line-height:0;">&nbsp;</td>
                    </tr>

                    <!-- Encabezado / Marca -->
                    <tr>
                        <td align="center" style="padding:36px 40px 0 40px;">
                            {_marca_html()}
                            <div style="margin-top:14px; font-family:'Manrope', Arial, sans-serif; font-size:10px; font-weight:600; letter-spacing:3px; text-transform:uppercase; color:#9C9287;">Sistema de Gestión</div>
                            <div style="width:46px; height:2px; background-color:#D8A85B; margin:24px auto 0 auto; font-size:0; line-height:0;">&nbsp;</div>
                        </td>
                    </tr>

                    <!-- Título y mensaje -->
                    <tr>
                        <td align="center" style="padding:24px 40px 0 40px;">
                            <h1 style="margin:0; font-family:'Manrope', Arial, sans-serif; font-size:25px; line-height:32px; font-weight:700; color:#F5F5F5;">{titulo}</h1>
                            <p style="margin:14px 0 0 0; font-family:'Manrope', Arial, sans-serif; font-size:15px; line-height:24px; color:#B8B1A8;">{mensaje}</p>
                        </td>
                    </tr>

                    <!-- Código -->
                    <tr>
                        <td align="center" style="padding:26px 40px 0 40px;">
                            <div style="font-family:'Manrope', Arial, sans-serif; font-size:10px; font-weight:700; letter-spacing:2.5px; text-transform:uppercase; color:#9C9287;">{etiqueta}</div>
                            <table role="presentation" cellpadding="0" cellspacing="0" border="0" align="center" style="margin-top:12px;">
                                <tr>
                                    <td align="center" style="background-color:#1D1A17; border:1px solid #D8A85B; border-radius:14px; padding:18px 34px; font-family:'Courier New', Courier, monospace; font-size:34px; line-height:40px; font-weight:700; letter-spacing:10px; text-indent:10px; color:#D8A85B;">{codigo}</td>
                                </tr>
                            </table>
                        </td>
                    </tr>

                    <!-- Aviso -->
                    <tr>
                        <td style="padding:30px 32px 0 32px;">
                            <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="background-color:#2D2620; border:1px solid #45382E; border-radius:12px;">
                                <tr>
                                    <td align="center" style="padding:14px 18px; font-family:'Manrope', Arial, sans-serif; font-size:12px; line-height:19px; color:#9C9287;">{nota}</td>
                                </tr>
                            </table>
                        </td>
                    </tr>

                    <!-- Pie -->
                    <tr>
                        <td align="center" style="padding:28px 40px 32px 40px;">
                            <div style="height:1px; background-color:#45382E; font-size:0; line-height:0;">&nbsp;</div>
                            <div style="padding-top:18px; font-family:'Manrope', Arial, sans-serif; font-size:11px; line-height:18px; color:#6B5A48;">© {anio} La Cabaña · Mensaje automático, por favor no respondas a este correo.</div>
                        </td>
                    </tr>

                </table>

            </td>
        </tr>
    </table>

</body>
</html>"""


# Crear el mensaje con sus versiones de texto y HTML, e incrustar el logo
def _crear_mensaje(asunto: str, correo_destino: str, html_content: str, texto_content: str) -> MIMEMultipart:
    msg = MIMEMultipart("related")
    msg["Subject"] = asunto
    msg["From"] = f"LaCabaña <{GMAIL_USER}>"
    msg["To"] = correo_destino

    alternativa = MIMEMultipart("alternative")
    alternativa.attach(MIMEText(texto_content, "plain", "utf-8"))
    alternativa.attach(MIMEText(html_content, "html", "utf-8"))
    msg.attach(alternativa)

    # El logo viaja dentro del correo (cid), así Gmail lo muestra sin internet
    if LOGO_RUTA.is_file():
        with open(LOGO_RUTA, "rb") as archivo_logo:
            logo = MIMEImage(archivo_logo.read(), _subtype="png")
        logo.add_header("Content-ID", f"<{LOGO_CID}>")
        logo.add_header("Content-Disposition", "inline", filename="logo-lacabana.png")
        msg.attach(logo)

    return msg


# Enviar correo de recuperación de contraseña
def enviar_correo_recuperacion(correo_destino: str, codigo: str):
    html_content = _plantilla_correo_codigo(
        titulo="Recupera tu contraseña",
        mensaje="Has solicitado restablecer tu contraseña.",
        etiqueta="Código de verificación",
        codigo=codigo,
        nota="Si no solicitaste este cambio, ignora este mensaje.",
        resumen="Tu código de recuperación de contraseña está listo.",
    )

    texto_content = (
        "La Cabaña\n\n"
        "Recupera tu contraseña\n\n"
        "Has solicitado restablecer tu contraseña.\n\n"
        f"Tu código de verificación es: {codigo}\n\n"
        "Si no solicitaste este cambio, ignora este mensaje."
    )

    # Armar el correo con texto, HTML y logo incrustado
    msg = _crear_mensaje(
        "Código de Recuperación de Contraseña - LaCabaña",
        correo_destino,
        html_content,
        texto_content,
    )

    try:
        # Enviar el correo mediante SMTP de Gmail
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(GMAIL_USER, GMAIL_PASS)
            server.sendmail(GMAIL_USER, correo_destino, msg.as_string())
        return True

    # Manejar errores durante el envío
    except Exception as e:
        print(f"Error al enviar correo: {e}")
        return False


# Enviar correo de desbloqueo de cuenta
def enviar_correo_desbloqueo(correo_destino: str, codigo: str):
    html_content = _plantilla_correo_codigo(
        titulo="Desbloquea tu cuenta",
        mensaje="Has solicitado desbloquear tu cuenta.",
        etiqueta="Código de desbloqueo",
        codigo=codigo,
        nota="Si no solicitaste este desbloqueo, ignora este mensaje.",
        resumen="Tu código de desbloqueo de cuenta está listo.",
    )

    texto_content = (
        "La Cabaña\n\n"
        "Desbloquea tu cuenta\n\n"
        "Has solicitado desbloquear tu cuenta.\n\n"
        f"Tu código de desbloqueo es: {codigo}\n\n"
        "Si no solicitaste este desbloqueo, ignora este mensaje."
    )

    # Armar el correo con texto, HTML y logo incrustado
    msg = _crear_mensaje(
        "Código de Desbloqueo de Cuenta - LaCabaña",
        correo_destino,
        html_content,
        texto_content,
    )

    try:
        # Enviar el correo mediante SMTP de Gmail
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(GMAIL_USER, GMAIL_PASS)
            server.sendmail(GMAIL_USER, correo_destino, msg.as_string())
        return True

    except Exception as e:
        print(f"Error al enviar correo: {e}")
        return False


# Plantilla visual del correo de alerta de inventario
def _plantilla_correo_alerta_stock(productos: list[dict]) -> str:
    anio = datetime.now().year
    total = len(productos)
    plural = "s" if total != 1 else ""

    filas = []
    for indice, producto in enumerate(productos):
        nombre = escape(str(producto.get("nombre") or "Producto"))
        cantidad = int(producto.get("cantidad") or 0)
        minimo = int(producto.get("stock_minimo") or 0)

        if cantidad <= 0:
            color_estado = "#FF6B5B"
            estado = "Sin stock"
        elif cantidad <= minimo:
            color_estado = "#D8A85B"
            estado = "Stock bajo"
        else:
            color_estado = "#2ECC71"
            estado = "Disponible"

        borde = "" if indice == total - 1 else " border-bottom:1px solid #45382E;"

        filas.append(
            "<tr>"
            f'<td style="padding:14px 16px;{borde} font-family:\'Manrope\', Arial, sans-serif; font-size:14px; line-height:20px; font-weight:600; color:#F5F5F5;">'
            f"{nombre}"
            f'<div style="margin-top:3px; font-size:10px; line-height:14px; font-weight:700; letter-spacing:1.5px; text-transform:uppercase; color:{color_estado};">{estado}</div>'
            "</td>"
            f'<td align="center" style="padding:14px 10px;{borde} font-family:\'Manrope\', Arial, sans-serif; font-size:17px; line-height:20px; font-weight:700; color:{color_estado};">{cantidad}</td>'
            f'<td align="center" style="padding:14px 16px 14px 10px;{borde} font-family:\'Manrope\', Arial, sans-serif; font-size:14px; line-height:20px; color:#B8B1A8;">{minimo}</td>'
            "</tr>"
        )

    filas_html = "".join(filas)
    resumen = f"{total} producto{plural} con stock bajo en La Cabaña."

    return f"""<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <meta name="color-scheme" content="dark">
    <meta name="supported-color-schemes" content="dark">
    <title>La Cabaña</title>
</head>
<body style="margin:0; padding:0; background-color:#15120F;">

    <!-- Texto de vista previa en la bandeja de entrada -->
    <div style="display:none; max-height:0; overflow:hidden; mso-hide:all;">{resumen}</div>

    <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="background-color:#15120F;">
        <tr>
            <td align="center" style="padding:44px 14px;">

                <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="width:100%; max-width:540px; background-color:#32281F; border:1px solid #45382E; border-radius:18px;">

                    <!-- Barra superior dorada -->
                    <tr>
                        <td style="height:5px; background-color:#D8A85B; border-radius:18px 18px 0 0; font-size:0; line-height:0;">&nbsp;</td>
                    </tr>

                    <!-- Encabezado / Marca -->
                    <tr>
                        <td align="center" style="padding:36px 40px 0 40px;">
                            {_marca_html()}
                            <div style="margin-top:14px; font-family:'Manrope', Arial, sans-serif; font-size:10px; font-weight:600; letter-spacing:3px; text-transform:uppercase; color:#9C9287;">Sistema de Gestión</div>
                            <div style="width:46px; height:2px; background-color:#D8A85B; margin:24px auto 0 auto; font-size:0; line-height:0;">&nbsp;</div>
                        </td>
                    </tr>

                    <!-- Título y mensaje -->
                    <tr>
                        <td align="center" style="padding:24px 40px 0 40px;">
                            <h1 style="margin:0; font-family:'Manrope', Arial, sans-serif; font-size:25px; line-height:32px; font-weight:700; color:#F5F5F5;">Alerta de bajo stock</h1>
                            <p style="margin:14px 0 0 0; font-family:'Manrope', Arial, sans-serif; font-size:15px; line-height:24px; color:#B8B1A8;">Los siguientes productos cruzaron su nivel mínimo de inventario.</p>
                            <div style="margin-top:18px; display:inline-block; background-color:#3A2320; border:1px solid #7A3B33; border-radius:999px; padding:8px 16px; font-family:'Manrope', Arial, sans-serif; font-size:10px; font-weight:700; letter-spacing:2px; text-transform:uppercase; color:#FF6B5B;">Inventario · {total} producto{plural}</div>
                        </td>
                    </tr>

                    <!-- Detalle de productos -->
                    <tr>
                        <td style="padding:24px 32px 0 32px;">
                            <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="width:100%; border-collapse:separate; border-spacing:0; background-color:#2D2620; border:1px solid #45382E; border-radius:14px;">
                                <tr>
                                    <td style="padding:12px 16px; background-color:#2A221C; border-bottom:1px solid #45382E; font-family:'Manrope', Arial, sans-serif; font-size:10px; font-weight:700; letter-spacing:1.5px; text-transform:uppercase; color:#9C9287;">Producto</td>
                                    <td align="center" width="80" style="width:80px; padding:12px 10px; background-color:#2A221C; border-bottom:1px solid #45382E; font-family:'Manrope', Arial, sans-serif; font-size:10px; font-weight:700; letter-spacing:1.5px; text-transform:uppercase; color:#9C9287;">Actual</td>
                                    <td align="center" width="80" style="width:80px; padding:12px 16px 12px 10px; background-color:#2A221C; border-bottom:1px solid #45382E; font-family:'Manrope', Arial, sans-serif; font-size:10px; font-weight:700; letter-spacing:1.5px; text-transform:uppercase; color:#9C9287;">Mínimo</td>
                                </tr>
                                {filas_html}
                            </table>
                        </td>
                    </tr>

                    <!-- Aviso -->
                    <tr>
                        <td style="padding:22px 32px 0 32px;">
                            <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="background-color:#2D2620; border:1px solid #45382E; border-radius:12px;">
                                <tr>
                                    <td align="center" style="padding:14px 18px; font-family:'Manrope', Arial, sans-serif; font-size:12px; line-height:19px; color:#9C9287;">Revisa el inventario y registra el reabastecimiento correspondiente.</td>
                                </tr>
                            </table>
                        </td>
                    </tr>

                    <!-- Pie -->
                    <tr>
                        <td align="center" style="padding:28px 40px 32px 40px;">
                            <div style="height:1px; background-color:#45382E; font-size:0; line-height:0;">&nbsp;</div>
                            <div style="padding-top:18px; font-family:'Manrope', Arial, sans-serif; font-size:11px; line-height:18px; color:#6B5A48;">© {anio} La Cabaña · Mensaje automático, por favor no respondas a este correo.</div>
                        </td>
                    </tr>

                </table>

            </td>
        </tr>
    </table>

</body>
</html>"""


def enviar_alerta_bajo_stock(correo_destino: str, productos: list[dict]) -> None:
    if not GMAIL_USER or not GMAIL_PASS:
        raise RuntimeError("Configura GMAIL_USER y GMAIL_PASS para enviar alertas de inventario.")

    html_content = _plantilla_correo_alerta_stock(productos)
    details = "\n".join(
        f"- {producto['nombre']}: quedan {producto['cantidad']} unidades "
        f"(mínimo: {producto['stock_minimo']})."
        for producto in productos
    )
    texto_content = (
        "La Cabaña\n\n"
        "Alerta de bajo stock\n\n"
        "Los siguientes productos cruzaron su nivel mínimo de inventario:\n\n"
        f"{details}\n\n"
        "Revisa el inventario y registra el reabastecimiento correspondiente."
    )

    # Armar el correo con texto, HTML y logo incrustado
    message = _crear_mensaje(
        "Alerta de bajo stock - La Cabaña",
        correo_destino,
        html_content,
        texto_content,
    )

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(GMAIL_USER, GMAIL_PASS)
        server.sendmail(GMAIL_USER, correo_destino, message.as_string())