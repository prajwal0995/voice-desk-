import speech_recognition as sr
import pyttsx3
import os
import shutil
from docx import Document

recognizer = sr.Recognizer()
engine = pyttsx3.init()

current_path = os.getcwd()
path_history = []
copied_path = None

def speak(text):
    print("Assistant:", text)
    engine.say(text)
    engine.runAndWait()

def listen(timeout=10):
    with sr.Microphone() as source:
        recognizer.adjust_for_ambient_noise(source)
        speak("I'm listening...")
        try:
            audio = recognizer.listen(source, phrase_time_limit=timeout)
            command = recognizer.recognize_google(audio)
            print(f"You said: {command}")
            return command.lower()
        except sr.UnknownValueError:
            speak("Sorry, I didn't catch that.")
            return ""
        except sr.RequestError:
            speak("There was a problem with the speech service.")
            return ""

def change_directory(folder):
    global current_path, path_history
    if "volume" in folder:
        drive_letter = folder.replace("volume", "").strip().upper()
        path = f"{drive_letter}:/"
    else:
        path = os.path.join(current_path, folder)

    if os.path.exists(path):
        path_history.append(current_path)
        current_path = path
        speak(f"Changed directory to {current_path}")
        os.startfile(current_path)
    else:
        speak(f"Path '{path}' does not exist.")

def go_back():
    global current_path, path_history
    if path_history:
        previous_path = path_history.pop()
        current_path = previous_path
        speak(f"Returning to previous folder: {current_path}")
        os.startfile(current_path)
    else:
        speak("No previous folder in history.")

def open_folder():
    speak("Say the folder or volume name to open.")
    folder = listen()
    if folder:
        change_directory(folder)
    else:
        speak("No folder name heard.")

def create_folder():
    global current_path
    speak("Say the folder name to create.")
    folder_name = listen()
    if folder_name:
        path = os.path.join(current_path, folder_name)
        try:
            os.mkdir(path)
            speak(f"Folder '{folder_name}' created in {current_path}.")
        except FileExistsError:
            speak("That folder already exists.")
        except Exception as e:
            speak(f"Error creating folder: {e}")
    else:
        speak("No folder name provided.")

def delete_item(item_type):
    global current_path
    speak(f"Say the name of the {item_type} to delete.")
    name = listen()
    if not name:
        speak("No name provided.")
        return

    files = os.listdir(current_path)
    matches = []

    for file in files:
        if name.lower() in file.lower():
            full_path = os.path.join(current_path, file)
            if (item_type == "file" and os.path.isfile(full_path)) or \
               (item_type == "folder" and os.path.isdir(full_path)):
                matches.append(full_path)

    if not matches:
        speak(f"No matching {item_type} found for '{name}'.")
        return

    target = matches[0]
    try:
        if item_type == "folder":
            shutil.rmtree(target)
        else:
            os.remove(target)
        speak(f"{item_type.capitalize()} '{os.path.basename(target)}' deleted from {current_path}.")
    except Exception as e:
        speak(f"Error deleting {item_type}: {e}")

def copy_item(item_type):
    global copied_path, current_path
    speak(f"Say the name of the {item_type} to copy.")
    name = listen()
    if name:
        source_path = os.path.join(current_path, name)
        if os.path.exists(source_path):
            copied_path = (source_path, item_type)
            speak(f"{item_type.capitalize()} '{name}' copied.")
        else:
            speak(f"{item_type.capitalize()} '{name}' not found in {current_path}.")
    else:
        speak(f"No {item_type} name provided.")

def paste_item():
    global copied_path, current_path
    if copied_path is None:
        speak("Nothing copied yet.")
        return

    source, item_type = copied_path
    item_name = os.path.basename(source)
    destination = os.path.join(current_path, item_name)

    try:
        if item_type == "folder":
            shutil.copytree(source, destination)
            speak(f"Folder '{item_name}' pasted in {current_path}.")
        elif item_type == "file":
            shutil.copy2(source, destination)
            speak(f"File '{item_name}' pasted in {current_path}.")
        else:
            speak("Invalid item type.")
    except Exception as e:
        speak(f"Error during paste: {e}")

def voice_to_docx():
    global current_path
    speak("Dictation started. Say 'save it by' followed by file name to save and stop.")
    doc = Document()
    file_name = None
    while True:
        text = listen()
        if "save it by" in text:
            file_name = text.split("save it by", 1)[-1].strip()
            break
        elif text:
            doc.add_paragraph(text)
    try:
        if file_name:
            file_path = os.path.join(current_path, f"{file_name}.docx")
            doc.save(file_path)
            speak(f"Document saved as '{file_name}.docx' in {current_path}.")
        else:
            speak("No file name provided. Document not saved.")
    except Exception as e:
        speak(f"Could not save the document: {e}")

def main():
    speak("VoiceDesk activated. Waiting for command.")
    while True:
        command = listen()
        if not command:
            continue
        elif "open folder" in command:
            open_folder()
        elif "create folder" in command:
            create_folder()
        elif "delete folder" in command:
            delete_item("folder")
        elif "delete file" in command:
            delete_item("file")
        elif "copy file" in command:
            copy_item("file")
        elif "copy folder" in command:
            copy_item("folder")
        elif "paste" in command:
            paste_item()
        elif "start dictation" in command or "create document" in command:
            voice_to_docx()
        elif "go back" in command:
            go_back()
        elif "exit" in command or "quit" in command:
            speak("Goodbye! VoiceDesk shutting down.")
            break
        else:
            speak("Unknown command. Try again.")

if __name__ == "__main__":
    main()
