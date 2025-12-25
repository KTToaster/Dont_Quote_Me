## IMPORTS ##
from collections import OrderedDict
from datetime import datetime

from app.data import *
from app.data.PlayerHandler import *
from app.data.QuotesHandler import *
from app.data.SessionHandler import *
from app.data.SettingsHandler import *

## CLASSES ##
class JSONManager():
  """Class to Handle the connections with the bot and the file handlers
  """
  ## STATIC VALUES ##
  TIMEOUT_SECS = 1800                   # (constant) The amount of time, in seconds, before a cache is considered stale

  ## DYNAMIC VALUES ##
  __cache:OrderedDict[int, FileHandler] # Holds the list of the objects with currently-open caches, in the key-value pair guild_id:FileHandler
  CAPACITY:int                          # (constant) The Capacity of the cache
  datatype:type                         # The datatype to create new objects as 

  ## CONSTRUCTOR ##
  def __init__(self, capacity:int, datatype:type):
    self.__cache = OrderedDict()
    self.CAPACITY = capacity

    if issubclass(datatype, FileHandler):
      self.datatype = datatype
    else:
      raise TypeError("datatype must be a subclass of FileHandler")
  # End of __init__()

  ## PUBLIC METHODS ##
  def get(self, gid:int, toCache:bool=True) -> FileHandler:
    """Returns a FileHandler for a given guild ID
    Args:
      gid (int): The ID of the guild to return the FileHandler for
    Returns:
      FileHandler: The associated FileHandler
    """
    if(not(toCache)):
      return self.datatype(gid)

    if(gid in self.__cache.keys()):
      self.__cache.move_to_end(gid)
    else:
      self.cacheObj(gid)
      if(len(self.__cache.keys()) > self.CAPACITY):
        self.__cache.items()[0].clearCache(True)
        self.__cache.popitem(False)
    return self.__cache[gid] 
  # End of get()

  def cacheObj(self, gid:int) -> tuple[str,str]:
    """Manually Caches an object for a given guild ID
    Args:
      gid (int): The ID of the guild to cache a FileHandler for.
    Returns:
      tuple[str,str]: A Response Code, indicating either a warning, or success;\n
      A return message, which can be used to respond to the user.
    """
    if(gid in self.__cache.keys()):
      return WARNING_IND, "Object already cached."
    self.__cache[gid] = self.datatype(gid)
    self.__cache.move_to_end(gid)
    return SUCCESS_IND, "Object cached successfully."
  # End of cacheObj()

  def uncacheObj(self, gid:int, save:bool=True) -> tuple[str,str]:
    """Manually Uncaches an object for a given guild ID
    Args:
      gid (int): The ID of the guild to uncache a FileHandler for.
      save (bool, optional): Whether to save the cached item before clearing it. Defaults to True.
    Returns:
      tuple[str,str]: A Response Code, indicating either a warning, or success;\n
      A return message, which can be used to respond to the user.
    """
    if(gid in self.__cache.keys()):
      self.__cache[gid].clearCache(save)
      self.__cache.pop(gid)
      return SUCCESS_IND, "Object removed successfully."
    return WARNING_IND, "Object not Cached"
  # End of uncacheObj()
# End of JSONManager