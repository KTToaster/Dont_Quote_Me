## IMPORTS ##
from flask import Flask, render_template

## CONSTANTS ##
app = Flask (__name__)

## PROCEDURAL METHODS ##
@app.route('/')
@app.route('/index')
def indexRoute() -> str:
  return render_template('index.html')