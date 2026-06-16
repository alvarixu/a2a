# Copyright (c) Microsoft. All rights reserved.

"""Ejemplo de Reconexión de Streams de Streaming A2A.

Este script demuestra cómo recuperar y continuar la lectura de un flujo de respuestas
interrumpido en streaming a través del protocolo A2A mediante el uso de tokens de continuación.

Al consumir respuestas extensas de forma asíncrona, cada fragmento recibido contiene
un token de continuación actualizado. Si la red se cae, podemos usar el último token
guardado para reconectarnos y reanudar la respuesta sin perder el progreso ni repetir el trabajo.
"""

import asyncio
import os

import httpx
# Resolutor para descargar el AgentCard del servidor
from a2a.client import A2ACardResolver
from agent_framework.a2a import A2AAgent
from dotenv import load_dotenv

# Cargamos las variables de entorno de .env
load_dotenv()


async def main() -> None:
    """Simula una desconexión y reconexión a un flujo de streaming en curso."""
    a2a_agent_host = os.getenv("A2A_AGENT_HOST")
    if not a2a_agent_host:
        raise ValueError("La variable de entorno A2A_AGENT_HOST no está configurada.")

    # 1. Resolvemos el AgentCard para crear el cliente A2A
    async with httpx.AsyncClient(timeout=60.0) as http_client:
        resolver = A2ACardResolver(httpx_client=http_client, base_url=a2a_agent_host)
        agent_card = await resolver.get_agent_card()

    async with A2AAgent(
        name=agent_card.name,
        agent_card=agent_card,
        url=a2a_agent_host,
    ) as agent:
        # 2. Solicitamos una tarea larga de generación con streaming y en segundo plano
        print("Iniciando tarea de streaming...")
        stream = agent.run(
            "Escribe un ensayo largo sobre la historia de la inteligencia artificial",
            stream=True,
            background=True,
        )

        # 3. Leemos las primeras respuestas y simulamos una caída de conexión guardando el token
        saved_token = None
        update_count = 0
        async for update in stream:
            update_count += 1
            if update.continuation_token:
                # Almacenamos el token de continuación provisto por el servidor
                saved_token = update.continuation_token
            for content in update.contents:
                if content.text:
                    print(content.text, end="", flush=True)

            # Simulamos un corte de conexión forzado tras recibir 3 bloques de datos
            if update_count >= 3:
                print("\n\n--- ¡Conexión interrumpida de forma simulada! ---\n")
                break

        if saved_token is None:
            print("No se recibió ningún token de continuación. La tarea podría haber terminado rápido.")
            return

        # 4. Reanudamos el streaming utilizando el token de continuación guardado.
        #    La propiedad background=True es necesaria para que el SDK exponga el estado actual.
        print(f"Reconectando con el token de continuación (task_id={saved_token['task_id']})...")
        resumed_stream = agent.run(
            continuation_token=saved_token,
            stream=True,
            background=True,
        )

        # 5. Continuamos imprimiendo el resto del flujo desde el punto de desconexión
        async for update in resumed_stream:
            update_count += 1
            for content in update.contents:
                if content.text:
                    print(content.text, end="", flush=True)
        print()  # Salto de línea final

        # 6. Recuperamos la respuesta completa y mostramos las métricas de control
        response = await resumed_stream.get_final_response()
        print(f"\nFlujo completado. Total de actualizaciones procesadas: {update_count}")
        print(f"Respuesta final consolidada: {len(response.messages)} mensaje(s) recibidos.")


if __name__ == "__main__":
    # Ejecutamos la corrutina principal
    asyncio.run(main())
