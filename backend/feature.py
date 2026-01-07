# import playsound
# import eel


# @eel.expose
# def playAssistantSound():
#     music_dir = "frontend\\assets\\audio\\start_sound.mp3"
#     playsound(music_dir)


from compileall import compile_path
import os
import re
from shlex import quote
import struct
import subprocess
import time
import webbrowser
import eel
from hugchat import hugchat 
import pvporcupine
import pyaudio
import pyautogui
import pywhatkit as kit
import pygame
from backend.command import speak
from backend.config import ASSISTANT_NAME
import sqlite3

from backend.helper import extract_yt_term, remove_words
conn = sqlite3.connect("jarvis.db")
cursor = conn.cursor()
# Initialize pygame mixer
pygame.mixer.init()

# Define the function to play sound
@eel.expose
def play_assistant_sound():
    sound_file = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "frontend", "assets", "audio", "start_sound.mp3")
    if os.path.exists(sound_file):
        pygame.mixer.music.load(sound_file)
        pygame.mixer.music.play()
    else:
        print(f"Audio file not found: {sound_file}")
    
    
def openCommand(query):
    try:
        query = query.replace(ASSISTANT_NAME,"")
        query = query.replace("open","")
        query = query.lower()
        
        app_name = query.strip()

        if app_name != "":
            # Dictionary of web services
            web_services = {
                'youtube': 'https://www.youtube.com',
                'google': 'https://www.google.com',
                'gmail': 'https://mail.google.com',
                'github': 'https://github.com',
                'facebook': 'https://www.facebook.com',
                'twitter': 'https://www.twitter.com',
                'instagram': 'https://www.instagram.com',
                'linkedin': 'https://www.linkedin.com',
                'reddit': 'https://www.reddit.com',
                'stackoverflow': 'https://stackoverflow.com',
                'whatsapp': 'https://web.whatsapp.com',
                'telegram': 'https://web.telegram.org',
                'discord': 'https://discord.com',
                'spotify': 'https://www.spotify.com',
                'netflix': 'https://www.netflix.com',
                'amazon': 'https://www.amazon.com',
            }
            
            # Check if it's a web service
            if app_name in web_services:
                speak("Opening " + app_name)
                webbrowser.open(web_services[app_name])
                return
            
            # Try system commands database
            try:
                cursor.execute( 
                    'SELECT path FROM sys_command WHERE LOWER(name) LIKE ?', ('%' + app_name + '%',))
                results = cursor.fetchall()

                if len(results) != 0:
                    speak("Opening " + app_name)
                    os.startfile(results[0][0])
                    return

            except Exception as db_error:
                print(f"Database error: {db_error}")
            
            # Try web commands database
            try:
                cursor.execute(
                    'SELECT url FROM web_command WHERE LOWER(name) LIKE ?', ('%' + app_name + '%',))
                results = cursor.fetchall()
                
                if len(results) != 0:
                    speak("Opening " + app_name)
                    webbrowser.open(results[0][0])
                    return
            except Exception as db_error:
                print(f"Database error: {db_error}")
                
            # Fallback: try to open using system
            speak("Opening " + app_name)
            try:
                os.system('start ' + app_name)
            except Exception as e:
                print(f"Error opening {app_name}: {e}")
                speak("I couldn't find that application. Try saying 'open google' or 'open youtube'")
    except Exception as e:
        print(f"Open command error: {e}")
        speak("Something went wrong trying to open that application")


def PlayYoutube(query):
    search_term = extract_yt_term(query)
    speak("Playing "+search_term+" on YouTube")
    kit.playonyt(search_term)


def hotword():
    porcupine=None
    paud=None
    audio_stream=None
    try:
       
        # pre trained keywords    
        porcupine=pvporcupine.create(keywords=["kitu","alexa"]) 
        paud=pyaudio.PyAudio()
        audio_stream=paud.open(rate=porcupine.sample_rate,channels=1,format=pyaudio.paInt16,input=True,frames_per_buffer=porcupine.frame_length)
        
        # loop for streaming
        while True:
            keyword=audio_stream.read(porcupine.frame_length)
            keyword=struct.unpack_from("h"*porcupine.frame_length,keyword)

            # processing keyword comes from mic 
            keyword_index=porcupine.process(keyword)

            # checking first keyword detetcted for not
            if keyword_index>=0:
                print("hotword detected")

                # pressing shorcut key win+j
                import pyautogui as autogui
                autogui.keyDown("win")
                autogui.press("j")
                time.sleep(2)
                autogui.keyUp("win")
                
    except:
        if porcupine is not None:
            porcupine.delete()
        if audio_stream is not None:
            audio_stream.close()
        if paud is not None:
            paud.terminate()


def findContact(query):
    
    words_to_remove = [ASSISTANT_NAME, 'make', 'a', 'to', 'phone', 'call', 'send', 'message', 'wahtsapp', 'video']
    query = remove_words(query, words_to_remove)

    try:
        query = query.strip().lower()
        cursor.execute("SELECT Phone FROM contacts WHERE LOWER(name) LIKE ? OR LOWER(name) LIKE ?", ('%' + query + '%', query + '%'))
        results = cursor.fetchall()
        print(results[0][0])
        mobile_number_str = str(results[0][0])

        if not mobile_number_str.startswith('+91'):
            mobile_number_str = '+91' + mobile_number_str

        return mobile_number_str, query
    except:
        speak('not exist in contacts')
        return 0, 0
    
    
def whatsApp(Phone, message, flag, name):
    

    if flag == 'message':
        target_tab = 12
        jarvis_message = "message send successfully to "+name

    elif flag == 'call':
        target_tab = 7
        message = ''
        jarvis_message = "calling to "+name

    else:
        target_tab = 6
        message = ''
        jarvis_message = "staring video call with "+name


    # Encode the message for URL
    encoded_message = quote(message)
    print(encoded_message)
    # Construct the URL
    whatsapp_url = f"whatsapp://send?phone={Phone}&text={encoded_message}"

    # Construct the full command
    full_command = f'start "" "{whatsapp_url}"'

    # Open WhatsApp with the constructed URL using cmd.exe
    subprocess.run(full_command, shell=True)
    time.sleep(5)
    subprocess.run(full_command, shell=True)
    
    pyautogui.hotkey('ctrl', 'f')

    for i in range(1, target_tab):
        pyautogui.hotkey('tab')

    pyautogui.hotkey('enter')
    speak(jarvis_message)


def chatBot(query):
    user_input = query.lower()
    try:
        chatbot = hugchat.ChatBot(cookie_path=r"backend\cookie.json")
        id = chatbot.new_conversation()
        chatbot.change_conversation(id)
        response = chatbot.chat(user_input)
        print(response)
        speak(response)
        return response
    except Exception as e:
        print(f"ChatBot Error: {e}")
        error_msg = "I'm unable to connect to the chat service right now. Please try again later."
        speak(error_msg)
        return error_msg