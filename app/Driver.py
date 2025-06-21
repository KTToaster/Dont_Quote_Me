## IMPORTS ##
import discord
from bot.DQMClient import DQMClient
from web.WebServer import *
from multiprocessing import Process

## CONSTANTS ##
TOKENFILE = "./core/envs/BotToken.env"  # The location of the Bot Token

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

def initBot():
  """initialises the discord bot
  """
  intents = discord.Intents.default()
  intents.message_content = True
  client = DQMClient(intents=intents)
  client.run(__fetchEnvData(TOKENFILE))
# End of initBot()


def initWeb():
  """Initialises the Web Server
  """
  app.run(debug=True)
# End of initWeb()

## CODE START ##
if __name__ == "__main__":
  # Creates The Bot Process #
  botProcess = Process(target=initBot)
  botProcess.start()
  # Creates The Web Process #
  webProcess = Process(target=initWeb)
  webProcess.start()
  # Runs the Bot & Web Processes
  botProcess.join()
  webProcess.join()
# EOF