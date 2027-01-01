---
title: "Seguridad"
description: "Cómo protegen sus datos Gotha y Luft en el navegador y en un Mac, qué depende de usted y cómo avisar a Koroleva Lab de un problema de seguridad."
lead: "Su copia de Gotha o de Luft es solo suya. En el navegador está en nuestro servidor, detrás de su inicio de sesión; en un Mac, en su propia computadora."
short: "Cómo están protegidos sus datos y cómo avisar de una vulnerabilidad."
group: "Trust"
order: 2
updated: "2027-01-01"
---

## En el navegador

- **Una copia para cada persona.** La suya tiene contenedor, base de datos, archivos y claves propios. Ninguna copia recibe respuesta de otra.
- **Una puerta vigilada.** Toda petición pasa primero por el inicio de sesión. Una contraseña tiene al menos 8 caracteres, con letras y números, y guardamos solo su huella. Detrás de ella puede haber además un código que genera su teléfono.
- **Usted se entera.** Le escribimos cuando alguien inicia sesión desde un navegador nuevo, cuando cambia su contraseña y cuando a la contraseña correcta le siguen varios códigos equivocados.
- **Cifrado.** Su navegador y el servidor se comunican por https. La copia de seguridad diaria del servidor está cifrada, y su clave se guarda en otro lugar.
- **Cuándo la abrimos.** Solo si usted nos pide ayuda con algo que hay en ella o si una ley nos obliga. Lo que vemos de ella sin abrirla se explica en la página de [privacidad](/es/privacy/).

## En un Mac

- **Locales.** Ambos programas responden solo en la dirección de su propia computadora. Rechazan las peticiones que vienen de otros sitios web.
- **Discretos.** Ninguno de los dos nos comunica nada.

## En ambos casos

- **Prudentes con la web.** Gotha abre solo direcciones públicas, nunca una de la red en la que funciona, y vuelve a comprobar cada redirección.
- **De solo lectura.** Luft puede mostrar la cuenta de su plataforma de trading y no puede enviar ninguna orden en ella. Una clave de Binance que permita operar o retirar fondos se rechaza.
- **Probados.** Con cada cambio se ejecutan pruebas automáticas antes de publicar una versión.

## Lo que depende de usted

En el navegador:

- Elija una contraseña que no use en ningún otro sitio y active en **Cuenta** el código que genera su teléfono. Guarde los códigos de reserva en papel.
- Cierre la sesión en las computadoras que usen otras personas. **Cuenta** muestra todos los navegadores en los que tiene la sesión abierta.
- Ponga un límite de gasto a cada clave que conecte. Los programas no vuelven a mostrar una clave guardada.
- Ambos programas hacen cada día una copia de seguridad junto a los datos. Descargue de vez en cuando una copia de su trabajo y guárdela con el mismo cuidado que el original.

En un Mac:

- Los datos están en archivos corrientes, y los programas, hasta las versiones actuales, no los cifran. La contraseña de un perfil bloquea la ventana, y tampoco cifra los archivos. Active el cifrado de su disco, FileVault.
- Las claves de los servicios que conecte están en un archivo junto a los datos. Ponga a cada una un límite de gasto y no comparta la carpeta.
- La copia de seguridad diaria está en el mismo disco. Tenga otra en un lugar distinto.
- Las aplicaciones para Mac, hasta las versiones actuales, no están firmadas con un certificado de Apple. Acepte solo una copia que venga de nosotros.

## Avisar de un problema

Escriba a [launch@korolevalab.com](mailto:launch@korolevalab.com?subject=Aviso%20de%20seguridad) con el asunto «Aviso de seguridad». Díganos:

- qué programa y qué versión, o qué dirección de este sitio;
- qué podría hacer un atacante;
- los pasos que lo demuestran.

Le confirmamos que su aviso ha llegado, le decimos qué conclusión sacamos y le avisamos cuando esté resuelto. Si lo desea, mencionamos su nombre en las notas de la versión. Por ahora no pagamos recompensas.

Nuestros datos para investigadores de seguridad están también en [security.txt](/.well-known/security.txt).

## Reglas para investigar

Estas reglas abarcan korolevalab.com, las cuentas y los programas en el navegador que están en sus direcciones, y las versiones publicadas de las aplicaciones para Mac. GitHub, Cloudflare y otros servicios que usamos tienen sus propias reglas.

Le pedimos que haga pruebas solo con datos y cuentas que sean suyos. No lea, modifique ni borre lo que pertenece a otros, no ralentice el sitio ni el servidor y no intente engañar a nadie. Denos tiempo para resolver el problema antes de publicarlo.

Si actúa de buena fe y respeta estas reglas, no emprenderemos acciones legales contra usted por su investigación.
