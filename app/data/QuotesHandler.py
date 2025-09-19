## IMPORTS ##
import json
import random
from data import *
from dataclasses import dataclass, asdict
from typing import TypeAlias, Literal
from data.SettingsHandler import SettingsHandler
from data.PlayerHandler import PlayerHandler

## CONSTANTS ##
DEFAULT_QUOTES = {} # The JSON a Quotes file should have by default
ALL_PARAM = "ALL"
CURRENT_PARAM = "CURRENT"
BOTH_PARAM = "BOTH"

## CLASSES ##
SingleQuoteType: TypeAlias = Literal["ALL", "CURRENT"]    # The valid literals that indicate which cache/file to operate on
QuoteType: TypeAlias = Literal["ALL", "CURRENT", "BOTH"]  # The valid literals that indicate which cache/file to operate on + a "both" literal, to indicate that both caches should be operated on.

@dataclass
class Quote:
  """A Dataclass containing the a quote and all it's metadata.
  """
  Quote:str
  Sent:str
  Context:str
  Sender:str
  Player:str
# End of Quote

class AllQuotesHandler(FileHandler):
  """Class to handle interactions with the quotes files for a specified guild
  """
  ## STATIC VALUES ##
  DEFAULT_CONTENT = DEFAULT_QUOTES

  ## DYNAMIC VALUES ##
  DIRECTORY:str                     # Holds the Directory all the guild's Quotes files are stored in.
  ALLPATH:str                       # Holds the Filepath of all quotes in the guild.
  CURRENTPATH:str                   # Holds the Filepath of currently valid quotes.
  currentCache:dict[str, any]|None  # Holds the current quotes in memory until they need to be written.
  allCache:dict[str, any]|None      # Holds all quotes in memory until they need to be written.
  
  ## CONSTRUCTOR ##
  def __init__(self, gid:str):
    """Creates an AllQuotesHandler Object
    Args:
      gid (str): The Guild ID the Quotes files are attached to
    """
    self.DIRECTORY = f"./data/quotesCache/{gid}"
    self.ALLPATH = self.DIRECTORY + "/all.json"
    self.CURRENTPATH = self.DIRECTORY + "/current.json"
    self.currentCache = None
    self.allCache = None
  # End of __init__()

  def nextQuote(self, players:PlayerHandler) -> Quote:
    """Retrieves the next valid quote from the current quotes cache and removes it.
    Does not save to the related JSON file. saveCache() must be invoked for non-volatile changes.
    Args:
      players (PlayerHandler): The PlayerHandler attached to the guild
    Returns:
      Quote: A Quote DataClass Object, containing all the relevant information of the quote.
    """
    # Creates a cache if none exists
    if(self.currentCache == None):
      self.read(self.CURRENTPATH, CURRENT_PARAM)

    # Randomly Selects a Quote from the cache
    quoted = random.choice(self.currentCache.keys())
    quote = random.choice(self.currentCache[quoted])
    self.currentCache[quoted].remove(quote)

    # Returns the quote as a Quote Object.
    return Quote(**quote)
  # End of nextQuote()

  ## MUTATORS ##
  def addAllQuote(self, quote:Quote, alias:str, players:PlayerHandler) -> tuple[str,str]:
    """Adds a quote to the 'All' Cache.
    Does not save to the related JSON file. saveCache() must be invoked for non-volatile changes.
    Args:
      quote (dict): the quote to add to the file
      alias (str): the player who said the quote
      players (PlayerHandler): The PlayerHandler attached to the guild
    Returns:
      tuple[str,str]: A response code, indicating either a success or error;\n
      A message explaining what has occurred, returnable to the end user
    """
    # Creates a cache if none exists
    if(self.allCache == None):
      self.read(self.ALLPATH, ALL_PARAM)

    # Get Unique Player Name from Alias
    players = players.getPlayers()
    player = None
    if(alias in players.keys()):  # Alias is a Name
      player = alias
    else:                         # Find the Name associated with the alias
      found = False
      for player, aliases in players.items():
        if alias in aliases:
          found = True
          break
      if(not(found)):
        return ERROR_IND, "Player Doesn't Exist"

    # Add Quote to Player
    if(player not in self.allCache):
      self.allCache[player] = []                # Creates new player
    elif(asdict(quote) in self.allCache[player].values()):
      return ERROR_IND, "Quote Already Exists"  # Prevents Duplicate Quotes
    self.allCache[player].append(asdict(quote))
    return SUCCESS_IND, f"Added \"{quote}\" to {player}"
  # End of addAllQuote()

  ## PUBLIC METHODS ##
  def fillCurrent(self) -> None:
    """Fills the Current Cache with all the data from the All Cache/File
    Does not save to the related JSON file. saveCache() must be invoked for non-volatile changes.
    """
    # Creates a cache if none exists
    if(self.allCache == None):
      self.currentCache = self.read(self.ALLPATH, None)
    else:
      self.currentCache = self.allCache
  # End of fillCurrentFile()

  def reset(self, cache:str=QuoteType) -> None:
    """Resets the cache to the default settings
    Does not save to the related JSON file. saveCache() must be invoked for non-volatile changes.
    Args:
      cache (QuoteType): The cache to reset to defaults, either "ALL", "CURRENT", or "BOTH"
    """
    if(cache == ALL_PARAM | cache == BOTH_PARAM):
      self.allCache = DEFAULT_QUOTES
    if(cache == CURRENT_PARAM | cache == BOTH_PARAM):
      self.currentCache == DEFAULT_QUOTES
  # End of reset()

  def saveCache(self, cache=QuoteType) -> None:
    """Saves the cache to the corresponding quotes file
    Args:
      cache (QuoteType): The cache to save to it's corresponding file, either "ALL", "CURRENT", or "BOTH"
    """
    # TODO: Check if any data has changed before writing (to reduce disk usage)
    if(cache == ALL_PARAM or cache == BOTH_PARAM):
      self.__write(self.allCache)
    if(cache == CURRENT_PARAM or cache == BOTH_PARAM):
      self.__write(self.currentCache)
  # End of saveCache()

  def clearCache(self, save:bool=True, cache=QuoteType) -> None:
    """Removes all information from the cache.
    Does not save to the related JSON file. saveCache() must be invoked for non-volatile changes.
    Args:
      save (bool, optional): Whether to save the cache before clearing it. Defaults to True.
      cache(QuoteType): The cache to remove all information from, either "ALL", "CURRENT" or "BOTH"
    """
    if(save):
      self.saveCache(cache)
    if(cache == ALL_PARAM or cache == BOTH_PARAM):
      self.allCache = None
    if(cache == CURRENT_PARAM or cache == BOTH_PARAM):
      self.currentCache = None
  # End of __clearCache()

  ## PRIVATE METHODS ##
  def __read(self, filePath:str, cacheData:SingleQuoteType|None=None) -> dict:
    """Reads data from the current settings file
    Args:
      filePath (str): The file to read from
      cacheData (str | None, optional): Which Cache to write data to, either ALL, CURRENT or None. Defaults to None.
    Returns:
      dict: The data read from the file
    """
    with open(filePath, "r+") as f:
      data = json.loads(f.read())
      # Fill with defaults if the file is new
      if(data == None):
        data = DEFAULT_QUOTES
        self.__write(DEFAULT_QUOTES)

      # Caching
      if(cacheData == ALL_PARAM):
        self.allCache = data
      elif(cacheData == CURRENT_PARAM):
        self.currentCache = data
  # end of __read()

  def __write(self, filePath:str, obj:dict) -> None:
    """Writes JSON data to a file
    Args:
      filePath (str): The file path to write data to.
      obj (dict): The object being written to the file.
    """
    with open(filePath, "w") as f:
      f.write(json.dumps(obj))
  # End of __write()
# End of AllQuotesHandler

class CurrQuotesHandler(FileHandler):
  pass
# End of CurrQuotesHandler