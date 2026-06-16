# Copyright (c) Microsoft. All rights reserved.

"""Ejemplo de Servidor A2A Mínimo para exponer un Agente del Agent Framework.

Este script es un ejemplo de referencia rápido para exponer un único agente
(un asistente de viajes europeo "Europe Travel Agent" con habilidades de reserva)
como un endpoint A2A autónomo en el puerto 9999.
"""

import uvicorn
# Importamos los controladores y enrutamientos mínimos para el servidor A2A
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.routes import create_agent_card_routes, create_jsonrpc_routes
from a2a.server.tasks import InMemoryTaskStore
from a2a.types import (
    AgentCapabilities,
    AgentCard,
    AgentInterface,
    AgentSkill,
)
from agent_framework import Agent
from agent_framework.a2a import A2AExecutor
# En este ejemplo se demuestra el uso opcional de un cliente OpenAI estándar
from agent_framework.openai import OpenAIChatClient
from dotenv import load_dotenv
from starlette.applications import Starlette

# Cargamos las variables de entorno de .env
load_dotenv()

if __name__ == "__main__":
    # 1. Definimos las habilidades (skills) que el agente publicará en su manifiesto
    #    Habilidad para reservar vuelos en Europa
    flight_skill = AgentSkill(
        id="Flight_Booking",
        name="Flight Booking",
        description="Search and book flights across Europe.",
        tags=["flights", "travel", "europe"],
        examples=[],
    )
    #    Habilidad para reservar hoteles en Europa
    hotel_skill = AgentSkill(
        id="Hotel_Booking",
        name="Hotel Booking",
        description="Search and book hotels across Europe.",
        tags=["hotels", "travel", "accommodation"],
        examples=[],
    )

    # 2. Construimos la tarjeta pública del agente (AgentCard) con las habilidades y rutas
    public_agent_card = AgentCard(
        name="Europe Travel Agent",
        description="A helpful Europe Travel Agent that can help users search and book flights and hotels across Europe.",
        version="1.0.0",
        default_input_modes=["text"],
        default_output_modes=["text"],
        capabilities=AgentCapabilities(streaming=True),
        # Expone que responde JSON-RPC en http://localhost:9999/
        supported_interfaces=[AgentInterface(url="http://localhost:9999/", protocol_binding="JSONRPC")],
        skills=[flight_skill, hotel_skill],
    )

    # 3. Creamos la instancia interna de nuestro agente basada en el framework de OpenAI
    agent = Agent(
        client=OpenAIChatClient(),
        name="Europe Travel Agent",
        instructions="You are a helpful Europe Travel Agent. You can help users search and book flights and hotels across Europe.",
    )

    # 4. Creamos el manejador por defecto asociando el ejecutor, el almacén de tareas y el AgentCard
    request_handler = DefaultRequestHandler(
        agent_executor=A2AExecutor(agent),
        task_store=InMemoryTaskStore(),
        agent_card=public_agent_card,
    )

    # 5. Creamos la aplicación Starlette enrutando el JSON-RPC y el AgentCard
    server = Starlette(
        routes=[
            *create_agent_card_routes(public_agent_card),
            *create_jsonrpc_routes(request_handler, "/"),
        ]
    )

    # 6. Ejecutamos el servidor ASGI local en el puerto 9999
    uvicorn.run(server, host="0.0.0.0", port=9999)
