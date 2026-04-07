import asyncio
import httpx

GEOCODE_URL = "https://data.geopf.fr/geocodage/search"

FALLBACK_URL = "https://api-adresse.data.gouv.fr/search"


async def geocode_one(
    client: httpx.AsyncClient,
    address: str | None,
    postcode: str,
    city: str,
) -> tuple[float, float] | None:
    query = f"{address}, {city}" if address else city
    params = {"q": query, "postcode": postcode, "limit": 1}

    for base_url in (GEOCODE_URL, FALLBACK_URL):
        try:
            resp = await client.get(base_url, params=params, timeout=10)
            if resp.status_code == 200:
                data = resp.json()
                features = data.get("features", [])
                if features:
                    lon, lat = features[0]["geometry"]["coordinates"]
                    return float(lon), float(lat)
        except (httpx.RequestError, KeyError, IndexError, ValueError):
            continue

    return None


async def geocode_batch(
    entries: list[dict],
) -> list[tuple[float, float] | None]:
    """Geocode a list of dicts with keys address, postcode, city."""
    async with httpx.AsyncClient() as client:
        tasks = [
            geocode_one(
                client,
                e.get("address"),
                str(e["postcode"]),
                e["city"],
            )
            for e in entries
        ]
        results = []
        # Process in chunks of 10 to respect rate limits (50 req/s)
        chunk_size = 10
        for i in range(0, len(tasks), chunk_size):
            chunk = tasks[i : i + chunk_size]
            results.extend(await asyncio.gather(*chunk))
            if i + chunk_size < len(tasks):
                await asyncio.sleep(0.25)
        return results
