---
title: "Seguridad"
description: "Cómo protegen sus datos Gotha y Luft, qué dejan en sus manos y cómo avisar a Koroleva Lab de un problema de seguridad."
lead: "El servidor más seguro para su investigación es el que no existe. Gotha y Luft funcionan en su propia computadora, y sus datos se quedan ahí."
short: "Cómo están protegidos sus datos y cómo avisar de una vulnerabilidad."
group: "Trust"
order: 2
updated: "2026-12-28"
---

## Cómo están hechos los programas

- **Locales.** Ambos programas responden solo en la dirección de su propia computadora. Rechazan las peticiones que vienen de otros sitios web.
- **Discretos.** Ninguno de los dos nos comunica nada. No tenemos ninguna copia de sus datos que alguien pudiera robarnos.
- **Prudentes con la web.** Gotha abre solo direcciones públicas, nunca una de su propia red, y vuelve a comprobar cada redirección.
- **De solo lectura.** Luft puede mostrar la cuenta de su plataforma de trading y no puede enviar ninguna orden en ella. Una clave de Binance que permita operar o retirar fondos se rechaza.
- **Probados.** Con cada cambio se ejecutan pruebas automáticas antes de publicar una versión.

## Lo que depende de usted

- Los datos están en archivos corrientes, y los programas, hasta las versiones actuales, no los cifran. La contraseña de un perfil bloquea la ventana, y tampoco cifra los archivos. Active el cifrado de su disco, por ejemplo FileVault en un Mac.
- Las claves de los servicios que conecte a Gotha están en un archivo de configuración. Gotha no vuelve a mostrar una clave guardada. Ponga a cada clave un límite de gasto y no comparta la carpeta.
- Haga copias de seguridad y guárdelas con el mismo cuidado que el original. Desde la versión 0.2.0, ambos programas hacen una al día por sí solos, pero en el mismo disco. Tenga otra en un lugar distinto.
- Las aplicaciones para Mac, hasta las versiones actuales, no están firmadas con un certificado de Apple. Acepte solo una copia que venga de nosotros.

## Avisar de un problema

Escriba a [launch@korolevalab.com](mailto:launch@korolevalab.com?subject=Aviso%20de%20seguridad) con el asunto «Aviso de seguridad». Díganos:

- qué programa y qué versión, o qué dirección de este sitio;
- qué podría hacer un atacante;
- los pasos que lo demuestran.

Le confirmamos que su aviso ha llegado, le decimos qué conclusión sacamos y le avisamos cuando esté resuelto. Si lo desea, mencionamos su nombre en las notas de la versión. Por ahora no pagamos recompensas.

Nuestros datos para investigadores de seguridad están también en [security.txt](/.well-known/security.txt).

## Reglas para investigar

Estas reglas abarcan korolevalab.com y las versiones publicadas de Gotha y Luft. GitHub, Cloudflare y otros servicios que usamos tienen sus propias reglas.

Le pedimos que haga pruebas solo con datos y cuentas que sean suyos. No lea, modifique ni borre lo que pertenece a otros, no ralentice el sitio y no intente engañar a nadie. Denos tiempo para resolver el problema antes de publicarlo.

Si actúa de buena fe y respeta estas reglas, no emprenderemos acciones legales contra usted por su investigación.
