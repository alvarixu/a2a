# Copyright (c) Microsoft. All rights reserved.

"""Ejemplo de Consulta Periódica (Polling) para Tareas A2A.

Este script demuestra cómo iniciar una tarea en segundo plano de larga duración en
un agente A2A y realizar consultas periódicas (polling) hasta su finalización
utilizando tokens de continuación.

Cuando se utiliza `background=True`, el agente remoto responde inmediatamente con un
token de continuación que permite consultar el estado del proceso en ejecuciones posteriores.
"""

import asyncio
import os

import httpx
# Importamos el resolutor de tarjetas A2A para consultar metadatos del agente
from a2a.client import A2ACardResolver
from agent_framework.a2a import A2AAgent
from dotenv import load_dotenv

# Cargamos las variables de entorno desde el archivo .env si está presente
load_dotenv()


async def main() -> None:
    """Inicia una tarea larga en segundo plano y realiza consultas periódicas (polling)."""
    # 1. Comprobamos la variable de entorno del host del agente
    a2a_agent_host = os.getenv("A2A_AGENT_HOST")
    if not a2a_agent_host:
        raise ValueError("La variable de entorno A2A_AGENT_HOST no está configurada.")

    # 2. Resolvemos el AgentCard del servidor para conocer su perfil
    async with httpx.AsyncClient(timeout=60.0) as http_client:
        resolver = A2ACardResolver(httpx_client=http_client, base_url=a2a_agent_host)
        agent_card = await resolver.get_agent_card()

    # 3. Creamos el agente cliente A2A con los datos obtenidos
    async with A2AAgent(
        name=agent_card.name,
        agent_card=agent_card,
        url=a2a_agent_host,
    ) as agent:
        # 4. Solicitamos una tarea larga especificando background=True.
        #    Esto hace que la petición retorne de inmediato sin bloquearse esperando al modelo.
        print("Iniciando tarea larga en segundo plano...")
        response = await agent.run(
            "Escribe un informe detallado sobre los avances en computación cuántica en 2025",
            background=True,
        )

        # 5. Si la respuesta se procesó de inmediato (sin necesidad de segundo plano) terminamos.
        if response.continuation_token is None:
            print("La tarea finalizó inmediatamente:")
            print(f"  {response.text}")
            return

        # 6. De lo contrario, realizamos consultas periódicas (polling) usando el token de continuación.
        token = response.continuation_token
        poll_count = 0
        while token is not None:
            poll_count += 1
            print(f"  Consulta #{poll_count} — Tarea aún en progreso. Esperando 2 segundos...")
            await asyncio.sleep(2)

            # Consultamos el estado de la tarea en curso utilizando el token
            response = await agent.poll_task(token)  # type: ignore[arg-type]
            token = response.continuation_token

        # 7. La tarea ha concluido. Mostramos el resultado final
        print(f"\nTarea finalizada después de {poll_count} consulta(s):")
        print(f"  {response.text[:200]}...")  # Mostramos solo los primeros 200 caracteres


if __name__ == "__main__":
    # Ejecutamos la corrutina principal
    asyncio.run(main())
