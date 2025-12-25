## IMPORTS ##
from abc import ABC
import json
from os import listdir
from os.path import isfile

## CONSTANTS ##
SUCCESS_IND = "S" # Used to indicate Success across the Data Handlers
ERROR_IND = "E"   # Used to indicate Errors across the Data Handlers
WARNING_IND = "W" # Used to indicate Warnings across the Data Handlers
END_IND = "F"     # Used to indicate an End Case across the Data Handlers
START_IND = "N"   # Used to indicate a Start case across the Data Handlers

TIMEOUT_SECS = 1800   # The default number of seconds before timing out a cache
MAX_PLAHANDLERS = 32  # The Maximum number of PlayerHandlers to Cache
MAX_QUOHANDLERS = 32  # The Maximum number of QuoteHandlers to Cache
MAX_SESHANDLERS = 256 # The Maximum number of SessionHandlers to Cache
MAX_SETHANDLERS = 128 # The Maximum number of SettingsHandlers to Cache

## CLASSES ## 
class FileHandler(ABC):
  """Parent Class for The Handler Objects.
  """
  ## STATIC VALUES ##
  DEFAULT_CONTENT:dict  # The JSON the Handler's file should have by default
  
  ## DYNAMIC VALUES ##
  FILEPATH:str              # Holds the Filepath of the file the non-volatile  data is stored in
  cache:dict[str, any]|None # Holds the current settings in memory until they need to be written

  ## PUBLIC METHODS ##
  def saveCache(self) -> None:
    """Saves the cache to the current settings file
    """
    # TODO: Check if any data has changed before writing (to reduce disk usage)
    self.__write(self.cache)
  # End of saveCache()
  
  def clearCache(self, save:bool=True) -> None:
    """Removes all information from the cache.
    Does not save to the related JSON file. saveCache() must be invoked for non-volatile changes.
    Args:
      save (bool, optional): Whether to save the cache before clearing it. Defaults to True.
    """
    if(save):
      self.saveCache()
    self.cache = None
  # End of clearCache()

  def reset(self) -> None:
    """Resets the cache to the default settings
    Does not save to the related JSON file. saveCache() must be invoked for non-volatile changes.
    """
    self.cache = self.DEFAULT_CONTENT
  # End of reset()
  
  ## PRIVATE METHODS ##
  def __read(self, cacheData:bool=True, filePath=None) -> dict:
    """Reads data from the current settings file
    Args:
      cacheData (bool, optional): Whether or not to cache the read data. Defaults to True.
    Returns:
      dict: The data read from the file
    """
    with open(self.FILEPATH, 'r+') as f:
      data = json.loads(f.read())
      # Fill with defaults if the file is new
      if(data == None):
        data = self.DEFAULT_CONTENT
        self.__write(self.DEFAULT_CONTENT)
      
      # Caching
      if(cacheData):
        self.cache = data
      return data
  # end of __read()
  
  def __write(self, obj:dict, filePath:str=None) -> None:
    """Writes JSON data to a file
    Args:
      obj (dict): The JSON data to write
      filePath (str, optional): The file path to write data to. Defaults to None, using the current settings file's path.
    """
    # Default Filepath
    if filePath == None:
      filePath = self.FILEPATH
    # Write Data
    with open(filePath, "w") as f:
      f.write(json.dumps(obj))
  # End of __write()
# End of FileHandler

class PresetHandler(FileHandler):
  """Parent class for Handler Objects that allow for Presets
  """
  ## DYNAMIC VALUES ##
  presetCount:int # Holds the current number of presets made. Defaults to 0.

  def getPresetCount(self) -> int:
    """Returns the number of current player presets there are for the guild
    Returns:
      int: The number of current player presets there are for the guild.
    """
    presetCount = 0
    for file in listdir(self.DIRECTORY):
      if isfile(file) and "preset" in file:
        presetCount += 1
    return presetCount
  # End of getPresetCount()

  def getPresetInfo(self, preset:int=None) -> str:
    """Returns The Details of a specified player preset
    Args:
      preset (int | None): the preset number to return the details of. Returns the active preset if None 
    Returns:
      str: The details of the specified player preset
    """
    # Retrieve preset info as a JSON object
    presetInfo = None
    if preset == None:
      presetInfo = self.__read()
    elif isfile(self.DIRECTORY + f"/preset_{preset}"):
      presetInfo = self.__read(False, self.DIRECTORY+f"/preset_{preset}")
    else:
      return "Preset Could Not Be Found."
    
    # Construct Response Message
    response = f"**Preset {preset}**\n```"
    for player in presetInfo.keys():
      response += self.getPlayerInfo(player)

    return response
  # End of getPreset()
  
  def savePreset(self, preset:int=None) -> tuple[str,str]:
    """Saves the current settings to a preset file. 
    Args:
      preset (int, optional): The preset number to overwrite. Defaults to None, creating a new preset, if possible.
    Returns:
      tuple[str,str]: A response code, indicating either a success or error;\n
      A message explaining what has occurred, returnable to the end user
    """
    # TODO: Response Codes
    # Loads Data To Cache
    if(self.cache == None):
      self.__read()

    # Construct filename
    presetPath = self.DIRECTORY + "/preset_"
    if(preset == None): # Creates new preset file
      presetPath += str(presetCount) + ".json"
      self.presetCount += 1
      open(presetPath+".json", "w+")    
    else:               # Overwrites existing preset
      presetPath += str(preset) + ".json"
    self.__write(self.cache, presetPath)
  # End of savePreset()

  def loadPreset(self, preset:int) -> tuple[str,str]:
    """Overwrites the cache with a given preset, stored in a file.
    Does not save to the related JSON file. saveCache() must be invoked for non-volatile changes.
    Args:
      preset (int): The preset to load.
    Returns:
      tuple[str,str]: A response code, indicating either a success or error;\n
      A message explaining what has occurred, returnable to the end user
    """
    # Construct Filepath
    presetPath = self.DIRECTORY + "/preset_" + str(preset) + ".json"
    
    # Read data
    try: 
      with open(self.FILEPATH, 'r') as f:
        data = json.loads(f.read())
        self.cache = data
        return SUCCESS_IND, f"Preset {preset} loaded"
    except(FileNotFoundError):
      return ERROR_IND, f"Preset {preset} could not be loaded, as it does not exist."
  # End of loadPreset()