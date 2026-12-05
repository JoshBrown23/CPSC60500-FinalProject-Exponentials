import pyttsx3

# TTS CODE
engine = pyttsx3.init()
voices = engine.getProperty('voices')
engine.setProperty('voice', voices[0].id)
rate = engine.getProperty('rate')
engine.setProperty('rate', rate - 35)

# AUDIO QUESTIONS
question_1 = "Will the next stack be taller than the previous stack?"
question_2 = "How many blocks will be in the next stack?"
question_3 = "What will happen if you choose a bigger number for k?"