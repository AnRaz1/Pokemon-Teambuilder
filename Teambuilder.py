import tkinter as tk
from tkinter import ttk
from tkinter import messagebox
import Pokemon_data
import requests
from Team_model import PokemonTeam
from File_operations import load_team_from_file, save_team_to_file, delete_team_from_file, add_new_team_to_file, set_team_name_to_file
from logzero import logger
from PIL import Image, ImageTk
from io import BytesIO
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
import numpy as np
'''
GET_ALL_POKEMON_NAMES
Accesses all pokemon names and their corresponding URL from the PokeAPI.
If the server request has succeeded, a list of pokemon names and their corresponding URLs is returned as a JSON object.
If the server request has failed, an empty list is returned.
'''
def get_all_pokemon_names():
    logger.info("Getting Pokemon names")
    url = "https://pokeapi.co/api/v2/pokemon?limit=1008"  
    #uses the python requests library to get the necessary data
    server_response = requests.get(url)
    #if server response is successful
    if server_response.status_code == 200:
        #parses JSON server response to extract the pokemon data
        pokemon_data = server_response.json()
        #allows all pokemon names to be returned from extracted pokemon data
        pokemon_names = [pokemon['name'] for pokemon in pokemon_data['results']]
        return pokemon_names
    else:
        #returns empty list if the requrest fails
        logger.error("Error: Unable to retrieve Pokemon data")
        return []
#runs function to get pokemon names
pokemon_names = get_all_pokemon_names()

#array to store the user's displayed team
user_team = []

'''
ADD_POKEMON_TO_TEAM
Takes in three arguments, then stores the selected_pokemon from the pokemon_combobox using the get() method. 
The selected Pokemon is inserted into the user's team using the append() method.
The function calls another function (from later on in the code), update_team_display(), and passes in the team_members_listbox and user_team as arguments.
'''
def add_pokemon_to_team(pokemon_combobox, user_team, team_members_listbox, move_comboboxes):
    logger.info("Adding Pokemon to team")
    try:
        selected_pokemon = pokemon_combobox.get()
        #checks if the pokemon name selected by the user is valid
        if selected_pokemon in pokemon_names:
            user_team.append(selected_pokemon)
            update_team_display(team_members_listbox, user_team)
            #update move comboboxes
            show_pokemon_moves(selected_pokemon, move_comboboxes)

    except Exception as e:
        logger.error(f"Error whilst adding Pokemon to team: {e}")
        messagebox.showerror("Error","No Pokemon was selected.")


'''
REMOVE_POKEMON_FROM_TEAM
Takes in the team_members_listbox and user_team as arguments. Gets the position of the Pokemon from the listbox using the curselection() method. 
The position of the pokemon is stored in the selected_index variable.
If the there is a Pokemon in the selected_index, the function removes the Pokemon at the specified index using the pop() method.
Finally, this function calls the update_team_display() function to display the change made to the user.
'''
def remove_pokemon_from_team(team_members_listbox, user_team, move_comboboxes):
    logger.info("Removing Pokemon from team")
    try:
        #gets index of the selected pokemon
        selected_index = team_members_listbox.curselection()
        #pops the pokemon of the selected index from team
        if selected_index:
            #gets the index specifid to the pokemon from the tuple 
            pokemon_index = selected_index[0]
            user_team.pop(pokemon_index)
            update_team_display(team_members_listbox, user_team)
            for combobox in move_comboboxes:
                combobox.set('')

    except Exception as e:
        logger.error(f"Error whilst removing Pokemon from team: {e}")
        messagebox.showerror("Error","No Pokemon was selected.")

'''
UPDATE_TEAM_DISPLAY
Again, this function takes in the team_members_listbox and user_team as arguments.
The function clears the team_members_listbox (which contains the list of the user's selected Pokemon) using the delete() method.
This deletes all items from the listbox.
Then, the function iterates for every Pokemon in the user's team, using the insert() method to add the Pokemon to the end of the listbox.
'''
def update_team_display(team_members_listbox, user_team):
    logger.info("Updating team display")
    team_members_listbox.delete(0, tk.END)
    if user_team:
        for member in user_team:
            team_members_listbox.insert(tk.END, member)
        logger.info("Team display updated with user's Pokemon Team.")
    else:
        logger.warning("User's Pokemon team is empty.")

def show_pokemon_moves(selected_pokemon, move_comboboxes):
    logger.info("Retrieving moves for the selected Pokemon.")
    pokemon_info = Pokemon_data.get_pokemon_info(selected_pokemon)
    if pokemon_info:
        pokemon_moves = pokemon_info['moves']
        for i, move_combobox in enumerate(move_comboboxes):
            move_combobox['values'] = pokemon_moves
            move_combobox.current(0)
    else:
        logger.error("Could not find moves for the selected Pokemon.")


def update_move_info(event, move_comboboxes, move_name_label, move_type, move_power, move_pp, move_accuracy, move_dmg_class, move_desc):
    #get index of the combobox from the array of comboboxes
    combobox_index = move_comboboxes.index(event.widget)
    #access move from combobox
    move = move_comboboxes[combobox_index].get()
    #gets url of move from API
    move_url = (f"https://pokeapi.co/api/v2/move/{move}/")
    try:
        server_response = requests.get(move_url)
        #if server response is successful
        if server_response.status_code == 200:
            move_info = server_response.json()
            #update move info labels
            move_name_label.config(text=f"Move: {move_info['name']}")
            move_type.config(text=f"Type: {move_info['type']['name']}")
            move_power.config(text=f"Power: {move_info['power']}")
            move_pp.config(text=f"PP: {move_info['pp']}")
            move_accuracy.config(text=f"Accuracy: {move_info['accuracy']}")
            move_dmg_class.config(text=f"Damage class: {move_info['damage_class']['name']}")
            for entry in move_info['flavor_text_entries']:
                if entry['language']['name'] == "en":
                    #sets the move desc to the english flavor text from API if found
                    move_desc.config(text=f"{entry['flavor_text']}")
                    return
                else:
                    continue
            logger.info(f"Could not retrieve the English flavor text for move {move}.")
            return

    except requests.exceptions.RequestException as e: #in case of an exception
        logger.error(f"Error while retrieving info for move {move}: {e}")

def update_ability_info(ability_combobox, ability_name_label, ability_desc):
    #get ability from value in combobox
    ability = ability_combobox.get()
    ability_url = (f"https://pokeapi.co/api/v2/ability/{ability}/")
    try:
        server_response = requests.get(ability_url)
        #if the server response is successful
        if server_response.status_code == 200:
            ability_info = server_response.json()
            #update ability info labels
            ability_name_label.config(text=f"Ability: {ability_info['name']}")
            for entry in ability_info['flavor_text_entries']:
                if entry['language']['name'] == "en":
                    ability_desc.config(text=f"{entry['flavor_text']}")
                    return
                else:
                    continue
            logger.info(f"Could not retrieve the English flavor text for ability {ability}.")
            return

    except requests.exceptions.RequestException as e: #in case of an exception
        logger.error(f"Error while retrieving info for ability {ability}: {e}")
        
'''
SHOW_POKEMON_INFO
This function takes in the all arguments relevant to the Pokemon data being displayed.
It attempts to get the name of the selected Pokemon from the combobox of names in the user's team.
In case of an exception, the error is caught and logged.

'''
def show_pokemon_info(team_members_listbox, pokemon_name_label, type1_label, type2_label, move_comboboxes, ability_combobox, sprite_frame):
    logger.info("Displaying Pokemon information")

    try:
        name = team_members_listbox.get(tk.ACTIVE)
    except Exception as e:
        logger.error(f"Error occurred while retrieving the selected Pokemon: {e}")
        return None

    #for robustness: checks if the name retrieved is empty before attempting to update labels
    if not name:
        logger.error("No Pokemon selected.")
        messagebox.showerror("Error","No Pokemon was selected.")
        return None

    pokemon_info = Pokemon_data.get_pokemon_info(name)
    
    if pokemon_info:
        #updates labels
        pokemon_name_label.config(text=f"{pokemon_info['name']}")
        type1_label.config(text=f"{pokemon_info['types'][0]}")
        type2_label.config(text=f"{pokemon_info['types'][1] if len(pokemon_info['types']) > 1 else ''}")
        
        #clears moves listbox and insert new moves
        show_pokemon_moves(name, move_comboboxes)
        
        #updates ability combobox values
        ability_combobox['values'] = pokemon_info['abilities']
        ability_combobox.current(0)  #sets default value to 0

        #displays pokemon sprite in frame
        display_pokemon_sprite(name, sprite_frame)

        #displays pokemon stats
        display_pokemon_stats(name)

    else:
        logger.error("Could not retrieve information for the Pokémon.")

def display_pokemon_sprite(selected_pokemon, sprite_frame):
    #erase any pre-existing image in the frame when function is called
    for child in sprite_frame.winfo_children():
        child.destroy()
    #gets the image url for the selected pokemon
    if selected_pokemon:
        pokemon_data =  Pokemon_data.get_pokemon_info(selected_pokemon)
        selected_pokemon_id = pokemon_data['id']
        #gets sprite url for pokemon sprite using github repository
        sprite_url = (f"https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/{selected_pokemon_id}.png")
        try:
            response = requests.get(sprite_url) #sends request to access sprite url
            if response.status_code == 200: #checks if response was successful
                retrieved_image = Image.open(BytesIO(response.content)) #loads the retrieved sprite
                #sets the dimensions for the retrieved image
                resize_dimensions = (150, 150)
                resized_image = retrieved_image.resize(resize_dimensions, Image.LANCZOS)
                #allows the resized image to be loaded in tkinter
                sprite_image = ImageTk.PhotoImage(resized_image)
                logger.info("Sprite image retrieved successfully")

            sprite_image_label = tk.Label(sprite_frame, image=sprite_image, bg="white")
            sprite_image_label.image = sprite_image #reference the photoimage object to avoid garbage collection
            sprite_image_label.grid(row=0, column=0)
        except requests.exceptions.RequestException as e: #catches any exception regarding the request
            logger.error(f"Error while retrieving Pokemon sprite: {e}")
            messagebox.showerror("Error", "Could not retrieve Pokemon image data.")


def display_pokemon_stats(selected_pokemon):
    logger.info("Displaying stats for the selected pokemon")
    #retrieve pokemon stats
    pokemon_info = Pokemon_data.get_pokemon_info(selected_pokemon)
    stats = pokemon_info.get('stats', {})
    if not stats:
        logger.error(f"Could not retrieve stats for the specific Pokemon")
        return        
    print(stats) #debug statement

    stat_ordered = ["hp", "attack", "defense", "special-attack", "special-defense", "speed"]
    stat_displayed_names = ["HP", "Atk", "Def", "Sp.A", "Sp.D", "Spe"]

    ordered_stat_values = np.array([stats[stat] for stat in stat_ordered])

    #define custom colourmap with specified points
    cdict = {
        'red':   [(0.0, 1.0, 1.0),  # red at 0
                (0.133, 1.0, 1.0),  # red at 20
                (0.333, 1.0, 1.0),  # yellow at 50
                (0.6, 0.5, 0.5),  # light lime green at 90
                (0.8, 0.0, 0.0),  # deep green at 120
                (1.0, 0.0, 0.0)],  # deep turquoise at 150
        'green': [(0.0, 0.0, 0.0),  # red at 0
                (0.133, 0.5, 0.5),  # red at 20
                (0.333, 1.0, 1.0),  # yellow at 50
                (0.6, 1.0, 1.0),  # light lime green at 90
                (0.8, 1.0, 1.0),  # deep green at 120
                (1.0, 0.302, 0.302)],  # deep turquoise at 150
        'blue':  [(0.0, 0.0, 0.0),  # red at 0
                (0.133, 0.0, 0.0),  # red at 20
                (0.333, 0.0, 0.0),  # yellow at 50
                (0.6, 0.0, 0.0),  # light lime green at 90
                (0.8, 0.0, 0.0),  # deep green at 120
                (1.0, 0.302, 0.302)]}  # deep turquoise at 150

    cmap = mcolors.LinearSegmentedColormap('custom_cmap', cdict)
    norm = mcolors.Normalize(vmin=0, vmax=150)

    fig, ax = plt.subplots(figsize=(6,4))
    y_position = np.arange(len(stat_displayed_names))

    #calculate the base stat total
    base_stat_total = np.sum(ordered_stat_values)

    bar_width = 0.3
    ax.barh(y_position, ordered_stat_values, height=bar_width, align="center", color=cmap(norm(ordered_stat_values)))
    ax.set_yticks(y_position)
    ax.set_yticklabels(stat_displayed_names)
    ax.set_xlabel("magnitude")
    ax.set_title(f"{selected_pokemon}'s stats")
    plt.suptitle(f"base stat total: {base_stat_total}", color="magenta", fontproperties= {"family":"monospace", "size":10})
    ax.invert_yaxis()

    plt.show()

def calculate_team_coefficient(team_members_listbox, coefficient_label):
    #function does not run if the team members listbox is empty
    if team_members_listbox.get(0) == "":
        return
    logger.debug("Running calculation of team coefficient function")
    #first, calculate stat total for currently active team
    team_stat_total = 0
    for team_member in team_members_listbox.get(0, tk.END):
        logger.debug("Calculating team member stat total")
        #get info for team member
        pokemon_info = Pokemon_data.get_pokemon_info(team_member)
        stats = pokemon_info.get('stats', {})
        ordered_stat_values = np.array([stats[stat] for stat in stats])
        #calculate base stat total for pokemon
        base_stat_total = np.sum(ordered_stat_values)
        print(base_stat_total)
        #increment team stat total
        team_stat_total += base_stat_total

    minimum, maximum = 6, 9180
    coefficient = round((team_stat_total - minimum) / (maximum - minimum) , 3)
    print(f"TP Coefficient: {coefficient}")
    logger.debug("Printing TP coefficient")
    coefficient_label.config(text=f"TP Coefficient: {coefficient}")
    return
    

def start_teambuilder(logged_in_user):
    #creates the main application window
    root = tk.Toplevel()
    root.title("Pokemon Team Builder")

    #sets a custom size for the window
    root.geometry("1000x650") 

    #frame for scrollbar
    scrollbar_frame = tk.Frame(root)
    scrollbar_frame.pack(fill="both", expand=1)

    #canvas for scrollbar
    scrollbar_canvas = tk.Canvas(scrollbar_frame)
    scrollbar_canvas.pack(side="left", fill="both", expand=1)

    #scrollbar
    window_scrollbar = ttk.Scrollbar(scrollbar_frame, orient="vertical", command=scrollbar_canvas.yview)
    window_scrollbar.pack(side="right", fill="y")
    #scrollbar canvas
    scrollbar_canvas.configure(yscrollcommand=window_scrollbar.set)
    scrollbar_canvas.bind('<Configure>', lambda e: scrollbar_canvas.configure(scrollregion=scrollbar_canvas.bbox("all")))

    #frame to be scrolled within canvas (no need for sticky here)
    scrollbar_frame2 = tk.Frame(scrollbar_canvas)
    scrollbar_canvas.create_window((0, 0), window=scrollbar_frame2, anchor="nw")
    
    #get teams of the currently logged in user
    teams = load_team_from_file(logged_in_user)

    #listbox to display teams
    team_names_listbox = tk.Listbox(scrollbar_frame2, width = 20, height= 20)
    team_names_listbox.grid(row=0, column=0, rowspan=10, padx = 30, pady = 5, sticky="nsew")    
        
    #display names of teams in listbox for selection
    for team in teams:
        team_names_listbox.insert(tk.END, team.team_name)

    #function triggered when new team button is clicked
    def new_team_button_click():
        #for robustness: if the team name 'New Team' already exists, give user warning
        if "New Team" in team_names_listbox.get(0, tk.END):
            #if the user does not want to overwrite the file, return None to end function. Otherwise, proceed overwrite team
            proceed = messagebox.askyesno(title="Warning", message="There is already a team named 'New Team'. \nAre you sure you want to overwrite it?") 
            if proceed == False:
                return None
            
        #adds new blank team by running file operation function & appends to listbox
        user_team.clear()
        #clears displayed team
        update_team_display(team_members_listbox, user_team)
        #adds new name of team to listbox
        team_names_listbox.insert(tk.END, "New Team")
        #updates the team name label field
        team_name_label.config(text="Team Name: New Team")
        #clear the team name entry field
        team_name_entry.delete(0, tk.END)
        #handles file operation
        add_new_team_to_file(logged_in_user)

    #button for adding a new team
    new_team_button = ttk.Button(scrollbar_frame2, text="New Team", command=new_team_button_click)
    new_team_button.grid(row=11, column=0, pady=5)

    def delete_team_button_click():
        #assigns the value of the selected index from listbox to the variable selected team
        selected_team = team_names_listbox.get(tk.ACTIVE)
        if selected_team is not None: #only runs branch if a team is selected
            proceed = messagebox.askyesno(title="Confirm Delete", message=f"Are you sure you want to delete team '{selected_team}'?")
            if proceed == True:
                #deletes the selected team from the JSON file
                delete_team_from_file(logged_in_user, selected_team)
                team_names_listbox.delete(tk.ACTIVE)
                return
            else:
                return
        else:
            messagebox.showerror("Error","You must select a team to delete.")
            logger.error("No team was selected to be deleted.")
            return
       

    #button for deleting a currently existing team
    delete_team_button = ttk.Button(scrollbar_frame2, text="Delete Team", command=delete_team_button_click)
    delete_team_button.grid(row=12, column=0, pady=5)

    #creates a frame to store the displayed pokemon info that isn't malleable
    static_pokemon_info_frame = tk.Frame(scrollbar_frame2)
    static_pokemon_info_frame.grid(row=0, column=1, padx=5, pady=5, sticky="nsew")

    #label that says 'Pokemon name'
    name_label = ttk.Label(static_pokemon_info_frame, text="Species:")
    name_label.grid(row=0, column=0, pady=5)

    #labels for Pokemon information
    pokemon_name_label = ttk.Label(static_pokemon_info_frame, text="")
    pokemon_name_label.grid(row=1, column=0, pady=5)

    #label that says 'type'
    type_label = ttk.Label(static_pokemon_info_frame, text="Type:")
    type_label.grid(row=2, column=0, pady=5)

    #label for pokemon type
    type1_label = ttk.Label(static_pokemon_info_frame, text="")
    type1_label.grid(row=3, column=0, pady=5)

    #label for pokemon type
    type2_label = ttk.Label(static_pokemon_info_frame, text="")
    type2_label.grid(row=4, column=0, pady=5)

    #creates a label for the team name
    team_name_label = ttk.Label(scrollbar_frame2, text="Team Name: ")
    team_name_label.grid(row=1, column=1, pady=5)

    #creates an entry widget for the user to enter the team name
    team_name_entry = ttk.Entry(scrollbar_frame2)
    team_name_entry.grid(row=1, column=2, pady=5)

    #function to retrieve the entered team name
    def set_team_name(): #shows team name on display
        selected_team = team_names_listbox.get(tk.ACTIVE)
        entered_team_name = team_name_entry.get().strip()  #get the entered team name from the entry widget

        if not entered_team_name:  #if entry widget is empty, do nothing but show an error message
            messagebox.showerror("Error","Please enter a valid team name.")
            return

        if set_team_name_to_file(logged_in_user, selected_team, entered_team_name):
            team_name_label.config(text="Team Name: " + entered_team_name)
            print("Team Name: ", entered_team_name)
            team_names_listbox.delete(tk.ACTIVE)  #delete the old name
            team_names_listbox.insert(tk.ACTIVE, entered_team_name)  #insert the new name at the same index
            messagebox.showinfo("Success", "Team name updated successfully")
        else:
            messagebox.showinfo("Info", "Please save team before setting team name.")

        return entered_team_name

    #creates a button to get the team name
    set_team_name_button = ttk.Button(scrollbar_frame2, text="Set Team Name", command=set_team_name)
    set_team_name_button.grid(row=2, column=2, pady=5)
    
    #label for selecting pokemon
    pokemon_label = ttk.Label(scrollbar_frame2, text="Select Pokemon:")
    pokemon_label.grid(row=4, column=1)
    #combobox for selecting Pokemon
    pokemon_combobox = ttk.Combobox(scrollbar_frame2, values=pokemon_names)
    pokemon_combobox.grid(row=4, column=2, pady=5, columnspan=2)

    #frame for displaying pokemon sprite images
    sprite_frame = tk.Frame(scrollbar_frame2, highlightbackground="black", bg="white", highlightthickness=1, width = 150, height= 150)
    sprite_frame.grid(row=0, column=2, padx=20, pady=5, sticky="nsew")

    '''frame for displaying ability description'''
    ability_info_frame = tk.Frame(scrollbar_frame2, highlightbackground="steel blue", highlightthickness=1)
    ability_info_frame.grid(row=2, column=6)

    ability_name_label = tk.Label(ability_info_frame, text="Ability:")
    ability_name_label.grid(row=0)

    ability_desc = ttk.Label(ability_info_frame, wraplength=200)
    ability_desc.grid(row=1)

    #label for selecting ability
    select_ability_label = ttk.Label(scrollbar_frame2, text="Select Ability:")
    select_ability_label.grid(row=5, column=1, pady=5)

    #combobox for selecting ability
    ability_combobox = ttk.Combobox(scrollbar_frame2)
    ability_combobox.grid(row=5, column=2, pady=5, columnspan=2)
    ability_combobox.bind("<<ComboboxSelected>>", lambda: update_ability_info(ability_combobox, ability_name_label, ability_desc))

    '''frame for displaying move information'''
    #frame for move information/desccription
    move_info_frame = tk.Frame(scrollbar_frame2, highlightbackground="steel blue", highlightthickness=1)
    move_info_frame.grid(row=0, column=8, padx=10, pady=5, sticky="nsew")

    #label for name of move inside move infro frame
    move_name_label = ttk.Label(move_info_frame, text="Move:")
    move_name_label.grid(row=0)

    move_type = ttk.Label(move_info_frame, text="Type:")
    move_type.grid(row=1)

    #label for move base power
    move_power = ttk.Label(move_info_frame, text="Power:")
    move_power.grid(row=2)

    move_pp = ttk.Label(move_info_frame, text="PP:")
    move_pp.grid(row=3)

    move_accuracy = ttk.Label(move_info_frame, text="Accuracy:")
    move_accuracy.grid(row=4)

    move_dmg_class = ttk.Label(move_info_frame, text="Damage class:")
    move_dmg_class.grid(row=5)

    move_desc = ttk.Label(move_info_frame, wraplength=200)
    move_desc.grid(row=6)
    
    '''frame for move comboboxes'''
    #frame for pokemon moves
    moves_frame = tk.Frame(scrollbar_frame2)
    moves_frame.grid(row=0, column = 6, columnspan=2, padx=20, pady=5, sticky="nsew")

    #define move comboboxes
    move_comboboxes = []
    moves_label = ttk.Label(moves_frame, text="Select Moves:")
    moves_label.grid(row=0, column=0, padx=20, pady=5)
    
    #use for loop to create each move combobox with the same attributes
    for i in range(0,4):
        move_combobox = ttk.Combobox(moves_frame)
        move_combobox.grid(row = i + 1, column=0, padx=20, pady=5, columnspan=2)
        move_comboboxes.append(move_combobox)
        #bind hover event to comboboxes
        move_combobox.bind("<<ComboboxSelected>>", lambda event: update_move_info(event, move_comboboxes, move_name_label, move_type, move_power, move_pp, move_accuracy, move_dmg_class, move_desc))

    '''handling team members'''
    #button for adding Pokemon
    add_button = ttk.Button(scrollbar_frame2, text="Add Pokemon to Team", command=lambda: add_pokemon_to_team(pokemon_combobox, user_team, team_members_listbox, move_comboboxes))
    add_button.grid(row=7, column=1, pady=5, columnspan=2)

    #button for removing Pokemon
    remove_button = ttk.Button(scrollbar_frame2, text="Remove Pokemon from Team", command=lambda: remove_pokemon_from_team(team_members_listbox, user_team, move_comboboxes))
    remove_button.grid(row=8, column=1, pady=5, columnspan=2)

    #display the user's team
    team_members_listbox = tk.Listbox(scrollbar_frame2, height=6)
    team_members_listbox.grid(row=9, column=1, pady=5, columnspan=2)

    coefficient_label = ttk.Label(scrollbar_frame2, text="TP Coefficient:")
    coefficient_label.grid(row=9, column=6, pady=5, columnspan=2)

    #button to get the team power coefficient
    coefficient_button = ttk.Button(scrollbar_frame2, text="Get TP Coefficient", command=lambda: calculate_team_coefficient(team_members_listbox, coefficient_label))
    coefficient_button.grid(row=10, column=6, pady=5, columnspan=2)

    #button to show Pokemon info
    show_info_button = ttk.Button(scrollbar_frame2, text="Load Pokemon Info", command=lambda: show_pokemon_info(team_members_listbox, pokemon_name_label, type1_label, type2_label, move_comboboxes, ability_combobox, sprite_frame))
    show_info_button.grid(row=10, column=1, pady=5, columnspan=2)

    #save button click function
    def save_button_click():
        team_name = team_names_listbox.get(tk.ACTIVE)
        team = PokemonTeam(team_name, user_team)
        if save_team_to_file(logged_in_user, team_name, team):
            messagebox.showinfo("Success","Team saved successfully")
        else:
            messagebox.showerror("Error","Team could not be saved")


    def load_button_click():
        #get index of the currently selected item
        selected_team = team_names_listbox.get(tk.ACTIVE)

        if selected_team:
            logger.debug(f"Selected team: {selected_team}")  #statement for debugging
            #loads up the teams from JSON file corresponding to the logged in user
            teams = load_team_from_file(logged_in_user)
            logger.debug(f"Teams loaded from file: {teams}")  #statement for debugging
            #iterates for every team in the list of teams
            for team in teams:
                print("Team name: ", team.team_name) #statement for debugging

                for team_member in team.team_members:
                    print(f"Team member: {team_member}") #statement for debugging

                #update user_team and display if the selected team exists
                if team.team_name == selected_team:
                    #deletes any potentially existing values in the team name entry
                    team_name_entry.delete(0, tk.END)
                    #clear previous list of user's pokemon team (if applicable)
                    user_team.clear()
                    #add loaded team members to list
                    user_team.extend(team.team_members)
                    #update display of user's team with pokemon
                    update_team_display(team_members_listbox, user_team)
                    team_name_label.config(text="Team Name: " + team.team_name) #changes appeared team name
                    return
            
            logger.error("Team data not found.")
            messagebox.showerror("Load failed","No team was selected.")
        

    save_button = ttk.Button(scrollbar_frame2, text="Save Team", command=save_button_click)
    save_button.grid(row=11, column=1, pady=5, columnspan=2)

    load_button = ttk.Button(scrollbar_frame2, text="Load Team", command=load_button_click)
    load_button.grid(row=12, column=1, pady=5, columnspan=2)

    #waits until the user exits the program
    root.mainloop()

