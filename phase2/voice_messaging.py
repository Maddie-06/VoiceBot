import speech_recognition as sr
import pyttsx3
import pywhatkit
import pandas as pd
from datetime import datetime
import os
import time

LOGS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "logs")
os.makedirs(LOGS_DIR, exist_ok=True)
CHAT_LOG = os.path.join(LOGS_DIR, "chat_logs.xlsx")

engine = pyttsx3.init()
engine.setProperty('rate', 160)

def speak(text):
    engine.say(text)
    engine.runAndWait()

def listen_command(timeout=5, phrase_time_limit=8):
    r = sr.Recognizer()
    with sr.Microphone() as source:
        r.adjust_for_ambient_noise(source, duration=0.7)
        print("🎧 Listening...")
        audio = r.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)
    try:
        text = r.recognize_google(audio)
        print("🗣️ You said:", text)
        return text.lower()
    except sr.UnknownValueError:
        speak("Didn't catch that.")
        return ""
    except sr.RequestError as e:
        print("Speech Recognition error:", e)
        return ""

def append_chat_log(sender, recipient, message):
    now = datetime.now()
    entry = {"timestamp": now, "sender": sender, "recipient": recipient, "message": message}
    if os.path.exists(CHAT_LOG):
        df = pd.read_excel(CHAT_LOG)
        df = pd.concat([df, pd.DataFrame([entry])], ignore_index=True)
    else:
        df = pd.DataFrame([entry])
    df.to_excel(CHAT_LOG, index=False)
    print("✅ Logged chat")

def send_whatsapp_message(phone, message):
    try:
        speak(f"Sending message to {phone}")
        pywhatkit.sendwhatmsg_instantly(phone, message, wait_time=10, tab_close=True, close_time=3)
        append_chat_log("You", phone, message)
        speak("Message sent.")
    except Exception as e:
        print("❌ Error:", e)
        speak("Failed to send message.")

def read_last_message():
    if not os.path.exists(CHAT_LOG):
        speak("No messages yet.")
        return
    df = pd.read_excel(CHAT_LOG)
    if df.empty:
        speak("Chat log empty.")
        return
    last = df.iloc[-1]
    text = f"Last message from {last['sender']} to {last['recipient']} was {last['message']}"
    speak(text)
    print(text)

def parse_and_execute(command):
    if command.startswith("send message to"):
        target = command.replace("send message to", "").strip()
        speak("What is the message?")
        message = listen_command(timeout=7, phrase_time_limit=10)
        if not message:
            speak("Message not heard.")
            return
        if target.startswith("+") or target.replace(" ", "").isdigit():
            phone = target
        else:
            speak(f"Say phone number for {target}")
            phone = listen_command(timeout=7, phrase_time_limit=6)
        send_whatsapp_message(phone, message)
    elif "read last message" in command:
        read_last_message()
    elif "exit" in command or "quit" in command:
        speak("Goodbye.")
        raise SystemExit
    else:
        speak("Command not recognized. Try again.")

def main():
    speak("Voice messaging system ready.")
    while True:
        try:
            cmd = listen_command()
            if cmd:
                parse_and_execute(cmd)
        except KeyboardInterrupt:
            break
        except SystemExit:
            break
        except Exception as e:
            print("Error:", e)
            speak("Something went wrong.")

if __name__ == "__main__":
    main()
