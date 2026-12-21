# Debate report: 2026-12-09 run of 2026-12-04-round-8-literal

## Survivors

### 1. #7: A live, unrecorded nave intertitle requiem whose names develop from blank only while the congregation's sung 'let perpetual light shine upon them' sounds, each on an 11-second Mellotron-style strip that springs back when the room falls silent, because one 7-second response cannot fix a name, so the dead surface only when the room answers again before the half-name sinks.

- **Ratings:** novelty 1489 · feasibility 1512 · promise 1692
- **Cards:** real-time only, Mellotron, liturgy
- **Lineage:** card swap (historical-artifact) of #3 ↑
- **Original:** A live, unrecorded nave intertitle requiem whose names develop from blank only while the congregation's sung 'let perpetual light shine upon them' is held, each on an 11-second Mellotron-style strip that springs back to blank when the voice breaks, because the strip outlasts one breath, so the dead surface only when the room learns to stagger its breathing.
- **Machine:** A Raspberry Pi with a real-time clock module, running in software a tape-strip model for each name (a 264-frame counter that runs forward at 24 fps or rewinds at 72 fps), the state machine below, and a reverb-slope voice detector on a chancel cardioid microphone aimed at the pews. The RT60 used by the detector is measured beforehand with a balloon pop in the empty nave. It drives a video projector and a bell sample through the church speakers., starting in `dark`

  ```
  dark --zero_hour--> waiting / lamp_on, load_next_strip
  waiting --voice_held--> running / run_forward
  running --voice_dropped--> springing_back / run_back
  running --strip_end--> fixed / stop_strip, toll
  springing_back --voice_held--> running / run_forward
  springing_back --strip_home--> waiting / stop_strip
  fixed --dwell_done--> waiting / load_next_strip
  fixed --roll_end--> ended / lamp_cut
  waiting --closing_hour--> ended / lamp_cut
  running --closing_hour--> ended / stop_strip, lamp_cut
  springing_back --closing_hour--> ended / stop_strip, lamp_cut
  fixed --closing_hour--> ended / lamp_cut
  ```

  - States: `dark`: Before zero hour: screen dark, church quiet.; `waiting`: A blank card is on screen at frame zero, waiting for the room's voice.; `running`: The room is singing, and the name is developing frame by frame.; `springing_back`: The room fell silent, and the strip is rewinding while the half-formed name sinks toward blank. A fresh response can still catch it.; `fixed`: The strip reached its end. The name holds sharp while the bell tolls and its tail dies away, and the detector is deaf.; `ended`: The lamp is cut. Any unreached names are never shown.
  - Inputs: `zero_hour`: The real-time clock reaches the war diary's recorded zero hour on the anniversary.; `voice_held`: The microphone detector: 150 to 800 Hz band energy rises above the room's silence floor, or rises against the measured reverb decay, for 0.3 s. The congregation is singing.; `voice_dropped`: The microphone detector: band energy falls at or faster than the nave's measured reverb decay slope (for example 6 dB in 0.6 s at an RT60 of 6 s) for 0.6 s. Nothing is feeding the room, and the congregation has stopped singing. A reverb tail alone does not count as singing.; `strip_end`: The strip's frame counter reaches frame 264, 11 s of run, where the name is fully developed.; `strip_home`: The rewinding frame counter reaches frame zero, a blank card.; `dwell_done`: A timer set to the measured RT60 plus 2 s after the toll, so the bell's tail has died before the detector listens again. It fires only if more names remain on the roll.; `roll_end`: Fires instead of dwell_done when the fixed name was the last on the roll.; `closing_hour`: The real-time clock reaches the war diary's recorded closing hour.
  - Outputs: `lamp_on`: Turns the projector lamp on.; `load_next_strip`: Loads the next name's strip in roll order, at frame zero, showing a blank card, and re-arms the voice detector.; `run_forward`: Advances the strip at 24 fps, so the name develops out of white.; `run_back`: Rewinds the strip at 72 fps, so the half-formed name sinks back to white.; `stop_strip`: Holds the strip on its current frame.; `toll`: Strikes one bell through the church speakers and mutes the voice detector until dwell_done or roll_end.; `lamp_cut`: Cuts the projector lamp for good.

**prosecutor** (minor, card_reading `mellotron`): The Mellotron card contributes only a hold-to-advance, release-to-rewind frame counter, a generic gated timer that lets the idea borrow Mellotron authority without needing any actual tape behavior.

> The pieces are each old: a live, one-time, liturgical requiem (Voices of Light, Antiphon), name-roll memorials for war dead (Voices of Memory, Deep Wounds, where names surface through audience action), and the Mellotron's strip that runs only while a key is held and springs back on release. The idea's real novelty is the pairing of a sung-drone detector with a strip longer than one breath. The prior art covers the pieces, not that pairing. The "Mellotron" is also only a rewinding-counter metaphor in the machine: a 24/72 fps frame counter with a voice gate. That is a generic hold-to-advance, release-to-rewind timer, so the Mellotron adds nothing to the build beyond the framing. Staggered breathing in choirs is also standard practice, so the claimed discovery is not new.

*Search: 36 results*

- [[voices-of-light]] (Voices of Light): Live liturgical-requiem work that already pairs the real-time and liturgy cards, though it has no sensing or film.
- [[antiphon]] (Antiphon): Live liturgical work already covering the real-time and liturgy cards.
- [[stairs-1-geneva]] (Stairs 1 Geneva): Another catalog work linking live performance and liturgy.
- [Sound On Sound: Did Mellotrons use tape loops or not](https://www.soundonsound.com/sound-advice/q-did-mellotrons-use-tape-loops-or-not): Documents the Mellotron/Chamberlin strip of about 8 seconds that stops and rewinds, and the crawling-spider workaround, which is the same limit the idea builds on.
- [Deep Wounds (Brian Knep)](https://narrative-environments.github.io/CourseCompendium/Deep-Wounds.html): Interactive war-dead memorial where names appear through visitor action (stepping rather than singing).
- [Voices of Memory](https://www.goethe.de/ins/ie/en/kul/sup/vom/mvw.html): WWI name-roll memorial sound installation; a distant cousin without audience triggering.

*Advocate rebuts:* You're right that staggered breathing is ordinary choir practice, so it can't be what the room discovers. The revision drops it. You're wrong that the Mellotron adds nothing beyond framing. A generic gated timer has no length that outlasts the gesture, no spring-back, and no way to catch a note on its way home. Those three are the physics of tape, and the revision makes the catch the whole discovery. One sung response runs the strip about two-thirds of the way. The room's silence sends it home, and a second response begun while it is still rewinding catches it and fixes the name. That is the Chamberlin player re-pressing a key before the strip returns, done by a congregation. Your evidence covers live requiems, name rolls and the tape itself. As you say, none of it covers a sung response that has to catch a rewinding strip.

**skeptic** (serious, machine): The nave mic hears the Pi's own bell sample and a stone nave's 4-6 second reverb tail, both inside the 150–800 Hz voice band, so voice_dropped never fires and the strip never springs back.

> The whole piece rests on the voice_held and voice_dropped inputs, and the spec puts them on a single band-energy floor in 150–800 Hz. The bell is struck through the same church speakers the mic is listening to, and a bell's fundamentals sit squarely in that band. A stone nave has a reverb tail of several seconds, so after each toll the band energy stays above the adaptive floor well past the 0.6 s drop window. The detector will read a held drone where there is silence. The strip then runs forward with nobody singing, and the 'breath' mechanic, the piece's whole point, is gone. The adaptive floor is calibrated to the nave's silence and reverb, but that calibration is a one-off measurement the builder can only make inside the real church, with a real congregation, and the piece is one take a year on one anniversary. The fix (a directional mic, a notch filter keyed to the bell's partials, a speaker placement study) is possible in principle, but it needs a venue, a congregation and repeated acoustic tests that one person working evenings cannot get before the anniversary.</argument>

*Advocate concedes:* This is correct and fatal as specified. A fixed band-energy floor in a stone nave reads the reverb tail and the bell as a held voice, and the breath mechanic disappears. The revision changes the detector and how the bell is handled. (1) The test for silence is no longer 'energy below a floor'. It is the shape of the decay: band energy falling at the room's own reverb slope for 0.6 s. A reverb tail decays at a fixed rate set by RT60 (a 6 s RT60 falls about 6 dB in 0.6 s), while even a few voices still singing hold the level up. The RT60 is measured with a balloon pop in the empty church, which one person can do on any weekday without a congregation. (2) The detector is ignored in the fixed state. The dwell is lengthened to the measured RT60 plus a margin, so the bell's tail has died before the next blank card can listen. (3) The mic is a cardioid in the chancel, pointed at the pews with the speakers behind it. A rehearsal with a real congregation is possible at an ordinary evensong, not only on the anniversary.

**taste_critic** (serious, machine): The Mellotron mechanism reduces to a hold-to-fill progress bar with a rewind, and since a reverberant congregation already staggers its breaths, the springback will rarely fire and the room will never notice the rule it supposedly discovers.

> Picture meeting it. People sing the response, and a name fades up out of white like a darkroom print. A bell tolls and the next card loads. Nothing in that sequence tells the room that its breathing matters. The idea depends on an audible, legible failure: the name sinking when everyone inhales together. But a congregation singing a sustained chant in a stone nave almost never breathes in unison. Staggered breathing is how plainchant has always been sung, and the idea's own rationale says reverb only helps bridge breaths. With a 0.6 s dropout tolerance and a 0.3 s onset, the detector will read a continuous drone nearly all the time. The strip will rarely rewind, and when it does it will look like a glitch or a late cue, not a lesson. The key mechanic then amounts to a progress bar that fills on its own while people sing the liturgy they were going to sing anyway. The Mellotron is decoration here. Finite tape, key-hold and spring-back were chosen to justify an 11-second timer. They add no state the congregation can feel, and the catch-mid-return behavior needs a precisely timed breakdown that nobody will perceive. What is left is a familiar commemoration: names of the dead fading in on a screen at a memorial service, with a bell. The photographic-development image is a stock metaphor for remembrance. The real idea is the lamp cut that leaves men unreached. That part is just a clock and needs none of the sensing machinery. The apparatus around it gives the congregation only a slightly more involved way to wait.

*Advocate rebuts:* The premise is wrong. Staggered breathing is a choir technique for long held notes. A congregation singing a short responsorial text ends together on 'them' and stops, because the text is over. So the spring-back fires on the very first name. The half-formed name visibly sinks into white at the exact moment the room goes quiet, and nothing could be more legible than that timing. You are right that staggering was the wrong lesson and that the catch had to be perceivable, and the revision makes the catch the thing the room finds. Someone starts the response again within the 2.5 s it takes the strip to sink, the name stops sinking and comes up sharp, and the bell tolls. The room learns to double its answer, which is the responsory's own shape. I reject the claim that the lamp cut alone is the idea. With a clock alone, who goes unreached is arbitrary. Here it depends on how fast the room learned to answer twice. That is why the unreached men belong to that room.

### 2. #13: A live two-church Vespers film whose umpire box, on a die roll at each verse's end, swaps the speaking church's picture on the far wall for that far congregation's own live silent image, because a church answering a call it never heard sings the fixed office to its own faces until the unseen, cut side sings out.

- **Ratings:** novelty 1649 · feasibility 1342 · promise 1668
- **Cards:** real-time only, Kriegsspiel, liturgy
- **Lineage:** carried #1
- **Original:** A live, unrecorded two-church Vespers film whose projected link is ruled by an umpire box that, at each verse's end, rolls a die for only the speaking church's direction, because a silenced congregation can't see its own cut and learns of it only when the other church stops answering, and only by singing out can it win its picture back.
- **Machine:** Two Raspberry Pis joined by a LoRa control radio, one with a hardware noise source running a small Python state machine. Each nave has a microphone with level and silence detectors, a nave camera, a GPIO-driven analog composite video switch and audio gate, and a projector. The two naves are linked across the valley by line-of-sight analog 5.8 GHz FM video-and-audio transmitter/receiver pairs, which carry no frame buffer., starting in `both_open`

  ```
  both_open --a_pass--> both_open / a_to_b_open
  both_open --a_fail--> a_cut / b_wall_mirror
  both_open --b_pass--> both_open / b_to_a_open
  both_open --b_fail--> b_cut / a_wall_mirror
  both_open --a_forte--> both_open / a_to_b_open
  both_open --b_forte--> both_open / b_to_a_open
  a_cut --a_pass--> a_cut / b_wall_mirror
  a_cut --a_fail--> a_cut / b_wall_mirror
  a_cut --b_pass--> a_cut / b_to_a_open
  a_cut --b_fail--> both_cut / a_wall_mirror
  a_cut --a_forte--> both_open / a_to_b_open
  a_cut --b_forte--> a_cut / b_to_a_open
  b_cut --a_pass--> b_cut / a_to_b_open
  b_cut --a_fail--> both_cut / b_wall_mirror
  b_cut --b_pass--> b_cut / a_wall_mirror
  b_cut --b_fail--> b_cut / a_wall_mirror
  b_cut --a_forte--> b_cut / a_to_b_open
  b_cut --b_forte--> both_open / b_to_a_open
  both_cut --a_pass--> both_cut / b_wall_mirror
  both_cut --a_fail--> both_cut / b_wall_mirror
  both_cut --b_pass--> both_cut / a_wall_mirror
  both_cut --b_fail--> both_cut / a_wall_mirror
  both_cut --a_forte--> b_cut / a_to_b_open
  both_cut --b_forte--> a_cut / b_to_a_open
  both_open --office_hour--> ended / a_wall_mirror, b_wall_mirror
  a_cut --office_hour--> ended / a_wall_mirror, b_wall_mirror
  b_cut --office_hour--> ended / a_wall_mirror, b_wall_mirror
  both_cut --office_hour--> ended / a_wall_mirror, b_wall_mirror
  ```

  - States: `both_open`: Both directions carry, and each church sees and hears the other; `a_cut`: A's voice no longer reaches B. B's wall shows B's own silent image, and A sees B fail to answer; `b_cut`: B's voice no longer reaches A. A's wall shows A's own silent image, and B sees A fail to call; `both_cut`: Neither direction carries, and each church sings toward its own mute reflection; `ended`: The office is over and each wall mirrors its own nave for good
  - Inputs: `a_pass`: Church A's nave mic detects the end of its verse and the Pi's hardware noise die rolls 3-6; `a_fail`: Church A's nave mic detects the end of its verse and the die rolls 1-2; `b_pass`: Church B's nave mic detects the end of its verse and the die rolls 3-6; `b_fail`: Church B's nave mic detects the end of its verse and the die rolls 1-2; `a_forte`: Church A's nave mic peak passes the forte threshold, at most once per verse; `b_forte`: Church B's nave mic peak passes the forte threshold, at most once per verse; `office_hour`: The Pi's real-time clock reaches the fixed closing hour of the office
  - Outputs: `a_to_b_open`: Sets B's analog video switch to the incoming radio picture from A and opens B's audio gate on A's radio sound; `b_wall_mirror`: Sets B's analog video switch to B's own nave camera and closes B's incoming audio gate, so B's wall shows B itself in silence; `b_to_a_open`: Sets A's analog video switch to the incoming radio picture from B and opens A's audio gate on B's radio sound; `a_wall_mirror`: Sets A's analog video switch to A's own nave camera and closes A's incoming audio gate, so A's wall shows A itself in silence

**prosecutor** (serious, machine): The Pi, switcher and gate machine is an ordinary live telematic link with a random per-direction mute, so a close neighbour already exists in networked performance, the Kriegsspiel umpire and live liturgy.

> The literal combination of a dice-ruled umpire box between two churches was not found. Its parts are well documented. Real-time two-site audio-video links for music are standard telematic practice, and the catalog already holds the Kriegsspiel and liturgy pairings with real-time-only. The Raspberry Pi switch-and-gate machine only routes two live feeds under a per-direction mute flag. That is a conventional video switcher with a random drop, so the design is not novel. The asymmetric unseen-cut idea is a close cousin of ordinary one-way dropouts in telematic performance. In those, one side hears silence and the performers have to work out the fault. Antiphony is a long-established two-choir form. The idea's novelty is therefore only the stacking of these known parts.

*Search: 18 results*

- [[iks-live-kriegsspiel-staff-command-napoleonic-battle-of-sedan]] (IKS Live - Kriegsspiel Staff Command - Napoleonic Battle of Sedan): A live Kriegsspiel with an umpire ruling what each separated party learns, so it already covers the umpire-mediated, real-time, hidden-information mechanism.
- [[voices-of-light]] (Voices of Light): A catalog work linking real-time-only with liturgy, so a liturgical live-only work already exists.
- [Telematic@Popsenteret: A Networked Music-Dance Performance](https://www.uio.no/ritmo/english/news-and-events/events/artistic-performances/2024/Telematic@Popsenteret/index.html): Documents two stages joined by live audio-video links where dropouts and jitter shape how performers perceive each other, which is the same medium as the idea's link.
- [Antiphon](https://en.wikipedia.org/wiki/Antiphon): Defines antiphonal psalmody as two choirs alternating, which is the liturgical call-and-response form the idea uses.
- [Telematic performance](https://en.wikipedia.org/wiki/Telematic_performance): Describes the field of live performance distributed across sites, including the latency and dropout problems the idea turns into a rule.

*Advocate rebuts:* I concede that telematic links, dropouts, antiphony and the umpire are each well known. The cited works do not hold the shape at issue, though. In telematic practice a dropout is an accident that both sides try to repair together. In the IKS live game the umpire rules troops on a map, not a sung rite. Voices of Light is a score to a silent film, not a link between two live congregations. What none of them does is rule each direction separately so that the cure lies with the one side that cannot see the fault. The revision adds something no dropout produces: the umpire substitutes the waiting church's own live image for its opponent. A network fault never shows you yourself in the other church's place. That substitution is the Kriegsspiel umpire's false report, made from live picture alone.

**skeptic** (serious, machine): HDMI switches cannot carry a live picture across a valley, and the IP link that could would buffer frames the real-time-only rule forbids.

> The machine is specified as two HDMI video switches carrying a live two-way picture between naves across a valley. HDMI over passive copper is reliable only to roughly 10-15 m, and a valley is hundreds of metres. Long-haul HDMI needs fibre extenders or an IP encoder/decoder on the Pi. An IP encoder adds tens to hundreds of milliseconds of buffering, which contradicts the real-time-only reading and the instant cut the rules depend on. The idea never names the transport that can cross the valley without buffering it.

*Advocate concedes:* Conceded. HDMI cannot cross a valley, and an IP codec would buffer frames, which breaks the card. The revision names the transport: line-of-sight analog 5.8 GHz FM video-and-audio links of the kind drone pilots use. They have no frame store and the delay is effectively zero. Switching is done locally at each nave by analog composite switches that choose between the incoming radio picture and the nave's own camera. Only the control bits cross the valley, over LoRa. Control latency delays when a switch flips, but it never buffers a frame of the rite.

**taste_critic** (serious, machine): Silence rendered as a black wall and a missing reply reads as a dropped video call, so the fog of war collapses into the familiar reflex of speaking louder and nothing strange or haunting is ever shown.

> Strip the Vespers and Kriegsspiel vocabulary and what remains is a two-way video call that drops out at random until someone shouts. The state machine is four states with a die roll and a loudness threshold, and the threshold is the whole game. Congregations will not experience fog of war. They will experience a bad connection, and everyone knows what to do with one: speak louder, wave, wait. Once a silent wall is read as an outage there is nothing to puzzle out. The 'discovery' is the oldest tech-support reflex there is. Nothing uncanny appears. A real uncanny version would let the faces on the far wall do something wrong, an answer arriving from a church that never sang, a response sung to a verse that was cut, or the lamps burning on after the office. Here every failure is only absence, a black wall and silence, and the machine never produces a wrong presence. It also takes liturgy to be only alternation, a turn-taking protocol. The valley, the dusk and the unbriefed congregants are staging for a mechanism that is a mute button with a dice roll. Meeting the finished thing would feel like a solemn demo of a network fault, with an ending (lamps off at the hour) that is the same on every run. It is clever as an explanation and flat as an experience: nothing is dreamed, nothing is mourned, and no one is haunted.

*Advocate concedes:* Conceded, and this is the better idea. A black wall reads as a dropped call, and the reflex fix is to shout. The revision makes every cut a wrong presence. The waiting church's wall switches, without a flicker of black, to its own live nave camera. People see a congregation in their own robes, standing mute, that moves when they move. Because Vespers is a fixed text, they can sing the response to a call they never heard, and the far church sings it back in perfect silence. That draws on liturgy as a known order you can keep alone, not just turn-taking. The ending still comes at the fixed hour, as the office demands. But it ends with each congregation looking at itself across a valley it can no longer reach, and which cuts led there differs every night. The mirror is still the live image of the nave, so the haunting comes from the link itself, not from a recording.

### 3. #6: A Vespers projection of the parish's 1950s procession film that splits the dead into two stacked copies when decani sings, three when cantoris answers, darkness at each asterisk and one sharp procession only in the full antiphon, because Rhythmicon flash rings caught mid-pull-down show their count as offset frames, collapsed into one by the full choir.

- **Ratings:** novelty 1587 · feasibility 1408 · promise 1630
- **Cards:** real-time only, Rhythmicon, liturgy
- **Lineage:** reworking of #3 ↑
- **Original:** A Vespers projection of the parish's 1950s procession film whose LED lamp flashes in Rhythmicon rings per frame, chosen by which choir stall is singing, because flicker fusion turns antiphonal psalmody into the dead procession's steadiness: shimmering, sharp, solid in the full antiphon, and smeared through the pull-down at every silent asterisk.
- **Machine:** A Teensy 4.0 reads a Hall sensor on the 16mm projector's shutter shaft (blades removed). In software it runs a per-frame phase-locked divider for rings 2 and 3, placing flashes either evenly across the pull-down interval or inside the still gate. It drives a MOSFET-switched high-power LED in the lamphouse with pulses of about 100 µs. Two laryngophone throat microphones, one worn by each side's leading cantor, feed it through envelope followers with hysteresis., starting in `dark`

  ```
  dark --office_start--> silent / projector_on, led_blank
  silent --decani_on--> decani / flash_ring2_pulldown
  silent --cantoris_on--> cantoris / flash_ring3_pulldown
  decani --decani_off--> silent / led_blank
  decani --cantoris_on--> full / flash_rings_23_gate
  cantoris --cantoris_off--> silent / led_blank
  cantoris --decani_on--> full / flash_rings_23_gate
  full --decani_off--> cantoris / flash_ring3_pulldown
  full --cantoris_off--> decani / flash_ring2_pulldown
  silent --office_end--> ended / projector_off
  decani --office_end--> ended / projector_off
  cantoris --office_end--> ended / projector_off
  full --office_end--> ended / projector_off
  ```

  - States: `dark`: Before Vespers: the wall is dark and the projector is still.; `silent`: Neither side is singing, as at the mediant asterisk. The film runs but the LED is blank and the wall is dark.; `decani`: Only decani is singing: two overlapping processions offset by half a frame, flickering.; `cantoris`: Only cantoris is singing: three overlapping processions offset by thirds of a frame, flickering.; `full`: Both sides are singing the full antiphon: all five flashes in the still gate make one sharp, bright procession.; `ended`: The office is over and the projector is off.
  - Inputs: `office_start`: The sacristan's key switch at the start of Vespers.; `decani_on`: The decani cantor's laryngophone envelope stays above threshold for 0.3 s: the north side is singing.; `decani_off`: The decani cantor's laryngophone envelope stays below threshold for 0.4 s: the north side has stopped.; `cantoris_on`: The cantoris cantor's laryngophone envelope stays above threshold for 0.3 s: the south side is singing.; `cantoris_off`: The cantoris cantor's laryngophone envelope stays below threshold for 0.4 s: the south side has stopped.; `office_end`: The sacristan's key switch at the end of Vespers.
  - Outputs: `projector_on`: Starts the projector motor and enables the LED driver.; `led_blank`: Suppresses all flashes while the film keeps running, so the wall goes dark.; `flash_ring2_pulldown`: Two flashes per frame spaced evenly across the pull-down: two copies of the procession offset by half a frame height.; `flash_ring3_pulldown`: Three flashes per frame spaced evenly across the pull-down: three copies of the procession offset by thirds of a frame height.; `flash_rings_23_gate`: The union of rings 2 and 3, five flashes per frame, all placed in the still gate: one sharp, bright procession.; `projector_off`: Turns off the LED and stops the projector motor.

**prosecutor** (serious, machine): Frame-locked LED strobing of a film projector, Rhythmicon-style n-pulse division and live liturgical performance each exist already, and at 36 Hz or more fusion makes the shimmer-versus-solid contrast mostly a brightness change.

> The idea's pieces each exist. The catalog already links real-time-only and liturgy in live, unrecordable sacred performance (Antiphon, Voices of Light, Stairs 1 Geneva). The Rhythmicon itself divides a period into n pulses with light through cogwheel disks. Flicker as content is established art, and phase-locking a projector light source to frame rate is standard engineering. I found no precedent that combines them, with choir-stall-selected ring sets and pull-down flash placement. So the neighbour is serious, not fatal. The weakest point is the claim of 'shimmer' at 36 Hz. That is already above fusion for a dim image, so the contrast between rings is mostly brightness.

*Search: 28 results*

- [[voices-of-light]] (Voices of Light): Live, unrepeatable liturgical performance already catalogued, covering the constraint and domain pair.
- [[antiphon]] (Antiphon): Antiphonal live liturgical work where the response structure drives the piece.
- [[stairs-1-geneva]] (Stairs 1 Geneva): Live site-specific liturgical work, so the constraint and domain pairing is not new.
- [[rhythmicon-wikipedia]] (Rhythmicon (Wikipedia)): The Rhythmicon already divides periods into n pulses using light through cogwheel disks, the mechanism the idea borrows.
- [Rhythmichrome @ Angelica Festival](https://johannapoethig.com/performance-video/rhythmichrome-angelica-festival): Rhythmicon-derived performance with projected video, a distant cousin of using it to drive projection.
- [Apparatus and method for driving light source of projector](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/7396134): A patent on phase-synchronising a projector light source to frame rate, the same flash-locked-to-frame engineering.

*Advocate rebuts:* None of the neighbours you cite does what this idea does. Voices of Light, Antiphon and Stairs 1 Geneva pair live performance with liturgy, but none of them lets the office's own form play an archive film. The projector patent locks a lamp to the frame rate so the picture stays steady. Here the flashes are placed so the picture breaks up. You judged the overlap serious rather than fatal, and I agree. Your sharper point, that at 36 Hz and above the rings fuse into brightness steps, is correct. The revision fixes it by making ring count a spatial thing you can count. The flashes are placed inside the pull-down, so each one catches the film at a different height on the wall. Ring 2 shows two offset processions and ring 3 shows three. Flicker fusion no longer matters, because the arithmetic shows up in space, not in time.

**skeptic** (serious, machine): Piezos on two oak stalls on one chancel floor will hear the same structure-borne singing, so decani and cantoris merge and the machine can never reliably tell which side is singing.

> The sensing chain is the first thing to break. The idea says the stalls carry each singer's own body through the wood, but two stalls a few metres apart on one timber floor share the same structure. Contact piezos on that floor pick up the whole chancel, including footfalls, hymnal rustle, the sacristan, and organ bass through the boards. Structure-borne voice is many tens of dB below the roughly 70 dB SPL a choir produces at one metre, so the piezo signal is small and the stall-to-stall difference is smaller still. The envelope followers with a 0.3 s rise threshold will be set by whatever is loudest in the floor, not by the stall. The transition table depends on decani_on and cantoris_on being distinct events, and the 2:3:5 "full" state depends on both being reliable. If the sensors cannot separate the stalls, the state machine collapses and the film's behaviour is decided by floor noise. The rationale claims oak isolates the body from the reverb tail, but it never shows any isolation between the two stalls. The builder can test this with a bench rig, but it is the premise the whole idea rests on.

*Advocate concedes:* You are right. Two stalls on one timber floor are one structure. Piezos would mix both sides with footfalls and organ bass through the boards, and decani_on and cantoris_on would never be separate events. The revision drops the stall transducers. The leading cantor on each side wears a laryngophone, a throat contact microphone. It picks up only the wearer's own larynx and is built to reject room sound, which is why aircrew use them. Each cantor sings with their side, so each mic tracks its side, and the two are electrically isolated from each other. The envelope thresholds stay at 0.3 s rise and 0.4 s fall. They now act on two clean, independent signals.

**taste_critic** (serious, machine): The Rhythmicon ring arithmetic collapses into a dimmer: 36 Hz, 54 Hz and the 2:3:5 union are all fused, so the audience sees only brightness steps, plus a smear at silences.

> The emotional core is good: the dead procession is held still only while the living sing, and it slides off the frame in each silence. But the ring machinery is decoration. A 16mm image flashed two, three or eight times per frame is already above flicker fusion at 36 Hz and up, on a bright chancel wall in a lit nave. A congregation will not see a 'shimmer' at 36 Hz or tell it from 54 Hz. The uneven 2:3:5 spacing is a timing detail nobody can perceive. So decani, cantoris and full read as three brightness steps set by flash count. The ring numbers, the Rhythmicon lineage and the 'quality of presence' all disappear. That leaves two perceptible events: the picture is lit while someone sings, and it smears when nobody does. This is a sound-reactive projection with a vertical smear, an old trick, and the polyrhythm behind it is invisible. Meeting the finished thing would feel like a film that brightens as the choir swells and goes ghostly in the rests. That is moving for a minute, then it reads as a volume meter on a wall. The Rhythmicon would survive only as a name in the program notes. The real idea is the pull-down smear as the dead slipping away, and it has to carry the piece without the ring system.

*Advocate concedes:* You are right that rings 2, 3 and 2:3:5 in the still gate would look like a dimmer and nothing more, so the Rhythmicon would survive only in the programme notes. But throwing out the rings is not the answer. The fix is to move them to where they can be seen. With the shutter blades removed, a flash of about 100 µs during the pull-down freezes the film partway through its move. Ring n spread evenly across the pull-down divides one frame height into n steps. The wall then shows n overlapping copies of the procession, with frame lines crossing it at halves or thirds, and each copy flickers at 18 Hz, well below fusion. Decani doubles the dead and cantoris answers by tripling them, so call and response becomes a 2-against-3 you can see from the nave. In the full antiphon the same five flashes move into the still gate, and the procession closes into one sharp image. At each asterisk the wall goes dark. The smear you liked becomes the structure of the piece: the dead are split apart by each side singing alone, and are made whole only when the whole choir sings.

## The rest, by promise

| # | Idea | Novelty | Feasibility | Promise | Outcome | Lineage |
|---|---|---|---|---|---|---|
| 10 | A phosphor zoetrope beside the intercessions at Evensong that writes a glowing walking figure frame by frame while the officiant prays, lets it dim through the silence kept after each intention, and walks it on only if voices return before it goes dark, because the phosphor makes the length of the room's silence decide whether the walker survives. | 1365 | 1495 | 1625 | revised | reworking of #6 ↑ |
| 1 | A one-night live Tenebrae film whose hearse is the camera's only light, where a Kriegsspiel combat table weighs each psalm's loudness between decani and cantoris and snuffs the loser's candle, because a side already sunk into black on the scrim can still out-sing and darken the side the congregation can see. | 1587 | 1415 | 1565 | revised | reworking of #1 ↓ |
| 3 | A strobe-lit phenakistiscope disc at Vespers that animates only while an antiphonal choir side sings, its strobe clocked from that side's reciting tone through a Novachord-style divider chain, because a tone held true pins the drawn figure in place while flattening or a cadence's drop visibly walks it around the disc, so the chant itself runs the film. | 1389 | 1463 | 1561 | revised | card swap (historical-artifact) of #1 ↓ |
| 2 | A dice-ruled tower mirror that throws the parish's Epiphany house-blessing round, as live light, onto a vestry table for parishioners who can no longer walk it, each sung response ordering one look the die rules true, stale, early or astray, because light can't be replayed, so the chalked door shown may already stand empty. | 1635 | 1327 | 1552 | revised | reworking of #1 ↓ |
| 4 | A two-screen live forecast film whose dice-ruled umpire box, each quarter-hour, may silently feed its "twenty minutes ahead" screen the same unbuffered rooftop sky shown beside it as "now", because when distance is the only foresight, the umpire's false report is the present passed off as the future, caught only by comparing screens. | 1572 | 1371 | 1472 | revised | card swap (domain) of #1 ↓ |
| 9 | A response censer that spins its slit-pierced, coal-lit lid on a hanging stand only by the push each sung congregational answer kicks into it, because the etched smoke band inside rises as moving film only above a zoetrope's sampling rate, so a Litany kept in cadence makes the drawn prayer rise with the real incense, while hesitation stalls it. | 1565 | 1440 | 1471 | revised | reworking of #6 ↑ |
| 5 | A Tenebrae light-film that, after each nocturn's final response, puts out whichever Rhythmicon ring next answers across a gate bar on the chancel wall, so its spot and harmonic sound once more and die there, until one hidden flash returns at the strepitus, because the overtone that replies first to the choir is the one silenced. | 1421 | 1520 | 1429 | revised | reworking of #3 ↑ |
| 14 | A live, unrecorded nave intertitle requiem that cuts to each memorial name on pulses of phase-locked Rhythmicon rings 2, 3 and 5, adding a ring when the congregation begins 'Grant them eternal rest' before the next cut and dropping one when a name passes unanswered, because their answering crowds the dead into a polyrhythm whose narrowest gaps prayer cannot fill. | 1564 | 1591 | 1427 | revised | carried #3 |
| 15 | A chapel response board, a hymn-board frame with a spinning slit drum behind its window, that holds a painted mouth open and trembling from the instant the officiant's call ends until the congregation answers, because the gap the order of service treats as nothing becomes a live, visible wait only the room can close. | 1319 | 1682 | 1362 | revised | carried #6 |
| 8 | A coin-fed shop-window CRT of an unrecorded live camera on the back alley that blacks out seconds on Rhythmicon rings 2, 3 and 5, adding a ring as each coin crosses a bracket in a one-minute fiscal year, because a live levy can only take seconds not yet seen, so late coins cost little and early ones darken everyone's view. | 1570 | 1665 | 1360 | revised | card swap (domain) of #3 ↓ |
| 11 | A hooded one-seat Sensorama pew at Evensong that hums the officiant's live voice through its seat, then blows rising wind and snuffed-wick smell on the sitter until the sitter sings the response themselves, because the answer the liturgy owes becomes the sitter's own debt, felt on the face until it is paid. | 1469 | 1632 | 1358 | revised | card swap (historical-artifact) of #6 ↓ |
| 12 | An escutcheon zoetrope by a doorway whose hatched heraldic lion climbs the blazon's attitudes, couchant, sejant, statant guardant, rampant, one rung at a time as a visitor lingers, nears and reaches, freezing into a flat blazon at every change, because heraldry's attitudes are the poses a living beast is stopped in, and a stopped zoetrope is exactly that. | 1320 | 1637 | 1328 | revised | card swap (domain) of #6 ↓ |

## Lineage

**#13 (was #1):** A live two-church Vespers film whose umpire box, on a die roll at each verse's end, swaps the speaking church's picture on the far wall for that far congregation's own live silent image, because a church answering a call it never heard sings the fixed office to its own faces until the unseen, cut side sings out.
- promise 1668
- #1 reworking of #1 ↓, promise 1565
- #3 card swap (historical-artifact) of #1 ↓, promise 1561
- #2 reworking of #1 ↓, promise 1552
- #4 card swap (domain) of #1 ↓, promise 1472

**#14 (was #3):** A live, unrecorded nave intertitle requiem that cuts to each memorial name on pulses of phase-locked Rhythmicon rings 2, 3 and 5, adding a ring when the congregation begins 'Grant them eternal rest' before the next cut and dropping one when a name passes unanswered, because their answering crowds the dead into a polyrhythm whose narrowest gaps prayer cannot fill.
- promise 1427
- #7 card swap (historical-artifact) of #3 ↑, promise 1692
- #6 reworking of #3 ↑, promise 1630
- #5 reworking of #3 ↑, promise 1429
- #8 card swap (domain) of #3 ↓, promise 1360

**#15 (was #6):** A chapel response board, a hymn-board frame with a spinning slit drum behind its window, that holds a painted mouth open and trembling from the instant the officiant's call ends until the congregation answers, because the gap the order of service treats as nothing becomes a live, visible wait only the room can close.
- promise 1362
- #10 reworking of #6 ↑, promise 1625
- #9 reworking of #6 ↑, promise 1471
- #11 card swap (historical-artifact) of #6 ↓, promise 1358
- #12 card swap (domain) of #6 ↓, promise 1328

Note: role files changed since the parent run (skeptic, advocate), so carried debates used older prompts.

## Judge health

Pairs judged in both orders. How often the idea shown as A won:

- novelty: A won 64 of 120 (53%); 8 of 60 pairs split between the two orders
- feasibility: A won 54 of 120 (45%); 6 of 60 pairs split between the two orders
- promise: A won 61 of 120 (51%); 3 of 60 pairs split between the two orders

Critique severities (this run's debates):

- prosecutor: fatal 0, serious 9, minor 3
- skeptic: fatal 1, serious 9, minor 0
- taste_critic: fatal 0, serious 12, minor 0

Defense outcomes: defended 0, revised 12, withdrawn 0

Prior-art search: 12 of 12 prosecutions with results, 0 with errors, 24 citations

## Provenance

- Generation: `generations/2026-12-04-round-8-literal.yaml` (sha256 `5a7ce23a0423`)
- Git commit: `3047a5566e93432690dd28d86e7fc48aad3c50f4`
- Tournament seed: 7
- Catalog at start: `eccf8144ce8b`
- Started: 2026-12-09T07:00:16.088579+00:00
- Stop reason: finished
- Roles: prosecutor `875fd83a0330`, skeptic `715c98c0fc0a`, taste_critic `35f2b6ae593e`, advocate `93cd4223fcc1`, judge `6912eed7650e`
- Usage: 313,662 in / 379,323 out tokens, 23 searches
- Estimated cost: $9.43 of a $10.00 budget
