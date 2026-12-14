const routes = {
  "ping": [],
  "ticker/price": ["symbol"],
  "depth": ["symbol", "limit"],
  "ticker/bookTicker": ["symbol"],
  "klines": ["symbol", "interval", "limit", "startTime", "endTime", "timeZone"],
  "aggTrades": ["symbol", "limit", "fromId", "startTime", "endTime"]
};

const headers = {
  "content-type": "application/json; charset=utf-8",
  "cache-control": "no-store",
  "access-control-allow-origin": "*"
};

export default async (request) => {
  const incoming = new URL(request.url);
  const endpoint = incoming.searchParams.get("endpoint");

  if (!Object.prototype.hasOwnProperty.call(routes, endpoint)) {
    return new Response(JSON.stringify({ error: "Unsupported endpoint", endpoint }), { status: 400, headers });
  }

  const upstream = new URL("https://data-api.binance.vision/api/v3/" + endpoint);
  for (const key of routes[endpoint]) {
    const value = incoming.searchParams.get(key);
    if (value !== null && value !== "") upstream.searchParams.set(key, value);
  }

  try {
    const response = await fetch(upstream.toString(), {
      method: "GET",
      headers: { "accept": "application/json" }
    });
    const body = await response.text();

    if (!response.ok) {
      return new Response(JSON.stringify({
        error: "Binance upstream error",
        status: response.status,
        endpoint,
        upstreamUrl: upstream.toString(),
        response: body
      }), { status: 502, headers });
    }

    return new Response(body, { status: 200, headers });
  } catch (error) {
    return new Response(JSON.stringify({
      error: "Upstream request failed",
      endpoint,
      upstreamUrl: upstream.toString(),
      detail: String(error)
    }), { status: 502, headers });
  }
};
