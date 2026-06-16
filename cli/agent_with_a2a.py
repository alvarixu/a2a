# Copyright (c) Microsoft. All rights reserved.

"""Ejemplo de Integración del Cliente con el Protocolo Agent2Agent (A2A).

Este script demuestra cómo conectarse e interactuar con agentes remotos
compatibles con A2A utilizando la clase `A2AAgent` de agent_framework.

El protocolo A2A permite la interoperabilidad entre diferentes agentes de IA.
De forma predeterminada, el cliente espera a que el agente remoto termine (síncrono),
pero también soporta flujos reactivos de streaming en tiempo real usando Eventos
Enviados por el Servidor (SSE).

Requisitos para ejecutar:
  1. Configurar la variable de entorno A2A_AGENT_HOST apuntando al servidor.
     Ejemplo: $env:A2A_AGENT_HOST="http://localhost:5001/"
  2. Haber levantado previamente el servidor A2A.
  3. Ejecutar: python cli/agent_with_a2a.py
"""

import asyncio
import os

import httpx
# Resolutor para obtener la tarjeta de presentación (AgentCard) del agente remoto
from a2a.client import A2ACardResolver
from agent_framework.a2a import A2AAgent
from dotenv import load_dotenv

# Cargamos las variables de entorno desde el archivo .env si existe
load_dotenv()


async def main():
    """Conecta e interactúa con un agente compatible con A2A remoto."""
    
    # 1. Obtenemos la dirección del servidor A2A desde las variables de entorno
    a2a_agent_host = os.getenv("A2A_AGENT_HOST")
    if not a2a_agent_host:
        raise ValueError("La variable de entorno A2A_AGENT_HOST no está configurada.")

    print(f"Conectándose al agente A2A en: {a2a_agent_host}")

    # 2. Resolvemos el AgentCard para descubrir el nombre y las habilidades del agente remoto
    async with httpx.AsyncClient(timeout=60.0) as http_client:
        resolver = A2ACardResolver(httpx_client=http_client, base_url=a2a_agent_host)
        agent_card = await resolver.get_agent_card()
        print(f"Agente encontrado: {agent_card.name} - {agent_card.description}")

    # 3. Creamos la instancia del cliente del agente A2A
    async with A2AAgent(
        name=agent_card.name,
        description=agent_card.description,
        agent_card=agent_card,
        url=a2a_agent_host,
    ) as agent:
        
        # 4. Solicitud Síncrona (No-streaming)
        #    Bloquea la ejecución y espera a que el servidor genere y retorne
        #    la respuesta completa de una sola vez.
        print("\n--- Respuesta Síncrona (No-streaming) ---")
        response = await agent.run("¿Cuáles son tus capacidades?")
        print(f"Respuesta del Agente:\n  {response.text}")

        # 5. Solicitud Asíncrona (Streaming)
        #    Las actualizaciones de texto del agente van llegando de forma progresiva
        #    a través de Server-Sent Events (SSE), permitiendo ver el resultado en tiempo real.
        print("\n--- Respuesta Asíncrona (Streaming) ---")
        stream = agent.run("Cuéntame sobre ti", stream=True)
        async for update in stream:
            for content in update.contents:
                if content.text:
                    print(content.text, end="", flush=True)
        print()  # Salto de línea al finalizar el streaming

        # Obtenemos la respuesta final consolidada del flujo de streaming
        response = await stream.get_final_response()
        print(f"\nRespuesta final consolidada:\n  {response.text}")


if __name__ == "__main__":
    # Arrancamos el bucle de eventos de asyncio
    asyncio.run(main())
