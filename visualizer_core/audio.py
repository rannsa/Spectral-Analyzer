import math
import numpy as np
import pyaudio
from scipy.fftpack import fft

class AudioFrame:
    """
    The universal data wrapper passed down the pipeline.
    Guarantees backwards compatibility while holding stereo data.
    """
    def __init__(self, raw_data, channels=2):
        samples = np.frombuffer(raw_data, dtype=np.float32)
        
        if channels >= 2:
            self.stereo = samples.reshape(-1, channels)[:, :2]
            
            # Remove DC Offset (Mean Subtraction) to prevent frantic jitter in silence
            l_raw = self.stereo[:, 0]
            r_raw = self.stereo[:, 1]
            self.left = l_raw - np.mean(l_raw) if len(l_raw) > 0 else l_raw
            self.right = r_raw - np.mean(r_raw) if len(r_raw) > 0 else r_raw
            
            # Algebraic Mono Downmix for existing rolling FFT buffer
            self.mono = (self.left + self.right) * 0.5
        else:
            self.mono = samples
            self.left = samples
            self.right = samples

class AudioState:
    def __init__(self, fft_values, master_volume, band_values, sample_rate, waveform=None, stereo_peaks=None):
        self.fft_values = fft_values
        self.master_volume = master_volume
        self.band_values = band_values
        self.sample_rate = sample_rate
        self.waveform = waveform
        self.stereo_peaks = stereo_peaks

class AudioEngine:
    def __init__(self, chunk=1024, rate=44100, channels=2, fmt=None, device_index=None):
        self.chunk = chunk
        self.rate = rate
        self.channels = channels
        self.format = fmt if fmt is not None else pyaudio.paFloat32
        self.p = pyaudio.PyAudio()
        self.stream = None
        self.device_index = device_index
        self.rolling_buffer = np.zeros(4096, dtype=np.float32)

    def list_devices(self):
        """Returns a list of available audio input devices for hardware appliance setup."""
        info = self.p.get_host_api_info_by_index(0)
        num_devices = info.get('deviceCount')
        devices = []
        for i in range(0, num_devices):
            if (self.p.get_device_info_by_host_api_device_index(0, i).get('maxInputChannels')) > 0:
                devices.append((i, self.p.get_device_info_by_host_api_device_index(0, i).get('name')))
        return devices

    def print_detailed_device_info(self):
        """Prints all available audio devices to the console for setup/debugging."""
        print("\n--- AUDIO DEVICE AUDIT ---")
        num_devices = self.p.get_device_count()
        for i in range(num_devices):
            info = self.p.get_device_info_by_index(i)
            if info.get('maxInputChannels') > 0:
                print(f"ID {i}: {info.get('name')} [INPUT]")
            else:
                # PyAudio can see Output devices, but standard input mode can't record from them 
                # without WASAPI Loopback support.
                print(f"ID {i}: {info.get('name')} [OUTPUT ONLY]")
        print("--------------------------\n")

    def find_device_by_keyword(self, keyword):
        """Searches for an audio device name containing the keyword."""
        num_devices = self.p.get_device_count()
        for i in range(num_devices):
            dev = self.p.get_device_info_by_index(i)
            if keyword.lower() in dev.get('name').lower():
                # Return device if it has input channels (Standard) or if it's on WASAPI (potential Loopback)
                if dev.get('maxInputChannels') > 0:
                    return i
                if "WASAPI" in self.p.get_host_api_info_by_index(dev['hostApi'])['name']:
                    return i
        return None

    def find_wasapi_loopback_device(self):
        """Fetches the active system playback endpoint index for WASAPI loopback capture."""
        try:
            # Locate the WASAPI host API type index
            wasapi_info = self.p.get_host_api_info_by_type(pyaudio.paWASAPI)
            wasapi_idx = wasapi_info['index']
            
            if wasapi_idx != -1:
                # Fetch system's active playback endpoint
                default_output = self.p.get_default_output_device_info()
                
                # If the default device is on WASAPI, return it. Otherwise, find name match.
                if default_output['hostApi'] == wasapi_idx:
                    return default_output['index']
                
                for i in range(self.p.get_device_count()):
                    info = self.p.get_device_info_by_index(i)
                    if info['hostApi'] == wasapi_idx and info['name'] == default_output['name']:
                        return i
        except Exception: pass
        return None

    def open_stream(self):
        """Initializes the audio stream, synchronizing engine parameters to hardware to prevent drift."""
        # Ensure we have a valid device index
        if self.device_index is None:
            try:
                self.device_index = self.p.get_default_input_device_info()['index']
            except Exception:
                pass

        if self.device_index is not None:
            try:
                dev_info = self.p.get_device_info_by_index(self.device_index)
                host_info = self.p.get_host_api_info_by_index(dev_info['hostApi'])
                is_wasapi = "WASAPI" in host_info.get("name", "")
                
                # Determine if this is an input device or an output device (Loopback)
                # WASAPI loopback endpoints typically report 0 input channels.
                is_output_device = dev_info.get('maxInputChannels', 0) == 0

                # Synchronize to hardware "Shared Mode" parameters
                self.rate = int(dev_info.get('defaultSampleRate', self.rate))
                
                # For loopback, match output channels. For input, match input channels.
                if is_output_device:
                    self.channels = dev_info.get('maxOutputChannels', self.channels)
                else:
                    self.channels = dev_info.get('maxInputChannels', self.channels)

                kwargs = {
                    'format': self.format,
                    'channels': self.channels,
                    'rate': self.rate,
                    'input': True,
                    'frames_per_buffer': self.chunk,
                    'input_device_index': self.device_index
                }

                # Only use loopback mode for WASAPI output endpoints
                if is_wasapi and is_output_device:
                    kwargs['as_loopback'] = True

                self.stream = self.p.open(**kwargs)
            except Exception as exc:
                print(f"AudioEngine: Error opening stream on device {self.device_index}: {exc}")
                raise


    @property
    def shared_sample_rate(self):
        """Returns the hardware-synchronized sample rate used by the engine."""
        return self.rate

    def read_audio(self):
        if self.stream is None:
            raise RuntimeError('Audio stream is not open')
        try:
            data = self.stream.read(self.chunk, exception_on_overflow=False)
        except Exception:
            data = np.zeros(self.chunk * self.channels, dtype=np.float32).tobytes()

        frame = AudioFrame(data, channels=self.channels)

        # Update the circular rolling buffer with the latest samples
        # We scale by 32768.0 to maintain magnitude compatibility with legacy int16-based FFT analysis.
        mono_scaled = frame.mono * 32768.0
        self.rolling_buffer = np.roll(self.rolling_buffer, -self.chunk)
        self.rolling_buffer[-len(mono_scaled):] = mono_scaled

        return frame

    def restart_stream(self, device_index):
        """Restarts the audio stream with a new device index."""
        if self.stream is not None:
            try:
                self.stream.stop_stream()
                self.stream.close()
            except: pass
        self.device_index = device_index
        self.open_stream()

    def analyze(self, audio_frame, fft_size):
        # Pull actual historical samples from the rolling buffer instead of using zero-padding
        analysis_samples = self.rolling_buffer[-fft_size:]
        fft_values = np.abs(fft(analysis_samples, n=fft_size))[:fft_size // 2]
        master_volume = math.sqrt(np.mean(fft_values**2)) if len(fft_values) > 0 else 0.0
        band_values = self._split_bands(fft_values)

        # Calculate True Stereo Levels from the current frame for VU metering
        # Scale by 32768.0 to maintain magnitude compatibility with legacy peak tracking
        l_peak = math.sqrt(np.mean(audio_frame.left**2)) * 32768.0 if len(audio_frame.left) > 0 else 0.0
        r_peak = math.sqrt(np.mean(audio_frame.right**2)) * 32768.0 if len(audio_frame.right) > 0 else 0.0

        # Apply Noise Gate: If signal is negligible, force to absolute zero
        if l_peak < 15.0: l_peak = 0.0
        if r_peak < 15.0: r_peak = 0.0

        waveform = analysis_samples / 32768.0

        return AudioState(
            fft_values=fft_values, 
            master_volume=master_volume, 
            band_values=band_values, 
            sample_rate=self.rate, 
            waveform=waveform,
            stereo_peaks=(l_peak, r_peak)
        )

    def _split_bands(self, fft_values):
        fft_len = len(fft_values)
        if fft_len == 0:
            return [0.0] * 6
        band_bounds = [
            0,
            max(1, int(0.012 * fft_len)),
            max(2, int(0.028 * fft_len)),
            max(4, int(0.0625 * fft_len)),
            max(8, int(0.127 * fft_len)),
            max(16, int(0.254 * fft_len)),
            fft_len,
        ]
        bands = []
        for i in range(len(band_bounds) - 1):
            start = band_bounds[i]
            end = band_bounds[i + 1]
            if end > start:
                bands.append(float(np.mean(fft_values[start:end])))
            else:
                bands.append(float(np.mean(fft_values)))
        return bands

    def close(self):
        if self.stream is not None:
            self.stream.stop_stream()
            self.stream.close()
            self.stream = None
        self.p.terminate()

class Audio_Manager:
    """
    Higher-level manager that handles the audio engine life-cycle.
    Provides a fallback to silent audio if the hardware is unavailable.
    """
    def __init__(self, chunk=1024, rate=44100, channels=2):
        self.audio_engine = AudioEngine(chunk=chunk, rate=rate, channels=channels)
        self.audio_open = False
        self.audio_state = None

    def init_audio(self):
        try:
            self.audio_engine.open_stream()
            self.audio_open = True
        except Exception as exc:
            print(f'Audio_Manager: Could not open stream: {exc}. Falling back to silent mode.')
            self.audio_open = False

    def update_audio_state(self, fft_size):
        if self.audio_open:
            frame = self.audio_engine.read_audio()
        else:
            # Generate a silent AudioFrame for consistency when the stream is closed
            silent_raw = np.zeros(self.audio_engine.chunk * self.audio_engine.channels, dtype=np.float32).tobytes()
            frame = AudioFrame(silent_raw, channels=self.audio_engine.channels)
            
        self.audio_state = self.audio_engine.analyze(frame, fft_size)
        return self.audio_state

    def close_audio(self):
        if self.audio_open:
            self.audio_engine.close()

    def restart_audio(self, device_index):
        """Re-initializes the audio engine with a specific device, updating manager state."""
        try:
            self.audio_engine.restart_stream(device_index)
            self.audio_open = True
            return True
        except Exception as exc:
            print(f'Audio_Manager: Could not restart stream: {exc}. Falling back to silent mode.')
            self.audio_open = False
            return False

    def resolve_device_index(self, source_type):
        """Finds the hardware index for a given source string (mic/line)."""
        if source_type == 'mic':
            return None  # Defaults to System Default Input
            
        # 1. Prioritize native WASAPI Loopback (Actual system audio)
        idx = self.audio_engine.find_wasapi_loopback_device()
        if idx is not None: return idx

        # 2. Fallback to common driver keywords if loopback discovery fails
        # Removed "Input" as it often matches noisy microphone channels
        keywords = ["Stereo Mix", "What U Hear", "Wave Out Mix", "Loopback", "Line In"]
        for kw in keywords:
            idx = self.audio_engine.find_device_by_keyword(kw)
            if idx is not None: return idx
            
        return None
