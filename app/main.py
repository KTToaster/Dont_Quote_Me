## IMPORTS ##
import discord
from threading import Thread
import asyncio
from hypercorn.asyncio import serve
from hypercorn.config import Config

from app.bot.DQMClient import DQMClient
from app.web.WebServer import *
import app.config as cnfg

## CONSTANTS ##
TOKENFILE = "./core/envs/BotToken.env"  # The location of the Bot Token
client = None

## PROCEDURAL METHODS ##
def __fetchEnvData(filePath:str) -> str:
  """Fetches data from an ENV file
  Args:
    filePath (str): The path to the ENV file
  Returns:
    str: the data in the file
  """
  data = ""
  with open(filePath) as f:
    data = f.readline()
  return data
# End of __fetchEnvData()

async def initBot():
  """initialises the discord bot
  """
  intents = discord.Intents.default()
  intents.message_content = True
  global client
  client = DQMClient(intents=intents)
  await client.start(__fetchEnvData(TOKENFILE))
# End of initBot()

async def initWeb():
  """Initialises the Web Server
  """
  # Wait for bot to be defined
  while(client is None):
    await asyncio.sleep(0.1)

  # Create Web Server
  ws = WebServer(client)
  ws.app.debug = True
  config = Config()
  config.bind = ["127.0.0.1:5000"]

  # Serve Web Server
  await serve(ws.app, config)
# End of initWeb()

async def main():
  bot_task = asyncio.create_task(initBot())
  web_task = asyncio.create_task(initWeb())

  await asyncio.gather(bot_task, web_task)
# End of main()

## CODE START ##
if __name__ == "__main__":
  asyncio.run(main())
# EOF