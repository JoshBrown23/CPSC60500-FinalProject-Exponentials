import pyttsx3

# AUDIO QUESTIONS
questions = [
    "Will the next stack be\ntaller than the previous stack?", # index 0
    "How many blocks will\nbe in the next stack?", # index 1
    "What will happen if you\nchoose a bigger number for k?" # index 2
]

# Initialize the text-to-speech engine with a slower speaking rate
def create_speech_engine():
    engine = pyttsx3.init()
    voices = engine.getProperty('voices')
    engine.setProperty('voice', voices[0].id)
    rate = engine.getProperty('rate')
    engine.setProperty('rate', rate - 35)
    return engine

# Return the question text at the given index
def get_audio_question(question_number):
    return questions[question_number]
