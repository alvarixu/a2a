# Copyright (c) Microsoft. All rights reserved.

"""Datos simulados de facturación y herramientas de consulta para el servidor A2A.

Proporciona una base de datos ficticia en memoria y herramientas de consulta
decoradas con `@tool` para permitir al InvoiceAgent buscar facturas
a través del protocolo A2A.
"""

import json
import random
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from typing import Annotated

from agent_framework import tool
from pydantic import Field


@dataclass
class Product:
    """Representa un producto o servicio detallado en una línea de factura."""

    name: str             # Nombre del producto
    quantity: int         # Cantidad facturada
    price_per_unit: float # Precio unitario

    @property
    def total_price(self) -> float:
        """Calcula el precio total para esta línea de producto."""
        return self.quantity * self.price_per_unit

    def to_dict(self) -> dict:
        """Convierte los datos del producto a un diccionario serializable."""
        return {
            "name": self.name,
            "quantity": self.quantity,
            "price_per_unit": self.price_per_unit,
            "total_price": self.total_price,
        }


@dataclass
class Invoice:
    """Representa una factura completa que contiene información del cliente y líneas de productos."""

    transaction_id: str             # Identificador de la transacción
    invoice_id: str                 # Identificador único de la factura
    company_name: str               # Nombre del cliente (empresa)
    invoice_date: datetime          # Fecha de emisión de la factura
    products: list[Product] = field(default_factory=list) # Lista de productos asociados

    @property
    def total_invoice_price(self) -> float:
        """Calcula la suma total de todos los productos facturados."""
        return sum(p.total_price for p in self.products)

    def to_dict(self) -> dict:
        """Convierte la factura completa a un diccionario serializable a JSON."""
        return {
            "transaction_id": self.transaction_id,
            "invoice_id": self.invoice_id,
            "company_name": self.company_name,
            "invoice_date": self.invoice_date.strftime("%Y-%m-%d"),
            "products": [p.to_dict() for p in self.products],
            "total_invoice_price": self.total_invoice_price,
        }


def _random_date_within_last_two_months() -> datetime:
    """Genera una fecha aleatoria dentro de los últimos 60 días."""
    end_date = datetime.now(timezone.utc)
    start_date = end_date - timedelta(days=60)
    random_days = random.randint(0, 60)
    return start_date + timedelta(days=random_days)


def _build_invoices() -> list[Invoice]:
    """Inicializa una base de datos simulada con 10 facturas ficticias."""
    return [
        Invoice(
            "TICKET-XYZ987",
            "INV789",
            "Contoso",
            _random_date_within_last_two_months(),
            [
                Product("T-Shirts", 150, 10.00),
                Product("Hats", 200, 15.00),
                Product("Glasses", 300, 5.00),
            ],
        ),
        Invoice(
            "TICKET-XYZ111",
            "INV111",
            "XStore",
            _random_date_within_last_two_months(),
            [
                Product("T-Shirts", 2500, 12.00),
                Product("Hats", 1500, 8.00),
                Product("Glasses", 200, 20.00),
            ],
        ),
        Invoice(
            "TICKET-XYZ222",
            "INV222",
            "Cymbal Direct",
            _random_date_within_last_two_months(),
            [
                Product("T-Shirts", 1200, 14.00),
                Product("Hats", 800, 7.00),
                Product("Glasses", 500, 25.00),
            ],
        ),
        Invoice(
            "TICKET-XYZ333",
            "INV333",
            "Contoso",
            _random_date_within_last_two_months(),
            [
                Product("T-Shirts", 400, 11.00),
                Product("Hats", 600, 15.00),
                Product("Glasses", 700, 5.00),
            ],
        ),
        Invoice(
            "TICKET-XYZ444",
            "INV444",
            "XStore",
            _random_date_within_last_two_months(),
            [
                Product("T-Shirts", 800, 10.00),
                Product("Hats", 500, 18.00),
                Product("Glasses", 300, 22.00),
            ],
        ),
        Invoice(
            "TICKET-XYZ555",
            "INV555",
            "Cymbal Direct",
            _random_date_within_last_two_months(),
            [
                Product("T-Shirts", 1100, 9.00),
                Product("Hats", 900, 12.00),
                Product("Glasses", 1200, 15.00),
            ],
        ),
        Invoice(
            "TICKET-XYZ666",
            "INV666",
            "Contoso",
            _random_date_within_last_two_months(),
            [
                Product("T-Shirts", 2500, 8.00),
                Product("Hats", 1200, 10.00),
                Product("Glasses", 1000, 6.00),
            ],
        ),
        Invoice(
            "TICKET-XYZ777",
            "INV777",
            "XStore",
            _random_date_within_last_two_months(),
            [
                Product("T-Shirts", 1900, 13.00),
                Product("Hats", 1300, 16.00),
                Product("Glasses", 800, 19.00),
            ],
        ),
        Invoice(
            "TICKET-XYZ888",
            "INV888",
            "Cymbal Direct",
            _random_date_within_last_two_months(),
            [
                Product("T-Shirts", 2200, 11.00),
                Product("Hats", 1700, 8.50),
                Product("Glasses", 600, 21.00),
            ],
        ),
        Invoice(
            "TICKET-XYZ999",
            "INV999",
            "Contoso",
            _random_date_within_last_two_months(),
            [
                Product("T-Shirts", 1400, 10.50),
                Product("Hats", 1100, 9.00),
                Product("Glasses", 950, 12.00),
            ],
        ),
    ]


# Base de datos global instanciada para que se mantenga estable a lo largo de la ejecución del servidor
INVOICES = _build_invoices()


@tool(approval_mode="never_require")
def query_invoices(
    company_name: Annotated[str, Field(description="El nombre de la empresa por el cual filtrar las facturas.")],
    start_date: Annotated[str | None, Field(description="Fecha de inicio opcional (formato YYYY-MM-DD) para filtrar facturas.")] = None,
    end_date: Annotated[str | None, Field(description="Fecha de fin opcional (formato YYYY-MM-DD) para filtrar facturas.")] = None,
) -> str:
    """Busca facturas asociadas a un nombre de empresa específico y opcionalmente dentro de un rango de fechas."""
    # Filtramos por el nombre de la empresa (sin importar mayúsculas/minúsculas)
    results = [i for i in INVOICES if i.company_name.lower() == company_name.lower()]

    # Filtramos por fecha de inicio si se proporciona
    if start_date:
        start = datetime.strptime(start_date, "%Y-%m-%d").replace(tzinfo=timezone.utc)
        results = [i for i in results if i.invoice_date >= start]

    # Filtramos por fecha de fin si se proporciona
    if end_date:
        end = datetime.strptime(end_date, "%Y-%m-%d").replace(tzinfo=timezone.utc) + timedelta(days=1)
        results = [i for i in results if i.invoice_date < end]

    # Retornamos los resultados formateados en formato JSON estructurado
    return json.dumps([i.to_dict() for i in results], indent=2)


@tool(approval_mode="never_require")
def query_by_transaction_id(
    transaction_id: Annotated[str, Field(description="El identificador de la transacción a buscar (ej. TICKET-XYZ987).")],
) -> str:
    """Obtiene una factura específica a partir de su ID de transacción."""
    results = [i for i in INVOICES if i.transaction_id.lower() == transaction_id.lower()]
    return json.dumps([i.to_dict() for i in results], indent=2)


@tool(approval_mode="never_require")
def query_by_invoice_id(
    invoice_id: Annotated[str, Field(description="El identificador de la factura a buscar (ej. INV789).")],
) -> str:
    """Obtiene una factura específica a partir de su ID único de factura."""
    results = [i for i in INVOICES if i.invoice_id.lower() == invoice_id.lower()]
    return json.dumps([i.to_dict() for i in results], indent=2)
