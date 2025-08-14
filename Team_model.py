'''
This module contains the class PokemonTeam.
This defines the structure of Pokemon teams, based on the team name and its members.
'''
class PokemonTeam:
    #constructor method
    def __init__(self, team_name, team_members):
        self.team_name = team_name
        self.team_members = team_members
    #instance method for teams dictionary format
    def to_dict(self):
        return {
            "team_name": self.team_name,
            #convert each team object into a dictionary using to_dict()
            "team_members": self.team_members
        }

