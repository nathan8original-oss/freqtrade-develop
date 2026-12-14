const allowed = new Set(["ping","ticker/price","depth","ticker/bookTicker","klines","aggTrades"]);
const headers = {"content-type":"application/json; charset=utf-8","cache-control":"no-store","access-control-allow-origin":"*"};
export default async (request) => {
  const incoming = new URL(request.url);
  const endpoint = incoming.searchParams.get("endpoint");
  if (!allowed.has(endpoint)) return new Response(JSON.stringify({error:"Unsupported endpoint"}),{status:400,headers});
  const upstream = new URL("https://data-api.binance.vision/api/v3/"+endpoint);
  for (const [key,value] of incoming.searchParams.entries()) {
    if (key !== "endpoint") upstream.searchParams.set(key,value);
  }
  try {
    const response = await fetch(upstream.toString(), {headers:{"accept":"application/json"}});
    const body = await response.text();
    return new Response(body,{status:response.status,headers});
  } catch (error) {
    return new Response(JSON.stringify({error:"Upstream request failed",detail:String(error)}),{status:502,headers});
  }
};
