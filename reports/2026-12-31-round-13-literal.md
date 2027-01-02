# Debate report: 2027-01-01 run of 2026-12-31-round-13-literal

## Survivors

### 1. #3: A one-take anniversary screening that scans each frame of a Pals battalion's 1914 departure footage into a Sonovox buzz so a cantor mouths each dead man's name in the voice of his segment, the film stepping only while the mouth moves, because the dead can answer the call only through a living mouth, and only while the clock lasts.

- **Ratings:** novelty 1657 · feasibility 1435 · promise 1641
- **Cards:** real-time only, Sonovox, liturgy
- **Lineage:** card swap (historical-artifact) of #11 ↑
- **Original:** A one-take anniversary screening that feeds a Pals battalion's 1914 departure footage, read by a photocell, through Sonovox throat transducers so a cantor mouths the response in the film's voice, each completed response advancing one man's segment, because the dead can answer only through a living mouth, and only while the clock lasts.
- **Machine:** A Raspberry Pi with a real-time clock module. It drives the stepper transport of a 16mm analyst projector and its lamp dimmer, and keeps a frame counter. An RP2040 microcontroller scans a 128-pixel linear photodiode array, mounted at the edge of the rear screen, at a fixed 110 lines per second. It plays each line through a DAC as one waveform cycle, into an amplifier that drives the Sonovox throat transducers through a relay the Pi controls. The same waveform goes to one Pi audio input as the reference. A close cardioid lip mic goes to a second input. The Pi estimates the throat-to-lip transfer function (the lip spectrum divided by the reference spectrum) on the 110 Hz harmonic grid, weighted by the reference's energy in each bin, and compares it with the closed-mouth transfer recorded in calibration. It sends the lip mic to the church speakers and plays the call and toll bells., starting in `dark`

  ```
  dark --pre_roll--> calibrating / calibrate
  calibrating --zero_hour--> called / call_bell, hold_frame
  called --articulation_on--> speaking / run_segment
  called --minute_tick--> called / call_bell, hold_frame
  speaking --articulation_off--> paused / hold_frame
  paused --articulation_on--> speaking / run_segment
  paused --response_complete--> reached / hold_frame, toll
  speaking --minute_tick--> called / call_bell, hold_frame
  paused --minute_tick--> called / call_bell, hold_frame
  reached --minute_tick--> called / call_bell, hold_frame
  called --closing_hour--> run_out / run_remainder
  speaking --closing_hour--> run_out / run_remainder
  paused --closing_hour--> run_out / run_remainder
  reached --closing_hour--> run_out / run_remainder
  run_out --reel_end--> ended / lamp_cut
  ```

  - States: `dark`: Before the pre-roll: the screen is dark and the transducers are silent.; `calibrating`: The minutes before zero hour. Frames sampled from across the reel are stepped at low light while the cantor keeps their mouth closed, and the closed-mouth transfer is recorded at every scan harmonic.; `called`: The call bell has sounded and the congregation has called for the current man. His current frame is held, and its buzz sits in the cantor's throat.; `speaking`: The cantor is mouthing the man's name. The film steps through his segment, and the footage's buzz is heard as his name.; `paused`: The mouth has stopped partway through or at the end of the name. The frame is held where it stopped.; `reached`: The man's segment has fully run and the mouth has closed. The toll is dying away, and the next man's first frame is held until the next minute.; `run_out`: Closing hour: the transducers are dead and the rest of the reel runs at full speed in silence.; `ended`: The reel has run out, the lamp is out, and the film is over.
  - Inputs: `pre_roll`: The real-time clock reaches five minutes before the war diary's zero hour on the anniversary.; `zero_hour`: The real-time clock reaches the war diary's recorded zero hour.; `minute_tick`: The real-time clock crosses into the next minute of the diary.; `articulation_on`: Reference plus lip mic: for 0.3 s, the measured throat-to-lip transfer departs from the recorded closed-mouth transfer by more than the calibrated threshold.; `articulation_off`: Reference plus lip mic: for 0.3 s, the measured throat-to-lip transfer is back within threshold of the closed-mouth transfer.; `response_complete`: Frame counter plus transfer estimate: the current segment's last frame has been shown, and the transfer has matched the closed-mouth transfer for 1 s.; `closing_hour`: The real-time clock reaches the war diary's recorded closing hour.; `reel_end`: The frame counter reaches the last frame of the footage.
  - Outputs: `calibrate`: Steps through sampled frames at low light with the transducers live, and records the closed-mouth transfer at each 110 Hz harmonic.; `call_bell`: Strikes the soft call bell through the church speakers.; `hold_frame`: Stops the stepper on the current frame with the gate lit, so the held frame's buzz stays in the transducers.; `run_segment`: Steps the film forward through the current man's segment, paced so that the whole segment spans the rehearsed length of his name.; `toll`: Strikes one deep bell and ignores the lip mic until the next minute_tick.; `run_remainder`: Opens the transducer relay, mutes the lip mic, and runs the rest of the reel at full speed and full lamp.; `lamp_cut`: Cuts the projector lamp for good.

**prosecutor** (minor, machine): The idea's pieces (Sonovox throat filtering, photocell-read film light, church Somme anniversary screenings, requiem call-and-response) each exist, and its novel step, mouth-gated transport via a spectral comparison in a reverberant nave, is the most fragile part.

> The pieces each exist separately, but not the combination. Sonovox throat transducers are documented as a talk-box ancestor that uses the throat as a filter. Optical sound reads film light with a photocell, and the film's own image turning into buzz is a known idea. Church centenary screenings of the Somme film, including a screening for the Accrington Pals, are common. The catalog hits (Abbey Somme vigil and requiem, Antiphon, Voices of Light) cover real-time liturgy and commemoration. The closest precedents are therefore distant cousins. The weakest part is the machine: a lip microphone must detect the mouth by comparing its spectrum to a recorded closed-mouth buzz. Church reverb, the speakers and the cantor's voice itself would corrupt that comparison, and the cantor's voice is not the buzz. The mouth-gated film transport is the only novel step, and it has the most engineering risk.

*Search: 35 results*

- [[abbey-holds-vigil-and-requiem-to-mark-somme-centenary]] (Abbey Holds Vigil and Requiem to Mark Somme Centenary): A real-time Somme centenary vigil and requiem, which is the same commemorative liturgy and anniversary timing but has no film or Sonovox.
- [[antiphon]] (Antiphon): Call-and-response liturgy tied to a real-time constraint, with no Sonovox or film.
- [[voices-of-light]] (Voices of Light): A requiem setting paired with film in real time, which is a distant cousin on the film-and-liturgy side.
- [Talk box (Wikipedia)](https://en.wikipedia.org/wiki/Talk_box): Documents the Sonovox as throat transducers that feed a non-voice sound for the mouth to shape into words, which is the mechanism the idea borrows.
- [Battle of the Somme Accrington screening](https://www.iwm.org.uk/partnerships/mapping-the-centenary/projects/battle-of-the-somme-accrington-screening): A church screening of the Somme film marking the Accrington Pals' worst day, which is the commemorative-screening subject without the machine.

*Advocate concedes:* You're right about both things. Every part exists on its own, and the mouth-gated transport is the only new step and the riskiest one. The lip test, as I specified it, compared a lip spectrum against a recorded spectrum, and reverb, the speakers or a stray voice could corrupt that. The revision rebuilds this test instead of defending it. The Pi now measures the transfer function from its own reference signal to the lip mic. Only sound that correlates with the buzz counts. The cantor's voice, coughs and nave noise don't correlate with the scanned image, so they fall out of the estimate. The delayed copy coming back from the speakers is much quieter than the close mic, and it arrives too late to fall inside a short analysis window. The cantor also mouths silently, so there is no voice in the mic. The precedents you cite are distant cousins, as you say. None of them puts a film's light through a living throat or lets articulation drive the projector.

**skeptic** (fatal, machine): The closed-mouth reference is recorded for the held frame's buzz, but that buzz changes with every stepped frame, so the reference goes stale as the film runs and articulation cannot be told from the film's own flicker.

> The machine is the part that breaks. Calibration records one closed-mouth spectrum, taken while the first frame is held, and both the articulation test and the 1 s response_complete test compare the lip sound against that single reference. But the transducers are driven by the photodiode reading a band of the image, and that band's brightness and pattern change as the transport steps. Each new frame changes the buzz's timbre before the cantor's mouth has moved at all. The Pi would read "departure from the closed-mouth sound" whenever a segment passes bodies or sky across the slit, and it would miss real articulation when the buzz happens to resemble the held frame. The design asks the Pi to hear its own buzz shaped by a closed mouth, yet it never re-records that reference for the buzz it is actually producing. Fixing this means re-calibrating per frame, which needs the cantor's mouth shut through every frame of every response, and the response never allows that. A Pi, a relay, a lip mic and a photodiode cannot close this loop as stated, and the idea does not acknowledge the drift.

*Advocate concedes:* This is fatal, and you found exactly where. I recorded one closed-mouth spectrum for one held frame. The buzz changes with every frame, so film content would read as articulation. The fix is to stop comparing spectra and measure the mouth instead. A closed mouth is one fixed filter, whatever buzz passes through it. So calibration records the closed-mouth transfer function H0 = lip/reference, and at run time the Pi divides each window's lip spectrum by the photodiode reference spectrum it already has. The film's timbre cancels out, and whatever is left is the vocal tract. The revision also fixes the source's pitch. A microcontroller scans a line sensor across the image band at a constant 110 lines per second, and each scan is one cycle of the waveform. So the harmonics always land on the same frequency grid, and H0 only has to be known on that grid. Calibration steps through frames sampled from across the whole reel, so every harmonic gets measured with energy behind it. Bins where a given frame has little energy are ignored. The cantor never has to hold their mouth shut through every frame, because the reference cancels the frame itself.

**taste_critic** (serious, behavior): Every minute repeats the same bell, known Latin response and toll, so the men's voices add nothing the liturgy didn't say, and the only turn, the silent run-out ending, is telegraphed.

> The one good image is a film speaking through a living throat. The behavior buries it under a metronome: bell, response, toll, repeat. Each man gets a minute and one response, and the rite runs for hours. The cantor mouths the same known Latin line every time, so the audience already knows the words. The photocell buzz can't make the men distinct, because a flicker through a slit gives a timbre that barely shifts between segments. Meeting the piece, you would sit in a nave listening to a buzzy talk-box version of a familiar text, with the film stopping and starting by the cantor's mouth. The deceased never say anything the liturgy didn't already say. The finale is also given away by the premise. The unreached men run past in silence, the lamp goes out, and the room is meant to feel the count it couldn't reach. That is the standard war-memorial beat: roll call, toll, silence, dark. A lost minute is only a held frame and a repeated bell, so missing one costs almost nothing you can feel. A weirder version would let the film's flicker actually garble or override the words, so the dead mouth something the living didn't choose. As written, the cantor is just the reverent operator of a solemn, predictable ritual.

*Advocate rebuts:* Partly right, and it changes the piece. The known Latin line made the dead say what the liturgy already says, so the response is now the man's own name, taken from the memorial. The congregation calls 'Eternal rest grant unto him, O Lord', and the cantor mouths that one name in the voice of his segment's light. Reading the names is already part of the rite of the dead. The single-photodiode slit did blur timbre into brightness, so I replaced it with a scanned line sensor whose scan is the waveform. The outline of caps, rifles, shoulders and sky across the band becomes the shape of the wave. A gap in the ranks or a raised arm changes the harmonics you hear, so the men really do sound different, and the film's grain and flicker roughen each name in ways nobody chose. Missing a minute now costs something you can see. At most one man is reached per minute, and the diary's day holds barely more minutes than names, so every lost minute sends a known man to the silent run-out. Where the diary's day has fewer minutes than names, some men can never be reached, and that is the fact itself. I rebut 'telegraphed'. The roll-call, toll and dark shape is familiar, but nobody can know in advance which men end up silent or how many. The room's own mouth decides that, once, live.

### 2. #17: A Teensy wavetable synth that records an 8-page minicomic onto a C46, holding each panel's ink contour as a tone for a time set by the panel's size and crossfading across each gutter for a time set by its width, because then the comic's own pacing times the music, and pages 1–4 and 5–8 each fill one 23-minute side.

- **Ratings:** novelty 1347 · feasibility 1647 · promise 1361
- **Cards:** fits on a 46-minute tape, wavetable synthesis, minicomic
- **Lineage:** fresh draw
- **Original:** A wavetable synth that plays an 8-page minicomic's scanned panel outlines in reading order onto a C46, turning to page 5 as the tape flips, because the minicomic's folded sheet and the cassette's two 23-minute sides share a center fold, so the insert you read is the score and the timbre you hear.
- **Machine:** Teensy 4.0 with audio shield. It loads 32 contour frames and the panel-area and gutter-width timing tables, computed from the scanned pages, from SD. It plays the wavetable oscillator to line out, into a cassette deck that is simply recording, and drives a flip LED and an end LED., starting in `idle`

  ```
  idle --start_button--> a_panel / load_page_1
  a_panel --panel_timer--> a_gutter / start_crossfade
  a_gutter --gutter_timer--> a_panel / load_next_panel
  a_panel --last_panel_timer--> a_fade / fade_out
  a_fade --fade_done--> flip_wait / flip_lamp
  flip_wait --flip_switch--> b_panel / load_page_5
  b_panel --panel_timer--> b_gutter / start_crossfade
  b_gutter --gutter_timer--> b_panel / load_next_panel
  b_panel --last_panel_timer--> b_fade / fade_out
  b_fade --fade_done--> done / end_lamp
  done --start_button--> a_panel / load_page_1
  ```

  - States: `idle`: Synth muted, blank C46 in the deck at the start of side A, waiting to begin an edition copy; `a_panel`: Side A: holding the current panel's frame (pages 1–4) for a time proportional to the panel's area; `a_gutter`: Side A: crossfading from the current frame to the next panel's frame over a time proportional to the gutter's width, longest at page turns; `a_fade`: Side A: 30 s amplitude ramp to silence on page 4's last panel, ending at 22:30; `flip_wait`: Side A done and silent, waiting for the performer to flip the cassette (now at side B's start) and press record; `b_panel`: Side B: holding the current panel's frame (pages 5–8) for a time proportional to its area; `b_gutter`: Side B: crossfading to the next panel's frame over a time proportional to the gutter's width; `b_fade`: Side B: 30 s fade on the back-cover panel, ending at 22:30; `done`: Both sides recorded, synth muted, copy finished
  - Inputs: `start_button`: Performer presses it, with the deck recording, to begin a new tape copy; `panel_timer`: Internal timer: the current panel's area-proportional hold has elapsed and it is not the side's last panel; `gutter_timer`: Internal timer: the current gutter's width-proportional crossfade has finished; `last_panel_timer`: Internal timer: the hold on the side's last panel (page 4 or back cover) has elapsed; `fade_done`: Internal timer: the 30 s fade has reached silence; `flip_switch`: Performer presses it after flipping the cassette and pressing record on side B
  - Outputs: `load_page_1`: Sets the wavetable position to page 1, panel 1, loads side A's timing table and unmutes; `start_crossfade`: Begins moving the wavetable position from the current frame toward the next panel's frame; `load_next_panel`: Sets the position fully on the next panel's frame and starts its hold timer; `fade_out`: Starts the 30-second amplitude ramp to silence; `flip_lamp`: LED that tells the performer to flip the tape and press record; `load_page_5`: Sets the position to page 5, panel 1 (the center fold), loads side B's timing table, turns off the flip lamp and unmutes; `end_lamp`: LED that tells the performer the copy is finished

**prosecutor** (serious, behavior): Scanned drawings as wavetable frames are established practice (Serum, NIME graphic waveshaping), so only the C46 and minicomic fold pairing is new, and it relies on a recording deck with a remote-pause jack.

> Turning scanned drawings into wavetables is well established: Serum's image import, TubImgSynth and a NIME 2013 paper on graphic waveshaping with scanned images. Comics and music have also been packaged together, for example the Sonic Comic compilation. The idea's own novelty is the fit between the 8-page fold and the C46's two sides. The machine also has a weak point. Few cassette decks have a remote-pause jack, and the fixed page ticks (345 s) are not tied to tape transport.

*Search: 33 results*

- [232 Paper (NIME 2013)](https://nime.org/web_archive/2013/program/papers/day2/poster2/232/232_Paper.pdf): NIME paper on graphic waveshaping, where scanned images drive a dynamic wavetable, close to the contour-to-wavetable behavior.
- [turn image into a serum wavetable](https://create.routenote.com/blog/turn-image-into-a-serum-wavetable/): Serum imports a PNG as a wavetable, so turning images into wavetables is standard practice.
- [TubImgSynth](https://bedroomproducersblog.com/2025/04/07/tubimgsynth/): A free dynamic image wavetable synth that plays images as wavetables.
- [Sonic Comic](https://soniccomic.bandcamp.com/music): A comics and music compilation with an accompanying sonic piece for each comic. It pairs the two media but doesn't use panel lines as waveforms.

*Advocate concedes:* Drawing-to-wavetable is established practice. Serum, TubImgSynth and the NIME paper all do it, and I never meant that as the new part. What is new is the physical edition: one folded sheet that is both the J-card and the instrument's bank of waveforms, split across the tape's two sides at its center fold. The remote-pause jack is a real weak point and the machine didn't need it, so the revision drops all deck control. The fixed 345 s page tick was arbitrary, as you say. In the revision the comic's own layout sets the timing, which is also the fix the taste critic asks for. That layout-driven timing is newer than anything in the cited work, none of which takes timing from panel geometry.

**skeptic** (serious, machine): The deck-pause plan cannot flip the tape: pausing keeps the cassette seated, so the flip needs an eject that loses the head position the 23:00 timer depends on.

> The machine stops at the flip. Pausing a deck keeps the cassette seated, so turning it over means ejecting it, and an eject throws away the head position that the 23:00 side_end timer depends on. The idea never says how side B gets its start point back. Also, the builder's inventory lists no cassette deck at all, and the design needs one with a working remote-pause contact, which many consumer decks lack. Tape speed error is the other problem: 1% drift over a 23-minute side is about 14 seconds, so the internal 22:30 fade_tick and 23:00 side_end can land well off the real ends of the tape. The timer is counting the Teensy's clock, not the tape's. Fixing this takes a deck with a known remote spec, a reference tone to cue the head, and a way to recover position after ejecting. That is a real second-prototype cost, but none of it is impossible for one person with a soldering iron and a few hundred dollars.

*Advocate rebuts:* The head-position problem isn't real. Side A records all the way to the end of the tape, so when you eject and flip it, side B is sitting at its own start. Every cassette works this way, and nothing has to be cued or recovered. The rest I accept. Many decks have no remote-pause contact, the inventory lists no deck, and 1% speed error is about 14 s over a side. The revision fixes all three cheaply. It drops deck control entirely: the deck just records, and the performer flips the tape, presses record and hits flip_switch. Each side's music and fade now end at 22:30, which leaves a 30 s margin, more than twice the worst-case drift. C46 sides usually run a little past 23:00 anyway. A used deck with a record button is a $20 thrift-store item, not a prototype cost.

**taste_critic** (serious, behavior): Every panel becomes a buzzy single-cycle shape, swept at a fixed 5:45 per page, so a comic's jokes, pacing and story drop out and the listener hears a long, samey drone with a clock behind it.

> Meeting the finished thing means holding a photocopied zine and listening to 46 minutes of slowly morphing buzz. Closed ink contours, once made into single cycles, all come out as bright, harmonically dense, sawtooth-like tones. The ear can't tell a speech-balloon panel from a face panel, so the claim that you are looking at the timbre you hear can't be checked by listening. It sits on the insert as a caption. The reader also reads at their own speed, while the machine turns pages on a metronome every 345 seconds. Reading and sound drift apart within the first page. The machine makes this worse. It is a timer with a pause relay: tick, load the next four frames, fade, pause, light a lamp. The comic's content never changes how it behaves. A blank sheet would run the same machine. Comics are about rhythm, gutters, a gag landing, a page-turn reveal. Here all of that is flattened into an even slow crossfade. The one surprise is that the tape flip lands on the fold, and it is a paper-size coincidence, not an event you hear. The nearest cliché is image-to-sound wavetable scanning, as in draw-a-waveform toys and spectrogram painters, with a cassette-zine wrapper for indie charm. There is no uncanny turn, no absurdity, and nothing that hurts. A real idea is buried in it: a comic whose drawing style is its instrument. It is stuck under a format-matching gimmick that plays the whole comic at one uniform speed.

*Advocate concedes:* You're right that the original machine was a metronome and a blank sheet would have driven it the same way. That is the real failure, and it's bigger than the format coincidence. The better idea is the one you named: the comic's drawing and layout are the instrument. So each panel's on-page area sets how long it plays. A splash panel becomes a long held tone and a strip of tiny panels becomes a quick run of changes. Each gutter's width sets how long the crossfade to the next panel lasts, and a page turn is the widest gutter. The comic's pacing is now the music's pacing. For the buzz, contours are read as distance from the panel's centroid around a full turn, not as a raw trace. A round face gives a near-sine, hatching and explosions give bright jagged spectra, and you can hear the difference. Reading along becomes checkable: the long quiet tone is the big empty panel.

### 3. #16: A nine-panel lamp-box comic that plays Nim with the Nimatron's nim-sum while wave function collapse strikes clashing drawings from neighbouring panels, because coupled heaps break the XOR strategy's perfection, so you beat the 1940 machine by reading panels in comic order, and the finished grid is a strip of you playing it.

- **Ratings:** novelty 1356 · feasibility 1647 · promise 1354
- **Cards:** nine-panel grid, wave function collapse, Nimatron (1940)
- **Lineage:** fresh draw
- **Original:** A nine-panel lamp-box comic that plays Nim against you: each panel's lit lamps are candidate drawings, and every collapse knocks out clashing candidates next door by wave function collapse, because coupling the heaps breaks the Nimatron's perfect XOR strategy that the box still uses, so beating it means reading the grid's adjacencies, not doing binary arithmetic.
- **Machine:** An ATmega328 microcontroller driving 36 edge-lighting LEDs (one per laser-engraved acrylic sheet, four stacked sheets per panel) and 36 LED-illuminated thumbnail push buttons through 74HC595 shift registers, reading the 36 buttons plus commit and reset through 74HC165 shift registers. Firmware runs AC-3-style directional propagation and the nim-sum move search with a one-ply contradiction filter., starting in `human_turn`

  ```
  human_turn --move_committed--> resolving_human / lamp_off
  resolving_human --prop_ok--> machine_thinking / cascade_lamps_off
  resolving_human --prop_contradiction--> machine_wins / contradiction_flash, win_light_machine
  resolving_human --prop_complete--> human_wins / cascade_lamps_off, reveal_strip, win_light_human
  machine_thinking --move_ready--> resolving_machine / lamp_off
  machine_thinking --no_safe_move--> human_wins / win_light_human
  resolving_machine --prop_ok--> human_turn / cascade_lamps_off
  resolving_machine --prop_contradiction--> human_wins / contradiction_flash, win_light_human
  resolving_machine --prop_complete--> machine_wins / cascade_lamps_off, reveal_strip, win_light_machine
  human_wins --reset_pressed--> human_turn / all_lamps_on
  machine_wins --reset_pressed--> human_turn / all_lamps_on
  ```

  - States: `human_turn`: Waiting for the player to switch off candidates in one panel and press commit.; `resolving_human`: Propagating the player's move: collapsed panels strike drawings from neighbours that break the left-to-right and top-to-bottom reading-order rules.; `machine_thinking`: Firmware computes the Nimatron nim-sum move over (candidates lit − 1) per panel and discards any candidate move whose own propagation would empty a panel.; `resolving_machine`: Propagating the machine's chosen move through the grid.; `human_wins`: The machine caused a contradiction, had no safe move, or the player collapsed the last panel.; `machine_wins`: The player caused a contradiction, or the machine collapsed the last panel.
  - Inputs: `move_committed`: Player presses commit after switching off one or more candidate buttons in a single panel, leaving at least one lit.; `prop_ok`: Propagator reports the board consistent with at least one panel uncollapsed.; `prop_contradiction`: Propagator reports a panel with zero live candidates.; `prop_complete`: Propagator reports all nine panels collapsed to one drawing each.; `move_ready`: Nim-sum search has chosen a safe panel and the candidates to switch off.; `no_safe_move`: Nim-sum search finds every legal machine move leads to an immediate contradiction.; `reset_pressed`: Player presses the reset button.
  - Outputs: `lamp_off`: Switches off the edge LED and thumbnail button light of each candidate chosen in the move.; `cascade_lamps_off`: Switches off, one after another, the edge LEDs and button lights of candidates propagation removed.; `contradiction_flash`: Strobes the emptied panel's four edge LEDs.; `reveal_strip`: Drives the nine surviving drawings at full brightness as a finished strip.; `win_light_human`: Lights the player's win lamp.; `win_light_machine`: Lights the machine's win lamp.; `all_lamps_on`: Relights all 36 edge LEDs and button lights for a new game.

**prosecutor** (serious, machine): The Nimatron's lamp-Nim XOR machine, a WFC contradiction-loses game and propagating Nim variants all exist, so only the lamp-box comic framing is new, and nim-sum over coupled heaps is not a valid strategy.

> The Nimatron half is exact history: relay-driven lamp Nim with the nim-sum reply. The WFC half has a close neighbour in a hand-played WFC puzzle where a contradiction loses, and Nim with propagating, coupled cells has been studied. The new parts are the coupling and the lamp-box comic framing. There is also a design flaw. Each panel's heap is (lamps lit − 1), but propagation removes lamps from neighbouring panels after every move. That makes the heaps dependent, so the nim-sum strategy is no longer perfect. It also means the machine will often lose by blundering into contradictions.

*Search: 30 results*

- [[nimatron]] (Nimatron (Wikipedia)): Documents the Nimatron's relay XOR strategy and lamp-style Nim play, which is the machine's whole strategy here.
- [US2215544A - Machine to play game of Nim](https://patents.google.com/patent/US2215544): The original patent for the Nim-playing machine whose nim-sum move the idea reuses.
- [TIC-80 WFC puzzle cart](https://tic80.com/play?cart=1462): A hand-played WFC game where you fix tiles, single-option tiles auto-fill, and a tile with no options loses, which is the same contradiction-loses rule.
- [Transverse Wave: an impartial color-propagation game inspired by social influence and quantum Nim](https://ar5iv.labs.arxiv.org/html/2101.07237): Impartial grid game where moves propagate and which generalizes Nim, so it is a close neighbour to Nim with coupled cells.

*Advocate rebuts:* You're right that the nim-sum stops being a valid strategy once the heaps are coupled. That is the idea's premise, not a flaw in it. The rationale says outright that the machine plays a once-perfect strategy on a board where it is no longer perfect. I agree the Nimatron half and a WFC game where a contradiction loses each exist separately, and that Transverse Wave is a propagating Nim-like game. None of them does what this does: it couples Nim heaps through WFC adjacency propagation and sets the historical XOR player loose on that board. The combination is the contribution. Your blunder point is fair, though. If the machine keeps walking into contradictions, there is no opponent. The revision keeps the Nimatron's nim-sum as the move chooser but drops any move whose own propagation empties a panel. The machine can no longer lose in one move. You have to set up two-move cascades to beat it, so it is a real opponent that is still blind in the way the 1940 machine was.

**skeptic** (serious, machine): Each panel's four lamps sit behind four full-panel acetates, so any lit lamp shows its drawing through every layer, and the player cannot read which candidates are still alive.

> The machine's central readout is "a lit lamp means that drawing is still possible there." That only works if each lamp's light reaches only its own drawing. The idea describes four backlit acetate drawings per panel, each a full panel, with lamps behind them. Acetate is translucent, and a lamp behind one layer lights the layers in front of it, so two or more lit lamps in a panel superimpose four drawings into one blended image. Switching a lamp off changes the blend, not a visible candidate set. The state the propagator reads (which lamps are lit) and the state the player sees (which drawings remain) are different things, so the game's central information channel is illegible. The fix is a per-lamp light mask or light guide, 3D-printed and light-sealed, that confines each lamp to its own quarter of the panel. That shrinks each drawing to a quarter of the panel, which undoes the full-panel nine-panel comic the idea is built around. Nothing in the firmware or the parts list addresses this, and the build has to be redesigned before the firmware matters.

*Advocate concedes:* Correct, and it would have sunk the build. Light from a lamp behind translucent acetate passes through every layer, so the readout can't be read. The fix keeps full-panel drawings. Each panel becomes a stack of four laser-engraved clear acrylic sheets, each edge-lit by its own LED, the way Lixie and edge-lit sign displays work. An engraving glows only when its own sheet's edge LED is on, and unlit sheets stay clear. A panel with three live candidates shows exactly those three drawings laid over each other, a visible superposition, and a collapsed panel shows one clean drawing. For an exact readout, the 36 lamp buttons are LED-illuminated push buttons, each with a thumbnail of its drawing, so the live candidate set can always be read at the panel's edge.

**taste_critic** (serious, machine): The comic is only a skin: four interchangeable weather tiles with day/night adjacency rules, so the game is lamp-counting Nim with a constraint checker, and no story, surprise or uncanny image ever appears.

> Meeting the finished thing, you see a 3x3 box of 36 LEDs. You switch lamps off, press commit, and watch a cascade of lights go dark. Then a dumb opponent answers. That is Lights Out or a Nim puzzle box with acetate over the bulbs. The drawings do no work. The game only reads how many lamps are lit in each panel. Which drawing sits under a lamp matters only through a two-line clash table (day/night, rain/dusk). Swap the acetates for colored gels and nothing changes. The promise that the finished board reads as a consistent nine-panel comic is weak. Nine weather tiles with no clashes next to each other make a swatch chart, not a strip. Nothing in it is sequential, narrative, odd or moving. The grid never makes you read panels the way a comics reader does. You just count neighbours, as in sudoku.

The Nimatron half is also decoration. The machine runs nim-sum and ignores propagation, so it is a fixed, mechanical opponent that is wrong in a predictable way. Once you see that its move ignores adjacency, you have solved it, and later games feel like farming the same blind spot. The Nimatron's historical weight (a 1940 World's Fair relay machine that beat visitors) is cited but never felt. A player gets no sense of facing a relentless, eerie calculator. They face a flashing box that sometimes walks into its own contradiction. The trophy, a lit weather strip, is a consolation image with no emotional charge. The idea combines three known things, and each piece works on its own. The result is tidy, competent and forgettable.

*Advocate concedes:* Fair. Weather tiles with a two-line clash table make a swatch chart, and a machine that ignores adjacency is farmed after one game. In the revision the four candidates are story beats of the 1940 World's Fair scene: a visitor studies the Nimatron, a hand on its switches, the machine's lamps blazing, the visitor walking away. The adjacency rules are directional and follow comics reading order: left to right across a row, top to bottom down a column. So any completed board reads as a sequence of a person playing the machine, and the player's game leaves behind a comic of themselves playing it. The tileset is checked by enumerating all 4^9 boards, so valid strips and contradictions both exist. Uncollapsed panels show ghosted overlaid moments that resolve into one image as you play, which is the uncanny image the original lacked. The machine's one-ply safety filter closes the obvious blind spot and leaves a deeper one: cascades two moves ahead that you learn to see by reading the grid the way you read a page.

## The rest, by promise

| # | Idea | Novelty | Feasibility | Promise | Outcome | Lineage |
|---|---|---|---|---|---|---|
| 7 | A one-take live title-card film for a Pals battalion's anniversary that loops the nave's one-second 8-bit sample of its response for each memorial name as the next man's call, resampled under the room's new singing so earlier voices wear down beneath later ones, because the chain of mourning accumulates and a missed minute erases it to a bare bell. | 1402 | 1503 | 1626 | revised | card swap (historical-artifact) of #15 ↑, passed over: family of round 1 #10 already survives |
| 15 | A one-tide harbour cinema that pulls archive film of this slipway through a Mellotron capstan only while a stilled sea gauge stands above the tide table's prediction, drawn as light across the slipway, and springs it back in reverse when the water falls short, because the table predicts all but the weather, so only the night's surge finishes shots. | 1596 | 1359 | 1602 | revised | carried #14, passed over: family of round 1 #10 already survives |
| 13 | A one-take live lumia film for a Pals battalion's anniversary whose memorial mask of pinhole cameras opens one hole per completed sung response, so that man projects his own moving image of the coloured form, because the room's prayer, not the clock, decides how many dead are seen moving before the closing hour freezes the rest. | 1506 | 1494 | 1597 | revised | carried #11, passed over: family of round 1 #10 already survives |
| 14 | A one-take live lantern film for a Pals battalion's anniversary that lights the next name from the parish memorial beside the war diary's current minute only when the nave completes its sung response, because the diary holds minutes without names, the roll holds names without minutes, and the film opens by telling the room there are more men than minutes. | 1537 | 1526 | 1587 | revised | carried #15, passed over: family of round 1 #10 already survives |
| 10 | A drive-in score for a tidal causeway closure that has a hired Mellotron's strings play two notes falling under silent archive cine of the crossing, one following the tide table's predicted water and one the probe's real water, because the interval between them is that night's surge, heard live, and the 8-second tape strips make both breathe. | 1523 | 1406 | 1579 | revised | reworking of #14 ↓, passed over: family of round 1 #10 already survives |
| 11 | A one-tide harbour cinema that grazes this slipway's archive cine across a black drumhead the stilled sea lifts by however far it beats the tide table, running the film only while the dome breaks the beam, because the table forecasts all but the weather, so only that night's surge can carry a shot to its end. | 1645 | 1352 | 1550 | revised | card swap (historical-artifact) of #14 ↓, passed over: family of round 1 #10 already survives |
| 1 | A Tenebrae lumia that shows only the light the congregation cannot see, playing each snuffed wick's dying ember as a flare of its colour through a Wilfred form and the hidden apex flame through forms shaken by the strepitus, because a projection that doubles the visible hearse is a night-light, while one showing the withheld light answers the rite. | 1455 | 1545 | 1518 | revised | reworking of #11 ↓, passed over: family of round 1 #10 already survives |
| 12 | A New Year's Eve coin-fed cinema that pulls a town's archive New Year's Eves, newest decade first, through a Mellotron capstan, lets its spring claw back each coin's footage at the marginal income-tax rate, and locks each decade reached behind a pawl, because marginal rates tax only income past a threshold, so older years cost more and reached years stay. | 1596 | 1343 | 1491 | revised | card swap (domain) of #14 ↓, passed over: family of round 1 #10 already survives |
| 8 | A one-take overnight lantern film whose title cards are forecasts, composed each hour by three glass rings set by a rooftop barometer and wind vane and judged an hour later by a 0.2 mm rain gauge, because a forecast is a sentence about an hour that hasn't happened yet, and only sitting through that hour shows how it ends. | 1421 | 1616 | 1456 | revised | card swap (domain) of #15 ↓, passed over: family of round 1 #10 already survives |
| 2 | A live lumia film projected into the incense over the altar at Solemn Vespers, whose reflector, lamp and hue are played by the thurible's double and single swings during the Magnificat censing, because the rite already makes a screen that burns away and prescribes by rank the gesture that plays it, so the film exists only while this smoke hangs. | 1474 | 1510 | 1452 | revised | reworking of #11 ↓, passed over: family of round 1 #10 already survives |
| 6 | A porch lantern film whose two drawn wheels of seasons and saints visibly turn on the church wall at each first Vespers, running the saints' ring backwards to fetch any solemnity Holy Week displaced, because the church calendar is already two Lullian wheels and the rubrics of transfer make their collisions a motion that exists only once, live, each year. | 1460 | 1476 | 1440 | revised | reworking of #15 ↓, passed over: family of round 1 #10 already survives |
| 5 | A lantern film under a church tower whose 19-frame image wheel steps on each live Angelus stroke and never rewinds, beneath a four-sector prayer wheel stepped by the pauses, because 18 strokes on 19 frames slide each image one frame under the versicles every ringing, so the pairing of picture and prayer records how the village rang. | 1587 | 1599 | 1426 | revised | reworking of #15 ↓, passed over: family of round 1 #10 already survives |
| 4 | A live lumia film for a branch-line station's waiting room whose Clavilux form and colour wheel turn only while the timetabled train is overdue and freeze the instant it stops, because a punctual train always leaves the same still frame, while every late one leaves a frame shaped by exactly the seconds the railway owes, seen once. | 1419 | 1630 | 1414 | revised | card swap (domain) of #11 ↓, passed over: family of round 1 #10 already survives |
| 9 | A pier-end film kiosk whose key runs, and whose release springs back, one of seven dated cine strips of this pier, its gate carriage creeping between plays to the day whose sea missed the tide table by the same centimetres the sea outside misses it now, because weather is the only part of the sea no table predicts. | 1520 | 1413 | 1406 | revised | reworking of #14 ↓, passed over: family of round 1 #10 already survives |

## Lineage

**#13 (was #11):** A one-take live lumia film for a Pals battalion's anniversary whose memorial mask of pinhole cameras opens one hole per completed sung response, so that man projects his own moving image of the coloured form, because the room's prayer, not the clock, decides how many dead are seen moving before the closing hour freezes the rest.
- promise 1597
- #3 card swap (historical-artifact) of #11 ↑, promise 1641
- #1 reworking of #11 ↓, passed over: family of round 1 #10 already survives, promise 1518
- #2 reworking of #11 ↓, passed over: family of round 1 #10 already survives, promise 1452
- #4 card swap (domain) of #11 ↓, passed over: family of round 1 #10 already survives, promise 1414

**#14 (was #15):** A one-take live lantern film for a Pals battalion's anniversary that lights the next name from the parish memorial beside the war diary's current minute only when the nave completes its sung response, because the diary holds minutes without names, the roll holds names without minutes, and the film opens by telling the room there are more men than minutes.
- promise 1587
- #7 card swap (historical-artifact) of #15 ↑, passed over: family of round 1 #10 already survives, promise 1626
- #8 card swap (domain) of #15 ↓, passed over: family of round 1 #10 already survives, promise 1456
- #6 reworking of #15 ↓, passed over: family of round 1 #10 already survives, promise 1440
- #5 reworking of #15 ↓, passed over: family of round 1 #10 already survives, promise 1426

**#15 (was #14):** A one-tide harbour cinema that pulls archive film of this slipway through a Mellotron capstan only while a stilled sea gauge stands above the tide table's prediction, drawn as light across the slipway, and springs it back in reverse when the water falls short, because the table predicts all but the weather, so only the night's surge finishes shots.
- promise 1602
- #10 reworking of #14 ↓, passed over: family of round 1 #10 already survives, promise 1579
- #11 card swap (historical-artifact) of #14 ↓, passed over: family of round 1 #10 already survives, promise 1550
- #12 card swap (domain) of #14 ↓, passed over: family of round 1 #10 already survives, promise 1491
- #9 reworking of #14 ↓, passed over: family of round 1 #10 already survives, promise 1406

## Judge health

Pairs judged in both orders. How often the idea shown as A won:

- novelty: A won 57 of 102 (56%); 6 of 51 pairs split between the two orders
- feasibility: A won 51 of 102 (50%); 2 of 51 pairs split between the two orders
- promise: A won 63 of 102 (62%); 14 of 51 pairs split between the two orders

Critique severities (this run's debates):

- prosecutor: fatal 0, serious 9, minor 5
- skeptic: fatal 1, serious 13, minor 0
- taste_critic: fatal 0, serious 14, minor 0

Defense outcomes: defended 0, revised 14, withdrawn 0

Prior-art search: 14 of 14 prosecutions with results, 0 with errors, 33 citations

## Provenance

- Generation: `generations/2026-12-31-round-13-literal.yaml` (sha256 `ad46c3934d20`)
- Git commit: `3021fe2d30468f549483f9883e6e7e77413938c2`
- Tournament seed: 7
- Catalog at start: `5072cf25cf43`
- Started: 2027-01-01T07:02:23.830909+00:00
- Stop reason: finished
- Roles: prosecutor `875fd83a0330`, skeptic `715c98c0fc0a`, taste_critic `35f2b6ae593e`, advocate `93cd4223fcc1`, judge `6912eed7650e`
- Usage: 438,274 in / 367,897 out tokens, 32 searches
- Estimated cost: $9.85 of a $9.82 budget
