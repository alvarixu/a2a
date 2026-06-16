# Copyright (c) Microsoft. All rights reserved.

"""Servidor A2A - Aloja un agente del Agent Framework como un endpoint A2A compatible.

Este script crea un servidor web compatible con A2A en Python usando Starlette.
El servidor maneja peticiones JSON-RPC de mensajería y expone el archivo de metadatos
del agente (AgentCard) en la ruta estandarizada `/.well-known/agent.json`.

Hay tres tipos de agente disponibles configurables por línea de comandos:
  - invoice   — Responde consultas sobre facturas usando herramientas y datos en memoria.
  - policy    — Responde con una política corporativa (ahora actualizada a reembolsos en español).
  - logistics — Responde con detalles de envíos internacionales (ahora actualizada en español).

Uso:
  python server/a2a_server.py --agent-type policy --port 5001
  python server/a2a_server.py --agent-type invoice --port 5000
  python server/a2a_server.py --agent-type logistics --port 5002

Variables de entorno requeridas en el archivo .env:
  FOUNDRY_PROJECT_ENDPOINT — El endpoint del proyecto Azure AI Foundry.
  FOUNDRY_MODEL            — Nombre del despliegue del modelo (por ejemplo, gpt-4o-mini).
"""

import argparse
import os
import sys

import uvicorn
# Importaciones de a2a-sdk para manejar peticiones JSON-RPC, enrutamiento y almacenamiento de tareas
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.routes import create_agent_card_routes, create_jsonrpc_routes
from a2a.server.tasks import InMemoryTaskStore
# Importamos las fábricas de agentes y tarjetas desde nuestro archivo de definiciones modificado
from agent_definitions import AGENT_CARD_FACTORIES, AGENT_FACTORIES
from agent_framework.a2a import A2AExecutor
from agent_framework.foundry import FoundryChatClient
from azure.identity import AzureCliCredential
from dotenv import load_dotenv
from starlette.applications import Starlette

# Cargamos las variables de entorno desde el archivo .env
load_dotenv()


def parse_args() -> argparse.Namespace:
    """Configura y analiza los argumentos de la línea de comandos."""
    parser = argparse.ArgumentParser(description="Servidor de Agentes A2A")
    parser.add_argument(
        "--agent-type",
        choices=["invoice", "policy", "logistics"],
        default="policy",
        help="Tipo de agente a hospedar (opciones: invoice, policy, logistics. Por defecto: policy)",
    )
    parser.add_argument(
        "--host",
        default="localhost",
        help="Dirección IP de escucha (por defecto: localhost)",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=5001,
        help="Puerto TCP de escucha (por defecto: 5001)",
    )
    return parser.parse_args()


def main() -> None:
    """Función de inicio principal del servidor."""
    args = parse_args()

    # Validamos que las variables de entorno necesarias estén configuradas
    project_endpoint = os.getenv("FOUNDRY_PROJECT_ENDPOINT")
    model = os.getenv("FOUNDRY_MODEL")

    if not project_endpoint:
        print("Error: La variable de entorno FOUNDRY_PROJECT_ENDPOINT no está configurada.")
        sys.exit(1)
    if not model:
        print("Error: La variable de entorno FOUNDRY_MODEL no está configurada.")
        sys.exit(1)

    # Creamos las credenciales utilizando la autenticación por Azure CLI
    credential = AzureCliCredential()
    
    # Creamos el cliente de chat para Azure AI Foundry
    client = FoundryChatClient(
        project_endpoint=project_endpoint,
        model=model,
        credential=credential,
    )

    # Creamos la instancia del agente solicitado utilizando la fábrica correspondiente
    agent_factory = AGENT_FACTORIES[args.agent_type]
    agent = agent_factory(client)

    # Construimos la URL base donde escuchará el servidor
    url = f"http://{args.host}:{args.port}/"
    
    # Generamos la tarjeta de presentación (AgentCard) del agente con su URL
    agent_card = AGENT_CARD_FACTORIES[args.agent_type](url)
    
    # Creamos el ejecutor A2A que conectará el agente con el protocolo (habilita streaming por defecto)
    executor = A2AExecutor(agent, stream=True)
    
    # Almacén en memoria para mantener el estado de tareas asíncronas / de larga duración
    task_store = InMemoryTaskStore()
    
    # El manejador de solicitudes por defecto procesa las llamadas y asocia el ejecutor y las tareas
    request_handler = DefaultRequestHandler(
        agent_executor=executor,
        task_store=task_store,
        agent_card=agent_card,
    )

    # Construimos la aplicación Starlette montando las rutas del AgentCard y del JSON-RPC
    app = Starlette(
        routes=[
            *create_agent_card_routes(agent_card),       # Expone /.well-known/agent.json
            *create_jsonrpc_routes(request_handler, "/"), # Expone endpoint JSON-RPC en /
        ]
    )

    # Mostramos los logs iniciales informando de que el servidor está listo
    print(f"Iniciando servidor A2A: {agent_card.name}")
    print(f"  Tipo de Agente : {args.agent_type}")
    print(f"  Escuchando en  : {url}")
    print(f"  Agent card     : {url}.well-known/agent.json")
    print()

    # Arrancamos el servidor ASGI Uvicorn para servir la aplicación Starlette
    uvicorn.run(
        app,
        host=args.host,
        port=args.port,
    )


if __name__ == "__main__":
    main()
