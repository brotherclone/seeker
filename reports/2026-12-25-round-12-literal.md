# Debate report: 2026-12-26 run of 2026-12-25-round-12-literal

## Survivors

### 1. #11: A one-take live lumia film for a Pals battalion's anniversary whose memorial mask of pinhole cameras opens one hole per completed sung response, so that man projects his own moving image of the coloured form, because the room's prayer, not the clock, decides how many dead are seen moving before the closing hour freezes the rest.

- **Ratings:** novelty 1520 · feasibility 1497 · promise 1665
- **Cards:** real-time only, Thomas Wilfred's Clavilux, liturgy
- **Lineage:** card swap (historical-artifact) of #15 ↑
- **Original:** A one-take live lumia film for a Pals battalion's anniversary, whose colour wheel steps through the war diary's minutes and whose moving form unfurls only while the nave sings the response, uncovering one memorial pinhole per completed response, because the room's prayer, not the clock, decides how many of the dead get light before the closing hour.
- **Machine:** A Raspberry Pi with a real-time clock module, in a lined projector box at the west end. It drives a PWM-dimmed high-power LED lamp, a stepper colour wheel, a DC gear motor turning the foil form reflector, and a stepper shutter arm over the brass pinhole-camera plate. A chancel cardioid microphone faces the pews, away from the box, and feeds a voice detector in the 80 to 1000 Hz band. The detector cancels the Pi's own bell samples with an adaptive echo canceller that uses the sample as reference, and it tests for pitched, periodic energy. In a pre-roll before zero hour it measures the silence floor with the reflector motor off and with it on, and the nave's RT60 from a test bell's known decay. The response's sung length is set at rehearsal. The Pi plays the bell samples through the church speakers., starting in `dark`

  ```
  dark --pre_roll--> calibrating / calibrate
  calibrating --zero_hour--> waiting / advance_minute
  waiting --response_begun--> carrying / raise_form
  waiting --minute_tick--> waiting / advance_minute
  carrying --response_complete--> placed / seat_point, toll
  carrying --minute_tick--> waiting / advance_minute
  placed --minute_tick--> waiting / advance_minute
  waiting --closing_hour--> run_out / run_points
  carrying --closing_hour--> run_out / run_points
  placed --closing_hour--> run_out / run_points
  run_out --arm_clear--> ended / lamp_cut
  ```

  - States: `dark`: Before the pre-roll: screen dark, church quiet.; `calibrating`: The minutes before zero hour: screen still dark. The machine runs its reflector motor briefly and strikes a test bell to measure the nave's floors and RT60.; `waiting`: This minute's hue glows faintly over any images already uncovered, and the call has sounded. The next man's pinhole is still covered.; `carrying`: The room is singing. The lamp rises, the reflector turns, and every uncovered image moves in colour in step with the voiced time, holding still through pauses.; `placed`: The response is complete. The next man's own moving image is uncovered among the others, and the toll's tail is dying until the clock moves on.; `run_out`: The closing hour. Motion and colour are stopped, every image is frozen white, and the arm is withdrawing so the men never reached come out one by one.; `ended`: The lamp is cut and the film is over.
  - Inputs: `pre_roll`: The real-time clock reaches five minutes before the war diary's zero hour on the anniversary.; `zero_hour`: The real-time clock reaches the war diary's recorded zero hour on the anniversary.; `minute_tick`: The real-time clock crosses into the next minute of the war diary.; `response_begun`: Microphone detector: once the bell has been cancelled and its tail has decayed, pitched energy in the band stays above the floor for the motor's current state for 0.3 s.; `response_complete`: Microphone detector: voiced time since response_begun reaches 70% of the rehearsed response length, and the band then stays below the floor for the motor's current state for longer than the measured RT60 plus 1 s.; `closing_hour`: The real-time clock reaches the war diary's recorded closing hour.; `arm_clear`: The shutter stepper's count shows the arm has fully uncovered the last pinhole.
  - Outputs: `calibrate`: Keeps the lamp off. Measures the silence floor with the reflector motor off and then on, strikes a test bell, and measures the nave's RT60 from its decay.; `advance_minute`: Steps the colour wheel one sector to the new minute's hue, drops the lamp to a faint glow, stops the reflector, strikes the soft call bell, and re-arms the detector after the RT60.; `raise_form`: Raises the lamp and runs the form reflector in step with the voiced time, holding both still whenever the singing pauses, and switches the detector to the matching floor.; `seat_point`: Steps the arm back one hole, uncovering the next man's pinhole-camera image, and brings the lamp to full.; `toll`: Strikes one deep bell and mutes the detector until the next minute_tick.; `run_points`: Stops the reflector, turns the colour wheel to clear glass, brings the lamp to full white, and withdraws the arm at reading pace.; `lamp_cut`: Cuts the lamp for good.

**prosecutor** (serious, machine): Each strand has precedent (live lumia, real-time Somme anniversary liturgy, one-light-per-person commemoration), so only the voice-gated pinhole memory is new, and it depends on a detector that stone-nave reverb, coughing and organ sound could defeat.

> The pieces exist separately. Wilfred's Clavilux is the stated mechanism, and it is being restored for live recitals. Live, real-time Somme-centenary vigils and requiems are in the catalog. The silent "We're here because we're here" soldier performances used the real day and the real count of the dead. Voices of Light and Antiphon already pair liturgy with live performance. I found no single precedent that combines a Clavilux-style lumia, a pinhole mask and sung-response-gated uncovering, so the voice-gated memory mask is the novel part. That part also rests on a band-energy detector that must work in a reverberant stone nave, where coughs, organ tones and the bell can misfire it.

*Search: 33 results*

- [[abbey-holds-vigil-and-requiem-to-mark-somme-centenary]] (Abbey Holds Vigil and Requiem to Mark Somme Centenary): A live vigil and requiem on the real Somme centenary date, so liturgy plus real-time anniversary commemoration is already done.
- [[voices-of-light]] (Voices of Light): Liturgical text performed live with light and sound.
- [[antiphon]] (Antiphon): Antiphonal call-and-response practice tied to live performance.
- [[clavilux-wikipedia]] (Clavilux): Documents Wilfred's Clavilux and lumia mechanism.
- [[silent-soldiers-across-the-uk-mark-battle-of-the-somme-in-poignant-live-art-piece]] (Silent soldiers across the UK mark Battle of the Somme in poignant live art piece): A live Somme centenary memorial art piece performed on the anniversary, standing in for the dead.

*Advocate rebuts:* Your own search found no work that combines a lumia, a pinhole memory and uncovering gated on the sung response. The precedents you list are the ingredients, not the dish. A requiem on the date is a service. The silent soldiers stood in for the dead but did not let the room's act decide who appears. Antiphon and Voices of Light pair liturgy with performance but have no machine that remembers. The new part is not a bolt-on. It is the only reason the Clavilux and the liturgy share a room. On the detector you are right that the risk is real, and the skeptic names it more exactly. I answer it there: echo cancellation of the bell, a separate noise floor with the motor running, a test for pitched voicing, and an unaccompanied service. That risk is engineering, not a novelty problem.

**skeptic** (serious, machine): The voice detector listens in 80 to 1000 Hz, the same band as its own bell samples, stepper pulses and gear-motor whine, so the machine hears itself.

> The machine's sensing has no account of its own noise. The Pi plays soft call bells through the church speakers, and their fundamentals sit squarely in the 80 to 1000 Hz band the detector watches. The stepper arm and the DC gear motor run during the singing, and both put energy into that same band. The design still says the reflector "holds still through pauses" and that the detector re-arms "after the RT60", but the mechanism is driven by the same signal it is supposed to read. In a stone nave with an RT60 of several seconds, the bell's tail and the motor's hum will keep the band above the floor, so response_begun and response_complete can fire on the machine rather than the congregation. The idea needs isolation, a band the drive electronics cannot reach, or a second sensor. None of these appear in the spec, and the builder can only test the fix in the actual nave, not in a soundproofed studio.

*Advocate concedes:* Correct. The machine was listening to its own bells and motor in the band it watched, and in a stone nave that could fire response_begun on a bell tail or block response_complete with motor hum. The revision fixes this with signals the Pi already has. Bells are played from known samples, so an adaptive echo canceller subtracts them using the sample as reference, and the detector still re-arms only after the RT60 it measured. The projector sits in a lined box at the west end and the cardioid microphone is in the chancel, facing the pews and away from the box. In a pre-roll before zero hour the Pi measures two silence floors, with the reflector motor off and on, and always compares against the floor for the motor's current state. The arm stepper moves only after response_complete, and the toll mutes the detector until the next minute, so the arm is never heard. response_begun now needs 0.3 s of pitched, periodic energy, not just band energy, so coughs and clatter fail. The service is unaccompanied, so the organ is silent for the film. I can only test this in the nave, and the pre-roll is how the machine checks itself there each time.

**taste_critic** (serious, machine): The pinhole arm is a progress bar bolted onto the liturgy: each sung response unlocks one identical dot, so the lumia becomes a backdrop to a tally and the dead become interchangeable stars.

> Meeting the finished thing, you sit in a nearly dark nave watching a wall of pinpricks. You sing, and the dots stay put. A bell sounds. After the silence the room has to wait out (RT60 plus 1 s), one more dot appears, a deep bell tolls, and a receipt printer starts. That is unlock-on-input. The liturgy works as a button, the dead work as a counter, and the thermal-printer receipt makes the gesture feel like checkout. The hue for each minute is the only element tied to the diary's clock, and no one in the pews can read it. It would look like 'the colour changes sometimes'. The 'more men than minutes' argument and the white-versus-moving-light distinction only work if someone explains them. The film admits this when it says it carries no text on screen. The room is then left with the cliché of a constellation or candle-field standing for the dead. All the points look the same, no man is distinguishable, and the names live in a book nobody sees during the event. The Clavilux's strange gift is improvised, flowing colour-form. That is the uncanny part, and here it is cut down to a 'moves while singing' volume knob. Because everything is gated on a detector, the tension of the piece is mostly whether the microphone fires, not the grief. The ending, with unreached men appearing in still white light, is the one real image. The opening constellation has already explained it, so nothing catches the viewer off guard. A better version might exist, but as built it is solemn and tidy where it could be eerie. It is a memorial interface, not a haunting.

*Advocate concedes:* Mostly right, and you point at the better piece. Identical dots, a receipt printer and an opening constellation that explains the ending make a memorial interface. The revision changes what a pinhole is. A pinhole is not a dot. It is a camera. Each hole in the brass mask throws its own small image of the turning, coloured foil reflector onto the screen, seen from that hole's own place in the spiral, so no two sung men look alike. Each is a small, live window into the lumia, moving while the room sings, not a star that switches on. The Clavilux's uncanny form-play is now the man's own image, not a volume knob behind a tally. The receipt printer is gone, and the names stay on the memorial where they are cut. The opening roll call is gone too, so nobody is told the arithmetic. At the closing hour the reflector stops, the glass turns clear, and the arm withdraws. The men the hour never reached then come out one by one as the same frozen white image of the foil, many more than the room sang for. That is the surprise you said the old opening spoiled. The per-minute hue stays as the diary's clock made visible. It is not meant to be read, and it doesn't need to be.

### 2. #15: A one-take live lantern film for a Pals battalion's anniversary that lights the next name from the parish memorial beside the war diary's current minute only when the nave completes its sung response, because the diary holds minutes without names, the roll holds names without minutes, and the film opens by telling the room there are more men than minutes.

- **Ratings:** novelty 1551 · feasibility 1554 · promise 1650
- **Cards:** real-time only, Ramon Llull's combinatorial wheels, liturgy
- **Lineage:** carried #15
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

### 3. #14: A one-tide harbour cinema that pulls archive film of this slipway through a Mellotron capstan only while a stilled sea gauge stands above the tide table's prediction, drawn as light across the slipway, and springs it back in reverse when the water falls short, because the table predicts all but the weather, so only the night's surge finishes shots.

- **Ratings:** novelty 1640 · feasibility 1283 · promise 1638
- **Cards:** real-time only, Mellotron, tide tables
- **Lineage:** carried #14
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

## The rest, by promise

| # | Idea | Novelty | Feasibility | Promise | Outcome | Lineage |
|---|---|---|---|---|---|---|
| 13 | A one-dawn hedgerow cinema that pulls spliced film of the parish's lost breeding birds through its gate on a Mellotron capstan only while surviving birds sing in each lost bird's pitch band, springing it back, bird un-singing, between songs, because no single song can finish a shot, so a lost bird crosses only when neighbours answer each other in time. | 1591 | 1360 | 1620 | revised | carried #13 |
| 8 | A one-evening village-hall cinema that projects two shots of a family's home movies on Mellotron-style capstan transports, one per yarn, running whichever strip's yarn is the knitter's working strand and springing the other back, because the colour runs of a two-colour knitting chart then become the screening's edit, and the finished hat is its only record. | 1689 | 1442 | 1565 | revised | card swap (domain) of #14 ↓ |
| 12 | A one-take lantern film for a Pals battalion's anniversary whose ring of memorial names spins to seat a dead man at the war diary's current minute whenever a lone walker enters his 1914 home street, because the memorial lists the dead alphabetically but the town lost them street by street, and an hour on foot cannot reach them all. | 1310 | 1540 | 1549 | revised | card swap (domain) of #15 ↓ |
| 5 | A slipway-head viewer whose Mellotron-style strips, filmed from its own eyepiece at twelve measured water heights, light and play only while the tide table predicts that exact height, because then the strip's waterline is the forecast, and the ramp's shallow slope stretches any surge into a metre-scale gap between it and the live sea on the same stones. | 1445 | 1494 | 1531 | revised | reworking of #14 ↓ |
| 4 | A hive-stand cinema whose spring-return 16mm strips hold a forager's real flight home from the March willows, dragged backward toward the catkins only while departures overlap and released home in true time when they falter, because a Mellotron note sustains only while keys overlap, so leaving plays as reversed time and only coming home runs true. | 1469 | 1350 | 1484 | revised | card swap (domain) of #13 ↓ |
| 7 | A one-tide slipway cinema whose tide table exists only as RCA Mark II paper tape at the slipway head, which aims a bar of light and picks a surge-day, fair-day or short-day archive shot each six-minute row from the stilled sea's verdict, because the table fixes where the water should be but only tonight's weather picks which past answers. | 1527 | 1411 | 1445 | revised | card swap (historical-artifact) of #14 ↓ |
| 6 | A slipway listening post that sounds one eight-second Mellotron strip of this ramp's recorded water at each tide-stage through a dark December tide, sliding the hired instrument's tape frame between three past nights whenever the stilled sea leaves its forecast, because the tide table fixes which stage each key holds, so only weather chooses which night's water speaks. | 1585 | 1473 | 1432 | revised | reworking of #14 ↓ |
| 3 | A one-dawn hedgerow projector that runs a reel of the parish's lost breeding birds at fixed 24 fps while each live song band keys its own frame phase off a Novachord divider chain, because exact-phase sampling turns each combination of living singers into a distinct gait in the vanished bird, not more or less picture. | 1555 | 1604 | 1418 | revised | card swap (historical-artifact) of #13 ↓ |
| 9 | A Tenebrae lantern film whose two Lullian rings of Lamentations subjects and predicates each turn when a candle dies on their side of the hearse, composing one sentence that dims with the rite, because the acolyte's hands visibly write the night's proposition, which no one can rerun. | 1324 | 1693 | 1342 | revised | reworking of #15 ↓ |
| 1 | A garden-feeder hide whose live lens image is framed by a Mellotron-style tape strip that runs only while birds hold the perches down and then runs out to black, because each landing buys exactly one Mellotron note of sight, and a bird that settles vanishes into dark until it leaves and another lands. | 1451 | 1679 | 1336 | revised | reworking of #13 ↓ |
| 10 | A one-year dawn film from a church porch that turns two Lullian discs to where the fixed saints and Easter-moved seasons meet and holds any beaten solemnity on a third ring lit only by that morning's sky, because the calendar's clashes are computable but the light each displaced saint waits in is not. | 1341 | 1620 | 1324 | revised | reworking of #15 ↓ |

## Lineage

**#13 (was #13):** A one-dawn hedgerow cinema that pulls spliced film of the parish's lost breeding birds through its gate on a Mellotron capstan only while surviving birds sing in each lost bird's pitch band, springing it back, bird un-singing, between songs, because no single song can finish a shot, so a lost bird crosses only when neighbours answer each other in time.
- promise 1620
- #4 card swap (domain) of #13 ↓, promise 1484
- #3 card swap (historical-artifact) of #13 ↓, promise 1418
- #1 reworking of #13 ↓, promise 1336
- #2 reworking of #13, promise not ranked

**#14 (was #14):** A one-tide harbour cinema that pulls archive film of this slipway through a Mellotron capstan only while a stilled sea gauge stands above the tide table's prediction, drawn as light across the slipway, and springs it back in reverse when the water falls short, because the table predicts all but the weather, so only the night's surge finishes shots.
- promise 1638
- #8 card swap (domain) of #14 ↓, promise 1565
- #5 reworking of #14 ↓, promise 1531
- #7 card swap (historical-artifact) of #14 ↓, promise 1445
- #6 reworking of #14 ↓, promise 1432

**#15 (was #15):** A one-take live lantern film for a Pals battalion's anniversary that lights the next name from the parish memorial beside the war diary's current minute only when the nave completes its sung response, because the diary holds minutes without names, the roll holds names without minutes, and the film opens by telling the room there are more men than minutes.
- promise 1650
- #11 card swap (historical-artifact) of #15 ↑, promise 1665
- #12 card swap (domain) of #15 ↓, promise 1549
- #9 reworking of #15 ↓, promise 1342
- #10 reworking of #15 ↓, promise 1324

## Not ranked

- #2 not debated (advocate: invalid after retry: machine: reskin: The watching, shot and returning states map one-to-one onto the Mellotron's own transport (tape home with key up, key held and tape running, spring return that a key press can catch mid-strip), and the shutter only mirrors the key; the only change is that a bird crossing presses the key instead of a finger, so no new state dimension is added and no input chooses among transitions.): A night-migration scratch cinema whose black 16mm strip runs through the gate on a Mellotron capstan only while overhead flight calls keep coming, each call scratching a light mark in its pitch column, because the unseen passage then draws and projects its own film, which the spring keeps rewinding and dawn shreds.

## Judge health

Pairs judged in both orders. How often the idea shown as A won:

- novelty: A won 72 of 126 (57%); 9 of 63 pairs split between the two orders
- feasibility: A won 63 of 126 (50%); 6 of 63 pairs split between the two orders
- promise: A won 74 of 126 (59%); 13 of 63 pairs split between the two orders

Critique severities (this run's debates):

- prosecutor: fatal 0, serious 3, minor 8
- skeptic: fatal 1, serious 10, minor 0
- taste_critic: fatal 0, serious 11, minor 0

Defense outcomes: defended 0, revised 11, withdrawn 0

Prior-art search: 11 of 11 prosecutions with results, 1 with errors, 23 citations

## Provenance

- Generation: `generations/2026-12-25-round-12-literal.yaml` (sha256 `6748834d4863`)
- Git commit: `3047a5566e93432690dd28d86e7fc48aad3c50f4`
- Tournament seed: 7
- Catalog at start: `2b213b377708`
- Started: 2026-12-26T07:02:01.530166+00:00
- Stop reason: finished
- Roles: prosecutor `875fd83a0330`, skeptic `715c98c0fc0a`, taste_critic `35f2b6ae593e`, advocate `93cd4223fcc1`, judge `6912eed7650e`
- Usage: 340,903 in / 410,264 out tokens, 25 searches
- Estimated cost: $11.05 of a $14.82 budget
