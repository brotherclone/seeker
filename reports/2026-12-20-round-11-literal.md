# Debate report: 2026-12-21 run of 2026-12-20-round-11-literal

## Survivors

### 1. #13: A one-dawn hedgerow cinema that pulls spliced film of the parish's lost breeding birds through its gate on a Mellotron capstan only while surviving birds sing in each lost bird's pitch band, springing it back, bird un-singing, between songs, because no single song can finish a shot, so a lost bird crosses only when neighbours answer each other in time.

- **Ratings:** novelty 1667 · feasibility 1362 · promise 1678
- **Cards:** real-time only, Mellotron, ornithology
- **Lineage:** carried #13
- **Original:** A one-dawn, unrecorded hedgerow cinema whose 11-second film strips of the parish's lost breeding birds run only while surviving birds sing in the lost bird's pitch band, and spring back between songs, because one song can never finish a strip, so the lost birds surface only where the remaining chorus is dense enough to answer itself before the shot sinks.
- **Machine:** An electromechanical film transport built in the Mellotron's manner. A Steenbeck continuous-motion prism gate with an LED lamp projects onto the sheet. Three spliced 16mm strips sit side by side on a stepper-driven sled that shifts one strip into the gate, as the M400's head shifts tracks. A 24 fps capstan motor and a solenoid pinch roller pull the strip in the gate. Constant-force spring motors on the supply spools, damped by an eddy brake to about 36 fps, pull a strip back when the roller opens. A ratchet pawl drops behind each splice the strip passes. Microswitches sense the strip at its pawl (home), splice passage and a tail stop. A Raspberry Pi 4 with RTC and GPS (for twilight and sunrise) runs a song detector on an omni microphone in a fur windshield, high-passed at 300 Hz. It splits the signal into three bands (300–1000 Hz, 1–3 kHz, 3–8 kHz) and detects syllable onsets above each band's own noise floor. The Pi switches the solenoid, sled, capstan and lamp. All on battery., starting in `dark`

  ```
  dark --civil_twilight--> open / lamp_on
  open --song_low--> running / shift_low, engage_capstan
  open --song_mid--> running / shift_mid, engage_capstan
  open --song_high--> running / shift_high, engage_capstan
  running --band_silence--> sinking / release_capstan
  sinking --band_song--> running / engage_capstan
  sinking --strip_home--> open
  running --splice_passed--> open / release_capstan
  running --roll_end--> ended / release_capstan, lamp_cut
  open --sunrise--> ended / lamp_cut
  running --sunrise--> ended / release_capstan, lamp_cut
  sinking --sunrise--> ended / lamp_cut
  ```

  - States: `dark`: Before civil twilight: the sheet is dark and the birds have not started.; `open`: The sheet is white, every strip is at its pawl and the sled is free. The next song in any band with shots left takes the gate.; `running`: Birds are singing in the gated strip's band, and the capstan is pulling a lost bird forward through the gate.; `sinking`: The band has been silent for 1.5 s. The spring is pulling the strip back and the bird un-sings toward white. Another song in the band can still catch it.; `ended`: Sunrise or the end of all three strips: the lamp is cut, and shots not pulled through are never shown.
  - Inputs: `civil_twilight`: Clock: civil twilight for the site's coordinates on that date.; `song_low`: Detector: a song onset in 300–1000 Hz (wood pigeon, collared dove). Blocked if the low strip is at its tail stop.; `song_mid`: Detector: a song onset in 1–3 kHz (blackbird, song thrush). Blocked if the mid strip is at its tail stop.; `song_high`: Detector: a song onset in 3–8 kHz (wren, robin, dunnock). Blocked if the high strip is at its tail stop.; `band_song`: Detector: a syllable onset, from any bird, in the band of the strip now in the gate.; `band_silence`: Detector: 1.5 s with no syllable onset in the gated strip's band, longer than the gaps inside a song.; `splice_passed`: Microswitch: the gated strip's end splice has passed the pawl, so the shot is through. Fires when some strip still has shots.; `roll_end`: Microswitch: fires instead of splice_passed when the shot just pulled through was the last on all three strips.; `strip_home`: Microswitch: the sinking strip has sprung back against its pawl, so the gate shows clear leader.; `sunrise`: Clock: computed sunrise for the site.
  - Outputs: `lamp_on`: Turns the gate lamp on, showing white on the sheet.; `shift_low`: Steps the sled so the low-band strip is in the gate.; `shift_mid`: Steps the sled so the mid-band strip is in the gate.; `shift_high`: Steps the sled so the high-band strip is in the gate.; `engage_capstan`: Closes the pinch roller on the running capstan, pulling the gated strip forward at 24 fps so the lost bird comes up out of white.; `release_capstan`: Opens the pinch roller. The spring pulls the strip back (the bird runs in reverse toward white) or holds it at its pawl.; `lamp_cut`: Cuts the gate lamp for good.

**prosecutor** (minor, rationale): Putting lost-species presences into a dawn chorus is established in Forgotten Songs and Machine Auguries, so only the Mellotron-strip countersinging gate is new, and it is a mechanism riding on that existing premise.

> The specific machine (band-split song detector driving a rewinding Mellotron-style strip counter) is not found as such. But the core pairing of lost local species with live dawn-chorus conditions already exists. Forgotten Songs (Sydney) plays recordings of locally lost birds on a time-of-day schedule, and Machine Auguries stages a dawn chorus taken over by absent or artificial birds. The catalog's Winter Crow Roost Counting Guide already ties real-time-only to ornithological census. What remains new is the reactive coupling and the mechanism, so this is a close neighbour and not the idea itself.

*Search: 28 results*

- [[winter-crow-roost-counting-guide]] (Winter Crow Roost Counting Guide): Catalog work that already links real-time-only with ornithological counting of birds at a roost.
- [forgotten songs](https://www.cityofsydney.nsw.gov.au/installations/forgotten-songs): Permanent public installation that gives a place its locally lost bird species, timed to their natural daily habits, but it plays fixed recordings and doesn't respond to the living birds.
- [alexandra daisy ginsberg machine auguries](https://www.bildmuseet.umu.se/en/exhibitions/2024/alexandra-daisy-ginsberg--machine-auguries/): Light and sound installation that stages a dawn chorus and has artificial birds take it over, so it shares the dawn-chorus-as-medium premise.

*Advocate rebuts:* The overlap is in the subject, not in how the piece works. Forgotten Songs plays fixed recordings on a schedule and never listens to living birds. Machine Auguries stages a chorus of artificial birds. Neither lets the surviving birds decide, live, whether a lost bird gets seen at all, and that is the whole piece. The crow-roost guide pairs real time with counting, but nothing in it acts on the count. Here a census is never taken: the chorus itself has to answer quickly enough to keep a strip from springing back. Lost species in a dawn setting is a well-known theme, and I don't claim it as new. The gate is the work, and the critic agrees it hasn't been made.

**skeptic** (serious, card_reading `mellotron`): The idea swaps the Mellotron's physical tape strips for a Raspberry Pi counter, so the named artifact never sits in the build at all.

> The mellotron card names a real instrument: an M400-style machine whose tape head shifts across three parallel tracks and whose strips spring back on key release. The idea's own card reading says "I grow it" and then builds a software model of the strip: a 264-frame integer counter in Python on a Pi 4. That is not the Mellotron's mechanism, and it does not use any Mellotron. The builder's kit lists a Moog Grandmother and modular gear but no Mellotron, Chamberlin, or tape transport. Getting a working M400 with intact tapes means a used-instrument hunt that often runs past the $5,000 ceiling, plus rebuilding a tape drive that has not been maintained in decades. Under the literal reading the card's real object is missing, and the Pi counter is code the builder could write without any of the named artifact.

*Advocate concedes:* Fair. A 264-frame integer on a Pi is a picture of a Mellotron, not a Mellotron. Under a literal reading the instrument's real mechanism has to be physically in the build. That mechanism is a capstan that pulls a finite strip against a return spring only while the key holds a pinch roller closed, plus the M400's head that shifts across three parallel tracks. I won't promise an M400 for $5,000, and a 3/8-inch audio tape can't carry pictures anyway. So the revision builds the Mellotron transport itself, in film. Three spliced 16mm strips sit side by side on a sled that shifts across them like the M400 head. A capstan motor and a solenoid pinch roller pull the chosen strip only while its band is singing. Constant-force spring motors pull it back when the roller releases. The Pi only listens and switches solenoids. The strip, the spring and the catch-on-return are physical, as they are in the instrument.

**taste_critic** (serious, rationale): The piece is a self-explaining ecological allegory: the mechanism exists to prove that fewer singers means fewer ghosts, and a deadpan intertitle with species and last-bred year then states the moral outright.

> The idea's real material is strong: lost birds surfacing out of white and sinking back, kept alive only by the neighbours that answer them. Its stated rationale then turns that into a thesis. The text says that the habitat loss which removed the species also keeps them off the screen. The finished thing is built to demonstrate that sentence. Everything is legible and pre-interpreted, so a visitor has nothing left to find out.

Meeting it means standing in a cold field at dawn and watching a white sheet. A wood pigeon coos and a faint turtle dove swims up and sinks. After a long wait, one shot makes it to a title card reading something like 'Turtle Dove, last bred 1987.' That is the extinction-memorial placard: a ghost, a date and a hushed audience nodding. It is a very familiar register, the nature-writing elegy or museum 'lost species' installation, and it asks for solemn agreement instead of unsettling anyone.

The hard determinism also drains the uncanny. Detector bands map to taxa by pitch, a counter runs forward or back, and a title appears at frame 264. The dead birds never behave strangely. They are progress bars that are tied to a conservation statistic. A dreamlike version would let the wrong ghost appear, or would let the footage itself be odd. Here the content of the 11-second shots is the least-specified part, while the trigger logic is specified to the millisecond.

The heartbreak is there, but it is explained to you. The last-year title card is the most didactic gesture, and the sunrise cutoff exists mainly to illustrate scarcity.

*Advocate concedes:* Right about the intertitle and the thesis sentence. A name-and-date card turns the piece into a memorial placard. My rationale explained the moral when the machine should simply show it. Both go. Nothing is labelled now. A finished shot runs through its splice into the next lost bird on the same strip, so a dense band can carry one ghost straight into another. The determinism stays, because the birds are the only performers and they have to be able to drive it. But the strangeness now comes from the film itself. Each 11-second shot is archival footage of one bird singing or moving. When the hedge falls quiet, the spring pulls the strip back through a continuous-motion prism gate, and the lost bird visibly un-sings and un-flies, backwards, into the clear leader. A wren calls up a corn bunting. A wood pigeon drags a turtle dove forward and then lets it fall back. Nobody tells you which bird you saw or when it was last here.

### 2. #14: A one-tide harbour cinema that pulls archive film of this slipway through a Mellotron capstan only while a stilled sea gauge stands above the tide table's prediction, drawn as light across the slipway, and springs it back in reverse when the water falls short, because the table predicts all but the weather, so only the night's surge finishes shots.

- **Ratings:** novelty 1667 · feasibility 1347 · promise 1659
- **Cards:** real-time only, Mellotron, tide tables
- **Lineage:** carried #4
- **Original:** A one-tide harbour-wall cinema that pulls spliced cine film of this slipway through a Mellotron-style capstan only while the live sea stands above the tide table's predicted height, springing it back in reverse when the water drops under, because the table predicts everything but the weather, so only that night's surge can carry a shot to its end.
- **Machine:** An electromechanical film transport built in the Mellotron's manner. A Steenbeck continuous-motion prism gate with an LED lamp. A stepper sled carrying three spliced 16mm strips. A 24 fps capstan with a solenoid pinch roller. Constant-force spring motors, eddy-braked to about 36 fps, for the return. A mechanical ratchet pawl drops behind each splice, and microswitches sense home-at-pawl and the tail stop. A 150 mm stilling well with a small bottom orifice is bolted to the pier piles and levelled to the harbour benchmark in chart datum, with an ultrasonic range sensor looking down it. A stepper-aimed slit lamp on the harbour wall. A Raspberry Pi 4 with RTC computes the predicted height each second from the port's harmonic constants, aims the slit lamp at the predicted water's edge on the surveyed slipway profile, and compares the stilled level with the prediction using 2 cm hysteresis. It switches the solenoid, sled and lamps. All on battery., starting in `dark`

  ```
  dark --low_water_start--> waiting / lamp_on, line_on
  waiting --sea_over--> running / engage_capstan
  running --sea_under--> sinking / release_capstan
  sinking --sea_over--> running / engage_capstan
  sinking --strip_home--> waiting
  running --track_spent--> spent / release_capstan
  running --stage_turn--> turning / release_capstan
  sinking --stage_turn--> turning
  turning --strip_home--> waiting / shift_next
  waiting --stage_turn--> waiting / shift_next
  spent --stage_turn--> waiting / shift_next
  waiting --low_water_end--> ended / lamp_cut
  running --low_water_end--> ended / release_capstan, lamp_cut
  sinking --low_water_end--> ended / lamp_cut
  turning --low_water_end--> ended / lamp_cut
  spent --low_water_end--> ended / lamp_cut
  ```

  - States: `dark`: Before the table's predicted low water. The sheet and the slipway are dark.; `waiting`: The lamps are on: the sheet is white and the bar of light lies on dry concrete. The gated strip is home at its pawl, and the stilled sea is under the table's line.; `running`: The stilled sea is above the predicted height and the bar of light is under water. The capstan pulls footage forward out of white.; `sinking`: The sea has dropped under the line and the bar lies on wet stone. The spring pulls the strip back, running the footage in reverse toward white. A rise back over the line can catch it.; `turning`: The table has reached a tide-stage boundary. The roller is forced open and the strip sinks home whatever the sea does.; `spent`: The gated strip's last shot is through, and the sheet stays white until the next stage boundary.; `ended`: The next predicted low water. Both lamps are cut for good.
  - Inputs: `low_water_start`: RTC clock: the tide table's predicted low water that opens the piece.; `sea_over`: Pi comparator: the stilling-well level rises 2 cm above the table's predicted height.; `sea_under`: Pi comparator: the stilling-well level falls back below the predicted height.; `strip_home`: Microswitch: the sinking strip has sprung back against its pawl, showing clear leader.; `track_spent`: Tail-stop microswitch: the gated strip's last shot has passed its final splice.; `stage_turn`: RTC clock: the table's high water minus one hour, then high water plus one hour (fires twice).; `low_water_end`: RTC clock: the table's next predicted low water.
  - Outputs: `lamp_on`: Turns on the gate lamp, showing white on the sheet.; `line_on`: Turns on the slit lamp. From then on the Pi steers its bar of light to the table's predicted water's edge on the slipway.; `engage_capstan`: Closes the pinch roller, pulling the gated strip forward at 24 fps.; `release_capstan`: Opens the pinch roller. The spring pulls the strip back in reverse, or the pawl holds it.; `shift_next`: Steps the sled to the next strip: flood, then high water, then ebb.; `lamp_cut`: Cuts the gate lamp and the slit lamp for good.

**prosecutor** (minor, machine): Live tide-driven waterfront film and Pi-read tide-gauge art already exist, so only the prediction-versus-observation residual gating a spring-return Mellotron film transport is new, and that is a distant combination of known parts.

> The idea's combined machine is novel, but its parts have precedent. Tide-driven cinema on a waterfront exists: Hannah Fasching's Intertidal Cinema lets the tide set the projection's focus and screening. Elias Berkhout's brackish uses a Raspberry Pi to read live Thames tide level and drive a kinetic sculpture and sound in real time. Neither compares sea to a harmonic prediction, and neither uses a Mellotron-style film transport. So the live-sea-as-actuator-for-film and Pi-plus-tide-sensor-in-public-art parts are not new. The prediction-versus-observed residual and the spring-reverse film are the new parts.

*Search: 20 results*

- [Intertidal Cinema](https://we-make-money-not-art.com/intertidal_cinema/): A tidal waterfront film screening in which the tide itself controls how the projection appears, live and unrepeatable, but with no prediction comparison and no transport.
- [brackish (Elias Berkhout) as described in search result on tide-driven sound installations](https://compartsblog.doc.gold.ac.uk/?p=6617): A Raspberry Pi reads the live Thames tide level and drives a kinetic sculpture and sound in real time, which matches the sensor-to-actuator chain but not the residual idea.

*Advocate concedes:* I agree. Intertidal Cinema and brackish already cover the obvious parts: a sea that drives a projection, and a Pi that reads a tide sensor in public. Neither has the parts I care about. The first is a harmonic prediction used as the zero line, so only the weather residual, the part no table can know, can move anything. The second is a finite strip on a spring-return capstan, so falling short plays footage in reverse instead of just stopping it. Those two parts are the idea, and the revision puts more weight on both. I accept the severity as minor.

**skeptic** (serious, machine): A 3 cm hysteresis on an unfiltered ultrasonic surface reading will chatter the solenoid on every wave, so the strip reverses on each trough and never runs through a shot.

> The machine fails at its sensing step, and the failure is in the physics of the sensor, not in the film transport. The comparator uses a 3 cm hysteresis band on an ultrasonic range sensor that reads the unfiltered surface. A harbour pier with any wind has wave heights of tens of centimetres, so the measured surface swings several times the band within a single wave period. Every trough drops the reading under the line and fires sea_under, which opens the solenoid roller and springs the strip back at 36 fps. Every crest then fires sea_over and re-engages the capstan. The solenoid would chatter many times a minute, the gate would reverse on each trough, and the splices would be torn at both ends of each cycle. Shots would never advance, and the piece would sit in the lurch-and-slide case the idea calls the failure mode, for any sea with swell. The idea claims weather holds the key open, but it has no filter that separates wind-wave from surge, so the residual it depends on is buried under the noise it has not removed. The sensor also has a wide beam at pier range, picks up spray, and sits on a bracket that moves in wind, and the idea never gives the offset from bracket height to the table's chart datum. Each of these is solvable with a filter, a stilling well or a survey, which is why the severity is serious rather than fatal, but the machine as specified does not do what the idea says.

*Advocate concedes:* You're right, and it's worse than chatter. With the sensor reading the raw surface, wind-wave noise is several times larger than the surge, so the machine wasn't measuring the thing the idea is about. The fix is what tide gauges have always used: a stilling well. That's a 150 mm pipe bolted to the pier piles with a small orifice near the bottom. It physically filters out waves with periods under about a minute but passes surge and seiche. The ultrasonic sensor now looks down the pipe, so beam spread, spray and bracket sway stop mattering. The well is levelled to the harbour benchmark so the reading is in chart datum, the same datum as the table. The hysteresis grows to 2 cm on a signal that now changes over minutes, not seconds. On a calm night the image now rises and sinks back slowly over minutes, the way I wanted, instead of chattering. A surge holds it up long enough to finish shots.

**taste_critic** (serious, machine): The machine reduces the tide's harmonic prediction, hindcast sorting and residual to a single above/below comparator that no viewer can perceive, so the sheet reads as a jittery projector scrubbing clips, not as a sea failing its forecast.

> The best thing here is the image of a boy walking backwards out of the sea. Almost nothing else in the machine feeds it. The whole system comes down to one bit: sea above the line or sea below it. The harmonic constants, the hindcast sorting of reels into flood, high-water and ebb strips, the stepping sled and the ratchet pawl all sit upstream or downstream of a comparator. Nobody on the slipway can see the table, so they can't see the line the sea is meant to beat. They also can't tell which strip is in the gate, because the footage is unlabelled and undated, and the flood, high-water and ebb sorting is invisible by design. Meeting the finished thing, you would see a white sheet, then a launch that jerks forward and slides back, over and over. You wouldn't read that as a sea failing its forecast. It would look like a projector with a loose belt, or a sensor-to-film mapping, which is the familiar data-driven installation where a signal scrubs a clip. The stage turns are clock events that happen with no cause you can see, so they read as glitches. The Mellotron is only a picture on a pinch-roller-and-spring transport. The key-held-to-the-end idea becomes a threshold switch with 3 cm of hysteresis. The piece also hangs its payoff on weather. On a night without a surge, which is most nights, the cinema shows a few seconds of twitching archive and then white for the rest of a twelve-hour tide. That is a tame, patient meter that mostly doesn't happen. There is a heartbreaking piece buried in the reversal, where the sea's shortfall drags the dead backwards out of the water. But the sensing and sorting machinery doesn't serve it, and the one-bit comparator flattens it into on/off.

*Advocate concedes:* Most of this lands. Nobody can see the line, so the comparison is invisible and the piece reads as a loose belt. The revision makes the line visible on the slipway. A stepper-aimed slit lamp on the harbour wall throws a thin bar of light across the concrete ramp where the table says the water's edge should be, and it creeps up and down the ramp all night. When the sea gets past the bar and the light glints on water instead of concrete, the film runs. When the water falls back and the bar lands on wet stone again, the boy walks backwards out of the sea. Now the viewer can see the forecast and the sea disagreeing. The stage turns can be read too, because they fall as the bar slows near high water. I also agree that a surge-less night is mostly white sheet, so the night is no longer picked from the calendar alone. It is a December night with darkness over a whole tide and a positive storm surge forecast. That makes a performance likely, but the actual residual is still only known live. I rebut one point: the Mellotron is not a picture on a transport. The capstan, pinch roller, spring return, finite strip and three-track sled are the Mellotron's actual mechanism, built literally in film.

### 3. #15: A one-take live lantern film for a Pals battalion's anniversary that lights the next name from the parish memorial beside the war diary's current minute only when the nave completes its sung response, because the diary holds minutes without names, the roll holds names without minutes, and the film opens by telling the room there are more men than minutes.

- **Ratings:** novelty 1558 · feasibility 1513 · promise 1639
- **Cards:** real-time only, Ramon Llull's combinatorial wheels, liturgy
- **Lineage:** carried #7
- **Original:** A one-take projected Lullian volvelle for a Pals battalion's anniversary that turns its ring of the dead only while the nave sings, and on each breath joins the name under the pointer to the war diary's current minute, because the record holds minutes without names and the roll holds names without minutes, and the dead outnumber the minutes.
- **Machine:** A Raspberry Pi with a real-time clock module runs this state machine. It drives a lantern projector built around two stepper-driven concentric glass discs behind a slot aperture: the inner disc is etched with the diary minutes and the outer disc with the memorial names. Two PWM-dimmed LED backlights light the minute half and the name half of the aperture separately. A chancel cardioid microphone aimed at the pews feeds a voice detector with an 80 to 1000 Hz band. At zero hour the detector measures the silence floor from the quiet before the first call bell, and the full nave's RT60 from that bell's known decay. The response's sung length is set at rehearsal. The Pi plays bell samples through the church speakers and drives a thermal printer., starting in `dark`

  ```
  dark --zero_hour--> waiting / lamp_on
  waiting --response_begun--> carrying / carry_name
  waiting --minute_tick--> waiting / advance_minute
  carrying --response_complete--> placed / seat_name, toll
  carrying --minute_tick--> waiting / advance_minute
  placed --minute_tick--> waiting / next_name, advance_minute
  waiting --closing_hour--> run_out / run_names
  carrying --closing_hour--> run_out / run_names
  placed --closing_hour--> run_out / next_name, run_names
  run_out --roll_passed--> ended / lamp_cut
  ```

  - States: `dark`: Before zero hour: screen dark, church quiet.; `waiting`: This minute's diary entry is lit and the call has sounded. The next man's name sits unlit beneath it, waiting for the room's response.; `carrying`: The room is singing the response, and the man's name is brightening as it proceeds.; `placed`: The response is complete, the name burns fully lit beside this minute and is printed, the bell's tail is dying, and the minute is closed until the clock moves on.; `run_out`: The closing hour has come: there are no more minutes, and the names never seated are rolling through the frame.; `ended`: The lamp is cut, and the film is over.
  - Inputs: `zero_hour`: The real-time clock reaches the war diary's recorded zero hour on the anniversary.; `minute_tick`: The real-time clock crosses into the next minute of the war diary.; `response_begun`: Microphone detector: once the call bell's tail has decayed, 80 to 1000 Hz band energy stays above the silence floor for 0.3 s. The congregation has started the response.; `response_complete`: Microphone detector: voiced time since response_begun adds up to 70% of the rehearsed response length, and the band then stays below the silence floor for longer than the measured RT60 plus 1 s. Breaths between phrases are too short to trigger it.; `closing_hour`: The real-time clock reaches the war diary's recorded closing hour.; `roll_passed`: The outer disc's stepper count shows the last unseated name has passed the aperture.
  - Outputs: `lamp_on`: Lights the lantern on the opening card etched in the inner disc's first sector, giving the number of men and the number of minutes. The disc then steps to the first diary minute.; `advance_minute`: Steps the inner disc one sector to the new minute's diary entry, fades the name backlight to dark, strikes the soft call bell and re-arms the voice detector after the bell's RT60.; `next_name`: Steps the outer disc one sector to the next man on the memorial, unlit.; `carry_name`: Raises the name backlight in step with the response's voiced time, holding its level whenever the singing pauses.; `seat_name`: Brings the name backlight to full with the 'remembered at' caption lit, and prints the man's name and the minute on the thermal printer.; `toll`: Strikes one deep bell and mutes the voice detector until the next minute_tick.; `run_names`: Darkens the minute backlight and turns the outer disc once at reading pace with the name backlight on, so every unseated name passes the aperture.; `lamp_cut`: Cuts both backlights for good.

**prosecutor** (minor, machine): The pairing of an unrecorded dead man with a diary minute by congregational breath is new, but the name-roll-as-memorial form and live liturgical real-time projection are established, and the breath detector is unlikely to work in a reverberant nave.

> The idea's parts each have precedent, but I found no single work that combines them. Real-clock-driven liturgical or memorial projection exists in the catalog, for example Antiphon and Voices of Light. Names of the First World War dead sounded as a memorial is established; Kubisch's Voices of Memory does it for 49,000 Irish dead. Voice-activated installations are also common. What the searches did not show is a Lullian volvelle that pairs names with war-diary minutes by sung breath. The specific join is therefore novel, and the closest neighbours are only partial. The machine's reverb-slope breath detection in a stone nave is also fragile, because organ and choir tails and the 150–800 Hz band would be hard to separate from a congregation's breath.

*Search: 34 results*

- [[antiphon]] (Antiphon): Catalog work linking live real-time performance with liturgical call and response, the closest catalog neighbour to the liturgy and real-time cards.
- [[voices-of-light]] (Voices of Light): Catalog work linking liturgical material to live presentation, but it has no name-to-minute join and no wheel.
- [Voices of Memory](https://www.goethe.de/ins/ie/en/m/kul/sup/vom/mvw.html): Christina Kubisch's sound installation sounds the names of the Irish First World War dead, a name-roll memorial with no wheel, no clock and no voice control.

*Advocate concedes:* I accept the finding and its minor severity. Your own searches show the combination is new. Kubisch's Voices of Memory sounds names with no clock, no wheel and no voice control. Antiphon and Voices of Light use liturgical form but never join names to minutes. So novelty is not the problem. Fragility is, as you say: picking a breath out of a stone tail full of organ and choir is the weakest part of the machine. The revision stops listening for breaths. It waits for the whole response to finish and the nave to go quiet for longer than the measured RT60 plus 1 s, which a reverb tail cannot fake.

**skeptic** (serious, machine): The voice_dropped test fires when band energy falls at or faster than the nave's reverb slope, but a sung phrase's own tail decays at that same slope, so phrase ends and breaths cannot be told apart.

> The machine cannot do what the spec says. A nave with a few seconds of reverb has a decay slope set by the room, and a congregation's sung phrase, once the voices stop, decays along that same slope. The breath criterion is defined by the very quantity a phrase end produces, so every phrase break in 'Grant them eternal rest' reads as a breath. The minute then seals on the first mid-response phrase break and the rest of the response is lost. The balloon-pop calibration in an empty nave also measures a longer reverb time than a packed nave gives, because bodies absorb sound, so the slope threshold is wrong once the pews fill. The 150 to 800 Hz band misses the fundamentals of low male voices, which sit around 100 to 130 Hz, so the men the wheel honours drop out of the detector. The Pi, a cardioid mic and a bell sample are all available, so this is serious rather than fatal, but the detector as specified cannot separate its two triggers and needs redesign before any service.

*Advocate concedes:* You are right on all three counts. When voices stop, a phrase end decays along the room's own slope, so a slope test cannot tell a breath from a phrase break, and the minute would close halfway through 'Grant them eternal rest'. A balloon pop in an empty nave gives the wrong RT60 for a full one. A 150 Hz floor cuts off the fundamentals of the men's voices. The revision fixes all three. The trigger becomes 'response complete': voiced time adding up to at least 70% of the rehearsed response length, followed by quiet below the floor for longer than RT60 plus 1 s. No breath lasts that long, and every true end of the response does, because the next call only comes on the minute. RT60 is measured at zero hour from the first call bell's own decay in the full nave, using a known signal. The band is widened to 80 to 1000 Hz.

**taste_critic** (serious, behavior): The felt act is a congregation singing a wheel of names to a random stop, which is Wheel of Fortune in a nave, so a profound shortage (more dead than minutes) plays as a slot-machine draw.

> The strong part is the arithmetic: the dead outnumber the diary's minutes. The behavior never makes anyone feel that. In the room, a bell rings, people sing, and a ring of names spins faster with the volume. Then the singing breaks and the ring stops on whichever name the brass pointer lands on. That is a raffle drum or a prize wheel, and the cliché brings its own tension: whose name will it land on? The rationale says nothing reads as a game, but a spinner that halts on a name is the most familiar game picture there is. Nobody can aim it, so the stop is chance, and the loudness-to-speed link changes nothing about who is chosen. It is a flourish on a dice roll. The pairing is also arbitrary. Writing a name into 09:47 is a claim, whatever the rationale says, and the room is performing a random match, not a hard choice. Meeting the finished piece, I would watch a pleasant, solemn Wheel of Fortune and then forget it. The uncanny version is buried: the closing hour leaves names circling with no minute. The idea spends its hour on lottery mechanics and saves that image for the last second.

*Advocate concedes:* This is the critique that matters most. A ring that spins faster with volume and stops on whoever is under the pointer is a raffle drum, and saying it isn't a game does not stop the room asking whose name will come up. You also pointed to the better idea: the shortage should be felt from the first minute, not revealed in the last second. The revision removes chance entirely. The names come in the order they are cut on the parish memorial, so there is no 'whose name?'. The film opens on the card 'N men. M minutes.' Each completed response lights the next man fully beside the current minute's diary entry. A minute left unsung does not skip anyone; the same man waits for the next minute. The only thing the singing decides is whether a minute carries anyone at all. At the closing hour the unseated names roll through the frame over a dark minute before the lamp dies. The card that opens the film has promised that image, so it is no longer a surprise. Each pairing reads 'remembered at 09:47', which makes no claim about time of death.

## The rest, by promise

| # | Idea | Novelty | Feasibility | Promise | Outcome | Lineage |
|---|---|---|---|---|---|---|
| 11 | A one-take live film for a Pals battalion's anniversary that shows its dead as Nimatron bulb heaps by company, lets each timed war-diary entry choose a heap for as long as it stands, and lets each completed sung response name one man, because the record's own gaps ration the time and the room's prayer alone decides who is reached. | 1558 | 1623 | 1612 | revised | card swap (historical-artifact) of #7 ↓ |
| 12 | A one-take lantern film for a Pals battalion's anniversary that enciphers each diary minute under the next fallen man of the company that minute names, and turns its cipher disk one letter for each quiet beat in the nave, because whatever the room cannot hold still to read stays locked under his name in the parish book. | 1453 | 1589 | 1607 | revised | card swap (domain) of #7 ↓ |
| 7 | A one-tide harbour cinema that turns the stilled sea's half-hourly departure from its tide table into Simon steps, screening archive films of this slipway from days with matching weather between rounds while the crowd echoes the growing sequence on slipway mats, because the table holds only the astronomical sea, so tonight's weather survives only in their memory. | 1605 | 1375 | 1528 | revised | card swap (historical-artifact) of #4 ↓ |
| 2 | A rooftop silent-film night scored from dusk to dawn by a real Mellotron M400 whose keys are solenoid-pressed by each overhead migrant flight call, at the call's pitch and on its band's track, because nocturnal migration is heard only as calls and Mellotron tapes are dead session players, so passing thrushes play the orchestra live. | 1310 | 1445 | 1499 | revised | reworking of #13 ↓ |
| 8 | A one-night silent cinema in a commune's common house whose founders' Super 8 reel runs forward only while every member holds a key of a rented Mellotron, freezes when the tapes run out, and runs backward if anyone doesn't press again, because a Mellotron can't sustain a note and a commune can't simply hold consent: both must be given again. | 1460 | 1652 | 1462 | revised | card swap (domain) of #4 ↓ |
| 4 | A one-night window cinema in a closed newspaper's office that pulls morgue envelopes, clippings and prints, through a Mellotron-style 16mm capstan only while two people standing on separate pavement mats keep answering each other, springing the town backwards when talk lapses, because the paper was the town talking to itself and its morgue should move only when that resumes. | 1418 | 1428 | 1447 | revised | card swap (domain) of #13 ↓ |
| 5 | A 35-key Mellotron film keyboard on a harbour slipway that the stilled sea strikes at each 10 cm crossing, playing eight seconds of archive cine of this ramp at that water line, then going dark, because hindcast tide tables key every shot to its height, so the tide's rhythm, swell trills and moon-set compass become the playing. | 1433 | 1285 | 1419 | revised | reworking of #4 ↓ |
| 6 | A harbour-window Super 8 Mellotron whose key is held down by every wave crest above the stilled sea, running one of three 8-second quay-ladder takes forward and springing it back in each trough, its track chosen by the sea's residual against the tide table, because the sea then plays its argument with the forecast live on film, one tide, unrecorded. | 1538 | 1480 | 1419 | revised | reworking of #4 ↓ |
| 9 | A Tenebrae lantern film that projects last year's east window, at this same clock minute, beside the real window, and masks one more of its panes each time a hearse candle is snuffed, because Easter's moving date makes the two dusks visibly disagree and the snuffer, not an editor, decides which of last year's light is taken away. | 1486 | 1585 | 1368 | revised | reworking of #7 ↓ |
| 3 | A one-dawn hedgerow gamebook film whose gate shots print 'if the left hedge sings, turn to 23', lets two territory microphones pick each branch, and opens named, unlinked lost-bird pages only when left and right hedges answer each other, because countersinging is neighbours trading song across territories, and a page no link reaches suits a bird the hedge has lost. | 1438 | 1631 | 1366 | revised | card swap (historical-artifact) of #13 ↓ |
| 10 | A lantern film for the seven O Antiphon Vespers that pairs each night's title with one of the seven antiphons' 'veni' petitions, chosen by the thurible's uncounted swings during the Magnificat, because Llull's wheels make new sentences from fixed terms and only a live incensing, never rehearsed or repeated, can turn them. | 1411 | 1685 | 1297 | revised | reworking of #7 ↓ |

## Lineage

**#13 (was #13):** A one-dawn hedgerow cinema that pulls spliced film of the parish's lost breeding birds through its gate on a Mellotron capstan only while surviving birds sing in each lost bird's pitch band, springing it back, bird un-singing, between songs, because no single song can finish a shot, so a lost bird crosses only when neighbours answer each other in time.
- promise 1678
- #2 reworking of #13 ↓, promise 1499
- #4 card swap (domain) of #13 ↓, promise 1447
- #3 card swap (historical-artifact) of #13 ↓, promise 1366
- #1 reworking of #13, promise not ranked

**#14 (was #4):** A one-tide harbour cinema that pulls archive film of this slipway through a Mellotron capstan only while a stilled sea gauge stands above the tide table's prediction, drawn as light across the slipway, and springs it back in reverse when the water falls short, because the table predicts all but the weather, so only the night's surge finishes shots.
- promise 1659
- #7 card swap (historical-artifact) of #4 ↓, promise 1528
- #8 card swap (domain) of #4 ↓, promise 1462
- #5 reworking of #4 ↓, promise 1419
- #6 reworking of #4 ↓, promise 1419

**#15 (was #7):** A one-take live lantern film for a Pals battalion's anniversary that lights the next name from the parish memorial beside the war diary's current minute only when the nave completes its sung response, because the diary holds minutes without names, the roll holds names without minutes, and the film opens by telling the room there are more men than minutes.
- promise 1639
- #11 card swap (historical-artifact) of #7 ↓, promise 1612
- #12 card swap (domain) of #7 ↓, promise 1607
- #9 reworking of #7 ↓, promise 1368
- #10 reworking of #7 ↓, promise 1297

## Not ranked

- #1 not debated (advocate: invalid after retry: statement: must be at most 60 words, but has 64): A kitchen-window cinema that runs one 40-second, three-camera scene only while a bird sits on the feeder perch and cuts between angles by the weight of each bird that displaces the last, because feeder pecking orders pass the perch on without a gap, so each morning's edit is that flock's dominance order and is never cut twice.

## Judge health

Pairs judged in both orders. How often the idea shown as A won:

- novelty: A won 82 of 126 (65%); 21 of 63 pairs split between the two orders
- feasibility: A won 62 of 126 (49%); 9 of 63 pairs split between the two orders
- promise: A won 75 of 126 (60%); 12 of 63 pairs split between the two orders

Critique severities (this run's debates):

- prosecutor: fatal 0, serious 2, minor 9
- skeptic: fatal 0, serious 11, minor 0
- taste_critic: fatal 0, serious 11, minor 0

Defense outcomes: defended 0, revised 11, withdrawn 0

Prior-art search: 11 of 11 prosecutions with results, 0 with errors, 28 citations

## Provenance

- Generation: `generations/2026-12-20-round-11-literal.yaml` (sha256 `f20ee105a1bd`)
- Git commit: `3047a5566e93432690dd28d86e7fc48aad3c50f4`
- Tournament seed: 7
- Catalog at start: `2817bef743d2`
- Started: 2026-12-21T07:04:27.618737+00:00
- Stop reason: finished
- Roles: prosecutor `875fd83a0330`, skeptic `715c98c0fc0a`, taste_critic `35f2b6ae593e`, advocate `93cd4223fcc1`, judge `6912eed7650e`
- Usage: 353,389 in / 361,936 out tokens, 26 searches
- Estimated cost: $10.00 of a $14.79 budget
