import json
import re
import os
import anthropic

client = anthropic.AsyncAnthropic(api_key=os.environ["ANTHROPIC_API_KEY"])

PROMPT_TEMPLATE = """You are an e-commerce expert specializing in Mercado Libre listing optimization.
Use the web search tool to access and analyze this listing: {url}

Score each dimension on a 1-10 scale and return ONLY valid JSON, with no markdown or extra text:
{{
  "product_name": "product name",
  "category": "listing category",
  "seller": "seller name",
  "price": "price formatted as $XX,XXX",
  "overall_score": number 0-100,
  "dimensions": {{
    "title":       {{"score": number 1-10, "label": "Title"}},
    "description": {{"score": number 1-10, "label": "Description"}},
    "photos":      {{"score": number 1-10, "label": "Photos"}},
    "price":       {{"score": number 1-10, "label": "Price"}},
    "keywords":    {{"score": number 1-10, "label": "Keywords"}},
    "category":    {{"score": number 1-10, "label": "Attributes"}}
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
            return {"error": "Could not parse model response"}

        return json.loads(match.group())

    except json.JSONDecodeError:
        return {"error": "Invalid JSON in model response"}
    except anthropic.APIError as e:
        return {"error": f"API error: {str(e)}"}
    except Exception as e:
        return {"error": str(e)}
