import json
import re
import os
import anthropic

client = anthropic.AsyncAnthropic(api_key=os.environ["ANTHROPIC_API_KEY"])

PROMPT_TEMPLATE = """Eres un experto en e-commerce y optimización de listados en Mercado Libre.
Usá la herramienta de búsqueda web para acceder y analizar este anuncio: {url}

Evaluá en escala 1-10 cada dimensión y devolvé SOLO JSON válido, sin markdown ni texto adicional:
{{
  "product_name": "nombre del producto",
  "category": "categoría del anuncio",
  "seller": "nombre del vendedor",
  "price": "precio con formato $XX.XXX",
  "overall_score": número 0-100,
  "dimensions": {{
    "title":       {{"score": número 1-10, "label": "Título"}},
    "description": {{"score": número 1-10, "label": "Descripción"}},
    "photos":      {{"score": número 1-10, "label": "Fotografías"}},
    "price":       {{"score": número 1-10, "label": "Precio"}},
    "keywords":    {{"score": número 1-10, "label": "Palabras clave"}},
    "category":    {{"score": número 1-10, "label": "Atributos"}}
  }},
  "pros": ["pro1", "pro2", "pro3"],
  "cons": ["con1", "con2", "con3"],
  "recommendations": ["rec1", "rec2", "rec3"]
}}"""


async def analyze_url(url: str) -> dict:
    try:
        response = await client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=1000,
            tools=[{"type": "web_search_20250305", "name": "web_search"}],
            messages=[{"role": "user", "content": PROMPT_TEMPLATE.format(url=url)}],
        )

        text = " ".join(
            block.text for block in response.content if block.type == "text"
        )

        match = re.search(r"\{[\s\S]*\}", text)
        if not match:
            return {"error": "No se pudo parsear la respuesta del modelo"}

        return json.loads(match.group())

    except json.JSONDecodeError:
        return {"error": "JSON inválido en la respuesta del modelo"}
    except anthropic.APIError as e:
        return {"error": f"Error de API: {str(e)}"}
    except Exception as e:
        return {"error": str(e)}
