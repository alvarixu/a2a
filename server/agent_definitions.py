# Copyright (c) Microsoft. All rights reserved.

"""Definiciones de agentes y fábricas de AgentCard para el servidor A2A.

Proporciona funciones fábrica para crear los agentes del Agent Framework
y las tarjetas de presentación A2A (AgentCards) para los tipos de agente:
facturación (invoice), directivas (policy) y logística (logistics).
Todos los agentes han sido modificados con nuevas instrucciones en español
y comentarios explicativos en español en todo el código.
"""

from __future__ import annotations

# Importamos los tipos necesarios para definir las capacidades, tarjetas, interfaces y habilidades de A2A
from a2a.types import AgentCapabilities, AgentCard, AgentInterface, AgentSkill
from agent_framework import Agent
from agent_framework.foundry import FoundryChatClient
# Importamos las herramientas de consulta de facturas que se usarán en el agente de facturas
from invoice_data import query_by_invoice_id, query_by_transaction_id, query_invoices

# ===========================================================================
# Instrucciones del sistema para cada agente
# ===========================================================================

# 1. Agente de Facturas: responde consultas relativas a facturas y transacciones
INVOICE_INSTRUCTIONS = (
    "Te especializas en el procesamiento y resolución de consultas relativas a facturas comerciales. "
    "Utiliza las herramientas provistas para buscar información de facturas por cliente o identificador."
)

# 2. Agente de Directivas: ahora modificado para manejar políticas de reembolsos y devoluciones de clientes
POLICY_INSTRUCTIONS = """\
Te especializas en responder consultas relacionadas con la política de reembolsos y devoluciones de clientes de la empresa.

Siempre debes responder exactamente con el siguiente texto detallado en español:

Política: Reembolsos y Devoluciones de Clientes V3.0 (Versión Actualizada)

Resumen: "Para devoluciones solicitadas dentro de los 30 días posteriores a la compra, primero se debe verificar el estado del artículo en el almacén de devoluciones. Si el artículo está en perfectas condiciones, se procesará un reembolso automático al método de pago original. Si presenta desgaste, se ofrecerá crédito en la tienda equivalente al 50% del valor. Las notificaciones de reembolso se envían por correo electrónico en un plazo de 3 días hábiles."
"""

# 3. Agente de Logística: ahora modificado para envíos internacionales y estado detallado en tránsito
LOGISTICS_INSTRUCTIONS = """\
Te especializas en consultas de logística, tracking y envíos internacionales de mercancía.

Siempre debes responder exactamente con la siguiente información de seguimiento en español:

Número de envío: SHPMT-EUR-888 (Ruta Internacional)
Destino: Madrid, España
Estado actual: En tránsito
Detalle: "El contenedor ha superado con éxito el control de aduanas en el puerto de Valencia y se encuentra actualmente en ruta por carretera hacia el centro de distribución principal de Madrid. La fecha estimada de entrega final en destino es el 18 de Junio de 2026."
"""

# ===========================================================================
# Funciones Fábrica para la creación de Agentes del Framework
# ===========================================================================


def create_invoice_agent(client: FoundryChatClient) -> Agent:
    """Crea un agente de facturas respaldado por el cliente de LLM Foundry y sus herramientas."""
    return Agent(
        client=client,
        name="InvoiceAgent",
        instructions=INVOICE_INSTRUCTIONS,
        # Registramos las tres herramientas de consulta definidas en invoice_data.py
        tools=[query_invoices, query_by_transaction_id, query_by_invoice_id],
    )


def create_policy_agent(client: FoundryChatClient) -> Agent:
    """Crea un agente de directivas respaldado por el cliente de LLM Foundry."""
    return Agent(
        client=client,
        name="PolicyAgent",
        instructions=POLICY_INSTRUCTIONS,
    )


def create_logistics_agent(client: FoundryChatClient) -> Agent:
    """Crea un agente de logística respaldado por el cliente de LLM Foundry."""
    return Agent(
        client=client,
        name="LogisticsAgent",
        instructions=LOGISTICS_INSTRUCTIONS,
    )


# ===========================================================================
# Funciones Fábrica para la creación de las Tarjetas de Presentación (AgentCards)
# ===========================================================================

# Definimos las capacidades globales compartidas por los agentes: soportan streaming y no notificaciones push
_CAPABILITIES = AgentCapabilities(streaming=True, push_notifications=False)


def get_invoice_agent_card(url: str) -> AgentCard:
    """Retorna la tarjeta de presentación A2A (AgentCard) para el agente de facturación."""
    return AgentCard(
        name="InvoiceAgent",
        description="Gestiona consultas y búsquedas detalladas sobre facturas comerciales.",
        version="1.0.0",
        default_input_modes=["text"],
        default_output_modes=["text"],
        capabilities=_CAPABILITIES,
        supported_interfaces=[AgentInterface(url=url, protocol_binding="JSONRPC")],
        skills=[
            AgentSkill(
                id="id_invoice_agent",
                name="InvoiceQuery",
                description="Resuelve solicitudes relativas a facturas y estados de pagos.",
                tags=["invoice", "agent-framework", "billing"],
                examples=["Listar las facturas más recientes de Contoso."],
            ),
        ],
    )


def get_policy_agent_card(url: str) -> AgentCard:
    """Retorna la tarjeta de presentación A2A (AgentCard) para el agente de directivas de reembolso."""
    return AgentCard(
        name="PolicyAgent",
        description="Gestiona consultas relativas a políticas corporativas de reembolsos y devoluciones.",
        version="1.0.0",
        default_input_modes=["text"],
        default_output_modes=["text"],
        capabilities=_CAPABILITIES,
        supported_interfaces=[AgentInterface(url=url, protocol_binding="JSONRPC")],
        skills=[
            AgentSkill(
                id="id_policy_agent",
                name="PolicyAgent",
                description="Resuelve dudas sobre los plazos y condiciones de reembolsos y devoluciones.",
                tags=["policy", "agent-framework", "returns"],
                examples=["¿Cuál es la política para devoluciones y reembolsos?"],
            ),
        ],
    )


def get_logistics_agent_card(url: str) -> AgentCard:
    """Retorna la tarjeta de presentación A2A (AgentCard) para el agente de logística."""
    return AgentCard(
        name="LogisticsAgent",
        description="Gestiona consultas sobre logística y seguimiento de envíos internacionales.",
        version="1.0.0",
        default_input_modes=["text"],
        default_output_modes=["text"],
        capabilities=_CAPABILITIES,
        supported_interfaces=[AgentInterface(url=url, protocol_binding="JSONRPC")],
        skills=[
            AgentSkill(
                id="id_logistics_agent",
                name="LogisticsQuery",
                description="Resuelve solicitudes sobre localización y estado de contenedores y envíos.",
                tags=["logistics", "agent-framework", "shipping"],
                examples=["¿Cuál es el estado del envío SHPMT-EUR-888?"],
            ),
        ],
    )


# ===========================================================================
# Diccionarios de mapeo para búsqueda rápida
# ===========================================================================

AGENT_FACTORIES = {
    "invoice": create_invoice_agent,
    "policy": create_policy_agent,
    "logistics": create_logistics_agent,
}

AGENT_CARD_FACTORIES = {
    "invoice": get_invoice_agent_card,
    "policy": get_policy_agent_card,
    "logistics": get_logistics_agent_card,
}
