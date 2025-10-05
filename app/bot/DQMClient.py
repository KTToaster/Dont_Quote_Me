## IMPORTS ##
import discord
from colouring import *
from bot import *
from data import *
from data.JSONManager import *
from datetime import datetime
import re

## CLASSES ##
class DQMClient(discord.Client):
  ## DYNAMIC VALUES ##
  lastQuotes:dict[int, Quote] # The last quote for each server 
  playerManager:JSONManager   # The JSONManager that handles the interactions between the Client and the PlayerHandlers
  quoteManagerC:JSONManager   # The JSONManager that handles the interactions between the Client and the CurrQuotesHandlers
  quoteManagerA:JSONManager   # The JSONManager that handles the interactions between the Client and the AllQuotesHandlers
  sessionManager:JSONManager  # The JSONManager that handles the interactions between the Client and the SessionHandlers
  settingsManager:JSONManager # The JSONManager that handles the interactions between the Client and the SettingsHandlers

  ## CONSTRUCTOR ##
  def __init__(self, intents:discord.Intents, **options:any):
    super().__init__(intents, **options)
    self.lastQuotes={}
    self.playerManager=JSONManager(MAX_PLAHANDLERS, PlayerHandler)
    self.quoteManagerC=JSONManager(MAX_QUOHANDLERS, CurrQuotesHandler)
    self.quoteManagerA=JSONManager(MAX_QUOHANDLERS, AllQuotesHandler)
    self.sessionManager=JSONManager(MAX_SESHANDLERS, SessionHandler)
    self.settingsManager=JSONManager(MAX_SETHANDLERS, SettingsHandler)
    loadAutoResponses()
  # End of __init__()


  ## PUBLIC METHODS ##
  async def on_ready(self) -> None:
    """Code for when the bot is active
    """
    print(f"{self.user}", end=" ")
    print(success("Online"))
  # End of on_ready()


  async def on_message(self, message:discord.message.Message) -> None:
    """Code for when a message is received
    Args:
      message (discord.message.Message): the received message
    """
    # Ignore Own Messages
    if(message.author==self.user):
      return
    # Only Respond to messages with the !DQM Prefix
    if(message.content.upper().startswith("!DQM")):
      print(f"{info(message.author)}\n{message.content}\n")

    # Process Message
    await self.__processMessage(message.content, message.channel)
  # End of on_message()


  ## PRIVATE METHODS ##
  async def __processMessage(self, content:str, channel:discord.TextChannel) -> None:
    """Processes messages
    Args:
      content (str): The string to process
      channel (discord.channel): The channel to respond to
    """
    # Split into Keywords
    content=content.split(" ")[1:]
    
    # Stateless Commands
    if(len(content)==0):  # No Commands Only Prefix  
      channel.send(AUTORESPONSES["INTRO"])
      return
    match(content[0].upper()):
      case "HELP":        # Help Commands
        self.__help_(content, channel)
        return
      case "LIST":        # List Details
        self.__list_(content, channel)
        return
      case "SAVE":        # Save Preset
        self.__save_(content, channel)

    # State-Based Commands
    sm:SessionHandler = self.sessionManager.get(channel.guild.id)
    if(sm.isActive):
      match(content[0].upper()):
        case "NEXT":                                                # Next Round
          self.__next_(channel)
          return
        case "END":                                                 # End Session
          self.__end_(channel)
          return
        case "START" | "SET" | "ADD" | "REMOVE" | "CLEAR" | "LOAD": # Invalid commands (State-Based)
          channel.send(AUTORESPONSES["INVACTIVE"])
          return
        case _:                                                     # Invalid command
          channel.send(AUTORESPONSES["INVALID"])
          return
    else:
      match(content[0].upper()):
        case "START":         # Start Session
          self.__start_(channel)
          return
        case "SET":           # Set Setting
          self.__set_(content, channel)
          return
        case "ADD":           # Add Player
          self.__add_(content, channel)
          return
        case "REMOVE":        # Remove Player/Alias
          self.__remove_(content, channel)
          return
        case "CLEAR":         # Clear Aliases/Players
          self.__clear_(content, channel)
          return
        case "LOAD":          # Load Preset
          self.__load_(content, channel)
          return
        case "NEXT" | "END":  # Invalid commands (State-Based)
          channel.send(AUTORESPONSES["INVINACTIVE"])
          return
        case _:               # Invalid command
          channel.send(AUTORESPONSES["INVALID"])
          return
  # End of __processMessage()


  async def __help_(self, content:list[str], channel:discord.TextChannel) -> None:
    """Handles Help Commands 
    Args:
      content (list[str]): The Tokenised content being handled
    """
    # Loads Correct Response
    response=AUTORESPONSES["INVALID"]         # Invalid By Default
    if(len(content)==1):
      response=AUTORESPONSES["HELP"]          # General Help Response
    elif(len(content)==2):
      thisToken=content[1]
      if(thisToken=="rules"):
        response = AUTORESPONSES["RULEHELP"]  # Rule-Specific Help Response
      elif(thisToken=="list"):
        response = AUTORESPONSES["LISTHELP"]  # List-Command Specific Help Response
    await channel.send(response)
  # End of __help_()


  async def __set_(self, content:list[str], channel:discord.TextChannel) -> None:
    """Handles Set Commands
    Args:
      content (list[str]): The Tokenised content being handled
    """
    if(len(content)==3):  # Length Check
      match(content[1].upper()):
        case "QUOTESCHANNEL" | "QUOTECHANNEL":  # Update Quotes Channel
          quotesChannel=self.get_channel(int(content[2][2:-1]))

          if(quotesChannel is not None):
            # Update Handler
            settings:SettingsHandler = self.settingsManager.get(channel.guild.id)
            old = settings.getQuotesChannel()
            settings.setQuotesChannel(quotesChannel.id)
            # TODO: Better response message
            await channel.send(f"**Updated Quotes Channel**\nPrevious Quotes Channel: {old}\nUpdated Quotes Channel: {content[2]}")
            await self.fetchAllQuotes()
            return
    await self.__invalid_(channel, "set") # Invalid Use of Set
  # End of __set_()


  async def __add_(self, content:list[str], channel:discord.TextChannel) -> None:
    """Handles Add Commands
    Args:
      content (list[str]): The Tokenised content being handled
    """
    players:PlayerHandler=self.playerManager.get(channel.id)

    if(len(content)>=3):  # Length Check
      match(content[1].upper()):
        case "PLAYER" | "PLAYERS":  # Add List of players (Comma Separated)
          currentName = ""
          for token in content[2:]:                 # Generate Full Name
            if(token == "," and currentName != ""): # Add Name to Players
              response, message = players.addPlayer(currentName[:-1].title())
              await channel.send(message)
            else:
              currentName += token + " "
          if currentName != "":                     # Catch Last Player Name in list
            response, message = players.addPlayer(currentName[:-1].title())
            await channel.send(message)
          return
        case "ALIAS" | "ALIASES": # Update Alias List for a specified player
          playerName = ""
          if(":" not in content[3:-1]):                       # No Name/Alias Separator Token
            await self.__invalid_(channel, "ADD")
            await channel.send("(Incorrect Format)")
          separatorPos = content.index(":")                   # Find where the Name/Alias Separator is 
          for token in content[2:separatorPos]:               # Generate Full Name
            if(token == ":"):
              playerName = playerName.title()[:-1]  
              if(players.getPlayerInfo(playerName) == None):  # Check Player Exists
                await channel.send(f"No Player with the name '{playerName}'.\nPlease check the spelling and try again")
                return
              break
            playerName += token + " "
          currentAlias = ""
          for token in content[separatorPos:]:
            if(token == "," and currentAlias != ""):          # Add Name to Players
              response, message = players.addAlias(playerName, currentAlias[:-1].title())
              await channel.send(message)
            else:
              currentAlias += token + " "
          if currentAlias != "":                              # Catch Last Player Name in list
            response, message = players.addAlias(playerName, currentAlias[:-1].title())
            await channel.send(message)
          return
    # Invalid Use of Add
    await self.__invalid_()
  # End of __add_()


  async def __remove_(self, content:list[str], channel:discord.TextChannel) -> None:
    """Handles Remove Commands
    Args:
        content (list[str]): The Tokenised content being handled
    """
    if(len(content)==3):  # Length Check
      if(content[1].upper()=="PLAYER"): # Update Player List
        if(self.jh.removePlayer(content[2])):
          await channel.send(f"Removed Player: **{content[2]}** From the list of players.")
        else:
          await channel.send(f"Could not remove Player **{content[2]}**, as they do not exist.")
        return
    elif(len(content)>3):
      if(content[1].upper()=="ALIAS"): # Update Alias List
        # Process List of Aliases
        response=''
        code = self.jh.removeAlias(content[2], ' '.join(content[3:]))
        if(code == 0):    # Valid Aliases
          response+=f"Removed Alias: **{' '.join(content[3:])}** From the player **{content[2]}**"
        elif(code == -1): # Invalid Aliases
          response+=f"\nCould Not Remove Alias: **{' '.join(content[3:])}** From the player **{content[2]}**, as it doesn't exist."
        else:             # Player doesn't exist
          response+=f"\nCould Not Remove Alias: **{' '.join(content[3:])}** From the player **{content[2]}**, as the player doesn't exist."
        await channel.send(response)
        return
    await self.__invalid_() # Invalid Use of Remove
  # End of __remove_()


  async def __clear_(self, content:list[str], channel:discord.TextChannel) -> None:
    """Handles Clear Commands
    Args:
        content (list[str]): The Tokenised content being handled
    """
    if(len(content)==2):  #Length Check
      if(content[1].upper()=="PLAYERS"):  # Clear Players
        self.jh.clearPlayers()
        await channel.send(f"Removed all Players")
        return
      if(content[1].upper()=="CONTEXT"):    # Clear Rules
        self.jh.clearContext()
        await channel.send(f"Reset to Default Rules")
        return
      if(content[1].upper()=="ALIASES"):  # Clear All Aliases
        self.jh.clearAliases()
        await channel.send(f"Removed all Aliases")
        return
    elif(len(content)==3):
      if(content[1].upper()=="ALIASES"):
        if(self.jh.clearAliases(content[2])):
          await channel.send(f"Removed all Aliases from **{content[2]}**")
        else:
          await channel.send(f"Could not remove Aliases from **{content[2]}**, as they do not exist")
        return
    await self.__invalid_() # Invalid Use of Remove
  # End of __clear_()


  async def __list_(self, content:list[str], channel:discord.TextChannel) -> None:
    """Handles List Commands
    Args:
        content (list[str]): The Tokenised content being handled
    """
    if(len(content)==2):  #Length Check
      if(content[1].upper()=="PLAYERS"):  # Clear Players
        players=self.jh.listPlayers()
        response="**Players:**"
        for player in players:
          response+=f"\n{player}"
        await channel.send(response)
        return
      if(content[1].upper()=="CONTEXT"):  # Clear Rules
        context=self.jh.listContext()
        await channel.send(f"(\n`Quote Channel:{context['Channel']}`)")
        return
      if(content[1].upper()=="ALIASES"):  # Clear All Aliases
        aliases=self.jh.listAliases()
        response="**Aliases:**"
        for alias in aliases:
          response+=f"\n{alias}"
        await channel.send(response)
        return
    elif(len(content)==3):
      if(content[1].upper()=="ALIASES"):
        aliases=self.jh.listAliases()
        response=f"**{content[2]}'s Aliases:**"
        for alias in aliases:
          response+=f"\n`{alias}`"
        await channel.send(response)
        return
    await self.__invalid_() # Invalid Use of Remove
  # End of __list_()


  async def __start_(self, channel:discord.TextChannel) -> None:
    """Starts the Game
    """
    # Gets next quote
    await self.fetchAllQuotes()
    self.lastQuote = self.jh.nextQuote()
    # Check for no more quotes
    if(type(self.lastQuote) == bool):
      await channel.send(f"There Are No more valid quotes in this channel")
      await self.__end_()
      return
    
    # Indicate Game is in progress
    self.jh.setActive(True)

    # Send next quote
    await channel.send(f"**GAME START**")
    await channel.send(f"**\"{self.lastQuote['Quote']}\"**\n")
    self.lastQuote["Message"] = channel.last_message
  # End of __next_()


  async def __next_(self, channel:discord.TextChannel) -> None:
    """Proceeds to the next round of the game
    """
    # Constructs Result of last quote
    response = f"This was said by: **{self.lastQuote['Player']}**\n"
    if(self.lastQuote["Context"] != ""):
      response += f"Context: **{self.lastQuote['Context']}**"
    await channel.send(response, reference=self.lastQuote["Message"])

    # Gets next quote
    self.lastQuote = self.jh.nextQuote()
    # Check for no more quotes
    if(type(self.lastQuote) == bool):
      await channel.send(f"There Are No more valid quotes in this channel")
      self.jh.setActive(False)
      await channel.send(f"**ENDING SESSION**\nHope you had fun \:)")    
      return
    
    # Send next quote
    await channel.send(f"**ROUND START**")
    await channel.send(f"**\"{self.lastQuote['Quote']}\"**\n")
    self.lastQuote["Message"] = channel.last_message
  # End of __next_()


  async def __end_(self, channel:discord.TextChannel) -> None:
    """Handles The End of a game
    """
    # Constructs Result of last quote
    response = f"This was said by: **{self.lastQuote['Player']}**\n"
    if(self.lastQuote["Context"] != ""):
      response += f"Context: **{self.lastQuote['Context']}**"
    await channel.send(response, reference=self.lastQuote["Message"])
    
    # Indicate Game is no longer in progress
    self.jh.setActive(False)

    # Game End Message
    await channel.send(f"**ENDING SESSION**\nHope you had fun \:)")    
  # End of __end_()


  async def __save_(self, content:list[str], channel:discord.TextChannel) -> None:
    pass
  # End of __save_()

  async def __load_(self, content:list[str], channel:discord.TextChannel) -> None:
    pass
  # End of __load_()

  async def __invalid_(self, channel:discord.TextChannel, command:str|None=None) -> None:
    """Handles Invalid Commands
    """
    if(command == None):
      await channel.send(AUTORESPONSES["INVALID"])
      return
    await channel.send(f"Invalid use of {command}.\nUse /help {command} for info on usage")
  # End of __invalid_()

  async def fetchAllQuotes(self, channel:discord.TextChannel, setGuild:str="") -> int:
    """Saves all the Quotes to a json file
    Args:
        setGuild (str, optional): Updates the guild to fetch quotes for 
    Returns:
        int: The number of quotes saved
    """
    
    if(setGuild != ""):
      self.guild=setGuild
      self.jh=JSONHandler(self.guild)

    # Resets the Quotes    
    self.jh.clearQuotes()

    # Find The Quotes Channel
    qChannel = self.jh.getChannel()
    try:
      qChannel = self.get_channel(int(qChannel[2:-1]))
    except(ValueError):
      await channel.send("The Quotes channel is currently unset, use `!DQM /set quotechannel` in order to fetch quotes")
    if(qChannel is None):
      await channel.send("Sorry, We Could not fetch the quotes. Please try resetting the channel using `!DQM /set quotechannel`")
    
    # Initialise Message Scraper
    epoch = datetime.strptime("08/04/2023, 23:16", "%m/%d/%Y, %H:%M")
    quotePatterns = ["[\"\'“”‘’]+(.+)[\"\'“”‘’]", "(.+)\s*-"]
    authorPatterns = ["[\"\'“”‘’].*?[\"\'“”‘’]\s*-\s*(.+)$", '.*?\s*-\s*(.+)$']
    messages = []

    # Scrape Messages
    async for message in qChannel.history(oldest_first=True, after=epoch, limit=2147483647):
      # Ignores bot messages
      if(message.author == self.user):
        continue

      # Check if the quote has been processed (used for breaks)
      found = False

      # Check if the message has a valid quote
      thisQuote = ""
      thisAuthor = ""
      thisCtx = ""
      for pattern in quotePatterns:
        try:
          thisQuote = re.findall(pattern, message.content)[0]
        except: # No Quote Found
          continue
        # Find Author
        for pat in authorPatterns:
          try:
            thisAuthor = re.findall(pat, message.content)[0]
          except:
            continue
            

          # Check if the author is a player
          for player in self.jh.listPlayers():
            for alias in self.jh.listAliases(player):
              if(thisAuthor.upper().startswith(alias)):
                thisCtx = thisAuthor[len(alias):]
                thisAuthor = player
                # Print Quote
                print("\n" + thisQuote, end=" - ")
                print(info(thisAuthor), end=" ")

                # Add Quote to JSON
                self.jh.addQuote(thisQuote, thisAuthor, thisCtx)
                found=True
                break
            if(found):
              break
          if(found):
            break
        if(found):
          break
    print("")
    
  # End of fetchAllQuotes()
# End of DQMClient