## IMPORTS ##
import datetime
import json
from data import *
from os import listdir
from os.path import isfile

## CONSTANTS ##
DEFAULT_SETTINGS={"Rounds":0, # The JSON a Settings file should have by default 
                  "Channel":"", 
                  "From":"1970-01-01 00:00", 
                  "To":None} 

## CLASSES ##
class SettingsHandler(PresetHandler):
  """Class to Handle interactions with the Settings Files for a specified guild 
  """
  ## STATIC VALUES ##
  DEFAULT_CONTENT = DEFAULT_SETTINGS

  ## DYNAMIC VALUES ##
  DIRECTORY:str             # Holds the Directory all the guild's settings files are stored in.
  FILEPATH:str              # Holds the Filepath of the main file.
  presetCount:int           # Holds the current number of presets made. Defaults to 0.
  cache:dict[str, any]|None # Holds the current settings in memory until they need to be written

  ## CONSTRUCTOR ##
  def __init__(self, gid:str):
    """Creates a SettingsHandler Object
    Args:
      gid (str): The Guild ID the settings are attached to  
    """
    self.DIRECTORY = f"./data/settingsStorage/game/{gid}"
    self.FILEPATH = self.DIRECTORY + "/active.json"
    self.presetCount = self.getPresetCount()
    self.cache = None
  # End of __init__()


  ## ACCESSORS ##
  def getRounds(self) -> int:
    """Returns the Number of rounds to be played
    Returns:
      int: The number of rounds to be played
    """
    # Creates a cache if none exists
    if(self.cache == None):
      self.read()
    return(self.cache["Rounds"])
  # End of getRounds()

  def getQuotesChannel(self) -> str:
    """Returns the Channel to scrape for quotes
    Returns:
      int: The Channel to scrape for quotes
    """
    if(self.cache == None):
      self.read()
    return(self.cache["Channel"])
  # End of getQuotesChannel()

  def getFrom(self) -> datetime.datetime | None:
    """Returns the time quotes are valid from.
    Returns:
      str | None: The timestamp for the time that quotes are valid from. None indicates no start date.
    """ 
    # Creates a cache if none exists
    if(self.cache == None):
      self.read()
    return(self.cache["From"])
  # End of getFrom()

  def getTo(self) -> datetime.datetime | None:
    """Returns the time that quotes are valid to.
    Returns:
      str | None: The timestamp for the time that quotes are valid to. None indicates no end date.
    """
    # Creates a cache if none exists
    if(self.cache == None):
      self.read()
    return(self.cache["To"])
  # End of getTo()


  ## MUTATORS ##
  def setRounds(self, rounds:int) -> None:
    """Updates the settingsHandler Cache to indicate a new number of rounds to be played.\n
    Does not save to the related JSON file. saveCache() must be invoked for non-volatile changes.
    Args:
      rounds (int): the new number of rounds to be played.
    """
    # Creates a cache if none exists
    if(self.cache == None):
      self.read()
    self.cache["Rounds"] = rounds
  # End of setRounds()

  def setQuotesChannel(self, channel:int) -> None:
    """Updates the settingsHandler Cache to indicate a new quotes channel to be scraped.\n
    Does not save to the related JSON file. saveCache() must be invoked for non-volatile changes.
    Args:
      channel (int): the ID of the channel to scrape from.
    """
    # Creates a cache if none exists
    if(self.cache == None):
      self.read()
    self.cache["Channel"] = channel
  # End of setQuotesChannel()

  def setFrom(self, date:datetime.datetime | str | None) -> None:
    """Updates the settingsHandler Cache to indicate the new start point for valid quotes.\n
    Does not save to the related JSON file. saveCache() must be invoked for non-volatile changes.
    Args:
      from (datetime.datetime | str | None): the new start point for valid quotes as either a datetime object or string formatted Year-Month-Day Hour:Minute. None may be used to indicate no start point.
    """
    # Converts datetime to string for JSON storage 
    if(type(date) == str): # Check For Correct String Format
      date = datetime.datetime.strftime(date, "%Y-%m-%d %H:%M")
    if(type(date) != None): # NoneType should not be converted to a date 
      date = date.strptime("%Y-%m-%d %H:%M")
    
    # Creates a cache if none exists
    if(self.cache == None):
      self.read()
    self.cache["From"] = date
  # End of setFrom()

  def setTo(self, date:datetime.datetime | str | None) -> None:
    """Updates the settingsHandler Cache to indicate the new end point for valid quotes.\n
    Does not save to the related JSON file. saveCache() must be invoked for non-volatile changes.
    Args:
      from (datetime.datetime | str | None): the new end point for valid quotes as either a datetime object or string formatted Year-Month-Day Hour:Minute. None may be used to indicate no end point.
    """
    # Converts datetime to string for JSON storage 
    if(type(date) == str):  # Check For Correct String Format
      date = datetime.datetime.strftime(date, "%Y-%m-%d %H:%M")
    if(type(date) != None): # NoneType should not be converted to a date 
      date = date.strptime("%Y-%m-%d %H:%M")

    # Creates a cache if none exists
    if(self.cache == None):
      self.read()
    self.cache["To"] = date
  # End of setTo()
# End of settingsHandler