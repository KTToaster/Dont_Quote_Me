## IMPORTS ##
from collections import OrderedDict
import discord
import os
import os.path as path
import json
import random
import re
from data import *
from data.PlayerHandler import PlayerHandler
from data.QuotesHandler import QuotesHandler
from data.SessionHandler import SessionHandler
from data.SettingsHandler import SettingsHandler
from datetime import datetime

## CLASSES ##
class JSONManager():
  """Class to Handle the connections with the bot and the file handlers
  """
  ## STATIC VALUES ##
  TIMEOUT_SECS = 1800               # (constant) The amount of time, in seconds, before a cache is considered stale

  ## DYNAMIC VALUES ##
  objects:dict[int, FileHandler]    # (private) Holds the list of all objects, in the key-value pair guild_id:Handler
  cache:OrderedDict[datetime, int]  # Holds the list of the objects with currently-open caches, in the key-value pair lastAccessed:guild_id
  CAPACITY:int                      # (constant) The Capacity of the cache
  datatype:type                     # The datatype to create new objects as 

  ## CONSTRUCTOR ##
  def __init__(self, capacity:int, datatype:type):
    self.objects = {}
    self.cache = OrderedDict()
    self.CAPACITY = capacity

    if issubclass(datatype, FileHandler):
      self.datatype = datatype
    else:
      raise TypeError("datatype must be a subclass of FileHandler")
  # End of __init__()
  
  def addObj(self, gid:int) -> tuple[str,str]:
    self.objects[gid] = self.datatype(gid)
  # End of addObj()

  def removeObj(self, gid:int) -> tuple[str, str]:
    pass
  # End of removeObj()

  def get(self, gid:int) -> FileHandler:
    pass
  # End of get()

  def access(self, gid:int) -> None:
    pass
  # End of access()

  def cacheObj(self, gid:int) -> tuple[str,str]:
    pass
  # End of cacheObj()

  def uncacheObj(self, gid:int) -> tuple[str,str]:
    pass
  # End of uncacheObj()