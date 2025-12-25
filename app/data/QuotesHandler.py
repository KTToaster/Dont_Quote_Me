## IMPORTS ##
import random
from dataclasses import dataclass, asdict

from app.data import *
from app.data.PlayerHandler import PlayerHandler
from app.data.SettingsHandler import SettingsHandler

## CONSTANTS ##
DEFAULT_QUOTES = {} # The JSON a Quotes file should have by default
ALL_PARAM = "ALL"
CURRENT_PARAM = "CURRENT"
BOTH_PARAM = "BOTH"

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

class QuotesHandler(FileHandler):
  ## STATIC VALUES ##
  DEFAULT_CONTENT = DEFAULT_QUOTES
  
  ## DYNAMIC VALUES ##
  DIRECTORY:str # Holds the Directory all the guild's Quotes files are stored in.
# End of QuotesHandler

class AllQuotesHandler(QuotesHandler):
  """Class to handle interactions with the All Quotes File for a specified guild
  """
  ## CONSTRUCTOR ##
  def __init__(self, gid:str):
    """Creates an AllQuotesHandler Object
    Args:
      gid (str): The Guild ID the Quotes files are attached to
    """
    self.DIRECTORY = f"./data/quotesCache/{gid}"
    self.FILEPATH = self.DIRECTORY + "/all.json"
    self.cache = None
  # End of __init__()

  ## MUTATORS ##
  def addQuote(self, quote:Quote, alias:str, players:PlayerHandler) -> tuple[str,str]:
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
    if(self.cache == None):
      self.__read()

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
    if(player not in self.cache):
      self.cache[player] = []                   # Creates new player
    elif(asdict(quote) in self.cache[player].values()):
      return ERROR_IND, "Quote Already Exists"  # Prevents Duplicate Quotes
    self.cache[player].append(asdict(quote))
    return SUCCESS_IND, f"Added \"{quote}\" to {player}"
  # End of addQuote()
# End of AllQuotesHandler

class CurrQuotesHandler(FileHandler):
  """Class to handle interactions with the quotes files for a specified guild
  """
  ## CONSTRUCTOR ##
  def __init__(self, gid:str):
    """Creates a CurrQuotesHandler Object
    Args:
      gid (str): The Guild ID the Quotes files are attached to
    """
    self.DIRECTORY = f"./data/quotesCache/{gid}"
    self.FILEPATH = self.DIRECTORY + "/current.json"
    self.cache = None
  # End of __init__()

  ## ACCESSORS ##
  def nextQuote(self) -> Quote | None:
    """Retrieves the next valid quote from the current quotes cache and removes it.
    Does not save to the related JSON file. saveCache() must be invoked for non-volatile changes.
    Args:
      players (PlayerHandler): The PlayerHandler attached to the guild
    Returns:
      Quote: A Quote DataClass Object, containing all the relevant information of the quote.
    """
    # Creates a cache if none exists
    if(self.cache == None):
      self.__read()

    # Randomly Selects a Quote from the cache
    quoted = random.choice(self.cache.keys())
    quote = random.choice(self.cache[quoted])
    self.cache[quoted].remove(quote)

    # Returns the quote as a Quote Object.
    return Quote(**quote)
  # End of nextQuote()

  ## MUTATORS ##
  def fillCurrent(self, allQuotes:AllQuotesHandler, settings:SettingsHandler) -> None:
    """Fills the Current Cache with all the data from the All Cache/File
    Does not save to the related JSON file. saveCache() must be invoked for non-volatile changes.
    """
    # Creates a cache if none exists
    if(allQuotes.cache == None):
      all = self.__read(cacheData=False, filePath=allQuotes.FILEPATH)
      # TODO check quote meets settings
      for quote in all:
        print(quote)
    else:
      self.cache = allQuotes.cache
  # End of fillCurrentFile()

# End of CurrQuotesHandler