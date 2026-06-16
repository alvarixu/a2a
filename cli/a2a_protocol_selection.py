# Copyright (c) Microsoft. All rights reserved.

"""Ejemplo de Selección de Protocolo de Enlace en Clientes A2A.

Este script demuestra cómo configurar y elegir qué protocolo de enlace (protocol binding)
utiliza el cliente A2A para comunicarse con un agente remoto.

La especificación A2A contempla tres protocolos de transporte: JSONRPC, GRPC y HTTP+JSON.
Los servidores declaran qué interfaces soportan en su AgentCard, y los clientes pueden
especificar un orden de preferencia.
"""

import asyncio
import os

import httpx
# Importamos el resolutor para consultar las interfaces y tarjetas del agente
from a2a.client import A2ACardResolver
from agent_framework.a2a import A2AAgent
from dotenv import load_dotenv

# Cargamos el archivo de configuración .env
load_dotenv()


async def main() -> None:
    """Configura y negocia las preferencias de protocolos de comunicación con el servidor."""
    a2a_agent_host = os.getenv("A2A_AGENT_HOST")
    if not a2a_agent_host:
        raise ValueError("La variable de entorno A2A_AGENT_HOST no está configurada.")

    # 1. Resolvemos el AgentCard para inspeccionar los enlaces (interfaces) que ofrece el servidor
    async with httpx.AsyncClient(timeout=60.0) as http_client:
        resolver = A2ACardResolver(httpx_client=http_client, base_url=a2a_agent_host)
        agent_card = await resolver.get_agent_card()

    print(f"Agente: {agent_card.name}")
    print("Interfaces soportadas por el agente remoto:")
    for interface in agent_card.supported_interfaces:
        print(f"  - {interface.protocol_binding} en {interface.url}")

    # 2. Inicializamos el cliente indicando explícitamente nuestra lista ordenada de preferencias.
    #    El SDK seleccionará el primer protocolo compatible común entre la lista del cliente
    #    y las interfaces soportadas por el servidor.
    #
    #    Esto es útil si el servidor expone múltiples interfaces alternativas. Si el servidor
    #    solo ofrece una opción, se usará esa independientemente de la lista de prioridades.
    async with A2AAgent(
        name=agent_card.name,
        agent_card=agent_card,
        url=a2a_agent_host,
        supported_protocol_bindings=["HTTP+JSON", "JSONRPC"],
    ) as agent:
        print("\nProtocolos configurados en el cliente: ['HTTP+JSON', 'JSONRPC']")
        # Realizamos una consulta de prueba
        response = await agent.run("Cuéntame un chiste corto")
        print(f"Respuesta: {response.text}")


if __name__ == "__main__":
    # Ejecutamos el bucle asíncrono
    asyncio.run(main())
