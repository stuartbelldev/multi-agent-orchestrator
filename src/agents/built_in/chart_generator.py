import asyncio
import json
from io import BytesIO
from typing import Any, Dict, List

from ...core.logging import get_logger
from ...models.domain import AgentCapability
from .base import BaseAgent

logger = get_logger(__name__)

import asyncio
import base64
import json
import logging
from io import BytesIO
from typing import Any, Dict, List, Optional

from ...models.domain import AgentCapability
from .base import BaseAgent

logger = logging.getLogger(__name__)

class ChartGeneratorAgent(BaseAgent):

    def __init__(self):
        capabilities = [
            AgentCapability(
                name="line_chart",
                description="Generate line charts",
                parameters={
                    "data": {"type": "array", "required": True},
                    "x_field": {"type": "string", "required": True},
                    "y_field": {"type": "string", "required": True},
                    "title": {"type": "string", "default": ""},
                    "width": {"type": "number", "default": 800},
                    "height": {"type": "number", "default": 600}
                }
            ),
            AgentCapability(
                name="bar_chart",
                description="Generate bar charts",
                parameters={
                    "data": {"type": "array", "required": True},
                    "x_field": {"type": "string", "required": True},
                    "y_field": {"type": "string", "required": True},
                    "title": {"type": "string", "default": ""},
                    "width": {"type": "number", "default": 800},
                    "height": {"type": "number", "default": 600}
                }
            ),
            AgentCapability(
                name="pie_chart",
                description="Generate pie charts",
                parameters={
                    "data": {"type": "array", "required": True},
                    "label_field": {"type": "string", "required": True},
                    "value_field": {"type": "string", "required": True},
                    "title": {"type": "string", "default": ""},
                    "width": {"type": "number", "default": 800},
                    "height": {"type": "number", "default": 600}
                }
            )
        ]

        super().__init__(
            agent_type="chart_generator",
            capabilities=capabilities,
            description="Generates charts and visualizations from data",
            max_concurrent_tasks=3
        )

    async def _execute_impl(self, parameters: Dict[str, Any]) -> Dict[str, Any]:

        chart_type = parameters.get("chart_type", "line")

        if chart_type == "line":
            return await self._generate_line_chart(parameters)
        elif chart_type == "bar":
            return await self._generate_bar_chart(parameters)
        elif chart_type == "pie":
            return await self._generate_pie_chart(parameters)
        else:
            raise ValueError(f"Unsupported chart type: {chart_type}")

    async def _validate_parameters(self, parameters: Dict[str, Any]) -> None:

        if "data" not in parameters:
            raise ValueError("Data is required for chart generation")

        data = parameters["data"]
        if not isinstance(data, list) or len(data) == 0:
            raise ValueError("Data must be a non-empty list")

        chart_type = parameters.get("chart_type", "line")

        if chart_type in ["line", "bar"]:
            if "x_field" not in parameters or "y_field" not in parameters:
                raise ValueError(f"x_field and y_field are required for {chart_type} charts")
        elif chart_type == "pie":
            if "label_field" not in parameters or "value_field" not in parameters:
                raise ValueError("label_field and value_field are required for pie charts")

    async def _generate_line_chart(self, parameters: Dict[str, Any]) -> Dict[str, Any]:

        try:
            import matplotlib
            import matplotlib.pyplot as plt
            matplotlib.use('Agg')

            data = parameters["data"]
            x_field = parameters["x_field"]
            y_field = parameters["y_field"]
            title = parameters.get("title", "Line Chart")
            width = parameters.get("width", 800) / 100
            height = parameters.get("height", 600) / 100

            logger.info(f"Generating line chart with {len(data)} data points")

            x_values = [item.get(x_field) for item in data if x_field in item]
            y_values = [item.get(y_field) for item in data if y_field in item]

            if len(x_values) != len(y_values):
                raise ValueError("Mismatch in x and y data lengths")

            fig, ax = plt.subplots(figsize=(width, height))
            ax.plot(x_values, y_values, marker='o')
            ax.set_title(title)
            ax.set_xlabel(x_field)
            ax.set_ylabel(y_field)
            ax.grid(True)

            buffer = BytesIO()
            plt.savefig(buffer, format='png', dpi=100, bbox_inches='tight')
            buffer.seek(0)
            chart_data = base64.b64encode(buffer.getvalue()).decode()
            plt.close(fig)

            return {
                "success": True,
                "chart_type": "line",
                "chart_data": chart_data,
                "format": "png_base64",
                "data_points": len(data),
                "title": title,
                "metadata": {
                    "x_field": x_field,
                    "y_field": y_field,
                    "width": parameters.get("width", 800),
                    "height": parameters.get("height", 600)
                }
            }

        except ImportError:
            return await self._generate_text_chart(parameters, "line")
        except Exception as e:
            raise RuntimeError(f"Line chart generation failed: {str(e)}")

    async def _generate_bar_chart(self, parameters: Dict[str, Any]) -> Dict[str, Any]:

        try:
            import matplotlib
            import matplotlib.pyplot as plt
            matplotlib.use('Agg')

            data = parameters["data"]
            x_field = parameters["x_field"]
            y_field = parameters["y_field"]
            title = parameters.get("title", "Bar Chart")
            width = parameters.get("width", 800) / 100
            height = parameters.get("height", 600) / 100

            logger.info(f"Generating bar chart with {len(data)} data points")

            x_values = [item.get(x_field) for item in data if x_field in item]
            y_values = [item.get(y_field) for item in data if y_field in item]

            fig, ax = plt.subplots(figsize=(width, height))
            ax.bar(x_values, y_values)
            ax.set_title(title)
            ax.set_xlabel(x_field)
            ax.set_ylabel(y_field)

            buffer = BytesIO()
            plt.savefig(buffer, format='png', dpi=100, bbox_inches='tight')
            buffer.seek(0)
            chart_data = base64.b64encode(buffer.getvalue()).decode()
            plt.close(fig)

            return {
                "success": True,
                "chart_type": "bar",
                "chart_data": chart_data,
                "format": "png_base64",
                "data_points": len(data),
                "title": title,
                "metadata": {
                    "x_field": x_field,
                    "y_field": y_field,
                    "width": parameters.get("width", 800),
                    "height": parameters.get("height", 600)
                }
            }

        except ImportError:
            return await self._generate_text_chart(parameters, "bar")
        except Exception as e:
            raise RuntimeError(f"Bar chart generation failed: {str(e)}")

    async def _generate_pie_chart(self, parameters: Dict[str, Any]) -> Dict[str, Any]:

        try:
            import matplotlib
            import matplotlib.pyplot as plt
            matplotlib.use('Agg')

            data = parameters["data"]
            label_field = parameters["label_field"]
            value_field = parameters["value_field"]
            title = parameters.get("title", "Pie Chart")
            width = parameters.get("width", 800) / 100
            height = parameters.get("height", 600) / 100

            logger.info(f"Generating pie chart with {len(data)} data points")

            labels = [item.get(label_field) for item in data if label_field in item]
            values = [item.get(value_field) for item in data if value_field in item]

            fig, ax = plt.subplots(figsize=(width, height))
            ax.pie(values, labels=labels, autopct='%1.1f%%')
            ax.set_title(title)

            buffer = BytesIO()
            plt.savefig(buffer, format='png', dpi=100, bbox_inches='tight')
            buffer.seek(0)
            chart_data = base64.b64encode(buffer.getvalue()).decode()
            plt.close(fig)

            return {
                "success": True,
                "chart_type": "pie",
                "chart_data": chart_data,
                "format": "png_base64",
                "data_points": len(data),
                "title": title,
                "metadata": {
                    "label_field": label_field,
                    "value_field": value_field,
                    "width": parameters.get("width", 800),
                    "height": parameters.get("height", 600)
                }
            }

        except ImportError:
            return await self._generate_text_chart(parameters, "pie")
        except Exception as e:
            raise RuntimeError(f"Pie chart generation failed: {str(e)}")

    async def _generate_text_chart(self, parameters: Dict[str, Any], chart_type: str) -> Dict[str, Any]:

        data = parameters["data"]

        chart_text = f"Text-based {chart_type.upper()} Chart:\n"
        chart_text += f"Data points: {len(data)}\n"
        chart_text += "-" * 40 + "\n"

        if chart_type in ["line", "bar"]:
            x_field = parameters["x_field"]
            y_field = parameters["y_field"]
            for item in data[:10]:
                x_val = item.get(x_field, "N/A")
                y_val = item.get(y_field, "N/A")
                chart_text += f"{x_field}: {x_val}, {y_field}: {y_val}\n"

        elif chart_type == "pie":
            label_field = parameters["label_field"]
            value_field = parameters["value_field"]
            total = sum(item.get(value_field, 0) for item in data if isinstance(item.get(value_field), (int, float)))

            for item in data[:10]:
                label = item.get(label_field, "N/A")
                value = item.get(value_field, 0)
                percentage = (value / total * 100) if total > 0 else 0
                chart_text += f"{label}: {value} ({percentage:.1f}%)\n"

        return {
            "success": True,
            "chart_type": chart_type,
            "chart_data": chart_text,
            "format": "text",
            "data_points": len(data),
            "title": parameters.get("title", f"{chart_type.title()} Chart"),
            "note": "Text representation - matplotlib not available"
        }