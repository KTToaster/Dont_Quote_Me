## IMPORTS ##
from quart import Quart, render_template, request, redirect, url_for
from data.JSONManager import *
from bot.DQMClient import DQMClient
import discord
import json
from colouring import *
import asyncio

class WebServer():
  app = Quart(__name__)
  
  ## CONSTRUCTOR ##
  def __init__(self, bot:DQMClient):
    ## PUBLIC METHODS##
    @self.app.route('/')
    @self.app.route('/index')
    @self.app.route('/host')
    async def hostRoute() -> str:
      return await render_template('index.html', pType='host')
    # End of indexRoute()


    @self.app.route('/rules')
    async def rulesRoute() -> str:
      return await render_template('rules.html')
    # End of rulesRoute()


    @self.app.route('/setup/host/')
    async def setupHostRoute(retry:bool=False) -> str:
      servers = {}
      channels = {}
      known = JSONHandler.fetchJSON(self.FILES["settings"])
      # Fetch List of Servers
      for server in known.keys():
        try:
          # Fetch details of server
          guild = bot.get_guild(int(server))
          servers[server] = guild.name
          channels[server] = {}
          # Fetch all channels in the server
          for channel in guild.channels:
            if(type(channel) != discord.TextChannel):
              continue
            channels[server][str(channel.id)] = channel.name
        except:
          print(error("Could not find " + server))
      return await render_template('setup/host.html', servers=servers, channels=channels, retry=retry)
    # End of setupGameRoute()


    @self.app.route('/setup/host/assignment')
    async def assignmentRoute() -> str:
      return await render_template('setup/player-assignment.html')
    # End of assignmentRoute()


    @self.app.route('/setup/player')
    async def setupPlayerRoute() -> str:
      return await render_template('setup/player.html')
    # End of setupPlayerRoute()


    @self.app.route('/play/player')
    async def voteRoute() -> str:
      return await render_template('vote.html')
    # End of playRoute()

    def validateChannel(server: str, channel:str) -> bool:
      """_summary_
      Args:
          server (str): _description_
          channel (str): _description_
      Returns:
          bool: _description_
      """
      try:
        server = int(server)
        channel = int(channel)
      except:
        print(error("Not Valid Integers"))
        return False
    
      # Check Server Exists
      known = JSONHandler.fetchJSON(self.FILES["settings"])
      if(str(server) not in known.keys()):
        print(error("Invalid Server"))
        return False
      
      # Checks Channel Exists
      for c in bot.get_guild(server).channels:
        # Ignore Non-Text Channels
        if(type(c) != discord.TextChannel):
          continue
        if(channel==c.id):
          return True
      print(error("Invalid Channel"))
      return False
    # End of validateChannel()

    @self.app.route('/play/host', methods=['GET', 'POST'])
    async def playRoute() -> str:
      # Type Validation
      server = request.args.get('s')
      channel = request.args.get('c')
      p1 = request.args.get('p1')
      a1 = request.args.get('a1').split(",")
      p2 = request.args.get('p2')
      a2 = request.args.get('a2').split(",")

      # Get All Quotes
      if(validateChannel(server, channel)):
        # Get The Channel
        guild = bot.get_guild(int(server))
        jh = JSONHandler(guild)
        jh.setQChannel(f"<#{str(channel)}>")
        jh.clearPlayers()


        # Add Players
        jh.addPlayer(p1)
        for alias in a1:
          if(alias != ""):
            jh.addAlias(p1, alias)
        jh.addPlayer(p2)
        for alias in a2:
          if(alias != ""):
            jh.addAlias(p2, alias)
        
        # Fetch Quotes List
        await bot.fetchAllQuotes(guild)
        return redirect(url_for('roundRoute', s=server, c=channel))
      
      # Invalid Channel
      return redirect(url_for('setupHostRoute', retry=True))
    # End of playRoute()

    @self.app.route("/round", methods=['GET', 'POST'])
    async def roundRoute():
      # Get Server + Channel
      server = request.args.get('s')
      channel = request.args.get('c')
      scoreboard = request.args.get('sb', default={})
      if(scoreboard == {}):
        scoreboard = {
          "Connor":0, 
          "Eloise":0, 
          "Hannah":0,
          "Jack":0, 
          "Minty":0, 
          "Niall":0, 
          "Ramiro":0, 
          }

      # Get Next Quote
      if(validateChannel(server, channel)):
        guild = bot.get_guild(int(server))
        jh = JSONHandler(guild)
        jh.setQChannel(f"<#{str(channel)}>")

        quote = jh.nextQuote()
        # No More Quotes
        if(type(quote) == bool):
          return redirect(url_for('endRoute', sb=scoreboard))
        # Next Quote Found
        return await render_template('play.html', s=server, c=channel, quote=quote, scoreboard=scoreboard)
      # Invalid Server/Channel Combo
      return redirect(url_for('setupHostRoute', retry=True))
    # End of roundRoute()

    @self.app.route('/end')
    async def endRoute() -> str:
      scoreboard = request.args.get('sb', default={})
      scoreboard = dict(json.loads(str(scoreboard)))
      scoreboard = dict(sorted(scoreboard.items(), key=lambda item: item[1], reverse=True))
      return await render_template('end.html', scoreboard=scoreboard)
    # End of endRoute()