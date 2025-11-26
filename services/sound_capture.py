import logging

import sounddevice as sd
import numpy as np
import queue
import threading


class SoundCapturer:
    def __init__(self, logger: logging.Logger, sample_rate: int = 16000, block_size: int = 1024, ):
        self.audio_queue = queue.Queue()
        self.sample_rate = sample_rate
        self.block_size = block_size
        self.l = logger
        self.channels = 1
        self.running = False
        self.l.info('SoundCapturer initialized')

    def _audio_callback(self, indata, frames, time, status):
        if status:
            self.l.debug('SoundCapturer status: {}'.format(status))
        self.audio_queue.put(indata.copy())

    def capture(self, device_idx: int = None):

        if device_idx is None:
            self.l.warning("No device id specified, requesting manually...")
            self.list_devices()
            device_idx = self.manual_choose_device()
        self.l.info('SoundCapturer starting capture on device {}'.format(device_idx))
        self.running = True

        threading.Thread(target=self._process_blocks, daemon=True).start()

        try:
            with sd.InputStream(
                    device=device_idx,
                    samplerate=self.sample_rate,
                    channels=self.channels,
                    blocksize=self.block_size,
                    dtype='float32',
                    callback=self._audio_callback,
            ):
                while self.running:
                    block = self.audio_queue.get()
                    self.l.debug('SoundCapturer got block: {}'.format(block.shape))
        except Exception as e:
            self.l.info('SoundCapturer error: {}'.format(e))
        finally:
            self.l.info('SoundCapturer stopped')

    def stop_capture(self):
        self.running = False

    def _process_blocks(self):
        self.l.info("Process blocks thread started")
        while self.running:
            try:
                block = self.audio_queue.get(timeout=0.1)

                self.l.debug(f"Processing block: {block.shape}")

                # TODO: здесь будет интеграция Whisper / Translator / TTS
            except queue.Empty:
                continue

    def list_devices(self) -> dict:
        devices = sd.query_devices()
        real_mics = {}
        for idx, dev in enumerate(devices):
            name_lower = dev['name'].lower()
            if dev['max_input_channels'] > 0:
                if any(skip in name_lower for skip in ["stereo", "mix", "output", "input (steam,", "input"]):
                    continue
                if name_lower not in real_mics:
                    real_mics[name_lower] = idx

        print("Микрофоны:")
        for name, idx in real_mics.items():
            print(f"{idx}: {name}")

        return real_mics

    def manual_choose_device(self) -> int:
        device_idx = input("\n\nНомер устройства для перехвата звука: ")
        if device_idx.isdigit():
            device_idx = int(device_idx)
        return device_idx
