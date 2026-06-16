# Integración del Protocolo Agent2Agent (A2A)

Este proyecto es una colección de ejemplos prácticos que demuestran cómo integrar y usar el protocolo **Agent2Agent (A2A)** utilizando la biblioteca `agent_framework` de Python. 

El protocolo A2A es un estándar diseñado para permitir la comunicación, el intercambio de capacidades ("skills") y la interoperabilidad entre diferentes agentes de IA de forma transparente, permitiendo que sistemas construidos con distintos frameworks puedan interactuar utilizando mensajes JSON-RPC y el descubrimiento de capacidades mediante el estándar **AgentCard**.

---

## Estructura del Proyecto

El proyecto está organizado en dos componentes principales y sus archivos han sido comentados exhaustivamente en español:

### 1. Servidor (`/server`)
Contiene los archivos necesarios para exponer agentes de IA como servicios web compatibles con A2A utilizando **Starlette** y **Uvicorn**:

*   **[a2a_server.py](server/a2a_server.py)**: Servidor web principal que aloja tres agentes de prueba (`invoice`, `policy` y `logistics`). *[Comentado en español]*
*   **[agent_definitions.py](server/agent_definitions.py)**: Definición de las instrucciones internas de los agentes y de sus respectivas **AgentCard** (metadatos de capacidades). *[Modificado y comentado en español]*
    *   **PolicyAgent**: Configurado para la política corporativa de reembolsos y devoluciones V3.0.
    *   **LogisticsAgent**: Configurado para el seguimiento de envíos internacionales (Envío `SHPMT-EUR-888`).
*   **[agent_framework_to_a2a.py](server/agent_framework_to_a2a.py)**: Ejemplo mínimo para exponer un único agente personalizado de reservas ("Europe Travel Agent").
*   **[invoice_data.py](server/invoice_data.py)**: Datos en memoria simulados y herramientas de consulta (`@tool`) para el agente de facturas.
*   **[a2a_server.http](server/a2a_server.http)**: Peticiones HTTP en formato REST Client para pruebas rápidas del servidor JSON-RPC.

### 2. Cliente (`/cli`)
Muestra diferentes escenarios de consumo de un agente compatible con el protocolo A2A utilizando el SDK cliente:

*   **[agent_with_a2a.py](cli/agent_with_a2a.py)**: Ejemplo básico de consulta síncrona y streaming en tiempo real usando Eventos Enviados por el Servidor (SSE). *[Comentado en español]*
*   **[a2a_agent_as_function_tools.py](cli/a2a_agent_as_function_tools.py)**: Muestra cómo un agente orquestador puede importar las habilidades de un agente A2A remoto y utilizarlas como herramientas nativas (`FunctionTool`).
*   **[a2a_polling.py](cli/a2a_polling.py)**: Control de tareas asíncronas de larga duración mediante el uso de tokens de continuación (`poll_task`).
*   **[a2a_stream_reconnection.py](cli/a2a_stream_reconnection.py)**: Demostración de reanudación y reconexión de flujos de streaming interrumpidos usando tokens de continuación.
*   **[a2a_protocol_selection.py](cli/a2a_protocol_selection.py)**: Configuración y negociación de los protocolos soportados (JSONRPC, HTTP+JSON, gRPC).

---

## Guía de Inicio Rápido

### 1. Requisitos Previos e Instalación
1. Asegúrate de configurar las variables de entorno necesarias en un archivo `.env` dentro de la carpeta `server/` (basado en `env.example`):
   ```env
   FOUNDRY_PROJECT_ENDPOINT=https://pruebauno.services.ai.azure.com/api/projects/projuno
   FOUNDRY_MODEL=gpt-4o-mini
   ```
2. Crea el entorno virtual en la raíz del proyecto e instala las dependencias (incluyendo parches necesarios para compatibilidad):
   ```powershell
   # Crear entorno virtual
   python -m venv .venv

   # Instalar paquetes principales y SDK de A2A
   .venv\Scripts\pip install agent-framework-a2a agent-framework-foundry

   # Instalar dependencias adicionales de ejecución y servidor web
   .venv\Scripts\pip install uvicorn sse-starlette aiohttp
   ```

### 2. Autenticación en Azure
Dado que el código utiliza `AzureCliCredential` para autenticarse, debes haber iniciado sesión desde tu máquina mediante Azure CLI:
```powershell
az login
```

### 3. Iniciar el Servidor A2A (Ejemplo con PolicyAgent)
Desde la raíz del proyecto `a2a`, arranca el servidor en el puerto `5001`:
```powershell
.venv\Scripts\python server\a2a_server.py --agent-type policy --port 5001
```

### 4. Ejecutar el Cliente A2A
En otra terminal en la raíz de la carpeta `a2a`, ejecuta el cliente:
```powershell
$env:A2A_AGENT_HOST="http://localhost:5001/"
.venv\Scripts\python cli\agent_with_a2a.py
```
*(El cliente mostrará la respuesta síncrona y asíncrona en streaming recibida desde el PolicyAgent sobre reembolsos y devoluciones).*
