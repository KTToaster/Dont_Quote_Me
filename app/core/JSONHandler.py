## IMPORTS ##
import discord
import json
import core.colouring as c
import random
import re

## CONSTANTS ##
DEFAULTCTX={"Channel":""}
SETTINGSFILE="./core/rules.json"
ALLQUOTES="./core/allQuotes.json"

## CLASSES ##
class JSONHandler():
  ## CONSTRUCTOR ##
  def __init__(self, guild:str):
    self.guild = guild
    self.gid = str(self.guild.id)

    # Add Guild to Settings file
    settings=JSONHandler.fetchJSON(SETTINGSFILE)
    if(self.gid not in settings):
      settings[self.gid] = {"Active":False, "Round":1, "Players":{}, "Context":{"Rounds":0, "Channel":""}}
    JSONHandler.updateJSON(SETTINGSFILE, settings)

    # Add Guild to Quotes file
    quotes = JSONHandler.fetchJSON(ALLQUOTES)
    if(self.gid not in quotes):
      quotes[self.gid] = {}
    JSONHandler.updateJSON(ALLQUOTES, quotes)
  # End of __init__()



  ## PUBLIC METHODS ##
  def setQChannel(self, value:str) -> str:
    """Updates the channel that the quotes are fetched from
    Args:
        value (str): The new Channel to fetch quotes from
    Returns:
        str: The Former Channel quotes were fetched from
    """
    settings=JSONHandler.fetchJSON(SETTINGSFILE)

    _v = settings[self.gid]["Context"]["Channel"]
    settings[self.gid]["Context"]["Channel"] = value

    JSONHandler.updateJSON(SETTINGSFILE, settings)
    return _v
  # End of setQChannel()


  def addPlayer(self, value:str) -> bool:
    """Adds a player to the list
    Args:
        value (str): The Player Being Added
    Returns:
        bool: Whether the player was successfully added (False if the player already exists)
    """
    settings=JSONHandler.fetchJSON(SETTINGSFILE)

    if(value in settings[self.gid]["Players"]):
      return False
    settings[self.gid]["Players"][value] = [value.upper()] # Actual name is added as an alias so that only the keys need to be checked when analysing quotes
    
    JSONHandler.updateJSON(SETTINGSFILE, settings)
    return True
  # End of addPlayer()


  def addAlias(self, player:str, value:list[str]) -> int:
    """Adds An Alias To a Player
    Args:
        player (str): The Player Being Given Aliases
        value (str): The List of Aliases
    Returns:
        int: success code, 0 for success, -1 for alias already existing, -2 for player not existing
    """
    settings=JSONHandler.fetchJSON(SETTINGSFILE)
    
    # Check Player Exists
    if(player not in settings[self.gid]["Players"]):
      return -2
    newAlias = ' '.join(value).upper()
    # Check if Alias Already Exists
    for player in settings[self.gid]["Players"]:
      if newAlias in settings[self.gid]["Players"][player]:
        return -1

    settings[self.gid]["Players"][player].append(newAlias)
    # Sorts it Descending, to ensure superstrings are found before substrings
    settings[self.gid]["Players"][player] = sorted(settings[self.gid]["Players"][player], key=len)
    settings[self.gid]["Players"][player].reverse()

    JSONHandler.updateJSON(SETTINGSFILE, settings)
    return 0
  # End of addAlias()


  def removePlayer(self, value:str) -> bool:
    """Removes a player from the list
    Args:
        value (str): The Player Being Removed
    Returns:
        bool: Whether the player was successfully removed (False if the player doesn't exist)
    """
    settings=JSONHandler.fetchJSON(SETTINGSFILE)

    if(value not in settings[self.gid]["Players"]):
      return False
    settings[self.gid]["Players"].pop(value) # Actual name is added as an alias so that only the keys need to be checked when analysing quotes
    
    JSONHandler.updateJSON(SETTINGSFILE, settings)
    return True
  # End of removePlayer()


  def removeAlias(self, player:str, value:list[str]) -> int:
    """Removes a list of Aliases from a specified player
    Args:
        player (str): The Player Having Aliases Removed
        value (list[str]): The list of Aliases Being removed
    Returns:
        int: success code, 0 for success, -1 for invalid alias, -2 for player not existing
    """
    settings=JSONHandler.fetchJSON(SETTINGSFILE)
    
    # Check Player Exists
    if(player not in settings[self.gid]["Players"]):
      return -2
    alias = ' '.join(value).upper()
    # Check if Alias Exists
    if(alias not in settings[self.gid]["Players"][player]):
      return -1
    # Ensure Alias is not the primary Alias
    if(alias == player):
      return -1 

    settings[self.gid]["Players"][player].append(alias)

    JSONHandler.updateJSON(SETTINGSFILE, settings)
    return 0
  # End of removeAlias()


  def clearPlayers(self) -> None:
    """Clears all The Players from a guild
    """
    settings=JSONHandler.fetchJSON(SETTINGSFILE)

    settings[self.gid]["Players"] = {}

    JSONHandler.updateJSON(SETTINGSFILE, settings)
  # End of clearPlayers()


  def clearContext(self) -> None:
    """Clears all The Context from a guild
    """
    settings=JSONHandler.fetchJSON(SETTINGSFILE)
    
    settings[self.gid]["Context"] = DEFAULTCTX

    JSONHandler.updateJSON(SETTINGSFILE, settings)
  # End of clearRules()


  def clearAliases(self, player:str=None) -> bool:
    """Clears all The Aliases from a guild or Specified player.
    Args:
        player (str, optional): The player that is having it's aliases cleared. Defaults to None.
    Returns:
        bool: Whether or not the Aliases could be cleared (returns false if the specified player doesn't exist)
    """
    settings=JSONHandler.fetchJSON(SETTINGSFILE)

    if(player is None):
      for p in settings[self.gid]["Players"]:
        settings[self.gid]["Players"][p] = p
    elif(player not in settings[self.gid]["Players"]):
      return False
    else:
      settings[self.gid]["Players"][player]=player

    JSONHandler.updateJSON(SETTINGSFILE, settings)
  # End of clearAliases()


  def listPlayers(self) -> list[str]:
    """Returns the list of players
    Returns:
        list[str]: The list of players
    """
    settings=JSONHandler.fetchJSON(SETTINGSFILE)
    return list(settings[self.gid]["Players"].keys())
  # End of listPlayers()


  def listContext(self) -> dict[str, any]:
    """Returns the list of rule's and their values
    Returns:
        dict[str, any]: The rule:value pairs
    """
    settings=JSONHandler.fetchJSON(SETTINGSFILE)
    return settings[self.gid]["Context"]
  # End of listContext()


  def listAliases(self, player:str=None) -> bool | dict[str, str]:
    """Returns a list of all aliases, or all aliases for a specified player
    Args:
        player (str, optional): The player that is specified. Defaults to None.
    Returns:
        bool | dict[str, str]: Returns the list of aliases, or false if the specified player doesn't exist
    """
    settings=JSONHandler.fetchJSON(SETTINGSFILE)
    if(player is None):                             # No Player Specified
      return settings[self.gid]["Players"].items()
    elif(player in settings[self.gid]["Players"]):  # Player Specified
      return settings[self.gid]["Players"][player]
    else:                                           # Player Does Not Exist
      return False
  # End of listAliases()


  def gameIsActive(self) -> bool:
    """Returns whether or not a game is ongoing
    Returns:
        bool: whether or not a game is ongoing
    """
    settings=JSONHandler.fetchJSON(SETTINGSFILE)
    return settings[self.gid]["Active"]
  # End of gameIsActive()


  def setActive(self, active:bool) -> None:
    settings=JSONHandler.fetchJSON(SETTINGSFILE)
    settings[self.gid]["Active"] = active
    JSONHandler.updateJSON(SETTINGSFILE, settings)
  # End of setActive


  def getChannel(self) -> str:
    """Returns the current quotes channel to pull from  
    Returns:
        str: the ID of the channel to pull from
    """
    settings=JSONHandler.fetchJSON(SETTINGSFILE)
    return settings[self.gid]["Context"]["Channel"]
  # End of getChannel()


  def nextQuote(self) -> dict[str, str] | bool:
    """Gets a random quote from the list of quotes, and removes it
    Returns:
        dict[str, str] | bool: the player, quote and context, returns false if there are no more quotes
    """
    quotes = JSONHandler.fetchJSON(ALLQUOTES)
    
    # No Quotes left
    if((len(quotes[self.gid])) == 0):
      return False
    
    # Selects a random quote
    player = list(quotes[self.gid].keys())[random.randint(0, len(quotes[self.gid])-1)]
    quote = list(quotes[self.gid][player].keys())[random.randint(0, len(quotes[self.gid][player])-1)]
    context = re.findall("[.,\-–—~]*", quotes[self.gid][player][quote])[0]
    
    # Removes quote to prevent duplicates
    quotes[self.gid][player].pop(quote)
    # Prevents players with no quotes from being queried
    if(len(quotes[self.gid][player]) == 0):
      quotes[self.gid].pop(player) 

    JSONHandler.updateJSON(ALLQUOTES, quotes)
    return {"Player":player, "Quote":quote, "Context":context}
  # End of nextQuote()


  def clearQuotes(self):
    """Clears all the quotes stored in the file
    """
    quotes = JSONHandler.fetchJSON(ALLQUOTES)
    quotes[self.gid] = {}
    JSONHandler.updateJSON(ALLQUOTES, quotes)
  # End of clearQuotes()


  def addQuote(self, quote:str, author:str, context:str) -> None:
    """adds quotes to the list of quotes
    Args:
        quote (str): the quote
        author (str): the quoted
        context (str): the context of the quote
    """
    quotes = JSONHandler.fetchJSON(ALLQUOTES)
    if(author not in quotes[self.gid]):
      quotes[self.gid][author] = {quote.strip():context}
    else:
      quotes[self.gid][author].update({quote.strip():context})
    JSONHandler.updateJSON(ALLQUOTES, quotes)
  # End of addQuote
  

  def resetCurrRound(self) -> None:
    """Resets the Round Counter
    """
    settings=JSONHandler.fetchJSON(SETTINGSFILE)
    settings[self.gid]["Round"] = 1
  # End of resetCurrRound()

  ## STATIC METHODS ##
  def fetchJSON(filePath:str) -> dict:
    jsonObj = None
    with open(filePath, 'r') as f:
      jsonObj = json.loads(f.read())
    return jsonObj
  # End of __fetchJSON()


  def updateJSON(filePath:str, object:dict) -> None:
    with open(filePath, "w") as f:
      f.write(json.dumps(object))
  # End of __updateJSON()

  ## PROCEDURAL METHODS ##
  def clearActive() -> None:
    """Resets all active games to false
    """
    settings = JSONHandler.fetchJSON(SETTINGSFILE)
    for guild in settings:
      settings[guild]["Active"] = False
    JSONHandler.updateJSON(SETTINGSFILE, settings)
    # End of clearActive()
# End of JSONHandler



