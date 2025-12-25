## IMPORTS ##
import discord

from app.data import *
from app.data.JSONManager import *

## CLASSES ##
class Scraper():
  """Handles Scraping Functions for a DQM Client
  """

  ## DYNAMIC VALUES ##
  channel:discord.channel     # The channel to scrape
  settings:SettingsHandler    # The settings that define which quotes should be scraped 
  allQuotes:AllQuotesHandler  # The handler that should manage the storage of scraped quotes
  

  ## CONSTRUCTOR ##
  def __init__(self, channel:discord.channel.TextChannel, 
               settings:SettingsHandler, allQuotes:AllQuotesHandler):
    pass
  # End of __init__()
  
  
  ## PUBLIC METHODS ##
  def fetchAllQuotes(self) -> None:
    pass
  # End of fetchAllQuotes()

  def addQuote(self) -> None:
    pass
  # End of addQuote()
  
  ## PRIVATE METHODS ##
  

# End of Scraper