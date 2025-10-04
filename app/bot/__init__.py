## CONSTANTS ##
# RESPONSES

AUTORESPONSES = {
  "INTRO":"./bot/responses/introduction.txt",           # The File Holding the response for an empty command
  "HELP":"./bot/responses/help/general.txt",            # The File Holding the response for /help 
  "LISTHELP":"./bot/responses/help/list.txt",           # The File Holding the response for /help list
  "RULEHELP":"./bot/responses/help/rules.txt",          # The File Holding the response for /help rules
  "INVALIDCOMM":"./bot/responses/invalid/general.txt",  # The File Holding the response for invalid commands
  "INVINACTIVE":"./bot/responses/invalid/inactive.txt", # The File Holding the response for commands that are invalid as there is no active session
  "INVACTIVE":"./bot/responses/invalid/active.txt",     # The File Holding the response for commands that are invalid as there is an active session
}
LOADEDFLAG = False

def loadAutoResponses():
  """Loads a list of preset responses for various commands into the AUTORESPONSES constant
  """
  if(LOADEDFLAG):
    return
  for key in AUTORESPONSES.keys():
    with open(AUTORESPONSES[key]) as f:
      AUTORESPONSES[key] = f.read()
  LOADEDFLAG = True
# End of loadCommands()
