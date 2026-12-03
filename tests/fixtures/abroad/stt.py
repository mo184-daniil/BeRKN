from deepgram import DeepgramClient


def transcribe(audio):
    return DeepgramClient().listen.rest.v("1").transcribe_file({"buffer": audio})
