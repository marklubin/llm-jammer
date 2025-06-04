# Voice Assistant TUI - Project Development Plan

## Project Overview
Building a terminal-based AI voice assistant that combines text and voice interaction in a sophisticated TUI interface using Python and Textual framework.

## Architecture Overview
- **Framework**: Python 3.12 with Textual TUI framework
- **Package Manager**: uv (not pip)
- **Testing**: pytest
- **Linting**: ruff
- **Type Checking**: Full type annotations throughout

## Development Phases

### Phase 1: Core Infrastructure (MVP)
1. **Project Setup** ✅
   - Created directory structure
   - Configured pyproject.toml with dependencies
   - Set up Makefile for common tasks
   - Initialized uv environment

2. **Core Application Structure** (Next)
   - Implement main Textual app with mode switching
   - Create base views and widgets
   - Set up event handling system

3. **Chat Functionality**
   - Build chat view with message display
   - Implement LLM client (OpenAI-compatible)
   - Add streaming response support
   - Create input handling with proper alignment

4. **Persistence Layer**
   - Implement chat history storage
   - Create configuration management
   - Set up user profiles

### Phase 2: Voice Integration
1. **Speech-to-Text**
   - Implement push-to-talk recording
   - Integrate Whisper.cpp for transcription
   - Add voice status indicators

2. **Text-to-Speech**
   - Integrate Piper TTS engine
   - Add streaming playback support
   - Implement interruption handling

### Phase 3: Advanced Features
1. **Command Palette**
   - Build fuzzy search functionality
   - Create command registry
   - Implement keyboard shortcuts

2. **Settings Panel**
   - Create tabbed interface
   - Build configuration forms
   - Add real-time updates

3. **Log Viewer**
   - Implement session browser
   - Add search functionality
   - Create export capabilities

## Technical Decisions

### State Management
- Using Pydantic models for configuration
- Async/await for non-blocking operations
- Event-driven architecture with Textual

### File Organization
```
voice_assistant_tui/
├── assistant/
│   ├── app.py              # Main application entry
│   ├── ui/
│   │   ├── views/          # Screen components
│   │   └── widgets/        # Reusable widgets
│   ├── models/             # Business logic
│   └── services/           # External integrations
└── tests/                  # Test suite
```

### Key Libraries
- **textual**: TUI framework
- **openai**: LLM API client
- **pyaudio**: Audio recording
- **httpx**: Async HTTP client
- **pydantic**: Data validation

## Development Workflow
1. Implement feature incrementally
2. Test functionality manually
3. Run `ruff check --fix`
4. Write unit tests
5. Update progress report

## Risk Mitigation
- **Audio Compatibility**: Fallback to text-only mode
- **API Failures**: Retry logic with exponential backoff
- **Performance**: Lazy loading for large datasets
- **Cross-platform**: Test on macOS/Linux primarily

## Success Metrics
- Responsive UI with <100ms input latency
- Successful voice transcription >90% accuracy
- Chat history persistence without data loss
- Mode switching without state corruption

## Next Steps
1. Create main app.py with basic Textual structure
2. Implement mode switching logic
3. Build initial chat view
4. Set up LLM client connection

---
*Last Updated: January 6, 2025*