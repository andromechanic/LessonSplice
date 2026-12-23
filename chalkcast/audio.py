"""Offline narration and local media mixing for the renderer."""

from pathlib import Path
import json
import platform
import subprocess
from typing import Protocol

import av
import numpy as np

RATE = 48_000
FORMATS = {".wav": "wav", ".mp3": "mp3", ".ogg": "ogg", ".flac": "flac",
           ".aiff": "aiff", ".m4a": "mov"}


class Narrator(Protocol):
    def synthesize(self, text: str, voice: str, output: Path) -> Path:
        """Write an offline recording and return its path."""
        ...


class OfflineNarrator:
    def __init__(self):
        self._windows = platform.system() == "Windows"
        if self._windows:
            return
        try:
            import pyttsx3
        except ImportError:
            raise ValueError('install the voice extra with pip install "chalkcast[voice]"') from None
        try:
            self._engine = pyttsx3.init()
        except Exception as error:
            raise ValueError(f"could not initialize the system speech engine ({error})") from error
        self._default = self._engine.getProperty("voice")
        self._voices = self._engine.getProperty("voices")

    def synthesize(self, text, voice, output):
        if self._windows:
            return self._windows_speech(text, voice, output)
        if voice:
            matches = [profile.id for profile in self._voices
                       if voice.casefold() in (profile.name.casefold(), profile.id.casefold())]
            if not matches:
                raise ValueError(f"unknown system voice '{voice}'. Use an installed voice name or ID")
            self._engine.setProperty("voice", matches[0])
        elif self._default:
            self._engine.setProperty("voice", self._default)
        if platform.system() == "Darwin":
            output = output.with_suffix(".aiff")
        self._engine.save_to_file(text, str(output))
        self._engine.runAndWait()
        if not output.is_file() or output.stat().st_size <= 44:
            raise ValueError("the system speech engine produced no recording")
        return output

    @staticmethod
    def _windows_speech(text, voice, output):
        script = """
            $ErrorActionPreference = 'Stop'
            $request = [Console]::In.ReadToEnd() | ConvertFrom-Json
            Add-Type -AssemblyName System.Speech
            $speech = New-Object System.Speech.Synthesis.SpeechSynthesizer
            try {
                if ($request.voice) {
                    $match = $speech.GetInstalledVoices() | Where-Object {
                        $_.Enabled -and ($_.VoiceInfo.Name -eq $request.voice -or
                        $_.VoiceInfo.Id -eq $request.voice)
                    } | Select-Object -First 1
                    if (-not $match) { throw "Unknown system voice '$($request.voice)'." }
                    $speech.SelectVoice($match.VoiceInfo.Name)
                }
                $speech.SetOutputToWaveFile($request.output)
                $speech.Speak($request.text)
            } finally {
                $speech.Dispose()
            }
        """
        payload = json.dumps({"text": text, "voice": voice, "output": str(output)})
        try:
            result = subprocess.run(["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", script],
                                    input=payload, text=True, capture_output=True, timeout=45,
                                    creationflags=subprocess.CREATE_NO_WINDOW, check=False)
        except subprocess.TimeoutExpired:
            raise ValueError("the Windows speech engine timed out") from None
        if result.returncode or not output.is_file() or output.stat().st_size <= 44:
            reason = next((line.strip() for line in result.stderr.splitlines() if line.strip()),
                          "no speech recording was produced")
            raise ValueError(f"Windows speech engine: {reason}")
        return output


def decode(path):
    """Read only explicit local audio formats and normalize to stereo float."""
    path = Path(path)
    if path.suffix.lower() not in FORMATS:
        raise ValueError(f"unsupported audio file '{path.name}'")
    options = {"protocol_whitelist": "file", "enable_drefs": "0"}
    try:
        with av.open(str(path), format=FORMATS[path.suffix.lower()], options=options) as source:
            resampler = av.AudioResampler(format="fltp", layout="stereo", rate=RATE)
            audio = source.streams.audio[0]
            chunks = [out.to_ndarray() for frame in source.decode(audio) for out in resampler.resample(frame)]
            chunks.extend(frame.to_ndarray() for frame in resampler.resample(None))
    except (av.FFmpegError, IndexError) as error:
        raise ValueError(f"could not decode audio '{path.name}' ({error})") from error
    if not chunks:
        raise ValueError(f"the recording '{path.name}' contains no audio")
    return np.concatenate(chunks, axis=1)


def duration(samples):
    return samples.shape[1] / RATE


def mix(clips, music, seconds):
    frames = round(seconds * RATE)
    result = np.zeros((2, frames), dtype=np.float32)
    if music is not None:
        length = music.shape[1]
        for start in range(0, frames, length):
            stop = min(frames, start + length)
            result[:, start:stop] += music[:, :stop-start] * .13
    for seconds, samples, volume in clips:
        start = round(seconds * RATE)
        length = min(samples.shape[1], frames - start)
        if length > 0:
            result[:, start:start+length] += samples[:, :length] * volume
    peak = np.max(np.abs(result), initial=0)
    if peak > .97:
        result *= .97 / peak
    return result
