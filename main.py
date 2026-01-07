import os
import eel
from backend.auth import recoganize
from backend.auth.recoganize import AuthenticateFace
from backend.feature import *
from backend.command import *



def start():
    
    eel.init("frontend") 
    
    play_assistant_sound()
    @eel.expose
    def init():
        try:
            eel.hideLoader()
        except:
            pass
        try:
            speak("Welcome to kitu")
            speak("Ready for Face Authentication")
            flag = recoganize.AuthenticateFace()
            if flag ==1:
                speak("Face recognized successfully")
                try:
                    eel.hideFaceAuth()
                except:
                    pass
                try:
                    eel.hideFaceAuthSuccess()
                except:
                    pass
                speak("Welcome to Your Assistant")
                try:
                    eel.hideStart()
                except:
                    pass
                play_assistant_sound()
            else:
                speak("Face not recognized. Please try again")
        except Exception as e:
            print(f"Init error: {e}")
        
    os.system('start msedge.exe --app="http://127.0.0.1:8000/index.html"')
    
    
    
    eel.start("index.html", mode=None, host="localhost", block=True) 

