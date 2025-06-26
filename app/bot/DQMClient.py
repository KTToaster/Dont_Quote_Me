## IMPORTS ##
import discord
from core.colouring import *
from core.JSONHandler import JSONHandler
from datetime import datetime
import re

## CONSTANTS ##
GENHELPFILE="./bot/messages/help/general.txt"
LISTHELPFILE="./bot/messages/help/list.txt"
RULEHELPFILE="./bot/messages/help/rules.txt"
INVALIDHELPFILE="./bot/messages/help/invalid.txt"

## CLASSES ##
class DQMClient(discord.Client):
  ## VALUES ##
  channel=None  # Holds The Channel This Client is Operating In
  guild=None    # Holds The Guild This Client is Operating In
  lastQuote={}  # Holds The Last Quote
  jh=None       # Holds The JSON-Handling Object

  ## PUBLIC METHODS ##
  async def on_ready(self) -> None:
    """Code for when the bot is active
    """
    JSONHandler.clearActive()
    print(f"{self.user}", end=" ")
    print(success("Online"))
  # End of on_ready()


  async def on_message(self, message:discord.message.Message) -> None:
    """Code for when a message is received
    Args:
        message (discord.message.Message): the received message
    """
    if(message.author==self.user):
      return
    if(message.content.upper().startswith("!DQM")):
      print(f"{info(message.author)}\n{message.content}\n")
      
      if(self.channel == None):
        self.channel=message.channel
      if(self.guild == None):
        self.guild=message.guild
      if(self.jh == None):
        self.jh=JSONHandler(self.guild)

      await self.__processMessage(message.content)
  # End of on_message()


  ## PRIVATE METHODS ##
  async def __processMessage(self, content:str) -> None:
    """Processes messages
    Args:
        content (str): The string to process
    """
    content=content.split(" ")[1:]
    # No Commands after invocation
    if(len(content)==0):
      await self.__invalid_()
      return
    # Checks for commands after invocation
    match(content[0].upper().removeprefix("/")):
      case "HELP":
        await self.__help_(content)   # Help Command
        return
      case "SET":
        if(self.jh.gameIsActive()):
          await self.__isRunningError_()
        else:
          await self.__set_(content)    # Set Command
        return
      case "ADD":
        if(self.jh.gameIsActive()):
          await self.__isRunningError_()
        else:
          await self.__add_(content)    # Add Command
        return
      case "REMOVE":
        if(self.jh.gameIsActive()):
          await self.__isRunningError_()
        else:
          await self.__remove_(content) # Remove Command
        return
      case "LIST":
        await self.__list_(content)   # List Command
        return
      case "CLEAR":
        if(self.jh.gameIsActive()):
          await self.__isRunningError_()
        else:
          await self.__clear_(content)  # Clear Command
        return
      case "START":
        if(self.jh.gameIsActive()):
          await self.__isRunningError_()
        else:
          await self.__start_()         # Start Command
        return
      case "NEXT":
        if(not self.jh.gameIsActive()):
          await self.__notRunningError_()
        else:
          await self.__next_()         # Start Command
        return
      case "END":
        if(not self.jh.gameIsActive()):
          await self.__notRunningError_()
        else:
          await self.__end_()         # Start Command
        return
      case _:
        await self.__invalid_()
  # End of __processMessage()


  async def __help_(self, content:list[str]) -> None:
    """Handles Help Commands 
    Args:
        content (list[str]): The Tokenised content being handled
    """
    # Loads Correct Response
    response=""
    with open(INVALIDHELPFILE, "r") as f:   # Invalid Query
      response=f.read()
    if(len(content)==1):
      with open(GENHELPFILE, "r") as f:     # General
        response=f.read()
    elif(len(content)==2):
      thisToken=content[1]
      if(thisToken=="rules"):
        with open(RULEHELPFILE, "r") as f:  # Rules
          response=f.read()
      elif(thisToken=="list"):
        with open(LISTHELPFILE, "r") as f:  # List 
          response=f.read()
    await self.channel.send(response)
  # End of __help_()


  async def __set_(self, content:list[str]) -> None:
    """Handles Set Commands
    Args:
        content (list[str]): The Tokenised content being handled
    """
    if(len(content)==3):  # Length Check
      if(content[1].upper()=="QUOTECHANNEL"):                     # Update Quotes Channel
        # Fetch Specified Channel
        quotesChannel = None
        try:
          quotesChannel=self.get_channel(int(content[2][2:-1]))
        except:
          self.__invalid_()
          return

        if(quotesChannel is not None):
          old=self.jh.setQChannel(content[2])
          await self.channel.send(f"**Updated Quotes Channel**\nPrevious Quotes Channel: {old}\nUpdated Quotes Channel: {content[2]}")
          await quotesChannel.send("I'm here now \>:)")
          await self.fetchAllQuotes()
          return
    await self.__invalid_() # Invalid Use of Set
  # End of __set_()


  async def __add_(self, content:list[str]) -> None:
    """Handles Add Commands
    Args:
        content (list[str]): The Tokenised content being handled
    """
    # Add Player
    if(len(content)==3):  # Length Check
      if(content[1].upper()=="PLAYER"): # Update Player List
        if(self.jh.addPlayer(content[2])):
          await self.channel.send(f"Added Player: **{content[2]}** To the list of players.")
        else:
          await self.channel.send(f"Cannot Add Player: **{content[2]}**, As they already exist.")
        return
    # Add Alias
    elif(len(content)>3):
      response=''
      if(content[1].upper()=="ALIAS"): # Update Alias List
        # Process List of Aliases
        code = self.jh.addAlias(content[2], ' '.join(content[3:]))
        if(code == 0):    # Valid Aliases
          response+=f"Added Alias: **{' '.join(content[3:])}** To the player **{content[2]}**"
        elif(code == -1): # Invalid Aliases
          response+=f"\nCould Not Add Alias: **{' '.join(content[3:])}** To the player **{content[2]}**, as a player already has this alias."
        else:             # Player doesn't exist
          response+=f"\nCould Not Add Alias: **{' '.join(content[3:])}** To the player **{content[2]}**, as the player doesn't exist."
        await self.channel.send(response)
        return
    # Invalid Use of Add
    await self.__invalid_()
  # End of __add_()


  async def __remove_(self, content:list[str]) -> None:
    """Handles Remove Commands
    Args:
        content (list[str]): The Tokenised content being handled
    """
    if(len(content)==3):  # Length Check
      if(content[1].upper()=="PLAYER"): # Update Player List
        if(self.jh.removePlayer(content[2])):
          await self.channel.send(f"Removed Player: **{content[2]}** From the list of players.")
        else:
          await self.channel.send(f"Could not remove Player **{content[2]}**, as they do not exist.")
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
        await self.channel.send(response)
        return
    await self.__invalid_() # Invalid Use of Remove
  # End of __remove_()


  async def __clear_(self, content:list[str]) -> None:
    """Handles Clear Commands
    Args:
        content (list[str]): The Tokenised content being handled
    """
    if(len(content)==2):  #Length Check
      if(content[1].upper()=="PLAYERS"):  # Clear Players
        self.jh.clearPlayers()
        await self.channel.send(f"Removed all Players")
        return
      if(content[1].upper()=="CONTEXT"):    # Clear Rules
        self.jh.clearContext()
        await self.channel.send(f"Reset to Default Rules")
        return
      if(content[1].upper()=="ALIASES"):  # Clear All Aliases
        self.jh.clearAliases()
        await self.channel.send(f"Removed all Aliases")
        return
    elif(len(content)==3):
      if(content[1].upper()=="ALIASES"):
        if(self.jh.clearAliases(content[2])):
          await self.channel.send(f"Removed all Aliases from **{content[2]}**")
        else:
          await self.channel.send(f"Could not remove Aliases from **{content[2]}**, as they do not exist")
        return
    await self.__invalid_() # Invalid Use of Remove
  # End of __clear_()


  async def __list_(self, content:list[str]) -> None:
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
        await self.channel.send(response)
        return
      if(content[1].upper()=="CONTEXT"):  # Clear Rules
        context=self.jh.listContext()
        await self.channel.send(f"(\n`Quote Channel:{context['Channel']}`)")
        return
      if(content[1].upper()=="ALIASES"):  # Clear All Aliases
        aliases=self.jh.listAliases()
        response="**Aliases:**"
        for alias in aliases:
          response+=f"\n{alias}"
        await self.channel.send(response)
        return
    elif(len(content)==3):
      if(content[1].upper()=="ALIASES"):
        aliases=self.jh.listAliases()
        response=f"**{content[2]}'s Aliases:**"
        for alias in aliases:
          response+=f"\n`{alias}`"
        await self.channel.send(response)
        return
    await self.__invalid_() # Invalid Use of Remove
  # End of __list_()


  async def __start_(self) -> None:
    """Starts the Game
    """
    # Gets next quote
    await self.fetchAllQuotes()
    self.lastQuote = self.jh.nextQuote()
    # Check for no more quotes
    if(type(self.lastQuote) == bool):
      await self.channel.send(f"There Are No more valid quotes in this channel")
      await self.__end_()
      return
    
    # Indicate Game is in progress
    self.jh.setActive(True)

    # Send next quote
    await self.channel.send(f"**GAME START**")
    await self.channel.send(f"**\"{self.lastQuote['Quote']}\"**\n")
    self.lastQuote["Message"] = self.channel.last_message
  # End of __next_()


  async def __next_(self) -> None:
    """Proceeds to the next round of the game
    """
    # Constructs Result of last quote
    response = f"This was said by: **{self.lastQuote['Player']}**\n"
    if(self.lastQuote["Context"] != ""):
      response += f"Context: **{self.lastQuote['Context']}**"
    await self.channel.send(response, reference=self.lastQuote["Message"])

    # Gets next quote
    self.lastQuote = self.jh.nextQuote()
    # Check for no more quotes
    if(type(self.lastQuote) == bool):
      await self.channel.send(f"There Are No more valid quotes in this channel")
      self.jh.setActive(False)
      await self.channel.send(f"**ENDING SESSION**\nHope you had fun \:)")    
      return
    
    # Send next quote
    await self.channel.send(f"**ROUND START**")
    await self.channel.send(f"**\"{self.lastQuote['Quote']}\"**\n")
    self.lastQuote["Message"] = self.channel.last_message
  # End of __next_()


  async def __end_(self) -> None:
    """Handles The End of a game
    """
    # Constructs Result of last quote
    response = f"This was said by: **{self.lastQuote['Player']}**\n"
    if(self.lastQuote["Context"] != ""):
      response += f"Context: **{self.lastQuote['Context']}**"
    await self.channel.send(response, reference=self.lastQuote["Message"])
    
    # Indicate Game is no longer in progress
    self.jh.setActive(False)

    # Game End Message
    await self.channel.send(f"**ENDING SESSION**\nHope you had fun \:)")    
  # End of __end_()


  async def __invalid_(self) -> None:
    """Handles Invalid Commands
    """
    await self.channel.send("Invalid Command.\nUse `!DQM /help` for info on valid commands.")
  # End of __invalid_()


  async def __isRunningError_(self) -> None:
    """Handles the user Changing settings when a game is running
    """
    await self.channel.send("This Command cannot be used when a game is in progress\nUse `!DQM /end` to end the current game.")
  # End of __isRunningError_()


  async def __notRunningError_(self) -> None:
    """Handles the user Changing settings when a game is running
    """
    await self.channel.send("No Game Currently Active.\nUse `!DQM /start` to start a new one.")
  # End of __isRunningError_()


  async def fetchAllQuotes(self, setGuild:str="") -> int:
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
      await self.channel.send("The Quotes channel is currently unset, use `!DQM /set quotechannel` in order to fetch quotes")
    if(qChannel is None):
      await self.channel.send("Sorry, We Could not fetch the quotes. Please try resetting the channel using `!DQM /set quotechannel`")
    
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