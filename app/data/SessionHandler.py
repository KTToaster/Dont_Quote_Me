## IMPORTS ##
import json
from data import *
from datetime import datetime
from data.QuotesHandler import QuotesHandler
from data.PlayerHandler import PlayerHandler
from data.SettingsHandler import SettingsHandler

## CONSTANTS ##
DEFAULT_SESSIONDETAILS={"Active":False, # The JSON a Session file should have by default
                        "Round":1,
                        "Started":"1970-01-01 00:00",
                        "Modified":"1970-01-01 00:00"}  


## CLASSES ##
class SessionHandler(FileHandler):
  """Class to handle interactions with the session files for a specified guild
  """
  ## STATIC VALUES ##
  DEFAULT_CONTENT = DEFAULT_SESSIONDETAILS
  
  ## DYNAMIC VALUES ##
  FILEPATH:str              # Holds the Filepath of the main file.
  cache:dict[str, any]|None # Holds the current settings in memory until they need to be written
  
  ## CONSTRUCTOR ##
  def __init__(self, gid:str):
    """Creates a SessionHandler Object
    Args:
      gid (str): The Guild ID the session is attached to
    """
    self.FILEPATH = f"./data/sessionInfo/{gid}.json"
    self.cache = None
  # End of __init__()
  
  
  ## ACCESSORS ##
  def getRound(self) -> int:
    """Returns the round number the session is currently on
    Returns:
      int: the round number the session is currently on. Returns 0 if the session is inactive.
    """
    # Creates a cache if none exists
    if(self.cache == None):
      self.read()

    # Checks for activity
    if(not(self.cache["Active"])):
      self.cache["Round"] = 0
    return self.cache["Round"]
  # End of getRound()
  
  def isActive(self) -> bool:
    """Returns whether or not the guild is actively running a session
    Returns:
      bool: whether or not the guild is actively running a session
    """
    # Creates a cache if none exists
    if(self.cache == None): 
      self.read()
    
    return self.cache["Active"]
  # End of isActive()

  ## MUTATORS ##
  def incrementRound(self, settings:SettingsHandler, quotes:QuotesHandler) -> tuple[str, str]:
    """Increments the current round and handles the associated functions
    Does not save to the related JSON file. saveCache() must be invoked for non-volatile changes.
    Args:
      settings (SettingsHandler): The Settings Handler for the corresponding guild
      quotes (QuotesHandler): The Quotes Handler for the corresponding guild
    Returns:
      tuple[str,str]: A Response Code, indicating either an error, Next Round (Round Number) or End Case;\n
      A return message, which can be used to respond to the user.
    """
    # Load to cache if required
    if(self.cache == None):
      self.read()
    
    # Check there is a round to increment
    if(not(self.cache["Active"])):
      return ERROR_IND, "Session is not active"
    
    # Increment Rounds
    self.cache["Round"] += 1
    _round = self.cache["Round"] 
    # Handle End of Session
    if(_round >= settings.getRounds):
      self.cache["Round"] = 0
      self.cache["Active"] = False
      self.clearCache(True) # Session will likely go stale as game is over
      return END_IND, quotes.nextQuote()
    # Update Modified Time
    self.cache["Modified"] = datetime.strftime(datetime.now(), "%Y-%m-%d %H:%M")
    return str(_round), quotes.nextQuote()
  # End of incrementRound()

  def setActive(self, active:bool) -> tuple[str, str]:
    """Updates whether or not there is an active session
    Does not save to the related JSON file. saveCache() must be invoked for non-volatile changes.
    Args:
      active (bool): whether or not there is an active session
    Returns:
      tuple[str,str]: A response code, indicating either an error ("Error"), the session is now active ("Start") or the session is now inactive ("End");\n
      A return message, which can be used to respond to the user 
    """
    # Creates a cache if none exists
    if(self.cache == None):
      self.read()

    # Determines user action based on how "Active" changes
    if(active == self.cache["Active"] == True): # Both Active
      return ERROR_IND, f"""An active session already exists
      Started: {self.cache["Started"]}
      Last Modified: {self.cache["Modified"]}"""
    elif(active == True):                       # Inactive to Active (Starting Session)
      self.cache["Started"] = datetime.strftime(datetime.now(), "%Y-%m-%d %H:%M")
      self.cache["Modified"] = self.cache["Started"]
      return START_IND, "Game Start"
    elif(active == self.cache["Active"]):       # Both Inactive
      return ERROR_IND, "No Active Session"
    return END_IND, "Ending Session"            # Active to Inactive (Ending Session)
  # End of setActive()
# End of SessionHandler