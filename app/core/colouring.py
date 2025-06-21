## IMPORTS ##
from termcolor import colored

## PROCEDURAL METHODS ##
def success(message:str):
  return colored(message, "green")
def info(message:str):
  return colored(message, "blue")
def error(message:str):
  return colored(message, "red")
def warning(message:str):
  return colored(message, "orange")