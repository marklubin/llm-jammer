# Audio System Redesign Plan - Self-Contained Local Processing

## Overview
Redesign the audio system to be completely self-contained with bundled local models, no system dependencies, and an enhanced voice workflow with user control.

## Local Audio Stack

### 1. Audio Recording (No System Dependencies)
```python
# Replace PyAudio with bundled solution
options = [
    "sounddevice + portaudio (bundle portaudio libs)",
    "miniaudio-python (pure Python, cross-platform)", 
    "pyaudio-lite (minimal bundled version)"
]
# Target: miniaudio-python for simplicity
```

### 2. Local TTS Models (Edge-Friendly)
```python
# Primary: Piper TTS (fast, small, high quality)
# - Voice models: 50-200MB each
# - Multiple language support
# - Fast inference on CPU
# - Bundle 2-3 best voices

# Fallback: Coqui TTS (if needed)
# - More voices but larger
# - Better quality for specific use cases
```

### 3. Local STT (Whisper Integration)
```python
# Options ranked by speed/size:
# 1. faster-whisper (optimized C++/Python)
# 2. whisper.cpp Python bindings
# 3. openai-whisper (reference implementation)

# Model sizes for edge deployment:
# - tiny: 39MB (fast, basic accuracy)
# - base: 74MB (good balance)
# - small: 244MB (better accuracy)
# - medium: 769MB (production quality)
```

## Enhanced Voice Workflow

### Current Flow:
```
Press Space → Record → Release → Transcribe → Auto-send
```

### New Enhanced Flow:
```
Double-Shift → Record → Release → Transcribe → Review Panel:
  [Send as-is] [Re-record] [Append to previous] [Edit text]
```

### Implementation:
```python
class VoiceWorkflowPanel(Static):
    """Post-transcription review panel with options."""
    
    def __init__(self, transcription: str, audio_path: Path):
        self.transcription = transcription
        self.audio_path = audio_path
    
    def compose(self) -> ComposeResult:
        yield Static(f"Transcribed: {self.transcription}")
        yield Horizontal(
            Button("Send", id="send"),
            Button("Re-record", id="rerecord"), 
            Button("Append", id="append"),
            Button("Edit", id="edit")
        )
        yield Input(value=self.transcription, id="edit-text")
```

## Package Structure for Edge Deployment

```
voice_assistant_tui/
├── models/
│   ├── tts/
│   │   ├── piper_voices/
│   │   │   ├── en_US-female.onnx (180MB)
│   │   │   ├── en_US-male.onnx (175MB)
│   │   │   └── config.json
│   │   └── piper_phonemize/ (50MB)
│   ├── stt/
│   │   └── whisper_small.bin (244MB)
│   └── libs/
│       ├── portaudio/ (platform-specific)
│       └── onnxruntime/ (if using ONNX)
├── assistant/
│   ├── audio/
│   │   ├── recording.py (miniaudio integration)
│   │   ├── tts_local.py (Piper TTS engine)
│   │   ├── stt_local.py (faster-whisper)
│   │   └── workflow.py (enhanced voice flow)
```

**Total Size Budget: ~1.2GB** (well under your few GB limit)

## Implementation Priority

### Phase 1: Self-Contained Audio Recording
```python
# Replace PyAudio dependency
uv add miniaudio  # Pure Python, cross-platform
uv add numpy     # For audio processing

class LocalAudioRecorder:
    def __init__(self):
        self.device = miniaudio.PlaybackDevice()
        self.capture_device = miniaudio.CaptureDevice()
    
    async def record_to_file(self, duration: float) -> Path:
        # Direct file recording, no system deps
```

### Phase 2: Bundle Local TTS (Piper)
```python
uv add piper-tts  # or build from source for bundling

class PiperTTSEngine:
    def __init__(self, model_path: Path):
        self.model = load_piper_model(model_path)
    
    async def speak_to_file(self, text: str) -> Path:
        # Generate audio file locally
```

### Phase 3: Local Whisper STT
```python
uv add faster-whisper  # Optimized Whisper

class LocalSTTEngine:
    def __init__(self, model_size: str = "small"):
        self.model = WhisperModel(model_size)
    
    async def transcribe(self, audio_path: Path) -> str:
        # Local transcription
```

### Phase 4: Enhanced Voice Workflow
```python
class VoiceWorkflowManager:
    async def handle_voice_input(self) -> None:
        # 1. Record with visual feedback
        audio_path = await self.record_audio()
        
        # 2. Transcribe locally
        transcription = await self.transcribe(audio_path)
        
        # 3. Show review panel
        await self.show_review_panel(transcription, audio_path)
        
    async def show_review_panel(self, transcription: str, audio_path: Path):
        # User chooses: send/re-record/append/edit
```

## Edge Device Optimization

### Model Selection Strategy:
1. **TTS**: Piper voices (small, fast, good quality)
2. **STT**: Whisper-small (244MB, good accuracy/speed balance)
3. **Audio**: miniaudio (no system deps, cross-platform)

### Performance Targets:
- **TTS Generation**: <2 seconds for typical response
- **STT Transcription**: <3 seconds for 30-second audio
- **Memory Usage**: <500MB additional for models
- **Cold Start**: <5 seconds to load models

## User Experience Flow

### Double-Shift Activation:
```
User: [Shift][Shift] 
App: 🔴 Recording... (visual indicator)
User: [speaks] [release or timeout]
App: ✍️ Transcribing...
App: Shows review panel with transcription
User: Chooses action (send/re-record/append/edit)
```

### Visual Indicators:
- 🔴 Recording active
- ✍️ Transcribing 
- 🎯 Ready to send
- 🔄 Re-recording
- ➕ Appending to previous

This approach gives you complete control over the audio pipeline while keeping everything bundled and edge-friendly. Would you like me to start implementing the local audio recording system first?