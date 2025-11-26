from logging_tools import logging_tools
from config import load_config
from services import sound_capture
import pyfiglet


def main():
    config = load_config()
    logger = logging_tools.get_logger("", level=config.LOG_LEVEL, file=config.LOG_FILE)
    sound_capturer = sound_capture.SoundCapturer(logger=logger)
    sound_capturer.capture()



if __name__ == "__main__":
    print(pyfiglet.figlet_format("SoundBe"))
    main()