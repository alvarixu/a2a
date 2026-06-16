# Copyright (c) Microsoft. All rights reserved.

"""Ejemplo de Habilidades de Agentes A2A como Herramientas de Función (Function Tools).

Este script demuestra cómo descubrir las habilidades ("skills") declaradas
en el AgentCard de un agente A2A remoto y registrarlas dinámicamente como
herramientas de función en un agente anfitrión (host).

Cada habilidad expuesta se convierte en una herramienta `FunctionTool` que el
agente anfitrión puede invocar de manera autónoma cuando decida que es necesario.
"""

import asyncio
import os
import re

import httpx
# Resolutor para descargar y leer el AgentCard desde el servidor A2A
from a2a.client import A2ACardResolver
from agent_framework.a2a import A2AAgent
from agent_framework.foundry import FoundryChatClient
from azure.identity import AzureCliCredential
from dotenv import load_dotenv

# Cargamos las variables de entorno desde el archivo .env
load_dotenv()


async def main() -> None:
    """Descubre las habilidades de un agente A2A y las registra como herramientas en un agente host."""
    # 1. Leemos la configuración de variables de entorno requeridas
    a2a_agent_host = os.getenv("A2A_AGENT_HOST")
    if not a2a_agent_host:
        raise ValueError("La variable de entorno A2A_AGENT_HOST no está configurada.")

    project_endpoint = os.getenv("FOUNDRY_PROJECT_ENDPOINT")
    model = os.getenv("FOUNDRY_MODEL")
    if not project_endpoint or not model:
        raise ValueError("Las variables de entorno FOUNDRY_PROJECT_ENDPOINT y FOUNDRY_MODEL deben estar configuradas.")

    print(f"Conectándose al agente A2A en: {a2a_agent_host}")

    # 2. Descargamos el AgentCard del servidor para inspeccionar qué habilidades ofrece
    async with httpx.AsyncClient(timeout=60.0) as http_client:
        resolver = A2ACardResolver(httpx_client=http_client, base_url=a2a_agent_host)
        agent_card = await resolver.get_agent_card()

    print(f"Agente encontrado: {agent_card.name} ({len(agent_card.skills)} habilidad(es) detectada(s))")
    for skill in agent_card.skills:
        print(f"  - {skill.name}: {skill.description}")

    # 3. Creamos el agente cliente A2A que gestiona la comunicación
    async with A2AAgent(
        name=agent_card.name,
        description=agent_card.description,
        agent_card=agent_card,
        url=a2a_agent_host,
    ) as a2a_agent:
        # 4. Convertimos cada habilidad remota en una herramienta local (FunctionTool).
        #    Como los nombres de las habilidades pueden contener espacios o caracteres raros,
        #    usamos expresiones regulares para sanitizarlos antes de pasárselos al método `as_tool()`.
        skill_tools = [
            a2a_agent.as_tool(
                name=re.sub(r"[^0-9A-Za-z]+", "_", skill.name),
                description=skill.description or "",
            )
            for skill in agent_card.skills
        ]

        # 5. Inicializamos el agente anfitrión utilizando Azure AI Foundry y registramos las herramientas creadas
        credential = AzureCliCredential()
        client = FoundryChatClient(
            project_endpoint=project_endpoint,
            model=model,
            credential=credential,
        )
        host_agent = client.as_agent(
            name="assistant",
            instructions="Eres un asistente útil y resolutivo. Utiliza las herramientas a tu disposición para contestar preguntas.",
            tools=skill_tools,
        )

        # 6. Ejecutamos una pregunta para el agente anfitrión.
        #    Este evaluará la entrada, decidirá qué herramienta remota llamar y procesará el resultado de forma transparente.
        query = "Muéstrame todas las facturas de Contoso"
        print(f"\nUsuario: {query}\n")
        response = await host_agent.run(query)
        print(f"Agente: {response}")


if __name__ == "__main__":
    # Arrancamos el flujo asíncrono
    asyncio.run(main())
