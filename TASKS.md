# Project Roadmap & Tasks

## High Priority
- [ ] **Phone Remote Control Server**: Implement the lightweight HTTP/WebSocket server in `remote_control.py` to allow mode switching and slider adjustments via a browser or mobile app.
- [ ] **Touch Lock Toggle**: Add a button to the UI to disable mode switching (carousel) to prevent accidental changes when using the touchscreen hardware.
- [ ] **Stereo Spectrum Refactor**: Update `SpectrumMode` to support a split-screen Left/Right frequency display when using stereo sources.

## Audio Engine & Stereo v4.0
- [x] **WASAPI Loopback Stereo**: Implement true stereo capture for Windows system audio.
- [x] **AudioFrame Architecture**: Create a universal wrapper to bridge stereo data to legacy mono modules.
- [x] **Drift Prevention**: Synchronize engine sample rates with hardware clocks.
- [x] **Smart VU Metering**: Auto-switch between Bass/Treble and Left/Right based on input source.

## UI/UX Enhancements
- [x] **Visual Version Stamp**: Added a small, semi-transparent text label in the bottom-right corner of the UI panel displaying the active version.
- [x] **Relocated Version Stamp**: Moved version stamp to top-left of the control panel for better visibility.
- [x] **Unified Control Buttons**: Replaced individual slider buttons with centered global utility buttons (v3.4.2).
- [x] **Color-Coded Utilities**: Applied Yellow/Green/Red color scheme to utility buttons and optimized vertical panel spacing (v3.4.4).
- [x] **UI Layout Finalization**: Optimized vertical spacing and professionalized button colors (v3.4.5).
- [x] **Micro-Alignment**: Refined vertical positioning of mode and settings buttons (v3.4.6).
- [x] **Fine-Tuning Mode Alignment**: Raised mode buttons by an additional 2 pixels (v3.4.7).
- [x] **Substantial Alignment Shift**: Raised mode buttons further and lowered utility buttons to resolve visibility issues with previous micro-nudges (v3.4.8).
- [x] **Layout Recalibration**: Reverted previous nudges and locked mode buttons to +3px from v3.4.5 baseline (v3.4.9).
- [x] **Panel Separation Finalized**: Moved mode buttons up an additional 3px from sliders for a cleaner 'Open' state layout (v3.5.0).
- [x] **State-Based Nudging**: Implemented dynamic -3px/+3px vertical shifts for mode buttons based on panel visibility (v3.5.1).
- [x] **Nudge Visibility Fix**: Applied scaling to state nudges to ensure visibility on 4K displays (v3.5.2).
- [x] **Navigation Alignment**: Raised upper button set by 2px within the control panel for better vertical balance (v3.5.6).
- [x] **Lip Height Optimization**: Lowered the closed panel edge by 3px for a tighter minimized state (v3.5.7).
- [x] **Minimized State Finalization**: Recalibrated lip offset to 174 units to account for panel height growth (v3.5.9).
- [x] **UI Engine Sync**: Solidified all vertical offsets and rendering thresholds (v3.6.0).
- [x] **Scope & Alignment Fix**: Resolved SyntaxError and refined top-button positioning (v3.6.1).
- [x] **Lip Height Micro-Adjustment**: Increased visible lip height by 3px (v3.6.2).
- [x] **Minimized Accessibility Fix**: Expanded lip height to 76px (144 offset) to prevent button clipping in closed state (v3.6.3).
- [x] **Open State Refinement**: Reduced panel height by 2px while locking lip size (v3.6.4).
- [x] **Button Spacing Tweak**: Increased gap between mode buttons and sliders by 1px (v3.6.5).
- [x] **Lip Height Optimization**: Slimmed closed lip by 1px from the bottom (v3.6.6).
- [x] **Slider Alignment**: Lowered sliders 1px closer to utility buttons (v3.6.7).
- [x] **Vertical Density Refinement**: Reduced panel height and slider-button gap by 1px each (v3.6.8).
- [x] **Codebase Synchronization**: Consolidated layout logic to resolve merge drift (v3.6.9).
- [x] **Layout Finalization**: Applied final 1px vertical refinements and synchronized UI engine (v3.7.0).
- [x] **Conflict Resolution**: Synchronized code to resolve merge drift and solidify spacing (v3.7.1).
- **Lip Height Refinement**: Reduced minimized lip height by 1px (v3.7.2).
- [x] **Thickness Slider Refinement**: Reduce max and adjust default for 'Thickness' slider.
- [x] **Aero Glass UI Styling**: Fully implement and unify semi-transparent glass effect across all buttons, the FPS box, and main UI panels (v3.8.11).
- [x] **Aero Glass Slider Handles**: Implement glossy highlights on slider handles for visual consistency (v3.9.1).
- [x] **Factory Default Sync**: Align UI defaults with mode-level default settings and synchronize internal keys (v3.9.0).
- [x] **Waveform Clipping Resolution**: Refined soft-limiting and applied to jitter in Wave Machine to eliminate jagged peaks (v3.9.5).
- [x] **Rendering Optimization**: Vectorized Wave Machine loop with NumPy for extreme performance gains (v3.9.6).
- [x] **Chassis Overhaul**: Replaced vintage walnut side panels with full-width procedural carbon fiber (v3.9.20).
- [x] **Mechanical Depth**: Added a physical "ledge" and 55% background split to VU dial faces (v3.9.23).
- [x] **Material Realism**: Implemented procedural brushed aluminum textures for the lower VU face (v3.9.25).
- [x] **Dynamic Dial Interaction**: Animated concentric rings to "bounce" in tandem with the hub aura (v3.9.26).
- [x] **Needle Ballistics Tuning**: Accelerated response speed and reduced peak-hold stagnant periods for snappiness (v3.9.27, v3.9.28).
- [x] **Stable Baseline**: Solidified v3.9.44 as the latest stable release and protected the baseline (v3.9.45).
- [x] **Cross-Platform Readiness**: Sanitized Windows-specific code for Raspberry Pi 5 prototype deployment (v3.9.32).
- [ ] **Settings Reset Animation**: Add a "flash" or "toast" notification when the "Default" button is clicked to provide better feedback.
- [x] **Gravity Slider**: Added 'Gravity' control to Spectrum mode for adjustable peak decay (v3.9.41).

## Completed UI/UX Enhancements (Chronological)
- [x] **Mode-Specific Control Panels**: Fully separated UI layout and settings persistence for each mode to prevent crosstalk (v3.9.33).
- [x] **Audio Source Toggle**: Implemented Mic/Line switching with Windows loopback support (v3.9.38).
- [x] **Line-In Reliability**: Improved device discovery logic for Windows system audio loopback (v3.9.39).
- [x] **Rolling Buffer**: Implemented a rolling circular buffer to provide real samples for FFT analysis, eliminating zero-padding artifacts (v3.9.37).
- [x] **FPS Restoration**: Optimized audio I/O chunking to resolve 21 FPS bottleneck while preserving 2048 FFT resolution (v3.9.36).
- [x] **Glow Intensity Slider**: Split the "Thickness" slider into two: one for the core line weight and one for the energy aura brightness (v3.9.34).

## Optimization
- [x] **Main Loop Refactor**: Transition the `main()` function into a class-based structure (`VisualizerApp`) for better state management (v3.9.42).
- [x] **Dynamic Frequency Mapping**: Eliminate hardcoded sample rate dependencies in visualization modes (v3.9.43).
- [x] **Pylance Undefined Variable**: Resolved typo in `load_saved_control_values` call (v3.9.44).
- [ ] **Mode Pre-Loading**: Optimize the initial load time by pre-rendering common surfaces for all modes during the splash/init phase.
- [x] **Needle Ballistics Parameterization**: Move hardcoded needle speed and decay multipliers in `vu.py` into the `default_settings` dictionary (v3.9.31).

## Hardware Integration
- [ ] **Hardware Volume Integration**: Map the physical volume knob on the target hardware to the `sensitivity` parameter.
- [ ] **GPIO Mapping**: Link physical hardware buttons to "Next Mode" and "Previous Mode" functions.

## Completed Milestone (v3.2.0)
- [x] Fullscreen resolution refactoring (F11)
- [x] Performance capping at 2560px for 4K stability
- [x] Standardized color persistence with internal invariant keys
- [x] Proportional aspect-ratio UI scaling