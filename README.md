# Ninja Clock

This project is a variation of the [Ninja Timer: Giant 7-Segment
Display](https://learn.adafruit.com/ninja-timer-giant-7-segment-display)
project. Notably, the Ninja Timer's published .SVG files were meant to
be cut out by a laser cutter, but I was using a CNC router instead. This
required quite a bit of fiddling, and reimporting the plans into FreeCAD,
so that I could generate the milling paths.

Huge thanks to [Keith Packard](https://github.com/keith-packard) for
his help with this project and the use of his CNC router. :)

## Materials

- TAP Plastics
  - 12x 16"x12" black acrylic 3mm
  - 4x 16"x12" black acrylic 6mm
  - 4x 16"x12" 6mm 45% opacity white acrylic
- 226x WS2812B LED strip
  - cut to 28x 8-LED long segments + 2 individual LEDs for colon
- McMaster hardware
  - 24x #6-32 small washers (top)
  - 24x #6-32 large washers (back)
  - 48x #6-32 spacers
  - 24x #6-32 nuts
  - 24x #6-32 bolts
- 48"x24" 1/2" plywood (backing)
- lots of 22awg stranded-core wire, black, red, white
- Adafruit electricals
  - 1x Adafruit Pixel Trinkey - USB Key for NeoPixel
  - 4x 3-pin JST SM Plug + Receptacle Cable Set
  - 1x 5V 10A switching power supply
  - 1x Female DC Power adapter - 2.1mm jack to screw terminal block

## Milling and Stacking Order

- Top layer, segments fit through these
  - 1x cutF-top-dot-3mm.nc
  - 1x cutF-bottom-dot-3mm.nc
  - 2x cutF-none-3mm.nc
- 4x cutD-inset-6mm.nc
- Spacer
- 4x cutE-inset-3mm.nc
- 4x cutC-jig-3mm.nc
  - LEDs go into this
- Spacer
- 4x cutB-spacer-6mm-white.nc
  - I ended up using 4x cutB-segments-6mm.nc to get smaller segments

## Tinkey setup

- Copy `code-over-usb.py` to Trinkey USB CircuitPython drive
- Run `clock-over-usb.py` to drive Trinkey with current time

## SVG to FreeCAD Workflow

- export 1 digit from Inkscape
  - name it with thickness
- FreeCAD:
  - new project
  - Part Designer, yellow +part button, blue +body button
  - import SVG as geometry
  - Draft mode, convert to Sketch
  - drag Sketch to body
  - Part Designer Mode, Pad to desired thickness
  - CAM mode, add Job
  - pick 3.175 tool
    - H speed: 40
    - V speed: 20
    - Spindle: 18000
  - use stock with 0.5mm +/-z borders, 1.0mm xy
  - pick upper corner vertex of lower left corner of stock, job: set origin
  - add operations...
    - shift-E, swipe R-to-L to select everything touched
    - shift-E, swipe L-to-R to select only what is completely covered
    - hold ctrl to add to existing selection

