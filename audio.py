import pyttsx3

# AUDIO QUESTIONS
questions = [
    "Will the next stack be taller than the previous stack?", # index 0
    "How many blocks will be in the next stack?", # index 1
    "What will happen if you choose a bigger number for k?" # index 2
]

def create_speech_engine():
    engine = pyttsx3.init()
    voices = engine.getProperty('voices')
    engine.setProperty('voice', voices[0].id)
    rate = engine.getProperty('rate')
    engine.setProperty('rate', rate - 35)
    return engine

def get_audio_question(question_number):
    return questions[question_number]
