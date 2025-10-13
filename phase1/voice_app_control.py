import json
import subprocess
import os
import speech_recognition as sr
import pyttsx3
import psutil
import time

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
MAPPING_FILE = os.path.join(BASE_DIR, "mapping", "apps_mapping.json")
LOGS_DIR = os.path.join(BASE_DIR, "logs")
os.makedirs(LOGS_DIR, exist_ok=True)
APP_LOG = os.path.join(LOGS_DIR, "app_logs.txt")

engine = pyttsx3.init()
engine.setProperty('rate', 160)

def speak(text):
    engine.say(text)
    engine.runAndWait()

def listen_command(timeout=5, phrase_time_limit=6):
    r = sr.Recognizer()
    with sr.Microphone() as source:
        r.adjust_for_ambient_noise(source, duration=0.5)
        print("🎤 Listening for command...")
        audio = r.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)
    try:
        return r.recognize_google(audio).lower()
    except:
        return ""

def load_mapping():
    with open(MAPPING_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def log_action(text):
    with open(APP_LOG, "a", encoding="utf-8") as f:
        f.write(f"{time.ctime()} - {text}\n")

def open_app(app_key, mapping):
    if app_key not in mapping:
        speak(f"No mapping for {app_key}")
        return
    path = mapping[app_key]["path"]
    try:
        subprocess.Popen(path, shell=True)
        speak(f"Opening {app_key}")
        log_action(f"Opened {app_key}")
    except Exception as e:
        speak(f"Failed to open {app_key}")
        log_action(f"Error: {e}")

def close_app(app_key, mapping):
    if app_key not in mapping:
        speak(f"No mapping for {app_key}")
        return
    proc_name = mapping[app_key]["process_name"]
    found = False
    for proc in psutil.process_iter(['name']):
        if proc_name.lower() in proc.info['name'].lower():
            proc.kill()
            found = True
            log_action(f"Killed {proc.info['name']}")
    if found:
        speak(f"Closed {app_key}")
    else:
        speak(f"{app_key} not running")

def parse_and_run(command, mapping):
    if command.startswith("open "):
        app = command.replace("open ", "").strip()
        open_app(app, mapping)
    elif command.startswith("close "):
        app = command.replace("close ", "").strip()
        close_app(app, mapping)
    elif "exit" in command:
        speak("Bye.")
        raise SystemExit
    else:
        speak("Say open or close followed by app name.")

def main():
    mapping = load_mapping()
    speak("App controller ready.")
    while True:
        try:
            cmd = listen_command()
            if cmd:
                parse_and_run(cmd, mapping)
        except KeyboardInterrupt:
            break
        except SystemExit:
            break
        except Exception as e:
            print("Error:", e)
            speak("Something broke.")

if __name__ == "__main__":
    main()
