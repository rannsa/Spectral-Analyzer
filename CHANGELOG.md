# Project Changelog: Modular Audio Visualizer

## [3.9.46]
### Added
- **True Stereo Capture**: Implemented the `AudioFrame` architecture to support native stereo capture via Windows WASAPI Loopback.
- **Float32 Audio Pipeline**: Transitioned the internal audio engine from `int16` to `float32` for higher precision analysis.
- **Legacy Compatibility Bridge**: Implemented algebraic mono downmixing and magnitude scaling (32768.0x) to ensure existing mono modules remain 100% compatible with the new stereo stream.
- **True Stereo VU Metering**: Updated `VUMeterMode` to visualize independent Left and Right channels when the 'Line' source is selected.
### Changed
- **Audio Engine Refactor**: Synchronized the engine clock to hardware "Shared Mode" sample rates to prevent audio drift across loopback modules.
- **Subsystem Decoupling**: Migrated `Audio_Manager` from the main application script into `visualizer_core/audio.py` as part of the v4.0 cleanup.
### Fixed
- **WASAPI Loopback Logic**: Corrected an issue where the engine forced loopback mode on microphones, causing device initialization failures.
- **Mic/Line Switching**: Expanded device discovery keywords to include physical "Line In" and stabilized the stream restart sequence.
- **AttributeError**: Resolved a crash during source switching caused by a misplaced `restart_audio` method.
- **VU Source Detection**: Fixed a bug where the Right needle would continue tracking microphone frequency data even after switching to Line-In.

## [3.9.45]
### Changed
- **Version Bump**: Incremented development version to 3.9.45 and marked v3.9.44 as the stable baseline.

## [3.9.44] - Latest Stable
### Fixed
- **Pylance Undefined Variable**: Corrected a typo in `UI_Builder.build_utility_buttons` where `load_saved_control_values` was misspelled as `load_saved_slider_values`, resolving a static analysis error.

## [3.9.43]
### Changed
- **Dynamic Frequency Calibration**: Updated `SpectrumMode` and `WaveMachineMode` to use the sample rate provided by `AudioEngine` instead of a hardcoded 44.1kHz. This ensures accurate frequency mapping across different audio hardware configurations.
- **Audio State Extension**: Refactored `AudioState` and `AudioEngine.analyze` to propagate real-time hardware sample rates to the visualization renderers.

## [3.9.42]
### Changed
- **Architectural Refactor**: Transitioned the main execution loop in `visualizer_sim63.py` into a cohesive `VisualizerApp` class. Encapsulated initialization, event handling, state updates, and cleanup into dedicated instance methods while preserving critical error-handling logic.

## [3.9.41]
### Added
- **Gravity Control in Spectrum**: Added a 'Gravity' slider to the Spectrum mode, allowing users to tune the falling speed of the peak dot indicators.
### Changed
- **Spectrum Mode Overhaul**: Fully integrated the high-density logarithmic mapping and peak dot ballistics into the modular `SpectrumMode` class.

## [3.9.40]
### Added
- **WASAPI Loopback Support**: Added a discovery method for Windows WASAPI loopback devices in `AudioEngine` to improve system audio capture when standard loopback drivers (like Stereo Mix) are not explicitly named or found.
### Changed
- **Version Bump**: Incremented to 3.9.40 Beta.

## [3.9.39]
### Changed
- **UI Relocation**: Moved the version stamp back to the control panel lip to maintain visual consistency during animations.
### Fixed
- **Audio Source Detection**: Expanded the keyword search for Windows loopback devices to include "Wave Out Mix" and added UI notifications for when a requested source cannot be found.

## [3.9.38]
### Added
- **Audio Source Selection**: Added Mic/Line toggle buttons to the right corner of the control panel lip. Line mode attempts to connect to Windows loopback (Stereo Mix/What U Hear).
- **Source Persistence**: The application now saves and restores the preferred audio input source.
- **Last Mode Memory**: Improved startup logic to ensure the visualizer opens the last used mode.
### Changed
- **UI Relocation**: Moved the version stamp from the control panel lip to the top-left corner of the main visualization screen.

## [3.9.37]
### Added
- **Rolling Audio Buffer**: Implemented a circular buffer in `AudioEngine` to maintain a history of the last 4096 samples. This allows the FFT to use real historical audio data for its 2048-point analysis instead of relying on zero-padding, resulting in smoother and more accurate frequency transitions.

## [3.9.36]
### Fixed
- **FPS Restoration**: Reverted the audio hardware buffer (chunk size) to 1024 while maintaining 2048-point FFT analysis resolution. This resolves the blocking I/O bottleneck that was capping performance at 21 FPS, restoring the frame rate to 42+.

## [3.9.35]
### Changed
- **Version Bump**: Incremented development version to 3.9.35 and marked v3.9.34 as the stable baseline.

## [3.9.34] - Latest Stable
### Added
- **Granular Control in Wave Machine**: Split the 'Thickness' slider into two independent controls: 'Line Weight' (core thickness) and 'Glow Intensity' (aura spread), allowing for more precise visual tuning.
### Changed
- **Version Bump**: Incremented development version to 3.9.34 to track UI improvements.

## [3.9.33]
### Added
- **Mode-Specific UI Architectures**: Implemented a dynamic UI building system where each visualization mode defines its own `ui_elements` list. This prevents control panel settings from conflicting between modes (e.g., VU vs Wave Machine).
- **Dynamic Control Generation**: Refactored `UI_Builder` to programmatically calculate slider and checkbox positions based on the active mode's requirements.
### Changed
- **High-Resolution Audio Sync**: Upgraded the default FFT resolution and Audio Engine chunk size to 2048 across all modes and the main engine for improved spectral detail.
### Fixed
- **Logic Restoration**: Restored missing `show_sliders` and `hide_sliders` methods in `VisualizerUI` to resolve UI transition crashes.
- **Subsystem Synchronization**: Synchronized `Audio_Manager` and FFT analysis calls to prevent buffer underrun/mismatch artifacts.

## [3.9.32]
### Changed
- **Cross-Platform Compatibility**: Implemented defensive guards for Windows-specific `ctypes` calls to support deployment on Linux-based systems (Raspberry Pi 5).
- **Hotkey Safety**: Wrapped the 'Emergency Recenter' logic to prevent crashes when running on non-Windows environments.

## [3.9.31]
### Changed
- **Architectural Refinement**: Parameterized hardcoded needle ballistics in `vu.py`. Moved AGC decay rates, peak-hold timers, and ghost needle decay multipliers into the `default_settings` dictionary to support future real-time tuning via the UI.

## [3.9.30]
### Changed
- **Version Bump**: Incremented development version to protect the v3.9.29 stable baseline from new modifications.

## [3.9.29] - Latest Stable
### Changed
- **Version Bump**: Incremented development version to protect the v3.9.28 stable baseline from new modifications.

## [3.9.28]
### Changed
- **Needle Response Optimization**: Reduced the peak-hold (ghost needle) stagnant period by 35% (from 2000ms to 1300ms). This makes the meters feel more active and responsive by allowing the peak indicators to decay sooner after a transient.

## [3.9.27]
### Changed
- **Needle Ballistics Tuning**: Increased the needle response speed by 20% for more energetic movement.
- **Dynamic Decay Optimization**: Accelerated the peak-hold (ghost needle) decay and the Automatic Gain Control (AGC) recovery by 20%, resulting in more responsive metering during quiet passages.

## [3.9.26]
### Changed
- **Dynamic Dial Interaction**: Converted the concentric white circles on the VU dial face from static elements to dynamic ones. They now "bounce" in tandem with the hub aura based on real-time audio amplitude, enhancing the mechanical responsiveness of the gauges.

## [3.9.25]
### Changed
- **VU Meter Material Realism**: Implemented a procedural "brushed aluminum" texture for the lower half of the VU dial faces. This adds high-frequency horizontal detail and subtle specular variance, creating a stronger material contrast against the shadowed upper section.

## [3.9.24]
### Changed
- **Chassis Detail Adjustment**: Increased the carbon fiber weave tile size from 8px to 12px for a more pronounced texture on the VU Meter background, improving visual definition on high-resolution screens.

## [3.9.23]
### Changed
- **Mechanical Depth Enhancement**: Added a physical "ledge" effect at the 55% background split on VU dial faces. This features a high-opacity horizontal shadow line and a subtle light-catching edge to simulate a tiered internal chassis structure.

## [3.9.22]
### Changed
- **VU Meter Refinement**: Lowered the visual background split on the dial faces by an additional 15%. The upper dark shading now extends to cover the top 55% of the gauge area, creating a deeper, more recessed appearance for the upper portion of the dials.

## [3.9.21]
### Changed
- **VU Meter Refinement**: Lowered the visual background split on the dial faces by 15%. The upper dark shading now extends to cover the top 40% of the inner gauge area, enhancing depth and focusing attention on the needle hub.

## [3.9.20]
### Changed
- **Chassis Overhaul**: Replaced the vintage walnut side panels with a full-width procedural carbon fiber finish.
- **Modernized Aesthetics**: Implemented a tiled weave pattern for the chassis background, complemented by deep-black recessed cavities and enhanced edge shading for a high-tech performance look.
- **Symmetry Fix**: Removed metal separator bars to allow the carbon fiber texture to span the entire dial housing.

## [3.9.19]
### Changed
- **Version Bump**: Incremented development version to protect the v3.9.18 stable baseline from new modifications.

## [3.9.18]
### Added
- **High-Energy Mode**: Implemented a toggleable aura flickering effect during loud audio transients for enhanced visual dynamism.
- **Luminous Bloom**: Integrated alpha brightness modulation into the "Aura Bloom" control. Higher settings now increase both the dispersion radius and the energetic density of the needle hub aura.
### Changed
- **Dynamic Control Refactor**: Successfully repurposed technical Resolution and Gain sliders into "Aura Reactivity" and "Aura Bloom" for more intuitive visual performance tuning.

## [3.9.17]
### Changed
- **Radiant Pivot Aura**: Engineered a high-intensity "white-hot" needle hub featuring logarithmic neon green energetic dispersion constrained to the dial face face for a premium analog aesthetic.
- **Mechanical Detail Overhaul**: Eliminated legacy hub shadows in favor of high-opacity, double-weight concentric white rings for improved visual depth and mechanical definition.
- **Optimized Warning Visuals**: Reduced the footprint of the Peak warning LED and its associated bloom by 15% to better balance the dial's layout density.

## [3.9.16]
### Changed
- **UI Symmetry & Balance**: Synchronized vertical alignment of "Bass" and "Treble" labels to perfectly mirror the top corner branding for optimal layout balance.
- **Typography Authority**: Standardized corner branding at 44pt (with 'Peak' tuned to 43pt) for a unified and authoritative look across the dial face.
- **Enhanced Needle Weight**: Increased main needle thickness to 10px and ghost needle to 6px for improved visual authority.
- **Refined Technical Readout**: Polished the central "db Offset" display with symmetric 6px spacing and a matching 6px divider line for improved clarity.
- **Peak Indicator Spacing**: Optimized visual breathing room by increasing the horizontal gap between the "Peak" label and its associated warning LED.

## [3.9.14]
### Added
- **Dynamic dB Offset Indicator**: Implemented a real-time dB offset display in the center of the UI, calculating the gain scaling applied to ambient audio for transparency.
- **Enhanced VU Branding & UI Typography**: Scaled up "VU" corner logos and channel labels ("Bass", "Treble", "Peak") to 36pt for professional visibility.
- **Sub-Tick Calibration**: Added 1/3rd scale sub-ticks between major dB markings and implemented a high-contrast white numbering scheme for the entire arc.
- **Visual Reference Dots**: Integrated a standardized set of reference dots beneath the primary arc for improved reading precision.
### Changed
- **Optimized Needle Pivot**: Doubled the size of the needle hub ("Rising Sun") and updated to bright white for a more striking focal point at the base of the meters.
- **Recalibrated Scale Spacing**: Refined vertical offsets for dots and percentage labels to ensure clean visual separation and alignment with major dB ticks (-20dB and -5dB).
- **Expanded Peak Indicators**: Enlarged the Peak warning LED and refined its glow ballistics to match the new larger typography.
- **Needle Authority**: Increased main needle thickness to 6px for improved readability against the high-density dial face.

## [3.9.13] - Latest Stable
### Changed
- **VU Meter Geometry Refinement**: Implemented an elliptical coordinate system to vertically compress the meter profile while preserving horizontal width for a more modern, wide-screen look.
- **Optimized Scale Placement**: Shifted the entire arc assembly upward as a single unit while anchoring the needle pivot to the bottom edge for a cleaner "rising sun" hub aesthetic.
- **Enhanced Needle Visuals**: Increased main needle thickness to 5px and optimized "ghost" peak needle flicker for improved visibility and authority.
- **Calibrated Tick Markings**: Adjusted tick lengths and positions to provide better visual breathing room near dB numbers while maintaining perfect tracking accuracy.
- **Compact Arc Span**: Tightened the horizontal width of the scale assembly to optimize dial face real estate and improve focus.

## [3.9.12] - Latest Stable
### Changed
- **Version Bump**: Incremented development version to protect the v3.9.11 stable baseline from new experimental changes.
- **Enhanced VU Meter Scale**: Significantly increased the size and visual prominence of the VU meter scales, arcs, and typography.
- **Elongated Arc Span**: Expanded the arc's angular range to 150 degrees (from 110) for a more dramatic and responsive needle movement, taking up more horizontal space.
- **Optimized Scale Placement**: Lowered the entire scale assembly and adjusted needle length to ensure clear overlap with the arc, improving readability and preventing clipping at the top of the screen.
- **Evenly Distributed Scale**: Remodulated the dB scale to be evenly distributed across the arc, with corresponding recalibration of needle ballistics for accurate readings.
- **Improved Peak Indicator**: Enlarged the Peak LED and its label for better visibility and impact.
- **Refined UI Element Sizing**: Increased font sizes for channel labels ("Bass", "Treble") and VU logos for enhanced legibility.

## [3.9.11]
### Added
- **Dark-Mode Analog Gauges**: Overhauled the VU Meter dial face with a deep charcoal background and high-contrast phosphorescent markings to match the reference aesthetic.
- **Radioactive Pivot Glow**: Implemented a layered hemispherical green glow effect at the base of the needle for a premium "glow-in-the-dark" look.
- **Advanced Dual Scales**: Synchronized both dB (-20 to +3) and Modulation Percentage (0-100%) scales on the dial face for professional calibration.
### Fixed
- **Transparency Blending Fix**: Corrected a visual artifact where semi-transparent backlight gradients were overwriting the dial face alpha channel, which previously caused the top 1/3rd of the meter to appear darkly shaded.

## [3.9.10] - Latest Stable
### Added
- **Analog VU Meter Overhaul**: Completely transformed the VU Meter mode from simple bars into high-fidelity vintage analog gauges.
- **Needle Ballistics & Physics**: Implemented smoothing logic and physical momentum to simulate mechanical needle weight.
- **Logarithmic dB Scaling**: Calibrated the dial faces and signal mapping to professional standards (-20dB to +3dB range).
- **Peak Management Suite**: Added shadow-peak "ghost" needles with hold-and-decay ballistics and reactive red diode LEDs.
- **Mechanical Aesthetics**: Added brushed metal chassis textures, walnut side panels, warm amber backlighting, and convex glass reflection overlays.
### Optimized
- **Surface Caching Engine**: Implemented pre-rendering for expensive static chassis and dial components, restoring 60 FPS performance on high-resolution displays.
### Changed
- **Workspace Optimization**: Deleted legacy scripts (`visualizer_sim61.py`, `visualizer_sim27.py`) and redundant prototypes to clean up the project root.
- **Maintenance**: Verified all internal paths and mode initializations are centered on the v3.9.x architecture.

## [3.9.8]
### Removed
- **Legacy Modes**: Deleted Avant-Garde I and Avant-Garde II modes from the active visualization suite.
- **UI Logic Cleanup**: Removed mode-specific slider label overrides for the deleted modes.

## [3.9.7]

## [3.9.6] - Latest Stable
### Optimized
- **Wave Machine Vectorization**: Refactored the core rendering loop to use NumPy vectorization. By replacing the per-pixel Python math with bulk array operations, the CPU load is significantly reduced, resulting in much higher FPS on 4K and wide displays.

## [3.9.5]
### Changed
- **Wave Machine Refinement**: Increased the "softness" of the waveform limiters by lowering the compression threshold to 60% of headroom.
- **Jitter Smoothing**: Replaced hard clipping in the accent line jitter with the soft-limit function to eliminate jagged artifacts at peak amplitudes.
- **Visual Fidelity**: Refined elastic squish behavior for a more fluid, non-distorted appearance during extreme audio transients.

## [3.9.4]
### Fixed
- **Wave Machine Clipping Fix**: Replaced hard limiters with a "Soft Limit" (tanh-based) function for waveform offsets. This prevents the flattening of waves at high amplitudes, maintaining a rounded, organic aesthetic during loud audio spikes.
- **Excursion Logic**: Synchronized dynamic headroom constraints with the new elastic squish behavior.

## [3.9.3]

## [3.9.2]
### Fixed
- **Utility Button Logic Corrected**: "Revert to Default" now correctly restores the last user-saved settings for the active mode.
- **Factory Reset Refinement**: "Reset to Factory" now properly clears user persistence and forces the hardcoded mode-level defaults onto the sliders.
- **Baseline Synchronization**: Updated all visualization modes with the new factory default settings (Sensitivity 1.21, Thickness 3.0) and unified internal keys.

## [3.9.1]
### Changed
- **Aero Glass Slider Handles**: Applied high-contrast gloss highlights to slider handles to match the unified "Aero Glass" design language across the interface.

## [3.9.0]
### Fixed
- **Calibration Lock**: Synchronized the UI control panel defaults with the `WaveMachineMode` factory defaults.
- **Key Alignment**: Unified the `thickness` property key across the UI and core engine (resolving the legacy `size_scale` mismatch).
- **State Propagation**: Fixed a bug where `speed` slider updates were not being passed to the active visualization mode.

## [3.8.11]
### Changed
- **Aero Glass UI Consolidation**: Updated the main control panel and minimized lip backgrounds to use the same "clear black glass" aesthetic as the buttons and FPS box.
- **Consistency Pass**: Unified global UI panel colors, borders, and gloss highlights for a cohesive interface look.

## [3.8.10]
### Changed
- **Closed Lip Padding Adjustment**: Increased the padding below the navigation buttons in the minimized state by 1 logical pixel (from 7px to 8px) for improved visual balance.
- **Nudge Recalibration**: Adjusted the state-based vertical nudge to reflect the new padding.

## [3.8.9]
### Changed
- **Closed Lip Padding Refinement**: Reduced the padding between the navigation buttons and the screen base in the minimized state by 50% (from 15px to 7px) via updated state-based nudging.

## [3.8.8]

## [3.8.7] - Latest Stable
### Changed
- **Color Slider Refinement**: Redesigned Hue sliders to begin with a Whites-to-Dark-Grays segment (0-25%) before entering the color spectrum.
- **Color De-Duplication**: Capped the hue spectrum at 90% (Pink/Magenta) to prevent the visual wrap-around to Red, ensuring each color appears uniquely on the track.
- **UI Consistency**: Updated rendering and value-mapping logic to ensure 1:1 visual parity on the slider tracks.

## [3.8.6] - Latest Stable
### Changed
- **Slider Label Update**: Renamed "Sensitivity" to "Sensitivity/Gain" for clearer technical context.
- **Color Spectrum Logic**: Redesigned the Hue sliders to feature a triple-segment gradient: Grayscale (White to Light Gray), Rainbow, and Dark Tones (Color to Dark Gray).
- **Visual Fidelity**: Synchronized the slider track rendering with the new HSV-based segment mapping.

## [3.8.5] - Latest Stable
### Changed
- **UI Layout Compression**: Reduced the overall height of the open control panel to 205 logical pixels for a more compact design.
- **Symmetric Padding**: Synchronized vertical padding so that top and bottom buttons share a uniform 14px margin from the panel edges.
- **Lip Recalibration**: Updated animation offsets to 131 units to maintain the 74px visible lip height at the new panel dimensions.

## [3.8.4] - Latest Stable
### Fixed
- **Current Mode Visual Restoration**: Restored the bright "white aero glass" look for the active mode button by increasing background opacity and disabling hover-darkening for that element.
- **Gloss Rendering Refinement**: Updated the `Button` class to render gloss highlights directly to the destination surface, ensuring optimal contrast and "pop" across all glass-style elements.

## [3.8.3]
### Changed
- **Alpha Transparency Fix**: Refactored `Button.draw` in `visualizer_core/ui.py` to use a temporary `SRCALPHA` surface, ensuring semi-transparent "Aero Glass" buttons render correctly on the main screen.
- **Animation Synchronization**: Synchronized FPS offsets and panel animation logic to better handle resolution switches (F11).
- **FPS Legibility**: Set the FPS counter font to bold for improved contrast against glass-style backgrounds.

## [3.8.2]
### Changed
- **Version Bump**: Incremented development version to protect the v3.8.1 stable baseline from experimental changes.

## [3.8.1]
### Changed
- **UI Label Refinement**: Renamed "Return to Default" to "Revert to Default" and "Save as Default" to "Save Current as Default" for improved clarity.
- **Button Layout Update**: Increased the width of utility buttons to 300px (logical) to accommodate the new "Save Current as Default" text.
- **FPS Counter Enhancement**: Enlarged the FPS text font to 28pt (scaled) and adjusted the containing Aero Glass box accordingly for better legibility.

## [3.8.0]
### Changed
- **Aero Glass UI Unification**: Synchronized the utility buttons (Return, Save, Reset) and the FPS counter box to use the same "clear black glass" aesthetic as the navigation carousel.
- **Consistency Pass**: Unified background colors, border tints, and glossy highlights across all persistent UI overlays.

## [3.7.9]
### Changed
- **Utility Buttons Aero Glass Darkened**: Adjusted the background colors of the 'Return to Default', 'Save as Default', and 'Reset to Factory' buttons to a deeper, more saturated "Aero Glass" look.

## [3.7.8]
### Changed
- **Navigation Buttons Aero Glass**: Updated the 'Prev Mode', 'Next Mode', and buffer buttons to a "clear black glass" aesthetic, featuring a darker, more transparent background.

## [3.7.7]
### Changed
- **Global Aero Glass UI**: Extended the Aero Glass design language to the mode navigation carousel and caret buttons for a unified, modern interface.
- **Visual Refinement**: Implemented high-contrast glass for the active mode display and subtle frosted effects for the navigation and utility toggles.

## [3.7.6]
### Changed
- **Aero Glass UI Full Implementation**: Fully implemented the "Aero Glass" design for utility buttons, including subtle semi-transparent borders and a glossy highlight effect.

## [3.7.4]
### Changed
- **Aero Glass UI Styling**: Initial implementation of semi-transparent "Aero Glass" design for utility buttons.
- **Typography Update**: Updated utility button text to white for improved contrast.

## [3.7.3]
### Changed
- **Thickness Slider Refinement**: Reduced the maximum value of the 'Thickness' slider to 4.0 and set its default to 3.0 for finer control.
- **Wave Machine Default Update**: Synchronized Wave Machine mode's default thickness to 3.0.

## [3.7.2]
### Changed
- **UI Lip Refinement**: Reduced the height of the minimized control panel "lip" by 1 logical pixel (offset increased to 142 units) for a slightly sleeker closed profile.
- **Animation Synchronization**: Updated all vertical thresholds and state-based nudging to maintain consistent UI behavior at the new 142px baseline.

## [3.7.1]
### Fixed
- **Merge Synchronization**: Fully synchronized the UI layout engine to resolve line-count drift and "Failed to Apply" errors.
- **Layout Finalization**: Verified and locked all 1px refinements to panel height, button elevation, and slider gaps.

## [3.7.0]
### Fixed
- **UI Synchronization**: Fully synchronized the layout engine to resolve "Failed to Apply" merge conflicts.
- **Vertical Spacing Refinement**: Implemented 1px adjustments to panel height, slider-to-button gaps, and mode button elevation for a tighter, more professional interface.
- **Lip Precision**: Locked the minimized lip to 75px across all resolutions.

## [3.6.9]
### Fixed
- **Merge Synchronization**: Consolidated all recent vertical alignment and density refinements into a clean baseline to resolve "Failed to Apply" code conflicts.
- **Layout Finalization**: Verified the 217px height and 142px offset provide the optimal vertical balance for the current button set.

## [3.6.8]
### Changed
- **Control Panel Vertical Density**: Reduced the overall height of the open control panel by 1px and decreased the vertical gap between sliders and utility buttons by 1px.
- **Lip Height Preservation**: Recalibrated the minimized offset to 142 units to maintain the 75px closed lip height, ensuring button visibility.
- **Layout Refinement**: Optimized vertical spacing for a more compact and cohesive interface.

## [3.6.7]
### Changed
- **UI Layout Refinement**: Lowered the sliders by 1 logical pixel and reduced the vertical gap between the sliders and the utility buttons to improve the control panel's visual density.

## [3.6.6]
### Changed
- **UI Lip Refinement**: Decreased the closed control panel lip height by 1 logical pixel (offset increased to 143 units) for a tighter minimized profile.
- **Layout Synchronization**: Updated animation targets and state nudges to match the new 143px minimized baseline.

## [3.6.5]
### Changed
- **UI Layout Refinement**: Increased the vertical spacing between the upper navigation buttons and the sliders by 1 logical pixel for improved visual separation.
- **Alignment Calibration**: Adjusted button anchor points while maintaining consistent panel proportions.

## [3.6.4]
### Changed
- **UI Height Refinement**: Reduced the open control panel height by 2 logical pixels (to 218 units) for a sleeker look.
- **Lip Sizing Preservation**: Recalibrated the minimized offset to 142 units to maintain the 76px closed lip size and ensure navigation button visibility.

## [3.6.3]
### Changed
- **Minimized Lip Expansion**: Increased the height of the closed control panel lip by reducing the vertical offset to 144 units. This ensures the bottom half of the mode navigation buttons is fully visible and accessible when the panel is minimized.
- **Layout Synchronization**: Refined rendering thresholds to match the new 144px baseline.

## [3.6.2]
### Changed
- **UI Lip Adjustment**: Increased the height of the closed control panel lip by 3 logical pixels (offset reduced to 174 units) based on usability feedback.

## [3.6.1]
### Fixed
- **Scope Binding Resolution**: Fixed a `SyntaxError` in `refresh_ui_layout` by correctly synchronizing the `nonlocal` declarations with the current variable scope (removing deprecated save/default button references).
- **UI Refinement**: Raised the upper mode buttons closer to the top edge and recalibrated the minimized offset to 177 units for a tighter closed lip.

## [3.6.0]
### Fixed
- **UI Engine Synchronization**: Consolidated all vertical alignment nudges and lip height recalibrations into a unified layout engine.
- **Logic Robustness**: Replaced all hardcoded visibility thresholds with dynamic, scale-aware checks to ensure UI elements render correctly across all resolutions without vanishing.
- **Stability Milestone**: Verified the 174-unit offset provides the perfect minimized "lip" for the 220-unit panel.

## [3.5.9]
### Fixed
- **Lip Height Recalibration**: Adjusted the minimized offset to 174 units to compensate for the v3.4.4 panel height increase. This physically "lowers" the closed panel edge to restore the sleek minimized look.
- **Dynamic UI Rendering**: Replaced hardcoded visibility thresholds with dynamic, scale-aware logic to prevent UI elements from flickering or vanishing during transitions.
- **Nudge Precision**: Verified the 5px state-based nudge is correctly applied across all resolutions.

## [3.5.8]
### Fixed
- **UI Alignment Persistence**: Consolidated and verified all vertical nudges for the mode buttons and the minimized panel lip. 
- **Rendering Logic**: Improved the visibility thresholds to prevent UI elements from vanishing during transitions on high-resolution displays.
- **Code Quality**: Cleaned up internal layout constants to ensure future UI refinements apply cleanly.

## [3.5.7]
### Changed
- **UI Closed Lip Refinement**: Lowered the closed control panel edge by an additional 3 logical pixels (to 131 units) to further minimize the interface footprint when hidden.
- **Layout Calibration**: Updated animation targets and rendering thresholds to match the new 131px minimized baseline.

## [3.5.6]
### Changed
- **UI Layout Tuning**: Moved the upper navigation buttons (Prev, Current, Next) and the 'hide' caret button up by 2 logical pixels within the control panel to refine the vertical spacing.
- **Alignment Optimization**: Balanced the whitespace between the mode carousel and the top edge of the panel.

## [3.5.5]
### Fixed
- **UI Visibility Logic**: Resolved an issue where UI elements were not being reflected or were vanishing prematurely on high-resolution displays. Threshold checks are now dynamically scaled to match the 128px minimized baseline.
- **Nudge Visibility**: Increased the state-based vertical nudge to 5 pixels (scaled) to ensure alignment shifts are clearly visible in both "Open" and "Closed" states.
- **Rendering Stability**: Synchronized logic to ensure sliders and buttons continue to draw throughout the entire animation cycle.

## [3.5.4]
### Changed
- **UI Closed Lip Refinement**: Increased the minimized vertical offset by 3 pixels (to 128 units). This shrinks the visible control panel "lip" to provide a sleeker look when the sliders are hidden.
- **Animation Sync**: Synchronized the state-aware nudging and rendering thresholds with the new 128px baseline.

## [3.5.3]
### Changed
- **Wave Machine Calibration Reversion**: Restored the original bass and treble wave height multipliers, reverting the 5% sensitivity shifts introduced in v3.5.1.
- **Layout Preservation**: Maintained the scaled vertical nudging for UI buttons to ensure continued visibility and stability.

## [3.5.2]
### Fixed
- **Button Nudge Scaling**: Applied the global `scale_factor` to the state-based vertical nudging logic. This ensures the -3px/+3px shift is physically visible on 4K displays.
- **Layout Robustness**: Verified all navigation indices (carousel and caret buttons) correctly respond to panel visibility transitions.

## [3.5.1]
### Changed
- **Wave Machine Tuning**: Raised treble wave height by 5% and lowered bass wave height by 5% for improved spectral clarity.
- **Dynamic Button Alignment**: Implemented state-based nudging for Mode and Hide buttons; elements now shift 3px higher when the panel is open and 3px lower when closed to optimize whitespace.
- **UI Sync**: Synchronized carousel clipping and animation logic with new vertical alignment states.

## [3.5.0]
### Changed
- **UI Vertical Recalibration**: Nudged mode navigation buttons up by another 3 pixels (to 196 units) to achieve the requested separation from the sliders in the opened control panel.
- **Layout Refinement**: Verified vertical spacing across all UI elements to ensure a balanced, touch-friendly interface.

## [3.4.9]
### Changed
- **UI Alignment Reset & Recalibration**: Reverted vertical nudges from v3.4.6-3.4.8. Relocated mode navigation buttons exactly 3 pixels higher than the v3.4.5 baseline for optimal separation from the slider area.
- **Utility Button Restoration**: Returned the lower utility buttons to their calibrated v3.4.5 vertical position.

## [3.4.8]
### Changed
- **Significant UI Nudge**: Increased the vertical offset for mode navigation buttons and lowered utility buttons to create a more distinct separation between interface zones.
- **Layout Visibility**: Amplified the movement to ensure UI alignment changes are clearly visible on high-resolution displays.

## [3.4.7]
### Changed
- **UI Alignment**: Nudged mode navigation buttons up by another 2 pixels to further refine the vertical balance and clear the slider area.

## [3.4.6]
### Changed
- **UI Fine-Tuning**: Nudged mode navigation buttons up by 3 pixels and utility buttons down by 1 pixel to perfect vertical spacing and balance within the control panel.
- **Layout Refinement**: Optimized the interaction buffer between sliders and command buttons.

## [3.4.5]
### Changed
- **UI Spacing Optimization**: Relocated mode navigation buttons higher in the panel to eliminate "squishing" near the slider area.
- **Professional Utility Aesthetics**: Updated the Yellow/Green/Red utility buttons with a more muted, professional color palette (Gold, Sage, and Muted Crimson).
- **Layout Refinement**: Adjusted vertical anchoring to improve visual balance on high-resolution displays.

## [3.4.4]
### Changed
- **Control Panel Expansion**: Increased the control panel height and refactored internal vertical spacing to accommodate more prominent utility buttons.
- **UI Aesthetics**: Color-coded the primary utility buttons (Yellow, Green, Red) and centered them vertically within the expanded lower panel area for better touch-usability and visual clarity.

## [3.4.3]
### Fixed
- **Scope Binding Fix**: Resolved a `SyntaxError` in `refresh_ui_layout` by removing deprecated references to `save_buttons` and `default_buttons` in the `nonlocal` scope declaration.
- **Code Cleanup**: Synchronized internal variable bindings with the v3.4.2 UI consolidation to ensure stable initialization.

## [3.4.2]
### Changed
- **UI Consolidation**: Replaced individual slider "Save/Default" buttons with a unified central utility block containing "Return to Default", "Save as Default", and "Reset to Factory".
- **Settings Workflow**: Implemented global mode-level configuration management, allowing users to manage entire visualization presets with single clicks.
- **Touch-Friendly Layout**: Center-aligned the new utility buttons and increased their physical footprint for improved accessibility.

## [3.4.1]
### Changed
- **Wave Machine Defaults**: Updated the hardcoded default settings for Wave Machine mode to match the current control panel baseline (Sensitivity: 1.21, Thickness: 1.45, Resolution: 1024).
- **Calibration**: Synchronized internal mode keys to ensure the 'Default' button correctly restores the intended visualization state.

## [3.4.0]
### Fixed
- **Stability Consolidation**: Verified all mode-switch transitions and rendering pipelines are crash-free.
- **Production Baseline**: Officially designated the current feature set and UI scaling as the stable foundation for hardware deployment.
- **Performance Verification**: Confirmed consistent 60 FPS across all visualization modes at the 2560px resolution cap.

## [3.3.1]
### Fixed
- **Mode Switch Stability**: Resolved a critical crash ("app death") when switching modes caused by legacy key references in Avant-Garde II and data type mismatches in Spherical mode.
- **Robust Rendering**: Updated mode renderers to defensively handle settings lookups during resolution and mode transitions.

## [3.3.0]
### Fixed
- **Stable Baseline Milestone**: Consolidated all UI refinements, font tuning, and settings persistence fixes into a new stable production-ready version.
- **Performance & Visual Balance**: Confirmed the 2560px resolution cap and the 1.225x global UI scale provide the optimal 60 FPS experience on 4K displays with "perfect" panel proportions.
- **Typography Finalization**: Set the Current Mode font to 30pt (non-bold) and the FPS font to 22pt for a clean, balanced interface.

## [3.2.10]
### Changed
- **UI Typography Refinement**: Aggressively lowered the Current Mode and FPS font sizes (to 30pt and 22pt respectively) to make the scaling reduction clearly visible.
- **UI Consistency**: Verified that the larger mode text remains centered and clean at the new smaller scale.

## [3.2.9]
### Changed
- **UI Typography Tuning**: Lowered both the Current Mode and FPS font sizes by another increment (to 34pt and 26pt respectively) to further refine the interface balance.

## [3.2.8]
### Changed
- **FPS UI Refinement**: Lowered the FPS box font size (from 30pt to 28pt) to improve layout proportions.
- **Mode Box Typography**: Explicitly disabled bold styling for the Current Mode display to ensure a cleaner, more consistent look.

## [3.2.7]
### Fixed
- **Scope Binding**: Added missing `mode_font` to the `nonlocal` scope declaration in `refresh_ui_layout`.
### Changed
- **UI Refinement**: Lowered the "Current Mode" box font size from 38pt to 36pt (scaled) to improve the layout's visual balance.

## [3.2.6]
### Changed
- **UI Font Unification**: Returned the "Current Mode" box to the original system font typeface used by the rest of the UI, ensuring a consistent look-and-feel.
- **Mode Display Size**: Maintained the enlarged 38pt (scaled) font size for the active mode display to preserve its status as the interface's primary focal point.

## [3.2.5]
### Fixed
- **Scope Binding Fix**: Resolved a `SyntaxError` by removing the deprecated `slider_keys` reference from the `nonlocal` declaration in `refresh_ui_layout`.
- **Stability**: Finalized the removal of legacy settings mapping logic to ensure smooth initialization.

## [3.2.4]
### Fixed
- **Merge Conflict Resolution**: Cleaned up the `refresh_ui_layout` function by removing abandoned references to `slider_keys`, resolving the "Failed to Apply" errors.
- **Mode Display Pop**: Further increased the font size of the "Current Mode" box to 38pt for maximum legibility on high-resolution displays.

## [3.2.3]
### Fixed
- **Persistence Logic Refactoring**: Removed the redundant `slider_keys` dictionary. The settings engine now directly accesses the `internal_key` property of UI elements, resolving synchronization issues and "Failed to Apply" code conflicts.
- **UI Stability**: Consolidated state management to ensure font sizes and element scales are always consistent across resolution switches.
- **Code Cleanup**: Simplified the main execution loop by removing redundant mapping logic.

## [3.2.2]
### Changed
- **Versioning UI Relocation**: Moved the version stamp to the upper-left corner of the control panel.
- **Mode Box Enhancement**: Increased the font size of the "Current Mode" box by ~50% (from 22pt to 34p) for better legibility and visual hierarchy.
- **UI Layout Refinement**: Synchronized font initialization in the layout engine to support the larger mode text.

## [3.2.1]
### Added
- **Visual Version Stamp**: Added a subtle, semi-transparent version indicator in the bottom-right corner of the UI panel that follows the sliding animation.

## [3.2.0] - Latest Stable
### Fixed
- **Stabilization Milestone**: Successfully resolved all settings persistence issues, color mapping conflicts, and initialization bugs across the entire visualization suite.
- **Reliability**: Verified first-frame stability and audio engine synchronization during resolution transitions.

## [3.1.9]
### Fixed
- **Audio Analysis Logic**: Resolved a `NameError` where `fft_size` was used before being defined in the main loop.
- **Stability**: Ensured consistent FFT resolution mapping between the analytical window and the zero-padding fallback.

## [3.1.8]
### Fixed
- **Color Persistence Finalization**: Resolved the issue where color settings were lost on restart by fixing a naming typo in the Avant-Garde II initialization.
- **First-Frame Stability**: Relocated the mode setting update logic to the start of the main loop to prevent rendering crashes or "reverting to defaults" on the initial frame.
- **Robust Settings Loading**: Improved the `load_saved_slider_values` function to gracefully handle and convert legacy color formats (tuples vs floats) found in existing settings files.

## [3.1.7]
### Fixed
- **Internal Key Persistence**: Resolved the final mismatch in settings persistence by ensuring the `slider_keys` map uses `internal_key` instead of dynamic labels. This fixes the issue where colors were not loading correctly on restart.
- **Avant-Garde II Initialization**: Corrected a copy-paste error in `main()` that prevented Avant-Garde II from maintaining its own independent settings block.
- **Default Button Logic**: Synchronized the "Default" reset logic to work with internal keys, ensuring reliable resets across all visualization modes.

## [3.1.6]
### Fixed
- **Full Render Synchronization**: Completed the color standardization by updating all mode rendering methods to use the new `primary_color`, `secondary_color`, and `accent_color` keys. This finally bridges the gap between saved settings and on-screen visuals.
- **Avant-Garde II Logic**: Corrected the initialization of Avant-Garde II in `main()` to point to its own settings block instead of mirroring Avant-Garde I.

## [3.1.5]
### Fixed
- **Global Color Standard**: Standardized color keys (`primary_color`, `secondary_color`, `accent_color`) across all modes and updated all defaults to Hue floats. This finally resolves the "colors not saving" issue across the entire suite.
- **Initialization Fix**: Corrected the initialization of Avant-Garde II settings in the main mode list.
- **UI Consistency**: Refactored mode rendering methods to use the standardized property keys for better performance and reliability.

## [3.1.4]
### Fixed
- **Color Persistence Final Fix**: Resolved a data type conflict where modes were providing RGB tuples as defaults instead of Hue floats, causing reloads to fail.
- **Initialization Correction**: Fixed a bug where Avant-Garde II was incorrectly sharing a settings block with Avant-Garde I.
- **Robust Type Handling**: Improved the settings loader to gracefully handle legacy or mismatched data types in the JSON file.

## [3.1.3]
### Fixed
- **Settings Key Synchronization**: Aligned internal slider keys with the keys used in visualization mode defaults (e.g., `primary_color` instead of `color_primary`). This ensures the "Default" button correctly resets sliders to their mode-specific baselines.
- **Logic Consolidation**: Re-issued the settings persistence fixes in a cleaner, more robust format to resolve merge failures encountered in the previous turn.
- **UI Consistency**: Guaranteed that all sliders, buttons, and settings keys are fully synchronized during resolution changes and mode switches.

## [3.1.2]
### Fixed
- **Robust Settings Keys**: Switched from label-based keys to invariant internal keys for settings persistence. This ensures colors and sliders are correctly saved and loaded regardless of dynamic UI renaming.
- **Restart Persistence**: Resolved the issue where color adjustments were lost upon closing and reopening the program.

## [3.1.1]
### Fixed
- **Settings Persistence Fix**: Resolved an issue where settings were not being loaded correctly upon restart. This was caused by the UI label synchronization renaming slider keys before they were mapped for the settings engine.
- **Key Synchronization**: Ensured that both saving and loading operations use the consistent, generic labels as dictionary keys.

## [3.1.0]
### Fixed
- **Unsaved Setting Persistence**: Resolved an issue where temporary slider adjustments were lost when toggling between windowed and fullscreen modes. The UI now correctly snapshots and restores in-memory values during resolution refactoring without triggering a reload from disk.
- **UI Sync Refactoring**: Consolidated label synchronization logic into a helper function to prevent redundant state desync during display resets.

## [3.0.9]
### Changed
- **Audio Responsiveness Tuning**: Decreased the beat (accent) line sensitivity by 15% and increased treble band responsiveness by 15% in Wave Machine mode to better balance the visual density during high-energy tracks.
- **Calibration Update**: Refined energy coefficients for more consistent band-to-band visual power.

## [3.0.8]
### Changed
- **Maximized UI Surface**: Increased the global scale multiplier to 1.225x. The control panel now fills 94% of the screen width (3% margins), maximizing touch-target size and visibility while preserving a consistent aspect ratio.
- **Accessibility Enhancement**: Further improved usability for high-resolution displays and future touchscreen hardware.

## [3.0.7]
### Changed
- **Aspect-Ratio UI Scaling**: Refactored the UI expansion logic to preserve aspect ratio. Increasing the panel width now proportionally increases the height and font sizes, preventing the "stretched" look and significantly improving touch-usability.
- **Clean Logic Unification**: Reverted hardcoded width overrides in favor of a unified scale multiplier derived from the 90% width target.

## [3.0.6]
### Fixed
- **UI Scale Unification**: Resolved a discrepancy where the control panel was oversized/overflowing in windowed mode. The scale is now unified to ensure the "perfect" proportions discovered in fullscreen are applied everywhere.
- **Thickness Slider**: Corrected the slider logic to properly allow the requested 5.0 maximum value.
- **Layout Consistency**: Guaranteed that the 90% width target is maintained across all display transitions.

## [3.0.5]
### Changed
- **Maximized Control Panel**: Expanded the width of all sliders and adjusted spacing to fill 90% of the screen width (5% margins), significantly improving touch-usability and interface accessibility.
- **Thickness Headroom**: Increased the 'Thickness' slider maximum to 5.0 for even more dramatic line weights and glow intensity.

## [3.0.4]
### Fixed
- **Thickness Slider Fix**: Corrected the 'Thickness' slider range to properly allow a maximum value of 4.0, as requested.

## [3.0.3]
### Changed
- **Thickness Slider Range**: Increased the maximum limit of the 'Thickness' slider from 3.0 to 4.0, providing more headroom for bold line weights and intense glow effects.

## [3.0.2]
### Changed
- **Global UI Scale Increase**: Increased the internal scaling factor by 15% across all modes. This physically enlarges the control panel, interactable elements, and text to improve readability and ensure the interface remains touch-friendly for future hardware deployments.
- **Usability Optimization**: Adjusted panel heights and control positioning to accommodate the larger UI footprint.

## [3.0.1]
### Changed
- **UI Label Update**: Renamed the 'Resolution' slider to 'Resolution/FFT' to more accurately reflect its technical function in audio analysis.

## [3.0.0]
### Fixed
- **4K Performance Bottleneck**: Capped logical fullscreen width at 2560. This allows the CPU to calculate 1440p-level math while the GPU (via SCALED mode) upscales to 4K, restoring 60 FPS.
- **Wave Machine Optimization**: Introduced loop-stepping in the Wave Machine math engine to reduce per-frame iteration overhead on high-resolution displays.

## [2.9.7]
### Fixed
- **Performance Optimization**: Reverted fullscreen logical resolution to 100% native (4K). This resolves the massive FPS drop (from 17 FPS back to 60 FPS) caused by super-sampling overhead while maintaining crisp visuals and "perfect" panel proportions.
- **UI Fluidity**: Restored smooth animation and responsiveness to the control panels by reducing the pixel-fill and procedural math load per frame.

## [2.9.6]
### Changed
- **Super-Sampled Fullscreen Resolution**: Increased logical resolution to ~133% of native (super-sampling) when in F11 mode. This physically shrinks visualization elements (fixed-pixel lines and dots) by an additional 25% while maintaining the "perfect" UI panel proportions.
- **Visual Density**: Boosted pixel density for a more detailed and professional appearance on 4K displays.

## [2.9.5]
### Changed
- **Native Resolution Restoration**: Increased logical fullscreen resolution to 100% of native (Native 4K) to physically shrink visualizations and increase pixel density by ~35%.
- **Scale Stability**: Confirmed that width-based UI scaling preserves "perfect" panel proportions even when logical resolution is increased to native limits.

## [2.9.4]
### Changed
- **Physical UI Scale Correction**: Increased logical fullscreen resolution to 75% of native (up from 50%) to physically shrink the visualization and UI elements on high-resolution displays.
- **Viewport Refinement**: Adjusted resolution mapping to improve pixel density and detail in visualization modes while maintaining "perfect" panel proportions.

## [2.9.3]
### Changed
- **Fullscreen Scale Optimization**: Reduced logical fullscreen resolution to 50% of native monitor resolution. This effectively doubles the physical size of the visualization and UI elements compared to native 4K, maximizing impact and touch-usability.
- **Layout Stability**: Confirmed the 0.85 internal scaling factor provides the "perfect" panel proportions for high-resolution displays.

## [2.9.2]
### Changed
- **FPS Interface Scaling**: Increased the size of the FPS counter box and text by 50% across all modes for better visibility.
- **Fullscreen Resolution Refactor**: Reduced logical fullscreen resolution by 25% to improve UI proportions and physical scale on high-resolution displays.

## [2.9.1]
### Changed
- **UI Scale Restoration**: Increased the fullscreen scaling factor to 0.85 (a ~42% increase from the previous version). This restores usability for high-resolution displays and ensures the interface remains touch-friendly for future hardware deployments.
- **Usability Fix**: Addressed feedback regarding panels being too small to interact with comfortably.

## [2.9.0]
### Changed
- **Aggressive Fullscreen Compression**: Reduced the internal UI scaling factor by an additional 25% (total 40% reduction from baseline) when in fullscreen mode. This maximizes visualization real estate and gives the interface a more refined, professional look on 4K displays.
- **Version Increment**: Promoted to v2.9.0 following layout finalization.

## [2.8.9]
### Changed
- **Fullscreen UI Compression**: Reduced the internal UI scaling factor by 20% when in fullscreen mode. This prevents the control panel and sliders from feeling overly bulky on 4K displays while maintaining a comfortable touch/click target size.
- **Initialization Refactoring**: Moved the display state trackers to the primary initialization block to ensure consistent scaling during the first layout pass.

## [2.8.8]
### Fixed
- **UI Scaling Finalization**: Synchronized scaling logic with monitor width to ensure the interface remains usable and aesthetically balanced in both windowed and native 4K fullscreen modes.
- **Deployment Readiness**: Verified the stability of the display subsystem reset and F11 toggling handlers across multiple hardware-accelerated transitions.

## [2.8.7]
### Fixed
- **UI Scaling Recalibration**: Adjusted the global `scale_factor` to be derived from screen width rather than height. This prevents horizontal layout overflow (sliders falling off-screen) on standard 16:9 displays while in fullscreen mode.

## [2.8.6]
### Fixed
- **UI Scaling Constructor Fix**: Resolved a `TypeError` in the `Button` class by adding the missing `scale` parameter to the constructor. This ensures buttons now correctly support the dynamic resolution scaling introduced in v2.8.5.

## [2.8.5]
### Added
- **Proportional UI Scaling**: Panels, sliders, buttons, and text now scale their dimensions based on vertical resolution (720p baseline). This ensures the UI remains legible and accessible in native 4K fullscreen mode.
- **Dynamic Font Management**: System fonts are now re-initialized during resolution changes to match the new UI scale.

## [2.8.4]
### Changed
- **UI Scale Correction**: Reverted the logical resolution shrink. By increasing the resolution back to 2560x720 (and 100% native in F11), the physical size of UI elements on screen is reduced to address the "getting bigger" issue.
- **Interface Re-calibration**: Restored standard slider widths and spacing to fit the high-density layout.

## [2.8.3]
### Changed
- **Continued Resolution Scaling**: Reduced logical resolution by another 20% (now 1152x324) to further increase UI visibility and scale on high-resolution displays.
- **Proportional UI Layout**: Scaled slider widths and spacing to fit the 1152px width while maintaining a centered and balanced control panel.

## [2.8.2]
### Changed
- **Aggressive Resolution Scaling**: Reduced logical resolution by an additional 25% (now 1440x405, or 50% of original) to further increase UI accessibility and visual impact on high-resolution displays.
- **UI Layout Refinement**: Compressed slider widths and spacing to maintain a perfectly centered control panel within the narrower 1440px canvas.

## [2.8.1]
### Changed
- **Resolution Scaling**: Reduced default logical resolution by 25% (from 2560x720 to 1920x540) to improve UI readability and performance.
- **UI Layout Optimization**: Adjusted slider widths and gaps to ensure the control panel remains centered and fully visible within the new 1920px width.

## [2.8.0]
### Fixed
- **Robust Fullscreen Pipeline**: Finalized the "Display Subsystem Reset" strategy for F11 toggling, ensuring perfect stability when moving between native 4K and logical windowed modes.
- **Native Resolution Mapping**: Switched to adopting physical monitor resolution during fullscreen to guarantee 100% screen coverage on all displays.
- **Input & Animation Sync**: All UI animations and keyboard handlers are now fully synchronized with resolution changes, preventing UI desync or "black lip" rendering issues.

## [2.7.3]
### Fixed
- **F11 Reentry Reliability**: Implemented a "Display Subsystem Reset" for mode switching. By briefly cycling `pygame.display.quit()` and `pygame.display.init()` during reentry, we force Windows to release exclusive hardware locks that cause "dead program" hangs.
- **High-DPI Re-Assertion**: Re-applying DPI awareness on every context switch to ensure native 4K clarity is maintained after resolution refactoring.

## [2.7.2]
### Fixed
- **F11 Reentry Death**: Implemented a "Context Reset" strategy for returning to windowed mode. The app now performs an intermediary display reset to prevent GPU driver hangs and SDL2 texture invalidation.
- **Transition Optimization**: Adjusted hardware stabilization delays and moved UI layout refresh to prevent frame flips on stale surfaces during resolution refactoring.

## [2.7.1]
### Fixed
- **F11 Reentry Stability**: Resolved a "dead program" hang when returning from fullscreen to windowed mode by implementing a display buffer "priming" pass and increasing stabilization delays.
- **Driver Synchronization**: Improved display re-assertion logic to ensure the OS window manager correctly hands focus back to the app after logical resolution changes.

## [2.7.0]
### Fixed
- **Input Logic Crash**: Fixed an `AttributeError` caused by checking keyboard keys on non-keyboard events. Keyboard handlers for F11 and 'R' are now correctly nested under the `KEYDOWN` event type.
- **Stability**: Ensured that `event.key` attributes are only accessed when the event type is guaranteed to be a key press.

## [2.6.9]
### Fixed
- **Hotkey Logic**: Restored functionality to the 'R' (Emergency Recenter) key by fixing an indentation error introduced during the F11 refactor.

## [2.6.8]
### Fixed
- **4K Screen Coverage**: Resolved an issue where the visualization only occupied 80% of the screen in F11 mode by switching to native resolution mapping instead of aspect-ratio refactoring.
- **Stability & Code Cleanup**: Removed redundant display initialization blocks and cleaned up conflicting version headers. Improved reentry reliability from fullscreen to windowed mode.

## [2.6.7]
### Fixed
- **Robust Display Recovery**: Implemented a "pre-priming" render pass during resolution switches to prevent driver-level crashes on reentry.
- **Defensive Mode Toggling**: Added exception handling to the F11 handler with an emergency fallback to windowed mode if the hardware context fails to initialize.

## [2.6.6]
### Fixed
- **Reentry Stability**: Resolved a crash occurring when returning from fullscreen to windowed mode by clearing the event queue during transitions and increasing the driver synchronization buffer.
- **State Initialization**: Ensured `last_mode_index` is initialized before the first UI layout pass to prevent reference errors.

## [2.6.5]
### Fixed
- **F11 Transition Logic**: Resolved the "black lip" issue where the UI would fail to redraw after returning to windowed mode by forcing an animation offset reset during resolution changes.
- **Toggle Reliability**: Improved `currently_full` state tracking and added a longer hardware sync delay to prevent F11 from becoming unresponsive on certain display drivers.

## [2.6.4]
### Fixed
- **UI Recovery**: Resolved an issue where the control panel would disappear or show default labels after returning from inactivity or toggling F11.
- **Input Focus**: Added event pumping after resolution changes to prevent F11 from locking up on repeated use.
- **Animation Sync**: Synchronized the visibility logic for the FPS box and UI panel to prevent premature hiding during transitions.

## [2.6.3]
### Fixed
- **Fullscreen Stability**: Resolved a crash occurring on the second F11 press by using a persistent state tracker and increasing driver sync delay during resolution refactoring.
- **Z-Order Handling**: Prevented redundant topmost calls during fullscreen transitions to avoid window focus instability.

## [2.6.2]
### Added
- **Proportional Fullscreen Scaling**: F11 mode now refactors the logical screen height to match the physical display's aspect ratio. On 4K (16:9) monitors, the visualization height expands to 1440px (proportional to 2560px width) instead of letterboxing.
- **Dynamic UI Relocation**: UI controls and pre-rendered surfaces now automatically recalculate their positions and dimensions when switching display modes to ensure they remain anchored to the bottom of the screen.

## [2.6.1]
### Added
- **Animated Inactivity Timeout**: UI components now slide completely off-screen after 2 seconds of mouse inactivity.
- **Horizontal FPS Slide**: The FPS counter now slides to the right edge of the screen instead of disappearing instantly.
- **Interaction Locking**: Auto-hide logic now checks `sliders_visible`; the timeout is suppressed while the control panel is open to prevent the UI from sliding away during adjustments.
- **Robust Exit Handling**: Wrapped the main loop in a `try...finally` block to handle `KeyboardInterrupt` (Ctrl+C) gracefully, ensuring audio streams and settings are saved/closed without tracebacks.

## [1.6.1]
### Added
- **Mode Persistence**: Implemented `SettingsStore` to save and load slider configurations uniquely for each visualization mode.
- **Navigation Carousel**: Added sliding animations and buffer buttons for the mode selection menu.
- **Vignette Surface**: Pre-rendered radial shadow for enhanced visual depth with high-performance 4K optimization.
- **High-DPI Awareness**: Added Windows-specific manifest calls to prevent blurring on 4K monitors and TVs.

### Fixed
- Resolved window positioning issues to ensure the interface stays within reachable screen bounds on launch.