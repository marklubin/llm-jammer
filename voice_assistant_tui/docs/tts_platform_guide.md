# Voice Assistant TUI - TTS Platform Guide

## Overview

This guide covers platform-specific dependencies and setup instructions for the Text-to-Speech (TTS) system. The Voice Assistant TUI uses a hybrid approach with offline (pyttsx3) and online (edge-tts) engines to provide the best experience across all platforms.

## Supported TTS Engines

### 1. **pyttsx3** (Offline, Default)
- Works completely offline
- Uses system speech synthesis
- Lower quality but no internet required
- Fastest response time

### 2. **edge-tts** (Online, High Quality)
- Requires internet connection
- High-quality neural voices
- Multiple language support
- Natural-sounding speech

### 3. **Custom Voices** (Voice Cloning Ready)
- Import your own voice samples
- Compatible with voice cloning tools
- Stored locally for privacy

## Platform-Specific Setup

### macOS

**Dependencies**: None (uses built-in system voices)

```bash
# No additional installation required
# macOS uses NSSpeechSynthesizer (built-in)
```

**Available Voices**:
- System voices from System Preferences → Accessibility → Spoken Content
- Download additional voices through System Preferences
- All system voices automatically available in the app

**Troubleshooting**:
```bash
# If voices are missing, check system TTS:
say "Hello, testing speech synthesis"

# List available voices:
say -v ?
```

### Linux (Ubuntu/Debian)

**Dependencies**: Speech synthesis engine required

```bash
# Option 1: eSpeak (lightweight, robotic)
sudo apt-get update
sudo apt-get install espeak

# Option 2: Festival (better quality)
sudo apt-get install festival

# Option 3: Speech Dispatcher (recommended)
sudo apt-get install speech-dispatcher
sudo apt-get install python3-speechd

# For development:
sudo apt-get install libespeak-dev
```

**Test Installation**:
```bash
# Test eSpeak
espeak "Hello, testing speech synthesis"

# Test Festival
echo "Hello, testing speech synthesis" | festival --tts

# Test Speech Dispatcher
spd-say "Hello, testing speech synthesis"
```

**Troubleshooting**:
```bash
# If no audio, check PulseAudio:
pulseaudio --check
pulseaudio --start

# Configure default TTS:
spd-conf
```

### Linux (Fedora/RHEL)

```bash
# eSpeak
sudo dnf install espeak

# Festival
sudo dnf install festival

# Speech Dispatcher
sudo dnf install speech-dispatcher
sudo dnf install python3-speechd
```

### Linux (Arch)

```bash
# eSpeak
sudo pacman -S espeak

# Festival  
sudo pacman -S festival

# Speech Dispatcher
sudo pacman -S speech-dispatcher
```

### Windows

**Dependencies**: None (uses built-in SAPI5)

```powershell
# No additional installation required
# Windows uses Speech API (SAPI5)
```

**Available Voices**:
- Windows Settings → Time & Language → Speech
- Additional voices can be downloaded through Windows Settings
- All installed voices automatically available

**Troubleshooting**:
```powershell
# Test TTS in PowerShell:
Add-Type -AssemblyName System.Speech
$speak = New-Object System.Speech.Synthesis.SpeechSynthesizer
$speak.Speak("Hello, testing speech synthesis")

# List available voices:
$speak.GetInstalledVoices() | Select-Object -ExpandProperty VoiceInfo
```

### Android (Termux)

**Dependencies**: Limited TTS support

```bash
# Update packages
pkg update && pkg upgrade

# Install eSpeak
pkg install espeak

# Alternative: Flite (lightweight)
pkg install flite

# For Python TTS support
pkg install python
pip install pyttsx3
```

**Limitations**:
- Limited voice options
- Quality depends on device
- Recommend using edge-tts for better quality

**Test Installation**:
```bash
# Test eSpeak
espeak "Hello from Termux"

# Test Flite
flite -t "Hello from Termux"
```

### iOS (iSH or similar)

**Dependencies**: Very limited support

```bash
# iSH uses Alpine Linux
apk update
apk add espeak

# Note: Native iOS TTS not accessible from terminal
```

**Recommendations**:
- Use edge-tts with internet connection
- Consider iOS Shortcuts for TTS integration
- Native TTS requires jailbreak or special apps

## Audio Output Dependencies

### All Platforms

For audio playback, additional dependencies may be required:

```bash
# Install simpleaudio for cross-platform audio
pip install simpleaudio

# Alternative: PyAudio (more complex)
pip install pyaudio

# For format conversion
pip install pydub
```

### Platform-Specific Audio

**macOS**:
```bash
# Usually works out of the box
# If issues, install PortAudio:
brew install portaudio
```

**Linux**:
```bash
# ALSA development files
sudo apt-get install libasound2-dev

# PortAudio (cross-platform)
sudo apt-get install portaudio19-dev

# PulseAudio (modern Linux)
sudo apt-get install pulseaudio
```

**Windows**:
```powershell
# Usually works out of the box
# May need Visual C++ Redistributable
```

## Voice Configuration

### System Voices

1. **List Available Voices**:
   ```bash
   # In the app
   F4 → Audio → Voice Selection
   ```

2. **Download Additional Voices**:
   - **macOS**: System Preferences → Accessibility → Spoken Content → System Voice → Manage Voices
   - **Windows**: Settings → Time & Language → Speech → Manage Voices
   - **Linux**: Depends on TTS engine

### Edge-TTS Voices (Online)

Edge-TTS provides high-quality neural voices:

**Popular Voices**:
- `en-US-JennyNeural` - Natural US female
- `en-US-GuyNeural` - Natural US male
- `en-GB-SoniaNeural` - Natural UK female
- `en-AU-NatashaNeural` - Natural Australian female

**Language Support**:
- 40+ languages
- Multiple voices per language
- Regional accents available

### Custom Voice Import

**Prepare Voice Files**:
1. Record clean voice samples (WAV format)
2. 16kHz or 22kHz sample rate recommended
3. Mono channel
4. Clear speech, minimal background noise

**Voice Cloning Tools** (External):
- **Coqui TTS**: Open-source voice cloning
- **Tortoise TTS**: High-quality voice cloning
- **Real-Time Voice Cloning**: Fast cloning

**Import Process**:
```python
# Example voice import
voice_file = Path("~/my_voice.wav")
tts_manager.add_custom_voice(
    voice_file,
    "My Custom Voice",
    "Personal voice clone"
)
```

## Troubleshooting

### Common Issues

1. **No voices available**:
   - Check platform dependencies installed
   - Verify TTS engine is running
   - Try edge-tts with internet connection

2. **Poor audio quality**:
   - Use edge-tts for better quality
   - Check audio output device settings
   - Adjust voice rate/pitch in settings

3. **Latency issues**:
   - Use pyttsx3 for lower latency
   - Pre-generate common responses
   - Enable audio caching

4. **No audio output**:
   - Check system audio settings
   - Verify audio dependencies installed
   - Test with system TTS commands

### Debug Commands

```bash
# Test TTS engines
python -c "import pyttsx3; engine = pyttsx3.init(); engine.say('Test'); engine.runAndWait()"

# List Python audio libraries
pip list | grep -E "audio|speech|tts"

# Check audio devices (Linux)
aplay -l

# Check audio devices (macOS)
system_profiler SPAudioDataType
```

## Performance Optimization

### Reduce Latency
1. Use pyttsx3 for immediate response
2. Pre-cache common phrases
3. Enable streaming TTS
4. Adjust chunk size for streaming

### Improve Quality
1. Use edge-tts when online
2. Download high-quality system voices
3. Use custom voices for personalization
4. Adjust voice parameters (rate, pitch)

### Resource Usage
1. Limit concurrent TTS operations
2. Clean up temporary audio files
3. Use appropriate model sizes
4. Monitor memory usage

## Auto-TTS Configuration

### Enable Auto-TTS
```bash
# In app settings
F4 → Audio → Enable Auto-TTS

# Or via command
/tts auto on
```

### Streaming Settings
- **Chunk Size**: Characters before speaking (default: 50)
- **Sentence Detection**: Speak at sentence boundaries
- **Buffer Time**: Delay before speaking chunk

### Best Practices
1. Enable for long responses
2. Disable for technical content
3. Adjust chunk size for naturalness
4. Use with high-quality voices

## Privacy & Security

### Local Processing
- pyttsx3 processes everything locally
- No data sent to external servers
- Custom voices stored locally
- Audio files temporary by default

### Online Processing (edge-tts)
- Text sent to Microsoft servers
- Use generic voices for sensitive content
- Consider network security
- No voice data uploaded

### Voice Cloning Considerations
- Store voice models securely
- Don't share personal voice models
- Be aware of voice cloning risks
- Use only with consent

---

## Quick Start Examples

### Basic Setup (All Platforms)
```bash
# Clone and install
git clone <repo>
cd voice_assistant_tui
pip install -e .

# Test TTS
python -m assistant.test_tts
```

### Platform Quick Test

**macOS**:
```bash
# Should work immediately
voice-assistant --test-tts
```

**Linux**:
```bash
# Install TTS engine first
sudo apt-get install espeak
voice-assistant --test-tts
```

**Windows**:
```powershell
# Should work immediately
voice-assistant --test-tts
```

## Support

For platform-specific issues:
1. Check this guide first
2. Review troubleshooting section
3. Test with simple TTS commands
4. Report issues with platform details

Remember: The app will automatically fall back to available TTS engines, so you'll always have some form of speech output available!