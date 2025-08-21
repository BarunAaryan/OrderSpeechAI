import os
from dotenv import load_dotenv
import azure.cognitiveservices.speech as speechsdk
from langchain.tools import Tool

load_dotenv()

# Use .env for config
AZURE_SPEECH_KEY = os.getenv('AZURE_SPEECH_SUBSCRIPTION_KEY')
AZURE_SPEECH_REGION = os.getenv('AZURE_SPEECH_REGION')

def stt_agent(state):
    """
    LangChain/LangGraph compatible agent for Azure STT (audio file).
    Args:
        state (dict): Should contain 'audio_file_path'.
    Returns:
        Updated state with 'recognized_text'.
    """
    audio_file_path = state.get('audio_file_path')
    if not audio_file_path:
        print("No audio file path provided in state.")
        state['recognized_text'] = None
        return state
    speech_config = speechsdk.SpeechConfig(subscription=AZURE_SPEECH_KEY, region=AZURE_SPEECH_REGION)
    audio_config = speechsdk.audio.AudioConfig(filename=audio_file_path)
    speech_recognizer = speechsdk.SpeechRecognizer(speech_config=speech_config, audio_config=audio_config)

    all_text = []
    def handle_final_result(evt):
        if evt.result.reason == speechsdk.ResultReason.RecognizedSpeech:
            print("Recognized: {}".format(evt.result.text))
            all_text.append(evt.result.text)

    speech_recognizer.recognized.connect(handle_final_result)
    speech_recognizer.session_started.connect(lambda evt: print("Session started"))
    speech_recognizer.session_stopped.connect(lambda evt: print("Session stopped"))
    speech_recognizer.canceled.connect(lambda evt: print("Canceled: {}".format(evt)))

    speech_recognizer.start_continuous_recognition()
    import time
    time.sleep(50) 
    speech_recognizer.stop_continuous_recognition()

    state['recognized_text'] = ' '.join(all_text)
    return state

# LangChain Tool wrapper for use in chains/agents
speech_to_text_tool = Tool(
    name="SpeechToText",
    func=lambda audio_file_path: stt_agent({'audio_file_path': audio_file_path})['recognized_text'],
    description="Transcribes an audio file using Azure Speech to Text."
)

# Standalone test
if __name__ == "__main__":
    state = {'audio_file_path': 'Audio.wav'}
    result_state = stt_agent(state)
    print("Azure STT Output:", result_state['recognized_text'])