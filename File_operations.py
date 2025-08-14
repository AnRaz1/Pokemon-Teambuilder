import json
from Team_model import PokemonTeam
from logzero import logger

def set_team_name_to_file(logged_in_user, old_team_name, new_team_name):
    #function to write the new team name to the file.
    user_id = logged_in_user
    try:
        #loads the existing teams
        existing_teams = load_team_from_file(logged_in_user)
        for team in existing_teams:
            #if the team name being searched for is found, set the team name to the new team name
            if team.team_name == old_team_name:
                team.team_name = new_team_name
                #carries out change to actual file
                with open(f"{user_id}_teams.json", "w") as file:
                    json.dump([team.to_dict() for team in existing_teams], file)
                logger.info(f"Team name updated from '{old_team_name}' to '{new_team_name}'.")
                return True
        logger.error(f"Team '{old_team_name}' not found.")
        return False
    except Exception as e: #exception handling
        logger.error(f"Error while updating team name: {str(e)}")
        return False
    
    
def load_team_from_file(logged_in_user):
    user_id = logged_in_user
    teams = []
    try:
        #opens file in read mode
        with open(f"{user_id}_teams.json", "r") as file:
            team_data_list = json.load(file)
        
        #iterates through team data list to create team objects for each item in list 
        for team_data in team_data_list:
            print("Parsed team data:", team_data)  #statement for debugging
            team_name = team_data.get("team_name")
            team_members = team_data.get("team_members")
            #instantiate team as a PokemonTeam object and append to list of teams
            team = PokemonTeam(team_name, team_members)
            teams.append(team)
        
        return teams
    
    except FileNotFoundError:
        return [] #if file does not exist

    except Exception as e:
        logger.error(f"Error while loading teams from file: {str(e)}")
        return [] #in case of another unforeseen error

def save_team_to_file(logged_in_user, selected_team_name, selected_team):
    user_id = logged_in_user
    try:
        #load existing teams from JSON file
        existing_teams = load_team_from_file(logged_in_user)
        #sets the boolean value to false
        team_found = False

        #iterate through all existing teams
        for team in existing_teams:
            if team.team_name == selected_team_name:
                #update data for team members
                team.team_members = [pokemon for pokemon in selected_team.team_members]
                #opens file in write mode to overwrite any existing data for the file
                with open(f"{user_id}_teams.json", "w") as file:
                    json.dump([team.to_dict() for team in existing_teams], file) #converts every team into a dictionary before dumping

                logger.info(f"All changes made to team {selected_team} saved to file.")
                #set the boolean value to true if the team is found
                team_found = True
                break

        if team_found == False:
            #if team not found, add it to existing teams
            existing_teams.append(selected_team)
            #opens file in write mode to overwrite any existing data for the file
            with open(f"{user_id}_teams.json","w") as file:
                json.dump([team.to_dict() for team in existing_teams], file) #converts each team to dictionary before dumping

            logger.info(f"Team '{selected_team_name}' created and saved to file.")
            
        return True

    except Exception as e:
        logger.error(f"Error while saving selected team to file: {str(e)}")
        return False

def add_new_team_to_file(logged_in_user):
    existing_teams = load_team_from_file(logged_in_user)
    user_id = logged_in_user
    new_team = PokemonTeam("New Team", []) #creates and instance of the PokemonTeam class
    existing_teams.append(new_team) #add new team object to the existing teams
    #opens file in write mode to overwrite any existing data for the file
    with open(f"{user_id}_teams.json", "w") as file:
        json.dump([team.to_dict() for team in existing_teams], file) #converts each existing team into a dictionary before dumping

    existing_teams.extend()


def delete_team_from_file(logged_in_user, selected_team):
    existing_teams = load_team_from_file(logged_in_user)
    user_id = logged_in_user
    #exception handling
    try:
        #attempts to iterate through all existing teams to find a team name that matches the selected team
        for team in existing_teams:
            if team.team_name == selected_team:
                existing_teams.remove(team)
                with open(f"{user_id}_teams.json","w") as file:
                    json.dump([team.to_dict() for team in existing_teams], file)
                    logger.info(f"Team '{selected_team}' sucessfully deleted from file.")
                break
            else:
                continue

    except Exception as e:
        logger.error(f"Error while deleting team from file: {str(e)}")
        return None
