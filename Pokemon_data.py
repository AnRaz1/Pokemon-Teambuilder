import requests

def get_pokemon_info(name):
    #makes API request to retrieve data about a specific pokemon
    url = f"https://pokeapi.co/api/v2/pokemon/{name}/"
    server_response = requests.get(url)
    #if server response is successful
    if server_response.status_code == 200:
        #parses JSON server response to get the information needed
        pokemon_info = server_response.json()

        ''' The following code is responsible for retrieving all of the Pokemon information needed for the application.
            All of the retrieved information is then returned as a dictionary.
        '''
        name = pokemon_info['name']
        #numerical pokemon identifier
        id = pokemon_info['id']
        #gets the type of the pokemon, e.g. fire, water, electric, steel etc.
        types = [type_data['type']['name'] for type_data in pokemon_info['types']]
        #gets the abilities of the pokemon, eg. torrent, blaze, levitate, etc.
        abilities = [ability_data['ability']['name'] for ability_data in pokemon_info['abilities']]
        #gets the moves of the pokemon, e.g. hammer arm, thunderbolt, tail whip, etc.
        moves = [move_data['move']['name'] for move_data in pokemon_info['moves']]
        #gets the stats of the pokemon e.g base HP, Atk, Def, Sp.Def, Sp.A, etc
        stats = {stat_data['stat']['name']: stat_data['base_stat'] for stat_data in pokemon_info['stats']}

        return {
            'name': name,
            'id': id,
            'types': types,
            'abilities': abilities,
            'moves': moves,
            'stats': stats
        }
    #debug error messsage in case the request for pokemon data fails
    else:
        print(f"Error: Unable to retrieve information for {name}")
        return None

