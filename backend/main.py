from fastapi import FastAPI, HTTPException
import httpx

app = FastAPI()

@app.get("/pokemons")
async def list_pokemons_gen1():
    url = "https://pokeapi.co/api/v2/generation/1"

    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(url, timeout=10)
            response.raise_for_status()
    except httpx.RequestError:
        raise HTTPException(status_code=503, detail="Erro ao acessar a PokeAPI")
    except httpx.HTTPStatusError:
        raise HTTPException(status_code=500, detail="Resposta inválida da PokeAPI")

    data = response.json()

    # Pegamos apenas o nome dos pokémons
    pokemons = [
        pokemon["name"]
        for pokemon in data["pokemon_species"]
    ]

    # Ordena em ordem alfabética
    pokemons.sort()

    return {
        "generation": "Kanto",
        "total": len(pokemons),
        "pokemons": pokemons
    }

@app.get("/pokemon/{name}")
async def get_pokemon_by_name(name: str):
    url = f"https://pokeapi.co/api/v2/pokemon/{name.lower()}"

    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(url, timeout=10)
            response.raise_for_status()
    except httpx.HTTPStatusError as e:
        if e.response.status_code == 404:
            raise HTTPException(status_code=404, detail="Pokémon não encontrado")
        raise HTTPException(status_code=500, detail="Erro ao buscar Pokémon")
    except httpx.RequestError:
        raise HTTPException(status_code=503, detail="Erro ao acessar a PokeAPI")

    data = response.json()

    # Pegamos apenas informações simples
    pokemon = {
        "id": data["id"],
        "name": data["name"],
        "height": data["height"],
        "weight": data["weight"],
        "types": [t["type"]["name"] for t in data["types"]],
    }

    return pokemon

