# Keyboard Event Monitoring System

A safe, classroom-friendly Python project that demonstrates:

- event-driven keyboard handling
- modular application design
- in-memory buffering
- file-based logging
- start/stop monitoring within the app's own window

## Safety Boundary

This project only captures keyboard events while the application window is focused.
It does not install system-wide hooks or collect input from other applications.

## Run

```bash
python main.py
```

