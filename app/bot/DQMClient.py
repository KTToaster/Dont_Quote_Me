## IMPORTS ##
import discord
from datetime import datetime
import re

from app.bot import *
from app.config import debugPrint as print
from app.config import *
from app.data import *
from app.data.JSONManager import *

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
    print("Online", DEBUG_SUCCESS)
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
      print(f"{(message.author)}\n{message.content}\n", DEBUG_INFO)

    # Process Message
    await self.__processMessage(message.content, message.channel)
  # End of on_message()


  ## PRIVATE METHODS ##
  async def __processMessage(self, content:str, channel:discord.TextChannel) -> None:
    """Processes messages based on parameters set through a user message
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
    if(sm.isActive):                                                # State: Active Game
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
      match(content[0].upper()):                                    # StateL Inactive Game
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
    """Handles Help Commands based on parameters set through a user message
    Args: 
      content (list[str]): The Tokenised content being handled
      channel (discord.channel): The channel to respond to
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
    """Handles Set Commands based on parameters set through a user message
    Args:
      content (list[str]): The Tokenised content being handled
      channel (discord.channel): The channel to respond to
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
    await self.__invalid_(channel, "/set")  # Invalid Use of Set
  # End of __set_()


  async def __add_(self, content:list[str], channel:discord.TextChannel) -> None:
    """Handles Add Commands based on parameters set through a user message
    Args:
      content (list[str]): The Tokenised content being handled
      channel (discord.channel): The channel to respond to
    """
    players:PlayerHandler = self.playerManager.get(channel.guild.id)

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
            await self.__invalid_(channel, "/add")
            await channel.send("(Incorrect Format)")
            return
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
    await self.__invalid_(channel, "/add")
  # End of __add_()


  async def __remove_(self, content:list[str], channel:discord.TextChannel) -> None:
    """Handles Remove Commands based on parameters set through a user message
    Args:
      content (list[str]): The Tokenised content being handled
      channel (discord.channel): The channel to respond to
    """
    players:PlayerHandler = self.playerManager.get(channel.guild.id)

    if(len(content)==3):  # Length Check
      match(content[1].upper()):
        case "PLAYER" | "PLAYERS":
          currentName = ""
          for token in content[2:]:                 # Generate Full Name
            if(token == "," and currentName != ""): # Remove Player from list
              response, message = players.removePlayer(currentName[:-1].title())
              await channel.send(message)
            else:
              currentName += token + " "
          if currentName != "":                     # Catch Last Player Name in list
            response, message = players.removePlayer(currentName[:-1].title())
            await channel.send(message)
          return
        case "ALIAS" | "ALIASES":
          playerName = ""
          if(":" not in content[3:-1]):                       # No Name/Alias Separator Token
            currentAlias = ""
            for token in content[2:]:
              if(token == "," and currentAlias != ""):        # Remove Alias from list
                response, message = players.removeAlias(currentAlias[:-1].title())
                await channel.send(message)
            if currentAlias != "":                            # Catch Last Player Name in list
              response, message = players.addAlias(currentAlias[:-1].title())
              await channel.send(message)
            return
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
            if(token == "," and currentAlias != ""):          # Remove alias from list
              response, message = players.removeAlias(playerName, currentAlias[:-1].title())
              await channel.send(message)
            else:
              currentAlias += token + " "
          if currentAlias != "":                              # Remove alias from list
            response, message = players.removeAlias(currentAlias[:-1].title(), playerName)
            await channel.send(message)
          return
    await self.__invalid_(channel, "/remove") # Invalid Use of Remove
  # End of __remove_()


  async def __clear_(self, content:list[str], channel:discord.TextChannel) -> None:
    """Handles Clear Commands based on parameters set through a user message
    Args:
      content (list[str]): The Tokenised content being handled
      channel (discord.channel): The channel to respond to
    """
    match(content[1].upper()):
      case "PLAYER" | "PLAYERS":              # Clear All Players
        players = self.playerManager.get(channel.guild.id)
        players.reset()
        await channel.send(f"Removed all Players")
        return
      case "CONTEXT" | "SETTINGS" | "RULES":  # Reset Settings to Default
        settings = self.settingsManager.get(channel.guild.id)
        settings.reset()
        await channel.send(f"Reset to Default Rules")
        return
      case "ALIAS" | "ALIASES":               # Clear All Aliases
        players:PlayerHandler = self.playerManager.get(channel.guild.id)
        playerName = " ".join(content[2:])
        response, message = players.clearAliases(playerName)
        await channel.send(message)
        return
    await self.__invalid_(channel, "/clear") # Invalid Use of Remove
  # End of __clear_()


  async def __list_(self, content:list[str], channel:discord.TextChannel) -> None:
    """Handles List Commands based on parameters set through a user message
    Args:
      content (list[str]): The Tokenised content being handled
      channel (discord.channel): The channel to respond to
    """
    match(content[1].upper()):
      case "PLAYER" | "PLAYERS":
        players:PlayerHandler = self.playerManager.get(channel.guild.id)
        presetNo = None
        if(len(content)>2):
          if(content[2].upper == "PRESET" and content[3].isdigit()):
            presetNo = content[3]
          else:
            self.__invalid_(channel, "/list")
            return
        players.getPresetInfo(presetNo)
        return
      case "CONTEXT" | "SETTINGS" | "RULES":
        settings:SettingsHandler = self.settingsManager.get(channel.guild.id)
        presetNo = None
        if(len(content)>2):
          if(content[2].upper == "PRESET" and content[3].isdigit()):
            presetNo = content[3]
          else:
            self.__invalid_(channel, "/list")
            return
        settings.getPresetInfo(presetNo)
        return
      case "ALIAS" | "ALIASES":
        players:PlayerHandler = self.playerManager.get(channel.guild.id)
        response = players.getPlayerInfo(content[2])
        if(response == None):
          self.__invalid_(channel, "/list")
          channel.send("Could not find player to list aliases for")
          return
        channel.send(response)
        return
      case "PRESET" | "PRESETS":
        if(len(content)==3):
          if(content[2] == "PLAYERS" | "PLAYER"):
            players:PresetHandler = self.playerManager.get(channel.guild.id)
            count = players.getPresetCount()
            await channel.send(f"**{count} Presets:**")
            for i in range(count):
              await channel.send(players.getPresetInfo(i))
            return
          if(content[2] == "CONTEXT" | "SETTINGS" | "RULES"):
            settings:PresetHandler = self.settingsManager.get(channel.guild.id)
            count = settings.getPresetCount()
            await channel.send(f"**{count} Presets:**")
            for i in range(count):
              await channel.send(settings.getPresetInfo(i))
            return
    await self.__invalid_(channel, "/list")
  # End of __list_()


  async def __start_(self, channel:discord.TextChannel) -> None:
    """Starts the Game
    Args:
      channel (discord.channel): The channel to respond to
    """
    # Create Required Objects
    allQuotes:AllQuotesHandler = self.quoteManagerA.get(channel.guild.id)
    currQuotes:CurrQuotesHandler = self.quoteManagerC.get(channel.guild.id)
    settings:SettingsHandler = self.settingsManager.get(channel.guild.id)
    session:SessionHandler = self.sessionManager.get(channel.guild.id)
    
    # Fill Quotes File
    currQuotes.fillCurrent(allQuotes)

    # Get Current Quote
    thisQuote = currQuotes.nextQuote()
    self.lastQuotes[channel.guild.id] = thisQuote

    # Indicate Game is in progress
    ind, message = session.setActive(True)

    # Send next quote
    # TODO: Better Responses
    await channel.send(f"{message}")
    if(ind == SUCCESS_IND):
      ind, roundMessage = session.incrementRound(settings)
      await channel.send(f"*{roundMessage}*")
      await channel.send(f"**\"{thisQuote.Quote}\"**\n")
  # End of __start_()


  async def __next_(self, channel:discord.TextChannel) -> None:
    """Proceeds to the next round of the game
    Args:
      channel (discord.channel): The channel to respond to
    """
    settings:SettingsHandler = self.settingsManager.get(channel.guild.id)
    session:SessionHandler = self.sessionManager.get(channel.guild.id)
    ind, roundMessage = session.incrementRound(settings)
    
    if(ind == END_IND):
      self.__end_(channel)
      return
    
    # Respond to previous quote
    lastQuote = self.lastQuotes[channel.guild.id]
    response = f"This was said by: **{lastQuote.Player}**\n"
    if(lastQuote.Context != ""):
      response += f"Context: **{lastQuote.Context}**"
    await channel.send(response)
    
    currQuotes:CurrQuotesHandler = self.quoteManagerC.get(channel.guild.id)

    # TODO: check if there are no quotes left
    thisQuote = currQuotes.nextQuote()
    if(thisQuote == None):
      await channel.send("No Available Quotes")
      self.__end_()
      return
    
    self.lastQuotes[channel.guild.id] = thisQuote

    await channel.send(f"**{roundMessage}**")
    await channel.send(f"**\"{thisQuote.Quote}\"**\n")
  # End of __next_()


  async def __end_(self, channel:discord.TextChannel) -> None:
    """Handles The End of a game
    Args:
      channel (discord.channel): The channel to respond to
    """
    # Respond to previous quote
    lastQuote = self.lastQuotes[channel.guild.id]
    response = f"This was said by: **{lastQuote.Player}**\n"
    if(lastQuote.Context != ""):
      response += f"Context: **{lastQuote.Context}**"
    await channel.send(response)
    
    session:SessionHandler = self.sessionManager.get(channel.guild.id)
    _, message = session.setActive(False)
    await channel.send(message)
    return
  # End of __end_()


  async def __save_(self, content:list[str], channel:discord.TextChannel) -> None:
    """Handles the saving of a preset based on parameters set through a user message
    Args:
      content (list[str]): The Tokenised content being handled
      channel (discord.TextChannel): the channel to respond to 
    """
    presets:PresetHandler
    # Check for preset type
    match(content[1].upper()):
      case "PLAYER" | "PLAYERS":
        presets = self.playerManager.get(channel.guild.id)
      case "RULES" | "SETTINGS":
        presets = self.settingsManager.get(channel.guild.id)
      case _:
        self.__invalid_(channel, "/save")
        return
    # Check for optional preset number
    if(len(content) >= 3):
      if(content[2].isdigit() and int(content[2]) <= presets.getPresetCount()):
        _, message = presets.savePreset(content[2])
        await channel.send(message)
        return
      self.__invalid_(channel, "/save")
      return
    presets.savePreset()
    await channel.send(message)
  # End of __save_()

  async def __load_(self, content:list[str], channel:discord.TextChannel) -> None:
    """Handles loading a preset based on parameters set through user messages
    Args:
      content (list[str]): The Tokenised content being handled
      channel (discord.TextChannel): the channel to respond to
    """
    presets:PresetHandler
    # Check for preset type
    match(content[1].upper()):
      case "PLAYER" | "PLAYERS":
        presets = self.playerManager.get(channel.guild.id)
      case "RULES" | "SETTINGS":
        presets = self.settingsManager.get(channel.guild.id)
      case _:
        self.__invalid_(channel, "/load")
        return
    # Check for Preset Number
    if(len(content) >= 3):
      if(content[2].isdigit() and int(content[2])):
        _, message = presets.loadPreset(content[2])
        await channel.send(message)
        return
    self.__invalid_(channel, "/save")
    return
  # End of __load_()

  async def __invalid_(self, channel:discord.TextChannel, command:str|None=None) -> None:
    """Handles Invalid Commands
    Args:
      channel (discord.TextChannel): the channel to respond to 
      command (str|None): The command that caused the invalid function to trigger. Defaults to None.
    """
    if(command == None):
      await channel.send(AUTORESPONSES["INVALID"])
      return
    await channel.send(f"Invalid use of {command}.\nUse /help {command} for info on usage")
  # End of __invalid_()

  async def fetchAllQuotes(self, channel:discord.TextChannel, setGuild:str="") -> int:
    """Saves all the Quotes to a json file
    Args:
      channel (discord.TextChannel): the channel to respond to 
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