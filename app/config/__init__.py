## IMPORTS ##
from typing import Literal, TypeAlias

## CONSTANTS ##
DEBUG:bool = False

DEBUG_STANDARD = "Standard"
DEBUG_INFO = "Info"
DEBUG_ERROR = "Error"
DEBUG_WARNING = "Warning"
DEBUG_SUCCESS = "Success"

DebugType:TypeAlias = Literal["Standard", "Info", "Error", "Warning", "Success"]
ANSIESC = {
  "Standard":"\u001B[0m",
  "Reset":"\u001B[0m",
  "Error":"\u001B[31m",
  "Success":"\u001B[32m",
  "Warning":"\u001B[33m",
  "Info":"\u001B[36m"
  }


## PROCEDURAL METHODS ##
def debugPrint(message:str, debugType:DebugType="Standard", **kwargs):
  if(DEBUG):
    print(ANSIESC[debugType] + message + ANSIESC["Reset"], **kwargs)
# End of debugPrint()