"""Offline narration and local media mixing for the renderer."""

from dataclasses import dataclass
import json
from pathlib import Path
import platform
import subprocess
from typing import Protocol

import av
import numpy as np

RATE = 48_000
FORMATS = {".wav": "wav", ".mp3": "mp3", ".ogg": "ogg", ".flac": "flac",
           ".aiff": "aiff", ".m4a": "mov"}
SPEAKING_RATES = {"nova": 0, "pip": 2, "sage": -2, "byte": 1,
                  "glitch": 3, "tensor": -1, "grad": -3, "dot": 4}


class Narrator(Protocol):
    def synthesize(self, text: str, voice: str, output: Path) -> Path:
        """Write an offline recording and return its path."""
        ...


@dataclass(frozen=True)
class VoiceProfile:
    voice: str
    rate: int = 0


def primary_languages(languages):
    tags = []
    for language in languages:
        if isinstance(language, bytes):
            language = language.decode("utf-8", errors="ignore")
        if language:
            tag = "".join(char for char in language if char.isprintable()).strip().lower()
            tags.append(tag.replace("_", "-").split("-")[0])
    return frozenset(filter(None, tags))


def same_language_voices(default, voices):
    """Keep the default voice and pick alternatives in its language."""
    voices = {voice: primary_languages(tags) for voice, tags in voices}
    default = default or next(iter(voices), "")
    languages = voices.get(default, frozenset())
    alternatives = [voice for voice in sorted(voices, key=str.casefold)
                    if voice != default and languages.intersection(voices[voice])]
    return (default, *alternatives)


class OfflineNarrator:
    def __init__(self):
        self._windows = platform.system() == "Windows"
        if self._windows:
            return
        try:
            import pyttsx3
        except ImportError:
            raise ValueError('install the voice extra with pip install "chalkcast-video[voice]"') from None
        try:
            self._engine = pyttsx3.init()
        except Exception as error:
            raise ValueError(f"could not initialize the system speech engine ({error})") from error
        self._default = self._engine.getProperty("voice")
        self._voices = self._engine.getProperty("voices")
        self._rate = self._engine.getProperty("rate")

    def assign(self, actors):
        if not actors:
            return {}
        if self._windows:
            default, voices = self._windows_voices()
        else:
            default = self._default
            voices = [(voice.id, voice.languages) for voice in self._voices]
        options = same_language_voices(default, voices)
        return {
            actor: VoiceProfile(options[index % len(options)],
                                SPEAKING_RATES.get(actor, (0, 1, -1, 2, -2)[index % 5]))
            for index, actor in enumerate(actors)
        }

    def synthesize(self, text, voice, output):
        profile = voice if isinstance(voice, VoiceProfile) else VoiceProfile(voice)
        if self._windows:
            return self._windows_speech(text, profile, output)
        if profile.voice:
            voice_id = profile.voice.casefold()
            matches = [voice.id for voice in self._voices
                       if voice_id in (voice.name.casefold(), voice.id.casefold())]
            if not matches:
                raise ValueError(f"unknown system voice '{profile.voice}'. Use an installed voice name or ID")
            self._engine.setProperty("voice", matches[0])
        elif self._default:
            self._engine.setProperty("voice", self._default)
        self._engine.setProperty("rate", round(self._rate * (1 + profile.rate * .065)))
        if platform.system() == "Darwin":
            output = output.with_suffix(".aiff")
        self._engine.save_to_file(text, str(output))
        self._engine.runAndWait()
        if not output.is_file() or output.stat().st_size <= 44:
            raise ValueError("the system speech engine produced no recording")
        return output

    @staticmethod
    def _windows_run(script, payload=None):
        try:
            result = subprocess.run(["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", script],
                                    input=payload or "", encoding="utf-8", errors="replace",
                                    capture_output=True, timeout=45,
                                    creationflags=subprocess.CREATE_NO_WINDOW, check=False)
        except subprocess.TimeoutExpired:
            raise ValueError("the Windows speech engine timed out") from None
        if result.returncode:
            reason = next((line.strip() for line in result.stderr.splitlines() if line.strip()),
                          "the speech command failed")
            raise ValueError(f"Windows speech engine: {reason}")
        return result.stdout

    @classmethod
    def _windows_voices(cls):
        script = """
            $ErrorActionPreference = 'Stop'
            [Console]::OutputEncoding = [System.Text.Encoding]::UTF8
            Add-Type -AssemblyName System.Speech
            $speech = New-Object System.Speech.Synthesis.SpeechSynthesizer
            try {
                $voices = @($speech.GetInstalledVoices() | Where-Object Enabled | ForEach-Object {
                    @{id = $_.VoiceInfo.Id; culture = $_.VoiceInfo.Culture.Name}
                })
                ConvertTo-Json -InputObject @{default = $speech.Voice.Id; voices = $voices} -Compress
            } finally {
                $speech.Dispose()
            }
        """
        result = json.loads(cls._windows_run(script).lstrip("\ufeff"))
        return result["default"], [(voice["id"], [voice["culture"]]) for voice in result["voices"]]

    @classmethod
    def _windows_speech(cls, text, profile, output):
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
                $speech.Rate = $request.rate
                $speech.SetOutputToWaveFile($request.output)
                $speech.Speak($request.text)
            } finally {
                $speech.Dispose()
            }
        """
        payload = json.dumps({"text": text, "voice": profile.voice, "rate": profile.rate, "output": str(output)})
        cls._windows_run(script, payload)
        if not output.is_file() or output.stat().st_size <= 44:
            raise ValueError("the Windows speech engine produced no recording")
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
