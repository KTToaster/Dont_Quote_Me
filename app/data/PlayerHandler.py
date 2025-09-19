## IMPORTS ##
import json
from data import *
from os import listdir
from os.path import isfile

## CONSTANTS ##
DEFAULT_PLAYERS={}  # The JSON a Players file should have by default

## CLASSES ##
class PlayerHandler(PresetHandler):
  """Class to Handle interactions with the Player Files for a specified guild
  """
  ## STATIC VALUES ##
  DEFAULT_CONTENT = DEFAULT_PLAYERS

  ## DYNAMIC VALUES ##
  DIRECTORY:str             # Holds the Directory all the guild's player files are stored in.
  FILEPATH:str              # Holds the Filepath of the main file.
  presetCount:int           # Holds the current number of presets made. Defaults to 0.
  cache:dict[str, any]|None # Holds the current player info in memory until they need to be written
  
  ## CONSTRUCTOR ##
  def __init__(self, gid:str):
    """Creates a PlayerHandler Object
    Args:
      gid (str): The Guild ID the settings are attached to  
    """
    self.DIRECTORY = f"./data/settingsStorage/players/{gid}"
    self.FILEPATH = self.DIRECTORY + "/active.json"
    self.presetCount = self.getPresetCount()
    self.cache = None
  # End of __init__()

  ## ACCESSORS ##
  def getPlayerInfo(self, name:str) -> str | None:
    """Returns the information about a player as formatted string
    Args:
      name (str): The name of the player to get info about
    Returns:
      str | None: The formatted string containing all relevant information about a player. Returns None if the player does not exist.
    """
    if self.cache == None:
      self.read()

    if name not in self.cache.keys():
      return None

    response = f"__**{name}**__\n"
    for alias in self.cache[name]:
      response += f"\t`{alias}` "
    return response
  # End of getPlayerInfo()
  
  ## MUTATORS ##
  def addPlayer(self, name:str) -> tuple[str,str]:
    """Adds a player to the list of players.
    Does not save to the related JSON file. saveCache() must be invoked for non-volatile changes.
    Args:
      name (str): The name of the player to add
    Returns:
      tuple[str,str]: A Response Code, indicating either an error, or success;\n
      A return message, which can be used to respond to the user.
    """
    name = name.title()
    if self.cache == None:
      self.read()
    if name in self.cache.keys():
      return ERROR_IND, "Player Already Exists"
    self.cache[name] = [name]
    return SUCCESS_IND, "Added Player."
  # End of addPlayer()

  def addAlias(self, name:str, alias:str) -> tuple[str,str]:
    """Adds an Alias to an existing player
    Does not save to the related JSON file. saveCache() must be invoked for non-volatile changes.
    Args:
      name (str): The name of the player to add the alias to
      alias (str): The alias to add to the player
    Returns:
      tuple[str,str]: A Response Code, indicating either an error, or success;\n
      A return message, which can be used to respond to the user.
    """
    name = name.title()
    alias = alias.title()
    if self.cache == None:
      self.read()
    if name not in self.cache.keys():
      return ERROR_IND, "Player Doesn't Exist."
    for player in self.cache.keys():
      if alias in self.cache[player]:
        return ERROR_IND, f"{player} already has the alias \"{alias}\""
    self.cache[player].append[alias]
    return SUCCESS_IND, f"Added alias: \"{alias}\" to the player: \"{player}\""
  # End of addAlias()

  def removePlayer(self, name:str) -> tuple[str,str]:
    """Removes a player from the list of people who can be quoted
    Does not save to the related JSON file. saveCache() must be invoked for non-volatile changes.
    Args:
      name (str): The name of the player to remove
    Returns:
      tuple[str,str]: A Response Code, indicating either an error, or success;\n
      A return message, which can be used to respond to the user.
    """
    name = name.title()
    if self.cache == None:
      self.read()
    if name not in self.cache.keys():
      return ERROR_IND, "Player doesn't exist."
    self.cache.pop(name)
    return SUCCESS_IND, "Successfully removed player"
  # End of removePlayer()

  def removeAlias(self, alias:str, name:str="") -> tuple[str,str]:
    """Removes an alias from a the list of aliases. A player can be specified for efficiency, but has no effect on the code's functionality.
    Does not save to the related JSON file. saveCache() must be invoked for non-volatile changes.
    Args:
      alias (str): The alias to remove
      name (str, optional): The player to remove the alias from, if known. Defaults to "".
    Returns:
      tuple[str,str]: A Response Code, indicating either an error, or success;\n
      A return message, which can be used to respond to the user.
    """
    name = name.title()
    alias = alias.title()
    # Name is known -- More Efficient
    if name != "" and name in self.cache.keys():
      if alias in self.cache[name]:
        self.cache[name].remove(alias)
        return SUCCESS_IND, f"Successfully removed alias: \"{alias}\" from {name}"
      return ERROR_IND, f"{name} doesn't have the alias \"{alias}\""
    # Name is unknown -- must be found.
    for name in self.cache.keys():
      if alias in self.cache[name]:
        self.cache[name].remove(alias)
        return SUCCESS_IND, f"Successfully removed alias: \"{alias}\" from {name}"
    return ERROR_IND, f"The alias \"{alias}\" does not exist."
  # End of removeAlias()

  def clearAliases(self, name:str="") -> tuple[str,str]:
    """Clears all aliases, either from the entire cache, or a specified player
    Does not save to the related JSON file. saveCache() must be invoked for non-volatile changes.
    Args:
      name (str, optional): The player to clear aliases from. Defaults to "".
    Returns:
      tuple[str,str]: A Response Code, indicating either an error, or success;\n
      A return message, which can be used to respond to the user.
    """
    if self.cache == None:
      self.read()

    name = name.title()
    if name == "":
      for name in self.cache.keys():
        self.cache[name] = [name]
      return SUCCESS_IND, "All aliases cleared"
    elif name in self.cache.keys():
      self.cache[name] = [name]
      return SUCCESS_IND, f"All aliases cleared from {name}"
    return ERROR_IND, f"The player \"{name}\" does not exist."
  # End of clearAliases()
# End of PlayerHandler