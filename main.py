from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel
import asyncio
import csv
import io
import json
from analyzer import analyze_url

app = FastAPI(title="ML Ad Analyzer", version="1.0.0")


class AnalyzeRequest(BaseModel):
    url: str


class BulkRequest(BaseModel):
    urls: list[str]
    concurrency: int = 3


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/analyze")
async def analyze_single(req: AnalyzeRequest):
    result = await analyze_url(req.url)
    if "error" in result:
        raise HTTPException(status_code=422, detail=result["error"])
    return result


@app.post("/analyze/bulk")
async def analyze_bulk(req: BulkRequest):
    semaphore = asyncio.Semaphore(req.concurrency)

    async def bounded(url):
        async with semaphore:
            result = await analyze_url(url)
            return {"url": url, **result}

    tasks = [bounded(url) for url in req.urls]
    results = await asyncio.gather(*tasks)
    return {"total": len(results), "results": results}


@app.post("/analyze/bulk/csv")
async def analyze_bulk_csv(req: BulkRequest):
    semaphore = asyncio.Semaphore(req.concurrency)

    async def bounded(url):
        async with semaphore:
            result = await analyze_url(url)
            return {"url": url, **result}

    tasks = [bounded(url) for url in req.urls]
    results = await asyncio.gather(*tasks)

    output = io.StringIO()
    fieldnames = [
        "url", "product_name", "category", "seller", "price",
        "overall_score",
        "title_score", "description_score", "photos_score",
        "price_score", "keywords_score", "category_score",
        "pros", "cons", "recommendations"
    ]
    writer = csv.DictWriter(output, fieldnames=fieldnames)
    writer.writeheader()

    for r in results:
        dims = r.get("dimensions", {})
        writer.writerow({
            "url": r.get("url", ""),
            "product_name": r.get("product_name", ""),
            "category": r.get("category", ""),
            "seller": r.get("seller", ""),
            "price": r.get("price", ""),
            "overall_score": r.get("overall_score", ""),
            "title_score": dims.get("title", {}).get("score", ""),
            "description_score": dims.get("description", {}).get("score", ""),
            "photos_score": dims.get("photos", {}).get("score", ""),
            "price_score": dims.get("price", {}).get("score", ""),
            "keywords_score": dims.get("keywords", {}).get("score", ""),
            "category_score": dims.get("category", {}).get("score", ""),
            "pros": " | ".join(r.get("pros", [])),
            "cons": " | ".join(r.get("cons", [])),
            "recommendations": " | ".join(r.get("recommendations", [])),
        })

    output.seek(0)
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=ml_analysis.csv"}
    )


app.mount("/", StaticFiles(directory="frontend", html=True), name="frontend")
