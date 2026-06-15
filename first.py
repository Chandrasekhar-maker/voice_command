

import speech_recognition as s
import pyttsx3
import webbrowser
import subprocess
import pyautogui


def voice_receiver():

    receiver=s.Recognizer()

    with s.Microphone() as source:
        receiver.adjust_for_ambient_noise(source)
        print('\nlistening.....')
        try:
            audio = receiver.listen(source, timeout=10, phrase_time_limit=7)
        except s.WaitTimeoutError:
            speech("No speech detected, please try again")
            return ''
    try:
        command=receiver.recognize_google(audio).lower()
        print('you:',command)
        return command
    except s.UnknownValueError:
        speech("sorry , iam not recognize can you repeate")
        return ''
    except s.RequestError:
        speech("sorry , this service is not available")
        return ''



def speech(text):
    print("bot:",text)
    conv=pyttsx3.init()
    conv.setProperty('rate',150)
    conv.setProperty('volume', 1.0)
    conv.say(text)
    conv.runAndWait()
    conv.stop()
    


def web_closer():
     speech("say 'close' when your done with usage")
     while True:
         new_command=voice_receiver()
         if 'close' in new_command or 'done' in new_command:
             pyautogui.hotkey("ctrl","w")
             speech('web closed successfully')
             break;
         else:
             print("say 'close' when your done with useage")


def browser(command):

    if('open youtube' in command):
        speech('opening youtube')
        webbrowser.open('https://www.youtube.com/')
        web_closer()
    elif('open google'in command):
        speech('opening google')
        webbrowser.open('https://www.google.com/')
        web_closer()
    elif "open chat g p t" in command or "open chatgpt" in command or "open chat gpt" in command:
        speech("Opening Chat GPT")
        webbrowser.open("https://chat.openai.com")
        web_closer()
    elif('open gmail' in command):
        speech('opening gmail')
        webbrowser.open('https://mail.google.com/mail/u/0/#inbox')
        web_closer()
    elif('open notepad' in command):
        speech('opening notepad')
        subprocess.run(['notepad.exe'])
    elif('open calculator' in command):
        speech('opening calculator')
        subprocess.run(['calc.exe'])
    elif('open power shell' in command):
        speech('opening powershell')
        subprocess.run(['powershell.exe'])
    elif "who are you" in command:
        speech("I am your basic Python voice assistant.")
    elif "open command prompt" in command or "open c m d" in command:
        speech("Opening command prompt")
        subprocess.run(["cmd.exe"])
    elif "open paint" in command:
        speech("Opening Paint")
        subprocess.run(["mspaint.exe"])
    elif('stop'in command or 'exit' in command or 'bye' in command):
        speech('exiting from the command')
        return False
    else:
        speech('this service is not available')
    return True


def main():
    speech('hello chandu you can start the commanding')
    result=True
    while result:
        command=voice_receiver()
        if command != '':
            result=browser(command)



if __name__=="__main__":
      main()